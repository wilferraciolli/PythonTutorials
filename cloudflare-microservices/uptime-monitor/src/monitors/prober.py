"""One HTTP check: is the URL answering as expected, and how fast?"""
import time
from dataclasses import dataclass
from typing import Optional

import httpx

from monitors.enums import HttpMethod, MonitorStatus
from monitors.models import MonitorModel

# Enough to find a keyword on a normal page without reading a whole download.
MAX_BODY_BYTES = 1024 * 1024
USER_AGENT = "uptime-monitor/0.1 (+self-hosted)"


@dataclass(frozen=True)
class ProbeResult:
    status: MonitorStatus
    http_status: Optional[int]
    latency_ms: Optional[int]
    error: Optional[str]


def _expected(monitor: MonitorModel, code: int) -> bool:
    return code in monitor.expected_statuses if monitor.expected_statuses else 200 <= code < 400


class Prober:
    def __init__(self, transport: Optional[httpx.AsyncBaseTransport] = None) -> None:
        self._transport = transport  # tests pass an httpx.MockTransport

    async def probe(self, monitor: MonitorModel) -> ProbeResult:
        method = HttpMethod.GET if monitor.keyword else monitor.method  # a keyword needs the body
        started = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=monitor.timeout_seconds, follow_redirects=True,
                                         transport=self._transport, headers={"User-Agent": USER_AGENT}) as client:
                async with client.stream(method.value, monitor.url) as response:
                    body = b""
                    if monitor.keyword:
                        async for chunk in response.aiter_bytes():
                            body += chunk
                            if len(body) >= MAX_BODY_BYTES:
                                break
        except httpx.TimeoutException:
            return ProbeResult(MonitorStatus.DOWN, None, None, f"No answer within {monitor.timeout_seconds}s")
        except httpx.HTTPError as exc:
            return ProbeResult(MonitorStatus.DOWN, None, None, f"Connection failed: {type(exc).__name__}")

        latency = int((time.monotonic() - started) * 1000)
        code = response.status_code
        if not _expected(monitor, code):
            expected = ",".join(map(str, monitor.expected_statuses)) if monitor.expected_statuses else "2xx/3xx"
            return ProbeResult(MonitorStatus.DOWN, code, latency, f"HTTP {code}, expected {expected}")
        if monitor.keyword and monitor.keyword.encode() not in body:
            return ProbeResult(MonitorStatus.DOWN, code, latency, f"Keyword {monitor.keyword!r} not found")
        return ProbeResult(MonitorStatus.UP, code, latency, None)
