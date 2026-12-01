from typing import Optional

from pydantic import BaseModel
from wiltech_labs_auth import UserRole
from wiltech_labs_rest import UtcDateTime


class UserModel(BaseModel):
    """A `user_detail_view` row: a user plus their roles."""
    id: str
    external_user_id: Optional[str] = None
    name: str
    email: str
    created_date: UtcDateTime
    role_ids: list[UserRole]
