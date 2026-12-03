from starlette.requests import HTTPConnection
from wiltech_labs_core import get_config, get_database

from monitors.monitor_repository import MonitorRepository
from monitors.monitor_service import MonitorService
from monitors.notifier import LogNotifier, NotificationHubNotifier
from monitors.prober import Prober


def build_monitor_service(connection: HTTPConnection, fallback_base_url: str = "") -> MonitorService:
    """
    Shared by the HTTP routes and the Worker's cron handler, which has no
    request, only a scope holding the Worker env (see entry.py).
    """
    notify_url, notify_key = get_config(connection, "NOTIFY_URL"), get_config(connection, "NOTIFY_API_KEY")
    notifier = NotificationHubNotifier(notify_url, notify_key) if notify_url and notify_key else LogNotifier()
    base_url = get_config(connection, "PUBLIC_BASE_URL") or fallback_base_url
    return MonitorService(MonitorRepository(get_database(connection)), Prober(), notifier, base_url)
