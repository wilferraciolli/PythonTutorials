from fastapi import APIRouter, Depends, Request
from wiltech_labs_core import EmailSender, get_database

from card_templates.card_template_repository import CardTemplateRepository
from cards.card_repository import CardRepository
from cards.card_service import CardService
from core.emails import get_app_email_sender
from core.urls import ui_base_url
from deliveries.block_repository import BlockRepository
from deliveries.delivery_repository import DeliveryRepository
from media.media_repository import MediaRepository
from orders.order_repository import OrderRepository
from viewer.schemas import (
    BlockCreateRequest,
    BlockResponse,
    ReceivedCardResponse,
    ReplyCreateRequest,
    ReplyResponse,
)
from viewer.viewer_service import ViewerService

# Public: the token in the path is the recipient's credential. No sign-in.
router = APIRouter(prefix="/c", tags=["viewer"])


def get_viewer_service(
    request: Request,
    email_sender: EmailSender = Depends(get_app_email_sender),
) -> ViewerService:
    db = get_database(request)
    cards = CardRepository(db)
    return ViewerService(
        DeliveryRepository(db),
        OrderRepository(db),
        cards,
        CardService(cards, CardTemplateRepository(db), MediaRepository(db)),
        email_sender,
        ui_base_url(request),
        BlockRepository(db),
    )


@router.get("/{token}")
async def open_card(
    token: str,
    preview: bool = False,
    service: ViewerService = Depends(get_viewer_service),
) -> ReceivedCardResponse:
    """The card behind a recipient link. Records the first open unless `?preview=true` (the sender looking)."""
    return service.build_response(await service.open_card(token, preview))


@router.post("/{token}/replies", status_code=201)
async def reply_to_card(
    token: str,
    request: ReplyCreateRequest,
    service: ViewerService = Depends(get_viewer_service),
) -> ReplyResponse:
    return service.build_reply_response(await service.reply(token, request.message))


@router.post("/{token}/block")
async def block_sender(
    token: str,
    request: BlockCreateRequest,
    service: ViewerService = Depends(get_viewer_service),
) -> BlockResponse:
    """The email's "don't want cards like this?" link: stop cards from this sender, or from eCards."""
    return service.build_block_response(await service.block(token, request.scope))
