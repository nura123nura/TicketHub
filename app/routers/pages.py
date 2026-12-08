from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.i18n import LANGUAGES
from app.models import Event, User, Venue, utcnow
from app.security import check_csrf, hash_password, verify_password
from app.services import free_seat_count, release_expired, taken_seats
from app.web import current_user, flash, render

router = APIRouter()

CATEGORIES = ("concert", "theatre", "cinema", "sport", "standup")


def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


@router.get("/")
def index(
    request: Request,
    q: str = "",
    city: str = "",
    category: str = "",
    db: Session = Depends(get_db),
    user: User | None = Depends(current_user),
):
    release_expired(db)
    stmt = (
        select(Event)
        .join(Venue)
        .options(joinedload(Event.venue))
        .where(Event.is_published.is_(True), Event.starts_at >= utcnow())
        .order_by(Event.starts_at)
    )
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(Event.title.ilike(like), Event.description.ilike(like)))
    if city:
        stmt = stmt.where(Venue.city == city)
    if category in CATEGORIES:
        stmt = stmt.where(Event.category == category)
    events = db.scalars(stmt).all()
    cities = db.scalars(select(Venue.city).distinct().order_by(Venue.city)).all()
    cards = [{"event": e, "free": free_seat_count(db, e)} for e in events]
    return render(
        request,
        "index.html",
        user,
        cards=cards,
        cities=cities,
        categories=CATEGORIES,
        q=q,
        city=city,
        category=category,
    )


@router.get("/events/{event_id}")
def event_page(
    event_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User | None = Depends(current_user),
):
    release_expired(db)
    event = db.get(Event, event_id)
    if event is None or not event.is_published:
        raise HTTPException(status_code=404)
    taken = taken_seats(db, event.id)
    return render(
        request,
        "event.html",
        user,
        event=event,
        taken=[f"{r}-{s}" for r, s in taken],
        is_past=event.starts_at < utcnow(),
    )


@router.get("/lang/{code}")
def set_lang(code: str, request: Request):
    target = request.headers.get("referer") or "/"
    response = redirect(target)
    if code in LANGUAGES:
        response.set_cookie("lang", code, max_age=60 * 60 * 24 * 365, samesite="lax")
    return response


@router.get("/login")
def login_form(request: Request, user: User | None = Depends(current_user)):
    if user:
        return redirect("/")
    return render(request, "login.html", user)


@router.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    csrf: str = Form(""),
    db: Session = Depends(get_db),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None or not verify_password(password, user.password_hash):
        flash(request, "auth.bad_credentials")
        return render(request, "login.html", None, status_code=401, email=email)
    request.session.clear()
    request.session["user_id"] = user.id
    next_url = request.query_params.get("next", "/")
    return redirect(next_url if next_url.startswith("/") and not next_url.startswith("//") else "/")


@router.get("/register")
def register_form(request: Request, user: User | None = Depends(current_user)):
    if user:
        return redirect("/")
    return render(request, "register.html", user)


@router.post("/register")
def register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    csrf: str = Form(""),
    db: Session = Depends(get_db),
):
    if not check_csrf(request.session, csrf):
        raise HTTPException(status_code=400)
    email = email.strip().lower()
    if len(password) < 8:
        flash(request, "auth.weak")
        return render(request, "register.html", None, status_code=400, name=name, email=email)
    if db.scalar(select(User).where(User.email == email)):
        flash(request, "auth.exists")
        return render(request, "register.html", None, status_code=400, name=name, email=email)
    user = User(name=name.strip()[:120], email=email, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    request.session.clear()
    request.session["user_id"] = user.id
    return redirect("/")


@router.post("/logout")
def logout(request: Request, csrf: str = Form("")):
    if check_csrf(request.session, csrf):
        request.session.clear()
    return redirect("/")


@router.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok", "time": utcnow().isoformat(timespec="seconds")}
