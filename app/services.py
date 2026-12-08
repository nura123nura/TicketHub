from datetime import timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Booking, Event, Ticket, User, utcnow


class BookingError(Exception):
    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


def release_expired(db: Session) -> int:
    expired_ids = db.scalars(select(Booking.id).where(Booking.status == "pending", Booking.expires_at < utcnow())).all()
    if not expired_ids:
        return 0
    db.execute(delete(Ticket).where(Ticket.booking_id.in_(expired_ids)))
    for booking in db.scalars(select(Booking).where(Booking.id.in_(expired_ids))):
        booking.status = "cancelled"
    db.commit()
    return len(expired_ids)


def taken_seats(db: Session, event_id: int) -> set[tuple[int, int]]:
    rows = db.execute(select(Ticket.row, Ticket.seat).where(Ticket.event_id == event_id)).all()
    return {(r, s) for r, s in rows}


def free_seat_count(db: Session, event: Event) -> int:
    total = event.venue.rows * event.venue.seats_per_row
    sold = db.scalar(select(func.count(Ticket.id)).where(Ticket.event_id == event.id)) or 0
    return total - sold


def parse_seats(raw: str, event: Event) -> list[tuple[int, int]]:
    seats: list[tuple[int, int]] = []
    for chunk in filter(None, (part.strip() for part in raw.split(","))):
        try:
            row_s, seat_s = chunk.split("-")
            row, seat = int(row_s), int(seat_s)
        except ValueError as exc:
            raise BookingError("error.bad_seats") from exc
        if not (1 <= row <= event.venue.rows and 1 <= seat <= event.venue.seats_per_row):
            raise BookingError("error.bad_seats")
        if (row, seat) not in seats:
            seats.append((row, seat))
    if not seats or len(seats) > settings.max_seats_per_booking:
        raise BookingError("error.bad_seats")
    return sorted(seats)


def create_booking(db: Session, user: User, event: Event, raw_seats: str) -> Booking:
    release_expired(db)
    seats = parse_seats(raw_seats, event)
    if taken_seats(db, event.id) & set(seats):
        raise BookingError("error.seat_taken")

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        status="pending",
        expires_at=utcnow() + timedelta(minutes=settings.hold_minutes),
        seats_label=", ".join(f"{r}/{s}" for r, s in seats),
    )
    for row, seat in seats:
        booking.tickets.append(Ticket(event_id=event.id, row=row, seat=seat, price=event.seat_price(row)))
    booking.total = sum(t.price for t in booking.tickets)
    db.add(booking)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BookingError("error.seat_taken") from exc
    return booking


def pay_booking(db: Session, booking: Booking) -> Booking:
    if booking.status != "pending":
        return booking
    if booking.expires_at and booking.expires_at < utcnow():
        release_expired(db)
        raise BookingError("checkout.expired")
    booking.status = "paid"
    booking.paid_at = utcnow()
    booking.expires_at = None
    db.commit()
    return booking


def cancel_booking(db: Session, booking: Booking) -> Booking:
    if booking.status == "pending":
        booking.status = "cancelled"
    elif booking.status == "paid":
        if booking.event.starts_at - utcnow() < timedelta(hours=24):
            raise BookingError("error.refund_late")
        booking.status = "refunded"
    else:
        return booking
    db.execute(delete(Ticket).where(Ticket.booking_id == booking.id))
    db.commit()
    db.refresh(booking)
    return booking


def check_in(db: Session, payload: str) -> tuple[str, Ticket | None]:
    parts = payload.strip().upper().split("-")
    if len(parts) != 4 or parts[0] != "TH":
        return "invalid", None
    code, row, seat = parts[1], parts[2], parts[3]
    if not (row.isdigit() and seat.isdigit()):
        return "invalid", None
    ticket = db.scalar(
        select(Ticket).join(Booking).where(Booking.code == code, Ticket.row == int(row), Ticket.seat == int(seat))
    )
    if ticket is None or ticket.booking.status != "paid":
        return "invalid", ticket
    if ticket.checked_in_at:
        return "already", ticket
    ticket.checked_in_at = utcnow()
    db.commit()
    return "ok", ticket


def event_stats(db: Session) -> list[dict]:
    result = []
    for event in db.scalars(select(Event).order_by(Event.starts_at)):
        capacity = event.venue.rows * event.venue.seats_per_row
        sold, revenue = db.execute(
            select(func.count(Ticket.id), func.coalesce(func.sum(Ticket.price), 0))
            .join(Booking)
            .where(Ticket.event_id == event.id, Booking.status == "paid")
        ).one()
        result.append(
            {
                "event": event,
                "capacity": capacity,
                "sold": sold,
                "revenue": revenue,
                "occupancy": round(100 * sold / capacity, 1) if capacity else 0,
            }
        )
    return result
