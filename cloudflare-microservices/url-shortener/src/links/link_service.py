import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlsplit
from uuid import uuid4

from wiltech_labs_auth import ServiceCaller
from wiltech_labs_core import InvalidInputError, NotFoundError, UniqueConstraintError
from wiltech_labs_rest import API_PREFIX, FieldMetadata, Link, NoMetadata, as_utc, read_only, utc_now

from links.click_repository import ClickRepository
from links.constants import (
    CUSTOM_CODE_MAX_LENGTH,
    GENERATED_CODE_ATTEMPTS,
    GENERATED_CODE_LENGTH,
    LINK_CREATE_LINK,
    LINK_DATA_NAME,
    LINK_DELETE_LINK,
    LINK_LINK,
    LINK_LINK_STATS,
    LINK_LINK_TEMPLATE,
    LINK_NEXT_PAGE,
    LINK_QR_CODE,
    LINK_SELF,
    LINK_SHORT_URL,
    LINK_STATS_DATA_NAME,
    LINK_UPDATE_LINK,
    LINKS_DATA_NAME,
    MAX_TITLE_LENGTH,
    MAX_URL_LENGTH,
    RESERVED_CODES,
    STATS_TOP_N,
)
from links.exceptions import CodeTakenError, LinkExpiredError
from links.link_repository import LinkRepository
from links.models import ClickModel, LinkModel
from links.qr_codes import QrFormat, QrImage, render_qr
from links.schemas import (
    ClickCountDTO,
    DailyClicksDTO,
    LinkCreateRequest,
    LinkDTO,
    LinkListResponse,
    LinkMetadata,
    LinkResponse,
    LinkStatsDTO,
    LinkStatsResponse,
    LinkTemplateMetadata,
    LinkTemplateResponse,
    LinkUpdateRequest,
)
from links.visitors import Visitor

LINKS_URL = f"{API_PREFIX}/links"
_CODE_ALPHABET = string.ascii_letters + string.digits


