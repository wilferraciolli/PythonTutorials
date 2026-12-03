# Names of the `_data` blocks in the response envelope.
SUMMARY_DATA_NAME = "summary"
SENTIMENT_DATA_NAME = "sentiment"
CLASSIFICATION_DATA_NAME = "classification"
REDACTION_DATA_NAME = "redaction"
ENTITIES_DATA_NAME = "entityExtraction"
KEYWORDS_DATA_NAME = "keywords"

# The API key scope every endpoint needs (wiltech-labs-auth `require_api_key`).
SCOPE_ANALYSE = "text:analyse"

# Provider order when AI_PROVIDERS isn't set: Groq first (fast, generous free
# tier), Workers AI when Groq rate-limits or fails.
DEFAULT_PROVIDERS = ("groq", "cloudflare")

# About 3,000 tokens of English. Groq's free tier caps tokens per minute per
# model, so one huge request could use the whole minute.
MAX_TEXT_LENGTH = 12_000

# Answers are short JSON; this keeps a runaway reply from eating the quota.
MAX_ANSWER_TOKENS = 1_024

# One extra attempt when the model's JSON doesn't match the expected shape.
JSON_ATTEMPTS = 2

MAX_LABELS = 20
MAX_LABEL_LENGTH = 50
MAX_KEYWORDS = 30
SUMMARY_WORDS_MIN, SUMMARY_WORDS_MAX, SUMMARY_WORDS_DEFAULT = 10, 500, 80
