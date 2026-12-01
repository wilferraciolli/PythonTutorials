from typing import Optional
from uuid import uuid4

from wiltech_labs_auth import AuthenticatedUser, UserRole
from wiltech_labs_rest import (
    API_PREFIX,
    Link,
    Message,
    MessageType,
    read_only,
    to_db_datetime,
    utc_now,
)

from users.constants import LINK_CLAIM_GUEST, LINK_SELF, ME_DATA_NAME
from users.models import UserModel
from users.schemas import MeDTO, MeMetadata, MeResponse
from users.user_repository import UserRepository


class MeService:
    """
    Maps the Clerk identity onto our own `users` row, creating it the first
    time a Clerk user is seen. Roles in the token that the saved user lacks
    are added, never removed (same rule as fastapi-template).
    """

    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def get_or_create_current_user(self, current_user: AuthenticatedUser) -> UserModel:
        existing = await self.user_repository.get_by_external_id(current_user.id)
        roles = self._normalise_role_ids(current_user.role_ids)

        if existing:
            missing = [role for role in roles if role not in existing.role_ids and role is not UserRole.STANDARD]
            if not missing:
                return existing
            await self.user_repository.add_roles(existing.id, missing)
            return await self.user_repository.get_by_id(existing.id) or existing

        return await self.user_repository.create(
            user_id=str(uuid4()),
            name=current_user.name,
            email=current_user.email or f"{current_user.id}@clerk.local",
            role_ids=roles,
            created_date=to_db_datetime(utc_now()),
            external_user_id=current_user.id,
        )

    async def claim_guest_items(self, user_owner_key: str, guest_owner_key: str) -> int:
        return await self.user_repository.transfer_ownership(guest_owner_key, user_owner_key)

    @staticmethod
    def _normalise_role_ids(role_ids: list[str]) -> list[UserRole]:
        roles: list[UserRole] = []
        for role_id in role_ids:
            try:
                roles.append(UserRole(role_id))
            except ValueError:
                continue
        return list(dict.fromkeys(roles)) or [UserRole.STANDARD]

    @staticmethod
    def to_dto(model: UserModel) -> MeDTO:
        return MeDTO(
            id=model.id,
            name=model.name,
            email=model.email,
            role_ids=model.role_ids,
            links={
                LINK_SELF: Link(href=f"{API_PREFIX}/me", method="GET"),
                LINK_CLAIM_GUEST: Link(href=f"{API_PREFIX}/me/claim-guest", method="POST"),
            },
        )

    @staticmethod
    def build_metadata() -> MeMetadata:
        return MeMetadata(
            id=read_only(hidden=True),
            name=read_only(),
            email=read_only(),
            role_ids=read_only(),
        )

    def build_response(self, me: MeDTO, claimed: Optional[int] = None) -> MeResponse:
        messages = []
        if claimed:
            messages.append(Message(type=MessageType.SUCCESS, value=f"{claimed} guest card(s) moved to your account."))
        return MeResponse.of(ME_DATA_NAME, me, self.build_metadata(), messages=messages)
