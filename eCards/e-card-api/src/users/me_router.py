from fastapi import APIRouter, Depends, HTTPException, Request, status
from wiltech_labs_core import get_database

from users.me_service import MeService
from users.owner import (
    GUEST_TOKEN_HEADER,
    Owner,
    get_owner,
    guest_owner_key,
    read_guest_token,
)
from users.schemas import MeResponse
from users.user_repository import UserRepository

router = APIRouter(prefix="/me", tags=["me"])


def get_me_service(request: Request) -> MeService:
    return MeService(UserRepository(get_database(request)))


async def get_signed_in_owner(owner: Owner = Depends(get_owner)) -> Owner:
    if owner.is_guest or owner.user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    return owner


@router.get("")
async def get_me(
    owner: Owner = Depends(get_signed_in_owner),
    service: MeService = Depends(get_me_service),
) -> MeResponse:
    user = await service.user_repository.get_by_id(owner.user_id)  # type: ignore[arg-type]
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return service.build_response(service.to_dto(user))


@router.post("/claim-guest")
async def claim_guest_items(
    request: Request,
    owner: Owner = Depends(get_signed_in_owner),
    service: MeService = Depends(get_me_service),
) -> MeResponse:
    """
    Move the cards, uploads and orders made as a guest (the `X-Guest-Token`
    sent with this request) to the signed-in account.
    """
    token = read_guest_token(request)
    if not token:
        raise HTTPException(status_code=400, detail=f"{GUEST_TOKEN_HEADER} header required")

    claimed = await service.claim_guest_items(owner.key, guest_owner_key(token))
    user = await service.user_repository.get_by_id(owner.user_id)  # type: ignore[arg-type]
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return service.build_response(service.to_dto(user), claimed)
