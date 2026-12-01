"""
Who owns a card, an upload or an order: a signed-in user or a guest.

eCards can be used without an account. A guest's browser makes up a random
token once (32+ characters), keeps it in local storage and sends it on every
call as `X-Guest-Token`; we only ever store its SHA-256. A signed-in user is
identified by their Clerk token, exactly like the other APIs in this repo,
and gets a `users` row on first sight (see `users.me_service`).

Everything owned is keyed by `owner_key`:
- `user:<users.id>` for a signed-in owner;
- `guest:<sha256(token)>` for a guest.

When a guest signs in, `POST /api/me/claim-guest` moves their guest items
over to their account.
"""
from dataclasses import dataclass
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from wiltech_labs_auth import UserRole, get_authenticated_user
from wiltech_labs_core import get_database

from core.tokens import hash_token
from users.me_service import MeService
from users.user_repository import UserRepository

GUEST_TOKEN_HEADER = "X-Guest-Token"
MIN_GUEST_TOKEN_LENGTH = 32
MAX_GUEST_TOKEN_LENGTH = 128

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Owner:
    key: str
    is_guest: bool
    user_id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    role_ids: tuple[str, ...] = ()

    @property
    def is_admin(self) -> bool:
        return UserRole.ADMIN.value in self.role_ids


def user_owner_key(user_id: str) -> str:
    return f"user:{user_id}"


def guest_owner_key(token: str) -> str:
    return f"guest:{hash_token(token)}"


def read_guest_token(request: Request) -> Optional[str]:
    token = (request.headers.get(GUEST_TOKEN_HEADER) or "").strip()
    if not token:
        return None
    if not (MIN_GUEST_TOKEN_LENGTH <= len(token) <= MAX_GUEST_TOKEN_LENGTH):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid {GUEST_TOKEN_HEADER}")
    return token


async def get_optional_owner(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
) -> Optional[Owner]:
    """
    The signed-in user if a bearer token was sent (an invalid one is a 401,
    never silently treated as a guest), else the guest behind
    `X-Guest-Token`, else None.
    """
    if credentials is not None:
        clerk_user = await get_authenticated_user(request, credentials)
        service = MeService(UserRepository(get_database(request)))
        user = await service.get_or_create_current_user(clerk_user)
        return Owner(
            key=user_owner_key(user.id),
            is_guest=False,
            user_id=user.id,
            name=user.name,
            email=user.email,
            role_ids=tuple(role.value for role in user.role_ids),
        )

    token = read_guest_token(request)
    if token:
        return Owner(key=guest_owner_key(token), is_guest=True)

    return None


async def get_owner(owner: Optional[Owner] = Depends(get_optional_owner)) -> Owner:
    """Route dependency: a signed-in user or a guest; 401 for neither."""
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Sign in, or send an {GUEST_TOKEN_HEADER} header to continue as a guest",
        )
    return owner


async def require_admin_owner(owner: Owner = Depends(get_owner)) -> Owner:
    if owner.is_guest or not owner.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return owner
