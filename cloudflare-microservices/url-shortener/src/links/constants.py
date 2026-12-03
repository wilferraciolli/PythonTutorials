# Names of the `_data` blocks in the response envelope.
LINK_DATA_NAME = "link"
LINKS_DATA_NAME = "links"
LINK_STATS_DATA_NAME = "linkStats"

# Link relation names, in a resource's `links` and in `_metaLinks`.
LINK_SELF = "self"
LINK_SHORT_URL = "shortUrl"
LINK_UPDATE_LINK = "updateLink"
LINK_DELETE_LINK = "deleteLink"
LINK_LINK_STATS = "linkStats"
LINK_QR_CODE = "qrCode"
LINK_LINK = "link"
LINK_CREATE_LINK = "createLink"
LINK_LINK_TEMPLATE = "linkTemplate"
LINK_NEXT_PAGE = "nextPage"

# API key scopes (wiltech-labs-auth `require_api_key`).
SCOPE_READ = "links:read"
SCOPE_WRITE = "links:write"

# Generated codes: 7 characters from 62 gives about 3.5 trillion codes.
GENERATED_CODE_LENGTH = 7
GENERATED_CODE_ATTEMPTS = 5

# Custom codes ("my-launch").
CUSTOM_CODE_PATTERN = r"^[A-Za-z0-9_-]{3,32}$"
CUSTOM_CODE_MAX_LENGTH = 32

# Paths the app serves itself, so they can never be a short code.
RESERVED_CODES = frozenset({"api", "docs", "redoc", "openapi", "health", "admin", "static"})

MAX_URL_LENGTH = 2048
MAX_TITLE_LENGTH = 200

PAGE_SIZE_DEFAULT, PAGE_SIZE_MAX = 50, 200
STATS_DAYS_DEFAULT, STATS_DAYS_MAX = 30, 365
STATS_TOP_N = 10
