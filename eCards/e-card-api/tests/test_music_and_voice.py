"""Phase 2 (background music) and phase 3 (the sender's own audio)."""
from conftest import ANIMATED_GIF, guest_headers

# The first bytes of each audio format we accept (enough for sniffing).
MP3 = b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 64
WEBM_RECORDING = b"\x1a\x45\xdf\xa3" + b"\x00" * 64  # what Chrome/Firefox MediaRecorder makes
M4A = b"\x00\x00\x00\x20ftypM4A " + b"\x00" * 64
WAV = b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 64


def new_card(client, headers) -> dict:
    template_id = client.get("/api/templates").json()["_data"]["templates"][0]["id"]
    return client.post("/api/cards", json={"templateId": template_id}, headers=headers).json()["_data"]["card"]


def upload_audio(client, headers, data: bytes, name: str = "voice.webm"):
    return client.post("/api/media", params={"purpose": "AUDIO"}, files={"file": (name, data, "audio/webm")}, headers=headers)


def test_a_card_starts_without_music(client):
    card = new_card(client, guest_headers())
    assert card["music"] is None
    assert card["musicVolume"] == 60
    assert card["voiceMedia"] is None


def test_choose_and_remove_background_music(client):
    guest = guest_headers()
    card = new_card(client, guest)
    url = f"/api/cards/{card['id']}"

    updated = client.put(url, json={"music": "silent_night", "musicVolume": 35}, headers=guest).json()["_data"]["card"]
    assert (updated["music"], updated["musicVolume"]) == ("silent_night", 35)

    assert client.put(url, json={"music": "macarena"}, headers=guest).status_code == 422
    assert client.put(url, json={"musicVolume": 101}, headers=guest).status_code == 422

    cleared = client.put(url, json={"music": None}, headers=guest).json()["_data"]["card"]
    assert cleared["music"] is None
    assert cleared["musicVolume"] == 35


def test_audio_uploads_are_recognised(client):
    guest = guest_headers()
    for data, content_type in ((MP3, "audio/mpeg"), (WEBM_RECORDING, "audio/webm"), (M4A, "audio/mp4"), (WAV, "audio/wav")):
        media = upload_audio(client, guest, data).json()["_data"]["media"]
        assert (media["kind"], media["contentType"]) == ("AUDIO", content_type)

    # A picture isn't audio, and audio isn't a picture.
    assert upload_audio(client, guest, ANIMATED_GIF).status_code in (400, 422)
    assert client.post("/api/media", files={"file": ("a.mp3", MP3, "audio/mpeg")}, headers=guest).status_code in (400, 422)


def test_voice_message_on_a_card_reaches_the_recipient(client):
    guest = guest_headers()
    card = new_card(client, guest)
    voice = upload_audio(client, guest, WEBM_RECORDING).json()["_data"]["media"]
    picture = client.post("/api/media", files={"file": ("a.gif", ANIMATED_GIF, "image/gif")}, headers=guest).json()["_data"]["media"]
    url = f"/api/cards/{card['id']}"

    # Sounds and pictures only go where they belong.
    assert client.put(url, json={"voiceMediaId": picture["id"]}, headers=guest).status_code in (400, 422)
    assert client.put(url, json={"frontMediaId": voice["id"]}, headers=guest).status_code in (400, 422)

    updated = client.put(url, json={"voiceMediaId": voice["id"], "music": "jingle_bells"}, headers=guest).json()["_data"]["card"]
    assert updated["voiceMedia"]["id"] == voice["id"]
    assert updated["voiceMedia"]["kind"] == "AUDIO"

    # In use, so it can't be deleted, and erasing my data keeps it.
    assert client.delete(f"/api/media/{voice['id']}", headers=guest).status_code == 409
    client.post(f"/api/cards/{card['id']}/checkout", json={
        "currency": "GBP", "senderName": "Sam", "senderEmail": "sam@example.com",
        "recipients": [{"name": "Ana", "email": "ana@example.com"}],
    }, headers=guest)
    assert client.post("/api/my-data/erase", headers=guest).json()["_data"]["erased"]["uploadsDeleted"] == 1  # the picture

    token = client.get("/api/deliveries", headers=guest).json()["_data"]["deliveries"][0]["viewPath"][3:]
    received = client.get(f"/api/c/{token}").json()["_data"]["receivedCard"]["card"]
    assert received["music"] == "jingle_bells"
    assert received["voiceMedia"]["id"] == voice["id"]
    sound = client.get(received["voiceMedia"]["href"])
    assert sound.status_code == 200
    assert sound.headers["content-type"] == "audio/webm"
