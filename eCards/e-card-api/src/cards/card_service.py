from typing import Optional
from uuid import uuid4

from wiltech_labs_core import ConflictError, InvalidInputError, NotFoundError, TooManyRequestsError
from wiltech_labs_rest import (
    API_PREFIX,
    FieldMetadata,
    Link,
    choice_field,
    read_only,
    to_db_datetime,
    utc_now,
)

from card_templates.card_template_repository import CardTemplateRepository
from card_templates.enums import FrontArt
from card_templates.models import CardTemplateModel
from cards.card_repository import CardRepository
from cards.constants import (
    CARD_DATA_NAME,
    CARDS_DATA_NAME,
    LINK_CHECKOUT,
    LINK_CREATE_CARD,
    LINK_DELETE_CARD,
    LINK_DUPLICATE_CARD,
    LINK_SELF,
    LINK_TEMPLATE,
    LINK_UPDATE_CARD,
    LINK_UPLOAD_MEDIA,
    MAX_FRONT_TEXT_LENGTH,
    MAX_INSIDE_MESSAGE_LENGTH,
    MAX_SIGNATURE_LENGTH,
    MAX_TITLE_LENGTH,
)
from cards.enums import CardFont, CardStatus, MusicTrack
from cards.models import CardEffects, CardModel
from cards.schemas import (
    CardCreateRequest,
    CardDTO,
    CardEffectsPayload,
    CardListResponse,
    CardMetadata,
    CardResponse,
    CardTemplateRef,
    CardUpdateRequest,
    MediaRef,
)
from core.limits import MAX_CARDS_PER_DAY, day_ago
from media.media_repository import MediaRepository
from media.media_service import media_content_href
from media.media_types import MediaKind, MediaStatus
from media.models import MediaAssetModel


