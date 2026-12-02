from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config, get_database, get_file_store

from renders.engines import BrowserRenderingEngine, Engine, GotenbergEngine
from renders.render_service import RenderService


def get_engines(connection: HTTPConnection) -> list[Engine]:
    """RENDER_PROVIDERS order (default CLOUDFLARE,GOTENBERG); an engine without its settings is skipped."""
    engines: list[Engine] = []
    for name in (get_config(connection, "RENDER_PROVIDERS") or "CLOUDFLARE,GOTENBERG").upper().split(","):
        name = name.strip()
        account, token = get_config(connection, "CF_ACCOUNT_ID"), get_config(connection, "CF_BROWSER_API_TOKEN")
        if name == "CLOUDFLARE" and account and token:
            engines.append(BrowserRenderingEngine(account, token))
        elif name == "GOTENBERG" and get_config(connection, "GOTENBERG_URL"):
            engines.append(GotenbergEngine(get_config(connection, "GOTENBERG_URL")))
    return engines


def build_render_service(connection: HTTPConnection, fallback_base_url: str = "") -> RenderService:
    return RenderService(get_engines(connection), get_database(connection), get_file_store(connection),
                         get_config(connection, "PUBLIC_BASE_URL") or fallback_base_url)
