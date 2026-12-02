from wiltech_labs_rest import ApiResponse, CamelModel, NoMetadata, UtcTimestamp

from cards.schemas import CardDTO
from deliveries.schemas import DeliveryDTO
from media.schemas import MediaDTO
from orders.schemas import OrderDTO


class MyDataDTO(CamelModel):
    """Everything eCards keeps about the caller (a guest or a signed-in user)."""
    exported_date: UtcTimestamp
    owner: str  # "guest" or "user"
    cards: list[CardDTO]
    uploads: list[MediaDTO]
    orders: list[OrderDTO]
    sent_cards: list[DeliveryDTO]


class ErasedDTO(CamelModel):
    drafts_deleted: int
    uploads_deleted: int


MyDataResponse = ApiResponse[MyDataDTO, NoMetadata]
ErasedResponse = ApiResponse[ErasedDTO, NoMetadata]
