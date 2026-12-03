"""WebVTT and SRT built from segments, so every provider gives the same subtitles."""
from typing import Sequence

from transcriptions.providers.base import Segment


def _timestamp(seconds: float, separator: str) -> str:
    millis = max(int(round(seconds * 1000)), 0)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"


def to_vtt(segments: Sequence[Segment]) -> str:
    cues = [f"{_timestamp(s.start, '.')} --> {_timestamp(s.end, '.')}\n{s.text}" for s in segments if s.text]
    return "WEBVTT\n\n" + "\n\n".join(cues) + ("\n" if cues else "")


def to_srt(segments: Sequence[Segment]) -> str:
    cues = [f"{index}\n{_timestamp(s.start, ',')} --> {_timestamp(s.end, ',')}\n{s.text}"
            for index, s in enumerate((s for s in segments if s.text), start=1)]
    return "\n\n".join(cues) + ("\n" if cues else "")
