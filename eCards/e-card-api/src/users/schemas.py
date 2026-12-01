from wiltech_labs_auth import UserRole
from wiltech_labs_rest import (
    ApiResponse,
    CamelLinkedResource,
    CamelMetadataBase,
    FieldMetadata,
)


class MeDTO(CamelLinkedResource):
    id: str
    name: str
    email: str
    role_ids: list[UserRole]


class MeMetadata(CamelMetadataBase):
    id: FieldMetadata
    name: FieldMetadata
    email: FieldMetadata
    role_ids: FieldMetadata


MeResponse = ApiResponse[MeDTO, MeMetadata]
