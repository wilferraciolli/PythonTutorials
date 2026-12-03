# Names of the `_data` blocks in the response envelope.
CONVERSIONS_DATA_NAME = "conversions"
FORMATS_DATA_NAME = "formats"

LINK_CREATE_CONVERSION = "createConversion"
LINK_FORMATS = "formats"

SCOPE_CONVERT = "documents:convert"

MAX_FILES = 5
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 20 * 1024 * 1024

# D1 rows are limited to 2 MB, so very long results aren't cached.
MAX_CACHED_MARKDOWN_CHARS = 1_000_000
