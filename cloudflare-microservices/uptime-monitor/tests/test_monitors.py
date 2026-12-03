import asyncio
from datetime import timedelta

import httpx
import pytest
from wiltech_labs_rest import utc_now

SITE = "https://example.com/health"


def create(client, key, expected=201, **body):
    body.setdefault("name", "Example")
    if body.get("kind", "HTTP") == "HTTP":
        body.setdefault("url", SITE)
    response = client.post("/api/monitors", json=body, headers=key)
    assert response.status_code == expected, response.text
    return response.json()["_data"]["monitor"] if expected == 201 else response.json()


def run(service, minutes_from_now: float = 0):
    return asyncio.run(service.run(now=utc_now() + timedelta(minutes=minutes_from_now)))


def get(client, key, monitor_id):
    return client.get(f"/api/monitors/{monitor_id}", headers=key).json()["_data"]["monitor"]


# --- CRUD -----------------------------------------------------------------------

def test_needs_an_api_key(client):
    assert client.get("/api/monitors").status_code == 401


def test_create_http_monitor(client, key):
    monitor = create(client, key, keyword="healthy", expected_statuses=[200, 204])
    assert monitor["status"] == "PENDING" and monitor["kind"] == "HTTP" and monitor["ping_url"] is None
    assert monitor["expected_statuses"] == [200, 204]
    assert monitor["links"]["checks"]["href"] == f"/api/monitors/{monitor['id']}/checks"


@pytest.mark.parametrize("body", [
    {"kind": "HTTP", "url": None},                               # HTTP needs a url
    {"kind": "HEARTBEAT", "url": SITE},                          # a heartbeat has none
    {"url": "ftp://example.com"},
    {"interval_minutes": 0},
    {"expected_statuses": [99]},
])
def test_validation(client, key, body):
    create(client, key, expected=422, **body)


def test_update_and_delete(client, key, service, sites):
    sites.set(SITE)
    monitor = create(client, key)
    run(service)
    updated = client.put(f"/api/monitors/{monitor['id']}", json={"name": "Renamed", "url": SITE, "interval_minutes": 10},
                         headers=key).json()["_data"]["monitor"]
    assert updated["name"] == "Renamed" and updated["status"] == "UP"  # same URL: state kept
    moved = client.put(f"/api/monitors/{monitor['id']}", json={"name": "Moved", "url": "https://other.example/"},
                       headers=key).json()["_data"]["monitor"]
    assert moved["status"] == "PENDING"                                  # new URL: start over
    assert client.get(f"/api/monitors/{monitor['id']}/checks", headers=key).json()["_data"]["checks"]  # history kept

    assert client.delete(f"/api/monitors/{monitor['id']}", headers=key).status_code == 204
    assert client.get(f"/api/monitors/{monitor['id']}", headers=key).status_code == 404


# --- Checks and alerts ----------------------------------------------------------

def test_first_good_check_is_up_without_alert(client, key, service, sites, notifier):
    sites.set(SITE, 200, "all healthy")
    monitor = create(client, key, keyword="healthy")
    result = run(service)
    assert (result.checked, result.up, result.down) == (1, 1, 0)
    detail = get(client, key, monitor["id"])
    assert detail["status"] == "UP"
    assert detail["uptime_24h"]["checks"] == 1 and detail["uptime_24h"]["uptime_percent"] == 100.0
    assert notifier.alerts == []
    assert sites.requests[0].headers["user-agent"].startswith("uptime-monitor/")


def test_down_needs_consecutive_failures_then_recovers(client, key, service, sites, notifier):
    sites.set(SITE)
    monitor = create(client, key, failure_threshold=2, interval_minutes=1)
    run(service)                                   # UP

    sites.set(SITE, 503)
    run(service, 1)                                # one failure: still UP (a blip)
    assert get(client, key, monitor["id"])["status"] == "UP" and notifier.alerts == []

    run(service, 2)                                # second failure: DOWN + alert
    detail = get(client, key, monitor["id"])
    assert detail["status"] == "DOWN" and detail["consecutive_failures"] == 2
    assert notifier.alerts[0]["title"] == "🔴 Example is DOWN"
    assert notifier.alerts[0]["priority"] == "HIGH"
    assert "HTTP 503, expected 2xx/3xx" in notifier.alerts[0]["message"]

    run(service, 3)                                # still down: no repeat alert
    assert len(notifier.alerts) == 1

    sites.set(SITE)
    run(service, 4)                                # back: recovery alert
    assert get(client, key, monitor["id"])["status"] == "UP"
    assert notifier.alerts[1]["title"] == "✅ Example is back UP"
    assert notifier.alerts[0]["dedupe_key"] != notifier.alerts[1]["dedupe_key"]