class CardService:
    """
    Drafts people design in the editor. Only the owner (user or guest) sees
    or changes a card; a paid card is locked (ORDERED) and can only be
    duplicated into a new draft.
    """

    def __init__(
        self,
        cards: CardRepository,
        templates: CardTemplateRepository,
        media: MediaRepository,
    ) -> None:
        self.cards = cards
        self.templates = templates
        self.media = media

    # --- commands -----------------------------------------------------------

    async def create_card(self, owner_key: str, request: CardCreateRequest) -> CardDTO:
        template = await self.templates.get_by_id(request.template_id)
        if template is None or not template.is_published:
            raise InvalidInputError("That card design is not available.")
        await self._check_daily_limit(owner_key)

        now = utc_now()
        model = await self.cards.create(CardModel(
            id=str(uuid4()),
            owner_key=owner_key,
            template_id=template.id,
            title=request.title or template.text(request.language, "name"),
            front_text=template.text(request.language, "defaultFrontText")[:MAX_FRONT_TEXT_LENGTH],
            inside_message=template.text(request.language, "defaultMessage")[:MAX_INSIDE_MESSAGE_LENGTH],
            language=request.language,
            signature="",
            font=self._template_font(template),
            effects=self._template_effects(template),
            status=CardStatus.DRAFT,
            created_date=now,
            updated_date=now,
        ))
        return await self.to_dto(model)

    async def update_card(self, owner_key: str, card_id: str, request: CardUpdateRequest) -> Optional[CardDTO]:
        existing = await self._get_owned(owner_key, card_id)
        if existing is None:
            return None
        if existing.status is not CardStatus.DRAFT:
            raise ConflictError("This card has been bought and can no longer be changed. Duplicate it to make a new one.")

        sent = request.model_fields_set
        kwargs: dict = {}
        if "font" in sent:
            kwargs["font"] = request.font
        if "front_art" in sent:
            kwargs["front_art"] = request.front_art
        if request.language is not None:
            kwargs["language"] = request.language
        if "music" in sent:
            kwargs["music"] = request.music
        if request.music_volume is not None:
            kwargs["music_volume"] = request.music_volume
        for field, audio in (("front_media_id", False), ("inside_media_id", False), ("voice_media_id", True)):
            if field in sent:
                media_id = getattr(request, field)
                if media_id is not None:
                    await self._check_media(owner_key, media_id, audio)
                kwargs[field] = media_id

        updated = await self.cards.update(
            card_id,
            updated_date=to_db_datetime(utc_now()),
            title=request.title.strip() if request.title else None,
            front_text=request.front_text,
            inside_message=request.inside_message,
            signature=request.signature,
            effects=CardEffects(**request.effects.model_dump()) if request.effects else None,
            **kwargs,
        )
        return await self.to_dto(updated)

    async def duplicate_card(self, owner_key: str, card_id: str) -> Optional[CardDTO]:
        existing = await self._get_owned(owner_key, card_id)
        if existing is None:
            return None
        await self._check_daily_limit(owner_key)
        now = utc_now()
        copy = existing.model_copy(update={
            "id": str(uuid4()),
            "title": f"{existing.title} (copy)"[:MAX_TITLE_LENGTH],
            "status": CardStatus.DRAFT,
            "created_date": now,
            "updated_date": now,
        })
        return await self.to_dto(await self.cards.create(copy))

    async def delete_card(self, owner_key: str, card_id: str) -> bool:
        existing = await self._get_owned(owner_key, card_id)
        if existing is None:
            return False
        if existing.status is not CardStatus.DRAFT or await self.cards.has_orders(card_id):
            raise ConflictError("A card that has been checked out can't be deleted.")
        await self.cards.delete(card_id)
        return True

    # --- queries ------------------------------------------------------------

    async def get_card(self, owner_key: str, card_id: str) -> Optional[CardDTO]:
        model = await self._get_owned(owner_key, card_id)
        return await self.to_dto(model) if model else None

    async def get_cards(self, owner_key: str) -> list[CardDTO]:
        return await self.to_dtos(await self.cards.get_by_owner(owner_key))

    async def get_owned_model(self, owner_key: str, card_id: str) -> CardModel:
        model = await self._get_owned(owner_key, card_id)
        if model is None:
            raise NotFoundError("Card not found")
        return model

    async def _get_owned(self, owner_key: str, card_id: str) -> Optional[CardModel]:
        model = await self.cards.get_by_id(card_id)
        # Someone else's card is "not found", so ids can't be probed.
        return model if model and model.owner_key == owner_key else None

    async def _check_daily_limit(self, owner_key: str) -> None:
        if await self.cards.count_since(owner_key, day_ago()) >= MAX_CARDS_PER_DAY:
            raise TooManyRequestsError("You've started a lot of cards today. Please finish one or try again tomorrow.")

    async def _check_media(self, owner_key: str, media_id: str, audio: bool) -> None:
        media = await self.media.get_by_id(media_id)
        if media is None or media.owner_key != owner_key or media.status is not MediaStatus.ACTIVE:
            raise InvalidInputError("That file was not found among your uploads.")
        if (media.kind is MediaKind.AUDIO) != audio:
            raise InvalidInputError("That's a sound, not a picture." if not audio else "That upload isn't a sound.")

    # --- mapping ------------------------------------------------------------

    @staticmethod
    def _template_font(template: CardTemplateModel) -> CardFont:
        try:
            return CardFont(template.config.get("font", CardFont.CLASSIC.value))
        except ValueError:
            return CardFont.CLASSIC

    @staticmethod
    def _template_art(template: CardTemplateModel) -> FrontArt:
        try:
            return FrontArt(template.config.get("frontArt", FrontArt.TREE.value))
        except ValueError:
            return FrontArt.TREE

    @staticmethod
    def _template_effects(template: CardTemplateModel) -> CardEffects:
        scene = template.config.get("scene")
        return CardEffects(snow=scene in ("snowfall", "aurora"), sparkles=scene in ("sparkles", "starry"))

    async def to_dto(self, model: CardModel, with_owner_links: bool = True) -> CardDTO:
        return (await self.to_dtos([model], with_owner_links))[0]

    async def to_dtos(self, models: list[CardModel], with_owner_links: bool = True) -> list[CardDTO]:
        templates = {
            template_id: await self.templates.get_by_id(template_id)
            for template_id in dict.fromkeys(model.template_id for model in models)
        }
        media = await self.media.get_by_ids(
            [media_id for model in models for media_id in (model.front_media_id, model.inside_media_id, model.voice_media_id)
             if media_id]
        )
        dtos = []
        for model in models:
            template = templates[model.template_id]
            if template is None:
                raise RuntimeError(f"card {model.id} refers to a missing template {model.template_id}")
            dtos.append(CardDTO(
                id=model.id,
                title=model.title,
                front_text=model.front_text,
                inside_message=model.inside_message,
                signature=model.signature,
                font=model.font or self._template_font(template),
                front_art=model.front_art or self._template_art(template),
                custom_front_art=model.front_art is not None,
                effects=CardEffectsPayload(**model.effects.model_dump()),
                front_media=self._media_ref(media.get(model.front_media_id or "")),
                inside_media=self._media_ref(media.get(model.inside_media_id or "")),
                music=model.music,
                music_volume=model.music_volume,
                voice_media=self._media_ref(media.get(model.voice_media_id or "")),
                status=model.status,
                template=CardTemplateRef(
                    id=template.id,
                    slug=template.slug,
                    name=template.text(model.language, "name"),
                    config=template.localized_config(model.language),
                ),
                language=model.language,
                created_date=model.created_date,
                updated_date=model.updated_date,
                links=self.build_links(model) if with_owner_links else {},
            ))
        return dtos

    @staticmethod
    def _media_ref(media: Optional[MediaAssetModel]) -> Optional[MediaRef]:
        # A picture an admin took down disappears from the card.
        if media is None or media.status is not MediaStatus.ACTIVE:
            return None
        return MediaRef(id=media.id, kind=media.kind, content_type=media.content_type, href=media_content_href(media.id))

    @staticmethod
    def build_links(model: CardModel) -> dict[str, Link]:
        url = f"{API_PREFIX}/cards/{model.id}"
        links = {
            LINK_SELF: Link(href=url, method="GET"),
            LINK_TEMPLATE: Link(href=f"{API_PREFIX}/templates/{model.template_id}", method="GET"),
            LINK_DUPLICATE_CARD: Link(href=f"{url}/duplicate", method="POST"),
        }
        if model.status is CardStatus.DRAFT:
            links[LINK_UPDATE_CARD] = Link(href=url, method="PUT")
            links[LINK_DELETE_CARD] = Link(href=url, method="DELETE")
            links[LINK_CHECKOUT] = Link(href=f"{url}/checkout", method="POST")
        return links

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {
            LINK_CREATE_CARD: Link(href=f"{API_PREFIX}/cards", method="POST"),
            LINK_UPLOAD_MEDIA: Link(href=f"{API_PREFIX}/media", method="POST"),
        }

    @staticmethod
    def build_metadata(card: Optional[CardDTO] = None) -> CardMetadata:
        locked = card is not None and card.status is not CardStatus.DRAFT
        return CardMetadata(
            id=read_only(hidden=True),
            title=FieldMetadata(mandatory=True, maxLength=MAX_TITLE_LENGTH, readOnly=locked or None),
            front_text=FieldMetadata(maxLength=MAX_FRONT_TEXT_LENGTH, readOnly=locked or None),
            inside_message=FieldMetadata(maxLength=MAX_INSIDE_MESSAGE_LENGTH, readOnly=locked or None),
            signature=FieldMetadata(maxLength=MAX_SIGNATURE_LENGTH, readOnly=locked or None),
            font=choice_field(CardFont),
            front_art=choice_field(FrontArt),
            music=choice_field(MusicTrack).model_copy(update={"mandatory": None}),
            music_volume=FieldMetadata(min=0, max=100, default=60),
            status=choice_field(CardStatus).model_copy(update={"readOnly": True}),
        )

    def build_response(self, card: CardDTO) -> CardResponse:
        return CardResponse.of(CARD_DATA_NAME, card, self.build_metadata(card), self.build_meta_links())

    def build_list_response(self, cards: list[CardDTO]) -> CardListResponse:
        return CardListResponse.of(CARDS_DATA_NAME, cards, self.build_metadata(), self.build_meta_links())
