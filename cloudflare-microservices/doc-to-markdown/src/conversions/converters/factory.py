from typing import Optional

from starlette.requests import HTTPConnection
from wiltech_labs_core import NotConfiguredError, get_config

from conversions.converters.base import MarkdownConverter
from conversions.converters.basic import BasicConverter
from conversions.converters.cloudflare import CloudflareBindingConverter, CloudflareRestConverter
from conversions.enums import Converter


def cloudflare_converter(request: HTTPConnection) -> Optional[MarkdownConverter]:
    """
    The env.AI binding inside a Worker (no token needed), otherwise the REST
    API when CF_AI_ACCOUNT_ID and CF_AI_API_TOKEN are set; None when neither.
    Same "prefer the binding" rule as get_database and get_ai.
    """
    env = request.scope.get("env")
    if env is not None and hasattr(env, "AI"):
        return CloudflareBindingConverter(env.AI)
    account_id = get_config(request, "CF_AI_ACCOUNT_ID")
    api_token = get_config(request, "CF_AI_API_TOKEN")
    if account_id and api_token:
        return CloudflareRestConverter(account_id, api_token)
    return None


def get_converters(request: HTTPConnection) -> dict[Converter, MarkdownConverter]:
    """Every converter available in this runtime. BASIC always is."""
    converters: dict[Converter, MarkdownConverter] = {Converter.BASIC: BasicConverter()}
    cloudflare = cloudflare_converter(request)
    if cloudflare is not None:
        converters[Converter.CLOUDFLARE] = cloudflare
    return converters


def require(converters: dict[Converter, MarkdownConverter], kind: Converter) -> MarkdownConverter:
    if kind not in converters:
        raise NotConfiguredError(
            "The CLOUDFLARE converter needs the Workers AI binding (in a Worker) or "
            "CF_AI_ACCOUNT_ID and CF_AI_API_TOKEN (see .env.example)")
    return converters[kind]
