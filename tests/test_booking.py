import re
from datetime import timedelta

from app.db import SessionLocal
from app.models import Booking, Event, utcnow


def book(client, csrf, seats, event_id=1):
    return client.post(f"/events/{event_id}/book", data={"seats": seats, "csrf": csrf}, follow_redirects=False)


def test_booking_requires_login(client):
    response = client.post("/events/1/book", data={"seats": "3-3"}, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"].startswith("/login")


def test_full_booking_flow(client, register):
    csrf = register()
    response = book(client, csrf, "3-4,3-5")
    assert response.status_code == 303
    checkout_url = response.headers["location"]
    code = re.search(r"/bookings/(\w+)/checkout", checkout_url).group(1)

    page = client.get(checkout_url)
    assert "30 000 ₸" in page.text

    paid = client.post(f"/bookings/{code}/pay", data={"csrf": csrf}, follow_redirects=True)
    assert paid.status_code == 200
    assert f"TH-{code}-3-4" in paid.text
    assert "<svg" in paid.text

    seats = client.get("/api/events/1/seats").json()
    assert {"3-4", "3-5"} <= set(seats["taken"])


def test_vip_price_applied(client, register):
    csrf = register()
    url = book(client, csrf, "1-1").headers["location"]
    assert "35 000 ₸" in client.get(url).text


def test_seat_cannot_be_sold_twice(client, register):
    csrf = register()
    book(client, csrf, "5-5")
    client.cookies.clear()
    csrf2 = register("bek@example.kz")
    response = book(client, csrf2, "5-5")
    assert response.headers["location"] == "/events/1"


def test_invalid_seats_rejected(client, register):
    csrf = register()
    for seats in ["", "99-1", "abc", "1-1,1-2,1-3,1-4,1-5,1-6,1-7"]:
        assert book(client, csrf, seats).headers["location"] == "/events/1"


def test_expired_hold_releases_seats(client, register):
    csrf = register()
    book(client, csrf, "6-6")
    with SessionLocal() as db:
        booking = db.query(Booking).one()
        booking.expires_at = utcnow() - timedelta(minutes=1)
        db.commit()
    taken = client.get("/api/events/1/seats").json()["taken"]
    assert "6-6" not in taken


def test_refund_frees_seat(client, register):
    csrf = register()
    code = re.search(r"/bookings/(\w+)/", book(client, csrf, "7-1").headers["location"]).group(1)
    client.post(f"/bookings/{code}/pay", data={"csrf": csrf})
    client.post(f"/bookings/{code}/cancel", data={"csrf": csrf})
    assert "7-1" not in client.get("/api/events/1/seats").json()["taken"]
    assert "Қайтарылды" in client.get("/my").text


def test_late_refund_blocked(client, register):
    csrf = register()
    code = re.search(r"/bookings/(\w+)/", book(client, csrf, "7-2").headers["location"]).group(1)
    client.post(f"/bookings/{code}/pay", data={"csrf": csrf})
    with SessionLocal() as db:
        event = db.get(Event, 1)
        event.starts_at = utcnow() + timedelta(hours=5)
        db.commit()
    client.post(f"/bookings/{code}/cancel", data={"csrf": csrf})
    assert "7-2" in client.get("/api/events/1/seats").json()["taken"]


def test_other_user_cannot_see_ticket(client, register):
    csrf = register()
    code = re.search(r"/bookings/(\w+)/", book(client, csrf, "8-8").headers["location"]).group(1)
    client.cookies.clear()
    register("other@example.kz")
    assert client.get(f"/bookings/{code}").status_code == 404
