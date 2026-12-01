"""
What a click records about the visitor, read from request headers. Kept
deliberately coarse: no IP address, no full User-Agent, no full referrer URL.
"""
import re
from dataclasses import dataclass
from typing import Mapping, Optional
from urllib.parse import urlsplit

from links.enums import Device

_BOT = re.compile(
    r"bot|crawl|spider|slurp|preview|facebookexternalhit|curl|wget|python-requests|python-httpx|httpx", re.I
)
_TABLET = re.compile(r"ipad|tablet|android(?!.*mobile)", re.I)
_MOBILE = re.compile(r"mobi|iphone|ipod|android", re.I)
_COUNTRY = re.compile(r"^[A-Z0-9]{2}$")


@dataclass(frozen=True)
class Visitor:
    country: Optional[str]
    referrer_host: Optional[str]
    device: Device


def device_from_user_agent(user_agent: Optional[str]) -> Device:
    if not user_agent:
        return Device.UNKNOWN
    if _BOT.search(user_agent):
        return Device.BOT
    if _TABLET.search(user_agent):
        return Device.TABLET
    if _MOBILE.search(user_agent):
        return Device.MOBILE
    return Device.DESKTOP


def referrer_host(referer: Optional[str]) -> Optional[str]:
    if not referer:
        return None
    host = urlsplit(referer).hostname
    return host.lower() if host else None


def country_code(header: Optional[str]) -> Optional[str]:
    """
    Cloudflare's `CF-IPCountry` (ISO 3166 alpha-2, `XX` unknown, `T1` Tor).
    Missing off Cloudflare, e.g. under local uvicorn.
    """
    value = (header or "").strip().upper()
    return value if _COUNTRY.match(value) and value != "XX" else None


def visitor_from_headers(headers: Mapping[str, str]) -> Visitor:
    return Visitor(
        country=country_code(headers.get("cf-ipcountry")),
        referrer_host=referrer_host(headers.get("referer")),
        device=device_from_user_agent(headers.get("user-agent")),
    )