class LinkService:
    """
    Short links owned by the API key that created them. A key never sees
    another key's links: they answer 404, as if they did not exist.
    """

    def __init__(self, links: LinkRepository, clicks: ClickRepository, short_url_base: str) -> None:
        self.links = links
        self.clicks = clicks
        self.short_url_base = short_url_base.rstrip("/")

    # --- Managing links ------------------------------------------------------

    async def create(self, request: LinkCreateRequest, caller: ServiceCaller) -> LinkDTO:
        self._check_destination(request.url)
        expires_date = self._check_expiry(request.expires_date)
        now = utc_now()

        if request.code:
            code = self._check_custom_code(request.code)
            try:
                link = await self.links.create(
                    str(uuid4()), code, request.url, request.title, caller.key_id, expires_date, now)
            except UniqueConstraintError as exc:
                raise CodeTakenError(f"The code '{code}' is already taken.") from exc
            return self.to_dto(link)

        for _ in range(GENERATED_CODE_ATTEMPTS):
            try:
                link = await self.links.create(
                    str(uuid4()), self._generate_code(), request.url, request.title, caller.key_id,
                    expires_date, now)
                return self.to_dto(link)
            except UniqueConstraintError:
                continue  # a collision: astronomically rare, so just draw again
        raise RuntimeError("could not generate a unique short code")

    async def list(self, caller: ServiceCaller, limit: int, offset: int) -> tuple[list[LinkDTO], bool]:
        """The caller's links, newest first, and whether there is another page."""
        models = await self.links.list_by_owner(caller.key_id, limit + 1, offset)
        return [self.to_dto(model) for model in models[:limit]], len(models) > limit

    async def get(self, link_id: str, caller: ServiceCaller) -> LinkDTO:
        return self.to_dto(await self._get_owned(link_id, caller))

    async def update(self, link_id: str, request: LinkUpdateRequest, caller: ServiceCaller) -> LinkDTO:
        await self._get_owned(link_id, caller)
        self._check_destination(request.url)
        expires_date = self._check_expiry(request.expires_date)
        return self.to_dto(await self.links.update(link_id, request.url, request.title, expires_date))

    async def delete(self, link_id: str, caller: ServiceCaller) -> None:
        await self._get_owned(link_id, caller)
        await self.links.delete(link_id)

    # --- Redirecting ---------------------------------------------------------

    async def follow(self, code: str, visitor: Visitor) -> str:
        """Records the click and returns where to send the visitor."""
        link = await self.links.get_by_code(code)
        if link is None:
            raise NotFoundError("Short link not found.")

        now = utc_now()
        if link.expires_date is not None and link.expires_date <= now:
            raise LinkExpiredError("This short link has expired.")

        click = ClickModel(
            id=str(uuid4()),
            link_id=link.id,
            clicked_date=now,
            country=visitor.country,
            referrer_host=visitor.referrer_host,
            device=visitor.device,
        )
        await self.clicks.record(click)
        return link.url

    # --- QR code -------------------------------------------------------------

    async def qr_code(self, link_id: str, caller: ServiceCaller, image_format: QrFormat, scale: int,
                      border: int) -> QrImage:
        """
        A QR code that opens the short URL, not the destination, so every scan
        goes through the redirect and is counted in the stats.
        """
        link = await self._get_owned(link_id, caller)
        return render_qr(f"{self.short_url_base}/{link.code}", image_format, scale, border, f"qr-{link.code}")

    # --- Stats ---------------------------------------------------------------

    async def stats(self, link_id: str, caller: ServiceCaller, days: int) -> LinkStatsDTO:
        link = await self._get_owned(link_id, caller)
        today = utc_now().date()
        first_day = today - timedelta(days=days - 1)
        since = datetime(first_day.year, first_day.month, first_day.day, tzinfo=utc_now().tzinfo)

        per_day = {row.value: row.clicks for row in await self.clicks.count_by(link.id, "day", since)}
        # Every day in the period, zeros included, so a chart needs no gap filling.
        daily = [
            DailyClicksDTO(date=day, clicks=per_day.get(day.isoformat(), 0))
            for day in (first_day + timedelta(days=offset) for offset in range(days))
        ]

        async def top(column: str) -> list[ClickCountDTO]:
            rows = await self.clicks.count_by(link.id, column, since, STATS_TOP_N)
            return [ClickCountDTO(value=row.value, clicks=row.clicks) for row in rows]

        return LinkStatsDTO(
            link_id=link.id,
            code=link.code,
            days=days,
            total_clicks=link.click_count,
            period_clicks=sum(entry.clicks for entry in daily),
            daily=daily,
            countries=await top("country"),
            referrers=await top("referrer_host"),
            devices=await top("device"),
            links={
                LINK_SELF: Link(href=f"{LINKS_URL}/{link.id}/stats?days={days}", method="GET"),
                LINK_LINK: Link(href=f"{LINKS_URL}/{link.id}", method="GET"),
            },
        )

    # --- Rules ---------------------------------------------------------------

    async def _get_owned(self, link_id: str, caller: ServiceCaller) -> LinkModel:
        link = await self.links.get_by_id(link_id)
        if link is None or link.owner_key_id != caller.key_id:
            raise NotFoundError("Link not found.")
        return link

    @staticmethod
    def _check_custom_code(code: str) -> str:
        if code.lower() in RESERVED_CODES:
            raise InvalidInputError(f"'{code}' is reserved; choose another code.")
        return code

    @staticmethod
    def _generate_code() -> str:
        return "".join(secrets.choice(_CODE_ALPHABET) for _ in range(GENERATED_CODE_LENGTH))

    def _check_destination(self, url: str) -> None:
        # A short link to another short link on this service could loop forever.
        if urlsplit(url).hostname == urlsplit(self.short_url_base).hostname:
            raise InvalidInputError("A short link can't point at this shortener.")

    @staticmethod
    def _check_expiry(expires_date: Optional[datetime]) -> Optional[datetime]:
        if expires_date is None:
            return None
        expires_date = as_utc(expires_date).replace(microsecond=0)
        if expires_date <= utc_now():
            raise InvalidInputError("expires_date must be in the future.")
        return expires_date

    # --- Shaping -------------------------------------------------------------

    def to_dto(self, link: LinkModel) -> LinkDTO:
        return LinkDTO(
            id=link.id,
            code=link.code,
            short_url=f"{self.short_url_base}/{link.code}",
            url=link.url,
            title=link.title,
            click_count=link.click_count,
            expires_date=link.expires_date,
            last_clicked_date=link.last_clicked_date,
            created_date=link.created_date,
            links=self.build_links(link),
        )

    def build_links(self, link: LinkModel) -> dict[str, Link]:
        url = f"{LINKS_URL}/{link.id}"
        return {
            LINK_SELF: Link(href=url, method="GET"),
            LINK_SHORT_URL: Link(href=f"{self.short_url_base}/{link.code}", method="GET"),
            LINK_UPDATE_LINK: Link(href=url, method="PUT"),
            LINK_DELETE_LINK: Link(href=url, method="DELETE"),
            LINK_LINK_STATS: Link(href=f"{url}/stats", method="GET"),
            LINK_QR_CODE: Link(href=f"{url}/qr-code", method="GET"),
        }

    @staticmethod
    def build_metadata() -> LinkMetadata:
        return LinkMetadata(
            id=read_only(hidden=True),
            code=read_only(),
            short_url=read_only(),
            url=FieldMetadata(mandatory=True, maxLength=MAX_URL_LENGTH),
            title=FieldMetadata(maxLength=MAX_TITLE_LENGTH),
            click_count=read_only(),
            last_clicked_date=read_only(),
            created_date=read_only(),
        )

    @staticmethod
    def build_meta_links() -> dict[str, Link]:
        return {
            LINK_CREATE_LINK: Link(href=LINKS_URL, method="POST"),
            LINK_LINK_TEMPLATE: Link(href=f"{LINKS_URL}/template", method="GET"),
        }

    def build_response(self, link: LinkDTO) -> LinkResponse:
        return LinkResponse.of(LINK_DATA_NAME, link, self.build_metadata())

    def build_list_response(self, links: list[LinkDTO], has_more: bool, limit: int, offset: int) -> LinkListResponse:
        meta_links = self.build_meta_links()
        if has_more:
            meta_links[LINK_NEXT_PAGE] = Link(href=f"{LINKS_URL}?limit={limit}&offset={offset + limit}", method="GET")
        return LinkListResponse.of(LINKS_DATA_NAME, links, self.build_metadata(), meta_links=meta_links)

    def build_template_response(self) -> LinkTemplateResponse:
        # `url=""` would fail validation: this is the empty form, not a request.
        template = LinkCreateRequest.model_construct(url="", code=None, title=None, expires_date=None)
        return LinkTemplateResponse.of(
            LINK_DATA_NAME,
            template,
            LinkTemplateMetadata(
                url=FieldMetadata(mandatory=True, maxLength=MAX_URL_LENGTH),
                code=FieldMetadata(maxLength=CUSTOM_CODE_MAX_LENGTH),
                title=FieldMetadata(maxLength=MAX_TITLE_LENGTH),
            ),
            meta_links=self.build_meta_links(),
        )

    @staticmethod
    def build_stats_response(stats: LinkStatsDTO) -> LinkStatsResponse:
        return LinkStatsResponse.of(LINK_STATS_DATA_NAME, stats, NoMetadata())
