from enum import Enum
from typing import Optional

from pydantic import Field
from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    CamelModel,
    FieldMetadata,
    NoMetadata,
    UtcTimestamp,
)

from cards.schemas import CardDTO
from deliveries.schemas import ReplyDTO
from viewer.constants import MAX_REPLY_LENGTH


class ReceivedCardDTO(CamelLinkedResource):
    """What a recipient sees at /c/{token}: the card plus who it is from and for."""
    recipient_name: str
    sender_name: str
    personal_message: Optional[str] = None
    sent_at: Optional[UtcTimestamp] = None
    replies_left: int
    card: CardDTO


class ReceivedCardMetadata(CamelMetadataBase):
    reply_message: FieldMetadata


class ReplyCreateRequest(CamelModel):
    message: str = Field(min_length=1, max_length=MAX_REPLY_LENGTH)


class BlockScope(str, Enum):
    SENDER = "SENDER"  # no more cards from whoever sent this one
    ALL = "ALL"        # no more cards from eCards at all


class BlockCreateRequest(CamelModel):
    scope: BlockScope = BlockScope.SENDER


class BlockDTO(CamelModel):
    scope: BlockScope
    sender_name: str


ReceivedCardResponse = ApiResponse[ReceivedCardDTO, ReceivedCardMetadata]
ReplyResponse = ApiResponse[ReplyDTO, NoMetadata]
BlockResponse = ApiResponse[BlockDTO, NoMetadata]
