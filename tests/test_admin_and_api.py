import re

from app.assistant import classify_keywords, detect_lang, parse_label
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


def test_assistant_endpoint(client):
    data = client.post("/api/assistant", json={"question": "Билетті қалай қайтарамын?"}).json()
    assert data["intent"] == "refund"
    assert data["source"] == "rules"


def test_assistant_rules():
    assert classify_keywords("Где мой билет? Не пришел на почту") == "ticket_access"
    assert classify_keywords("Kaspi картамен төлесем болады ма") == "payment"
    assert classify_keywords("hello there") == "other"


def test_parse_label():
    assert parse_label(" Refund\n") == "refund"
    assert parse_label("something weird") == "other"


def test_detect_lang():
    assert detect_lang("Қалай қайтарамын", "en") == "kk"
    assert detect_lang("Как вернуть", "kk") == "ru"
    assert detect_lang("How to refund", "kk") == "en"
