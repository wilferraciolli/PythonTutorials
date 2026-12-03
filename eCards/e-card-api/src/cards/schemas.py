from typing import Annotated, Any, Optional

from pydantic import Field
from wiltech_labs_rest import (
    ApiResponse,
    BlankAsNone,
    CamelLinkedResource,
    CamelMetadataBase,
    CamelModel,
    FieldMetadata,
    UtcTimestamp,
)

from card_templates.enums import FrontArt
from cards.constants import (
    MAX_FRONT_TEXT_LENGTH,
    MAX_INSIDE_MESSAGE_LENGTH,
    MAX_SIGNATURE_LENGTH,
    MAX_TITLE_LENGTH,
)
from core.language import DEFAULT_LANGUAGE, Language
from cards.enums import CardFont, CardStatus, MusicTrack
from media.media_types import MediaKind

# --- Requests ---------------------------------------------------------------

class CardEffectsPayload(CamelModel):
    snow: bool = True
    sparkles: bool = False


class CardCreateRequest(CamelModel):
    """`POST /cards`: start a draft from a template (texts start as the template's defaults)."""
    template_id: str
    title: Annotated[Optional[str], BlankAsNone] = Field(default=None, max_length=MAX_TITLE_LENGTH)
    # The card's language: its default greeting, its emails and its recipient page.
    language: Language = DEFAULT_LANGUAGE


class CardUpdateRequest(CamelModel):
    """`PUT /cards/{id}`: only the fields sent change. Send `frontMediaId: null` to remove a picture."""
    title: Optional[str] = Field(default=None, max_length=MAX_TITLE_LENGTH)
    front_text: Optional[str] = Field(default=None, max_length=MAX_FRONT_TEXT_LENGTH)
    inside_message: Optional[str] = Field(default=None, max_length=MAX_INSIDE_MESSAGE_LENGTH)
    signature: Optional[str] = Field(default=None, max_length=MAX_SIGNATURE_LENGTH)
    font: Optional[CardFont] = None
    # One of the built-in animated artworks; null goes back to the template's.
    front_art: Optional[FrontArt] = None
    effects: Optional[CardEffectsPayload] = None
    front_media_id: Optional[str] = None
    inside_media_id: Optional[str] = None
    # Background music (null = none), its volume, and the sender's own audio (an AUDIO upload).
    music: Optional[MusicTrack] = None
    music_volume: Optional[int] = Field(default=None, ge=0, le=100)
    voice_media_id: Optional[str] = None
    language: Optional[Language] = None


# --- DTOs -------------------------------------------------------------------

class MediaRef(CamelModel):
    """A picture on a card; `href` is where its bytes are (relative to the API origin)."""
    id: str
    kind: MediaKind
    content_type: str
    href: str


class CardTemplateRef(CamelModel):
    """Enough of the template for the 3D renderer, so a card renders in one request."""
    id: str
    slug: str
    name: str
    config: dict[str, Any]


class CardDTO(CamelLinkedResource):
    id: str
    title: str
    front_text: str
    inside_message: str
    signature: str
    font: CardFont
    front_art: FrontArt
    # True when the sender picked artwork other than the template's.
    custom_front_art: bool
    effects: CardEffectsPayload
    front_media: Optional[MediaRef] = None
    inside_media: Optional[MediaRef] = None
    music: Optional[MusicTrack] = None
    music_volume: int
    language: Language
    voice_media: Optional[MediaRef] = None
    status: CardStatus
    template: CardTemplateRef
    created_date: UtcTimestamp
    updated_date: UtcTimestamp


class CardMetadata(CamelMetadataBase):
    id: FieldMetadata
    title: FieldMetadata
    front_text: FieldMetadata
    inside_message: FieldMetadata
    signature: FieldMetadata
    font: FieldMetadata
    front_art: FieldMetadata
    music: FieldMetadata
    music_volume: FieldMetadata
    status: FieldMetadata


CardResponse = ApiResponse[CardDTO, CardMetadata]
CardListResponse = ApiResponse[list[CardDTO], CardMetadata]
