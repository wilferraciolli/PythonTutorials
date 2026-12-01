from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, Request, Response, UploadFile
from wiltech_labs_auth import require_api_key
from wiltech_labs_core import InvalidInputError, get_database

from transcriptions.enums import OutputFormat, SttProvider
from transcriptions.providers.base import Audio, Segment
from transcriptions.providers.factory import get_transcribers
from transcriptions.schemas import TranscriptionResponse
from transcriptions.subtitles import to_srt
from transcriptions.transcription_cache_repository import TranscriptionCacheRepository
from transcriptions.transcription_service import TranscriptionService

router = APIRouter(prefix="/transcriptions", tags=["transcriptions"])

SCOPE_TRANSCRIBE = "audio:transcribe"
# The largest any provider accepts (Groq's 25 MB); each provider's own limit is checked in the service.
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
AUDIO_EXTENSIONS = {"mp3": "audio/mpeg", "mp4": "audio/mp4", "m4a": "audio/mp4", "mpeg": "audio/mpeg",
                    "mpga": "audio/mpeg", "wav": "audio/wav", "webm": "audio/webm", "ogg": "audio/ogg",
                    "opus": "audio/ogg", "flac": "audio/flac"}


def get_transcription_service(request: Request) -> TranscriptionService:
    return TranscriptionService(get_transcribers(request), TranscriptionCacheRepository(get_database(request)))


@router.post("", dependencies=[Depends(require_api_key(SCOPE_TRANSCRIBE))],
             responses={200: {"content": {"application/json": {}, "text/vtt": {}, "application/x-subrip": {},
                                          "text/plain": {}}}})
async def create_transcription(
        file: Annotated[UploadFile, File(description="mp3, m4a, wav, webm, ogg, flac... up to 25 MB")],
        language: Annotated[Optional[str], Form(pattern=r"^[a-z]{2}$", description="ISO 639-1; detected if left out")] = None,
        format: Annotated[OutputFormat, Form(description="json (envelope), vtt, srt or txt")] = OutputFormat.JSON,
        provider: Annotated[Optional[SttProvider], Form(description="Use only this provider")] = None,
        service: TranscriptionService = Depends(get_transcription_service),
) -> TranscriptionResponse:
    """A transcript with timestamps. `format=vtt|srt|txt` returns the file itself instead of JSON."""
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise InvalidInputError("The audio is larger than 25 MB. Split long recordings into parts.")
    if not content:
        raise InvalidInputError("The file is empty.")
    name = file.filename or "audio"
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension not in AUDIO_EXTENSIONS:
        raise InvalidInputError(f"Unsupported audio type .{extension}; use one of {sorted(AUDIO_EXTENSIONS)}.")

    audio = Audio(name=name, mime_type=AUDIO_EXTENSIONS[extension], content=content, language=language)
    dto, messages = await service.transcribe(audio, provider)

    stem = name.rsplit(".", 1)[0]
    if format == OutputFormat.VTT:
        return Response(dto.vtt, media_type="text/vtt",
                        headers={"Content-Disposition": f'attachment; filename="{stem}.vtt"'})
    if format == OutputFormat.SRT:
        srt = to_srt([Segment(s.start, s.end, s.text) for s in dto.segments])
        return Response(srt, media_type="application/x-subrip",
                        headers={"Content-Disposition": f'attachment; filename="{stem}.srt"'})
    if format == OutputFormat.TXT:
        return Response(dto.text, media_type="text/plain; charset=utf-8")
    return service.build_response((dto, messages))
