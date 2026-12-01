from typing import Any, Mapping, Optional

from wiltech_labs_auth import UserRole, parse_role_ids
from wiltech_labs_core import Database, UniqueConstraintError

from users.models import UserModel

# Tables whose rows are owned through `owner_key` (see users.owner).
OWNED_TABLES = ("cards", "media_assets", "orders")


class UserRepository:
    """Users and their roles; reads go through `user_detail_view`."""

    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(
        self,
        user_id: str,
        name: str,
        email: str,
        role_ids: list[UserRole],
        created_date: str,
        external_user_id: Optional[str] = None,
    ) -> UserModel:
        try:
            await self.db.execute(
                "INSERT INTO users (id, external_user_id, name, email, created_date) VALUES (?, ?, ?, ?, ?)",
                (user_id, external_user_id, name, email, created_date),
            )
        except UniqueConstraintError:
            # Two first requests from the same Clerk user raced; the other one won.
            if external_user_id:
                existing = await self.get_by_external_id(external_user_id)
                if existing:
                    return existing
            raise

        await self.add_roles(user_id, role_ids)
        saved = await self.get_by_id(user_id)
        if saved is None:
            raise RuntimeError(f"saved user was not found: {user_id}")
        return saved

    async def get_by_id(self, user_id: str) -> Optional[UserModel]:
        row = await self.db.fetch_one("SELECT * FROM user_detail_view WHERE id = ?", (user_id,))
        return self._to_model(row)

    async def get_by_external_id(self, external_user_id: str) -> Optional[UserModel]:
        row = await self.db.fetch_one(
            "SELECT * FROM user_detail_view WHERE external_user_id = ?",
            (external_user_id,),
        )
        return self._to_model(row)

    async def add_roles(self, user_id: str, role_ids: list[UserRole]) -> None:
        for role_id in role_ids:
            await self.db.execute(
                "INSERT OR IGNORE INTO user_roles (user_id, role_id) VALUES (?, ?)",
                (user_id, role_id.value),
            )

    async def transfer_ownership(self, from_owner_key: str, to_owner_key: str) -> int:
        """Move every card, upload and order from one owner to another; returns the card count."""
        row = await self.db.fetch_one("SELECT COUNT(*) AS n FROM cards WHERE owner_key = ?", (from_owner_key,))
        await self.db.batch([
            (f"UPDATE {table} SET owner_key = ? WHERE owner_key = ?", (to_owner_key, from_owner_key))
            for table in OWNED_TABLES
        ])
        return int(row["n"]) if row else 0

    @staticmethod
    def _to_model(row: Optional[Mapping[str, Any]]) -> Optional[UserModel]:
        if not row:
            return None
        return UserModel(
            **{key: value for key, value in row.items() if key != "role_ids"},
            role_ids=parse_role_ids(row["role_ids"]),
        )
