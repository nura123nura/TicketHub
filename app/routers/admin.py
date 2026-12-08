from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Event, User, Venue
from app.routers.pages import CATEGORIES
from app.security import check_csrf
from app.services import check_in, event_stats
from app.web import render, require_admin

router = APIRouter(prefix="/admin")


@router.get("")
def dashboard(request: Request, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    stats = event_stats(db)
    totals = {
        "revenue": sum(s["revenue"] for s in stats),
        "sold": sum(s["sold"] for s in stats),
        "capacity": sum(s["capacity"] for s in stats),
    }
    return render(request, "admin/index.html", user, stats=stats, totals=totals)


@router.get("/events/new")
def new_event(request: Request, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    venues = db.scalars(select(Venue).order_by(Venue.city, Venue.name)).all()
    return render(request, "admin/event_form.html", user, venues=venues, categories=CATEGORIES, event=None)


@router.get("/events/{event_id}/edit")
def edit_event(event_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404)
    venues = db.scalars(select(Venue).order_by(Venue.city, Venue.name)).all()
    return render(request, "admin/event_form.html", user, venues=venues, categories=CATEGORIES, event=event)


@router.post("/events/save")
def save_event(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form(...),
    venue_id: int = Form(...),
    starts_at: str = Form(...),
    price: int = Form(...),
    vip_price: int = Form(...),
    vip_rows: int = Form(2),
    accent: str = Form("#f4a259"),
    is_published: bool = Form(False),
    event_id: int | None = Form(None),
    csrf: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    if category not in CATEGORIES or db.get(Venue, venue_id) is None or price < 0 or vip_price < price:
        raise HTTPException(status_code=422)
    event = db.get(Event, event_id) if event_id else Event()
    if event is None:
        raise HTTPException(status_code=404)
    event.title = title.strip()[:200]
    event.description = description.strip()
    event.category = category
    event.venue_id = venue_id
    event.starts_at = datetime.fromisoformat(starts_at)
    event.price = price
    event.vip_price = vip_price
    event.vip_rows = max(0, vip_rows)
    event.accent = accent[:20]
    event.is_published = is_published
    db.add(event)
    db.commit()
    return RedirectResponse("/admin", status_code=303)


@router.get("/checkin")
def checkin_form(request: Request, user: User = Depends(require_admin)):
    return render(request, "admin/checkin.html", user, result=None)


@router.post("/checkin")
def checkin(
    request: Request,
    payload: str = Form(...),
    csrf: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    result, ticket = check_in(db, payload)
    return render(request, "admin/checkin.html", user, result=result, ticket=ticket, payload=payload)
