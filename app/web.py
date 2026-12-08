from pathlib import Path

from fastapi import Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.i18n import normalize_lang, translate
from app.models import User
from app.security import csrf_token

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


def money(value: int) -> str:
    return f"{value:,}".replace(",", " ") + " ₸"


templates.env.filters["money"] = money


def current_lang(request: Request) -> str:
    return normalize_lang(request.cookies.get("lang"))


def current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.get(User, user_id)


def require_user(user: User | None = Depends(current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def require_admin(user: User = Depends(require_user)) -> User:
    if not user.is_admin:
        raise HTTPException(status_code=403)
    return user


def flash(request: Request, key: str, kind: str = "error") -> None:
    request.session.setdefault("flash", []).append({"key": key, "kind": kind})


def render(request: Request, template: str, user: User | None = None, status_code: int = 200, **context):
    lang = current_lang(request)
    messages = request.session.pop("flash", [])
    return templates.TemplateResponse(
        request,
        template,
        {
            "user": user,
            "lang": lang,
            "t": lambda key: translate(key, lang),
            "csrf": csrf_token(request.session),
            "messages": messages,
            **context,
        },
        status_code=status_code,
    )
