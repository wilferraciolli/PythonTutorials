from enum import Enum


class SttProvider(str, Enum):
    GROQ = "GROQ"              # whisper-large-v3-turbo over Groq's OpenAI-compatible API
    CLOUDFLARE = "CLOUDFLARE"  # Workers AI @cf/openai/whisper-large-v3-turbo


class OutputFormat(str, Enum):
    JSON = "json"  # the envelope
    VTT = "vtt"    # a WebVTT subtitle file
    SRT = "srt"    # a SubRip subtitle file
    TXT = "txt"    # plain text
