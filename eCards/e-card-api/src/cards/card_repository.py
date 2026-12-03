from typing import Any, Optional

from wiltech_labs_core import Database
from wiltech_labs_rest import to_db_datetime

from cards.enums import CardStatus
from cards.models import CardEffects, CardModel

_UNSET: Any = object()


class CardRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(self, model: CardModel) -> CardModel:
        await self.db.execute(
            "INSERT INTO cards (id, owner_key, template_id, title, front_text, inside_message, signature, font,"
            " front_art, effects, front_media_id, inside_media_id, music, music_volume, voice_media_id, language,"
            " status, created_date, updated_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                model.id,
                model.owner_key,
                model.template_id,
                model.title,
                model.front_text,
                model.inside_message,
                model.signature,
                model.font.value if model.font else None,
                model.front_art.value if model.front_art else None,
                model.effects.model_dump_json(),
                model.front_media_id,
                model.inside_media_id,
                model.music.value if model.music else None,
                model.music_volume,
                model.voice_media_id,
                model.language.value,
                model.status.value,
                to_db_datetime(model.created_date),
                to_db_datetime(model.updated_date),
            ),
        )
        return await self._get_saved(model.id)

    async def get_by_id(self, card_id: str) -> Optional[CardModel]:
        row = await self.db.fetch_one("SELECT * FROM cards WHERE id = ?", (card_id,))
        return CardModel(**row) if row else None

    async def get_by_owner(self, owner_key: str) -> list[CardModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM cards WHERE owner_key = ? ORDER BY updated_date DESC",
            (owner_key,),
        )
        return [CardModel(**row) for row in rows]

    async def update(
        self,
        card_id: str,
        updated_date: str,
        title: Optional[str] = None,
        front_text: Optional[str] = None,
        inside_message: Optional[str] = None,
        signature: Optional[str] = None,
        font: Any = _UNSET,
        front_art: Any = _UNSET,
        effects: Optional[CardEffects] = None,
        front_media_id: Any = _UNSET,
        inside_media_id: Any = _UNSET,
        music: Any = _UNSET,
        music_volume: Optional[int] = None,
        voice_media_id: Any = _UNSET,
        language: Any = None,
    ) -> CardModel:
        """
        Text fields change when not None. `font` and the media ids can also be
        cleared, so they change whenever they are passed at all (None clears).
        """
        updatable: dict[str, Any] = {
            key: value
            for key, value in (
                ("title", title),
                ("front_text", front_text),
                ("inside_message", inside_message),
                ("signature", signature),
                ("effects", effects.model_dump_json() if effects else None),
            )
            if value is not None
        }
        if font is not _UNSET:
            updatable["font"] = font.value if font else None
        if front_art is not _UNSET:
            updatable["front_art"] = front_art.value if front_art else None
        if front_media_id is not _UNSET:
            updatable["front_media_id"] = front_media_id
        if inside_media_id is not _UNSET:
            updatable["inside_media_id"] = inside_media_id
        if music is not _UNSET:
            updatable["music"] = music.value if music else None
        if music_volume is not None:
            updatable["music_volume"] = music_volume
        if voice_media_id is not _UNSET:
            updatable["voice_media_id"] = voice_media_id
        if language is not None:
            updatable["language"] = language.value
        updatable["updated_date"] = updated_date

        set_clause = ", ".join(f"{key} = ?" for key in updatable)
        await self.db.execute(f"UPDATE cards SET {set_clause} WHERE id = ?", (*updatable.values(), card_id))
        return await self._get_saved(card_id)

    async def set_status(self, card_id: str, status: CardStatus) -> None:
        await self.db.execute("UPDATE cards SET status = ? WHERE id = ?", (status.value, card_id))

    async def has_orders(self, card_id: str) -> bool:
        row = await self.db.fetch_one("SELECT 1 AS found FROM orders WHERE card_id = ? LIMIT 1", (card_id,))
        return row is not None

    async def count_since(self, owner_key: str, since: str) -> int:
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS n FROM cards WHERE owner_key = ? AND created_date >= ?",
            (owner_key, since),
        )
        return int(row["n"]) if row else 0

    async def delete_drafts(self, owner_key: str) -> int:
        """Delete this owner's drafts that never reached checkout; returns how many."""
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS n FROM cards c WHERE c.owner_key = ? AND c.status = ?"
            " AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.card_id = c.id)",
            (owner_key, CardStatus.DRAFT.value),
        )
        await self.db.execute(
            "DELETE FROM cards WHERE owner_key = ? AND status = ?"
            " AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.card_id = cards.id)",
            (owner_key, CardStatus.DRAFT.value),
        )
        return int(row["n"]) if row else 0

    async def delete(self, card_id: str) -> None:
        await self.db.execute("DELETE FROM cards WHERE id = ?", (card_id,))

    async def _get_saved(self, card_id: str) -> CardModel:
        saved = await self.get_by_id(card_id)
        if saved is None:
            raise RuntimeError(f"saved card was not found: {card_id}")
        return saved
