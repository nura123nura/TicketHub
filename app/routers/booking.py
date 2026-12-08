import qrcode
import qrcode.image.svg
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from markupsafe import Markup
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Booking, Event, User, utcnow
from app.security import check_csrf
from app.services import BookingError, cancel_booking, create_booking, pay_booking
from app.web import flash, render, require_user

router = APIRouter()


def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def own_booking(db: Session, code: str, user: User) -> Booking:
    booking = db.scalar(select(Booking).where(Booking.code == code))
    if booking is None or (booking.user_id != user.id and not user.is_admin):
        raise HTTPException(status_code=404)
    return booking


def qr_svg(payload: str) -> Markup:
    image = qrcode.make(payload, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=2)
    return Markup(image.to_string(encoding="unicode"))


@router.post("/events/{event_id}/book")
def book(
    event_id: int,
    request: Request,
    seats: str = Form(""),
    csrf: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    event = db.get(Event, event_id)
    if event is None or not event.is_published or event.starts_at < utcnow():
        raise HTTPException(status_code=404)
    try:
        booking = create_booking(db, user, event, seats)
    except BookingError as err:
        flash(request, err.key)
        return redirect(f"/events/{event_id}")
    return redirect(f"/bookings/{booking.code}/checkout")


@router.get("/bookings/{code}/checkout")
def checkout(code: str, request: Request, db: Session = Depends(get_db), user: User = Depends(require_user)):
    booking = own_booking(db, code, user)
    if booking.status == "paid":
        return redirect(f"/bookings/{code}")
    if booking.status != "pending" or (booking.expires_at and booking.expires_at < utcnow()):
        flash(request, "checkout.expired")
        return redirect(f"/events/{booking.event_id}")
    seconds_left = int((booking.expires_at - utcnow()).total_seconds()) if booking.expires_at else 0
    return render(request, "checkout.html", user, booking=booking, seconds_left=seconds_left)


@router.post("/bookings/{code}/pay")
def pay(
    code: str,
    request: Request,
    csrf: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    booking = own_booking(db, code, user)
    try:
        pay_booking(db, booking)
    except BookingError as err:
        flash(request, err.key)
        return redirect(f"/events/{booking.event_id}")
    flash(request, "status.paid", "success")
    return redirect(f"/bookings/{code}")


@router.post("/bookings/{code}/cancel")
def cancel(
    code: str,
    request: Request,
    csrf: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    booking = own_booking(db, code, user)
    try:
        cancel_booking(db, booking)
    except BookingError as err:
        flash(request, err.key)
    return redirect("/my")


@router.get("/bookings/{code}")
def ticket(code: str, request: Request, db: Session = Depends(get_db), user: User = Depends(require_user)):
    booking = own_booking(db, code, user)
    if booking.status == "pending":
        return redirect(f"/bookings/{code}/checkout")
    codes = [(t, qr_svg(t.qr_payload)) for t in sorted(booking.tickets, key=lambda t: (t.row, t.seat))]
    return render(request, "ticket.html", user, booking=booking, codes=codes)


@router.get("/my")
def my_tickets(request: Request, db: Session = Depends(get_db), user: User = Depends(require_user)):
    bookings = db.scalars(select(Booking).where(Booking.user_id == user.id).order_by(Booking.created_at.desc())).all()
    return render(request, "my.html", user, bookings=bookings)