@pytest.mark.parametrize("setup,error", [
    (lambda s: s.set(SITE, 200, "maintenance page"), "Keyword 'healthy' not found"),
    (lambda s: s.fail(SITE, httpx.ConnectTimeout("slow")), "No answer within 10s"),
    (lambda s: s.fail(SITE, httpx.ConnectError("refused")), "Connection failed: ConnectError"),
])
def test_failure_reasons(client, key, service, sites, setup, error):
    setup(sites)
    monitor = create(client, key, keyword="healthy", failure_threshold=1)
    run(service)
    checks = client.get(f"/api/monitors/{monitor['id']}/checks", headers=key).json()["_data"]["checks"]
    assert checks[0]["status"] == "DOWN" and checks[0]["error"] == error


def test_only_due_monitors_are_checked(client, key, service, sites):
    sites.set(SITE)
    create(client, key, interval_minutes=5)
    assert run(service).checked == 1
    later = run(service, 2)
    assert later.checked == 0 and later.skipped_not_due == 1
    assert run(service, 5).checked == 1


def test_disabled_monitors_are_skipped(client, key, service, sites):
    sites.set(SITE)
    create(client, key, enabled=False)
    assert run(service).checked == 0


def test_alert_failure_does_not_break_the_run(client, key, service, sites, notifier):
    notifier.ok = False
    sites.set(SITE, 500)
    monitor = create(client, key, failure_threshold=1)
    result = run(service)
    assert result.down == 1 and result.alerts == 0
    assert get(client, key, monitor["id"])["status"] == "DOWN"


def test_runs_endpoint(client, key, sites):
    sites.set(SITE)
    create(client, key)
    body = client.post("/api/runs", headers=key).json()
    assert body["_data"]["run"]["checked"] == 1


# --- Heartbeats -----------------------------------------------------------------

def test_heartbeat_lifecycle(client, key, service, notifier):
    monitor = create(client, key, name="Nightly backup", kind="HEARTBEAT", interval_minutes=60, grace_minutes=10)
    assert monitor["ping_url"].startswith("https://uptime.example.com/ping/")
    token = monitor["ping_url"].rsplit("/", 1)[1]

    run(service, 30)
    assert get(client, key, monitor["id"])["status"] == "PENDING"          # within interval + grace

    run(service, 71)                                                     # 60 + 10 minutes passed, no ping
    assert get(client, key, monitor["id"])["status"] == "DOWN"
    assert notifier.alerts[0]["title"] == "🔴 Nightly backup is DOWN"
    assert notifier.alerts[0]["message"].startswith("No ping for 7")

    response = client.get(f"/ping/{token}")
    assert response.status_code == 200 and response.text == "OK\n"
    assert get(client, key, monitor["id"])["status"] == "UP"
    assert notifier.alerts[1]["title"] == "✅ Nightly backup is back UP"

    client.post(f"/ping/{token}")                                       # POST works too, no new alert
    assert len(notifier.alerts) == 2


def test_unknown_ping_is_404(client):
    assert client.get("/ping/not-a-token").status_code == 404


# --- Status page ----------------------------------------------------------------

def test_status_page_is_public_and_shows_only_public_monitors(client, key, service, sites):
    sites.set(SITE)
    create(client, key, name="Website", public=True)
    create(client, key, name="Internal NAS", url="https://nas.example/")
    run(service)
    entries = client.get("/api/status").json()["_data"]["status"]
    assert [(e["name"], e["status"], e["uptime_24h"]) for e in entries] == [("Website", "UP", 100.0)]
    assert "url" not in entries[0]


def test_template(client, key):
    body = client.get("/api/monitors/template", headers=key).json()
    assert body["_data"]["monitor"]["interval_minutes"] == 5
    assert [v["id"] for v in body["_metadata"]["kind"]["values"]] == ["HTTP", "HEARTBEAT"]
    assert body["_metaLinks"]["runChecks"] == {"href": "/api/runs", "method": "POST"}
