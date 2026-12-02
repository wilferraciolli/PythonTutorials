from enum import Enum


class MonitorKind(str, Enum):
    HTTP = "HTTP"            # this service calls the URL on a schedule
    HEARTBEAT = "HEARTBEAT"  # a cron job or backup calls /ping/{token}; silence means DOWN


class HttpMethod(str, Enum):
    GET = "GET"
    HEAD = "HEAD"


class MonitorStatus(str, Enum):
    PENDING = "PENDING"  # not checked yet
    UP = "UP"
    DOWN = "DOWN"
