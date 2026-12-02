from wiltech_labs_core import FileStore

from cards.card_repository import CardRepository
from media.media_repository import MediaRepository
from privacy.schemas import ErasedDTO


class PrivacyService:
    """Deletes what an owner can delete: drafts never checked out, and uploads no card uses."""

    def __init__(self, cards: CardRepository, media: MediaRepository, files: FileStore) -> None:
        self.cards = cards
        self.media = media
        self.files = files

    async def erase(self, owner_key: str) -> ErasedDTO:
        drafts = await self.cards.delete_drafts(owner_key)
        removed = await self.media.delete_unused(owner_key)
        for model in removed:
            await self.files.delete(model.file_key)
        return ErasedDTO(drafts_deleted=drafts, uploads_deleted=len(removed))
