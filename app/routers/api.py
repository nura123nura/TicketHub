from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app import assistant
from app.db import get_db
from app.models import AssistantLog, Event, utcnow
from app.services import free_seat_count, release_expired, taken_seats
from app.web import current_lang

router = APIRouter(prefix="/api")


class AssistantIn(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@router.get("/events")
def list_events(db: Session = Depends(get_db)):
    events = db.scalars(
        select(Event)
        .options(joinedload(Event.venue))
        .where(Event.is_published.is_(True), Event.starts_at >= utcnow())
        .order_by(Event.starts_at)
    ).all()
    return [
        {
            "id": e.id,
            "title": e.title,
            "category": e.category,
            "city": e.venue.city,
            "venue": e.venue.name,
            "starts_at": e.starts_at.isoformat(),
            "price": e.price,
            "vip_price": e.vip_price,
            "free_seats": free_seat_count(db, e),
        }
        for e in events
    ]


@router.get("/events/{event_id}/seats")
def seats(event_id: int, db: Session = Depends(get_db)):
    release_expired(db)
    event = db.get(Event, event_id)
    if event is None or not event.is_published:
        raise HTTPException(status_code=404)
    return {
        "rows": event.venue.rows,
        "seats_per_row": event.venue.seats_per_row,
        "vip_rows": event.vip_rows,
        "taken": sorted(f"{r}-{s}" for r, s in taken_seats(db, event.id)),
    }


@router.post("/assistant")
def ask(body: AssistantIn, request: Request, db: Session = Depends(get_db)):
    lang = current_lang(request)
    upcoming = db.scalars(
        select(Event)
        .options(joinedload(Event.venue))
        .where(Event.is_published.is_(True), Event.starts_at >= utcnow())
        .order_by(Event.starts_at)
        .limit(20)
    ).all()
    events = "\n".join(
        f"- {e.title} | {e.starts_at:%d.%m.%Y %H:%M} | {e.venue.name}, {e.venue.city}, {e.venue.address} | "
        f"from {e.price} KZT, VIP {e.vip_price} KZT | {free_seat_count(db, e)} seats left"
        for e in upcoming
    )
    reply = assistant.answer(body.question, lang, events)
    db.add(AssistantLog(question=body.question, intent=reply.intent, source=reply.source, lang=lang))
    db.commit()
    return {"intent": reply.intent, "answer": reply.answer, "source": reply.source}
