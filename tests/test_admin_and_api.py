import json as json_lib
import re
from dataclasses import replace

import httpx

from app import assistant
from app.assistant import parse_reply
from tests.conftest import get_csrf


def login_admin(client):
    token = get_csrf(client)
    client.post("/login", data={"email": "admin@tickethub.kz", "password": "admin12345", "csrf": token})
    return get_csrf(client, "/admin")


def test_admin_dashboard(client):
    login_admin(client)
    page = client.get("/admin")
    assert page.status_code == 200
    assert "Qazaq Wave" in page.text


def test_admin_creates_event(client):
    csrf = login_admin(client)
    response = client.post(
        "/admin/events/save",
        data={
            "title": "Тест концерт",
            "category": "concert",
            "venue_id": 1,
            "starts_at": "2030-01-01T19:00",
            "price": 1000,
            "vip_price": 2000,
            "is_published": "true",
            "csrf": csrf,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert any(e["title"] == "Тест концерт" for e in client.get("/api/events").json())


def test_checkin_once(client, register):
    csrf = register()
    location = client.post("/events/2/book", data={"seats": "4-4", "csrf": csrf}, follow_redirects=False)
    code = re.search(r"/bookings/(\w+)/", location.headers["location"]).group(1)
    client.post(f"/bookings/{code}/pay", data={"csrf": csrf})
    client.cookies.clear()
    admin_csrf = login_admin(client)
    first = client.post("/admin/checkin", data={"payload": f"TH-{code}-4-4", "csrf": admin_csrf})
    assert "✓" in first.text
    second = client.post("/admin/checkin", data={"payload": f"TH-{code}-4-4", "csrf": admin_csrf})
    assert "✓" not in second.text


def test_api_events(client):
    data = client.get("/api/events").json()
    assert len(data) == 8
    assert {"id", "title", "free_seats"} <= set(data[0])


def test_assistant_without_key(client):
    data = client.post("/api/assistant", json={"question": "Билетті қалай қайтарамын?"}).json()
    assert data["source"] == "error"
    assert "support@tickethub.kz" in data["answer"]


def test_assistant_uses_gemini(client, monkeypatch):
    calls = {}

    def fake_post(url, headers, json, timeout):
        calls["url"], calls["key"], calls["payload"] = url, headers["x-goog-api-key"], json
        body = {"intent": "refund", "answer": "24 сағат бұрын қайтаруға болады."}
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": json_lib.dumps(body, ensure_ascii=False)}]}}]},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(assistant, "settings", replace(assistant.settings, gemini_api_key="test-key"))
    monkeypatch.setattr(assistant.httpx, "post", fake_post)
    data = client.post("/api/assistant", json={"question": "Билетті қалай қайтарамын?"}).json()
    assert data == {"intent": "refund", "answer": "24 сағат бұрын қайтаруға болады.", "source": "gemini"}
    assert calls["key"] == "test-key"
    assert "Qazaq Wave" in calls["payload"]["systemInstruction"]["parts"][0]["text"]


def test_assistant_api_error(client, monkeypatch):
    def fake_post(url, headers, json, timeout):
        return httpx.Response(400, text="API key not valid", request=httpx.Request("POST", url))

    monkeypatch.setattr(assistant, "settings", replace(assistant.settings, gemini_api_key="bad-key"))
    monkeypatch.setattr(assistant.httpx, "post", fake_post)
    data = client.post("/api/assistant", json={"question": "hello"}).json()
    assert data["source"] == "error"


def test_parse_reply():
    assert parse_reply('{"intent": "Refund", "answer": "ok"}') == ("refund", "ok")
    assert parse_reply('{"intent": "weird", "answer": "ok"}') == ("other", "ok")
