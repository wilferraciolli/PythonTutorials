from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config, get_database, get_file_store

from drops.drop_repository import DropRepository
from drops.drop_service import DropService
from drops.passwords import DEFAULT_ITERATIONS


def build_drop_service(connection: HTTPConnection, fallback_base_url: str = "") -> DropService:
    """Shared by the routes and the Worker's cron handler. Files: a folder locally, the R2 binding FILES in a Worker."""
    iterations = int(get_config(connection, "PASSWORD_ITERATIONS", str(DEFAULT_ITERATIONS)) or DEFAULT_ITERATIONS)
    return DropService(DropRepository(get_database(connection)), get_file_store(connection),
                       get_config(connection, "PUBLIC_BASE_URL") or fallback_base_url, iterations)
