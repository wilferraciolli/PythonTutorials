import pytest

from links.enums import Device
from links.visitors import country_code, device_from_user_agent, referrer_host


@pytest.mark.parametrize("user_agent,device", [
    (None, Device.UNKNOWN),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0", Device.DESKTOP),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1.15", Device.DESKTOP),
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15E148", Device.MOBILE),
    ("Mozilla/5.0 (Linux; Android 14; Pixel 8) Chrome/131.0 Mobile Safari/537.36", Device.MOBILE),
    ("Mozilla/5.0 (Linux; Android 14; SM-X710) Chrome/131.0 Safari/537.36", Device.TABLET),
    ("Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X)", Device.TABLET),
    ("Slackbot-LinkExpanding 1.0", Device.BOT),
    ("curl/8.9.1", Device.BOT),
])
def test_device(user_agent, device):
    assert device_from_user_agent(user_agent) == device


@pytest.mark.parametrize("referer,host", [
    (None, None),
    ("", None),
    ("https://WWW.Example.com/path?q=1", "www.example.com"),
    ("android-app://com.slack/", "com.slack"),
    ("not a url", None),
])
def test_referrer_host(referer, host):
    assert referrer_host(referer) == host


@pytest.mark.parametrize("header,country", [
    (None, None), ("nz", "NZ"), ("XX", None), ("T1", "T1"), ("NZL", None),
])
def test_country_code(header, country):
    assert country_code(header) == country
