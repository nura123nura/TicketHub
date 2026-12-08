from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Event, User, Venue, utcnow
from app.security import hash_password

VENUES = [
    ("Арена Холл", "Алматы", "Әл-Фараби д-лы, 77", 12, 18),
    ("Қалалық драма театры", "Алматы", "Абай д-лы, 50", 10, 16),
    ("Concert Hall Nur", "Астана", "Қабанбай батыр д-лы, 12", 12, 20),
    ("Cinema City IMAX", "Астана", "Тұран д-лы, 24", 9, 14),
    ("Спорт Арена", "Шымкент", "Тәуке хан д-лы, 5", 10, 16),
]

EVENTS = [
    (
        "Qazaq Wave: Жаңа тур",
        "concert",
        0,
        9,
        19,
        15000,
        35000,
        "#e76f51",
        "Q-pop әншілерінің жаңа альбомына арналған үлкен концерті. Жарық шоуы мен тірі дыбыс.",
    ),
    (
        "Абай жолы. Спектакль",
        "theatre",
        1,
        12,
        19,
        6000,
        14000,
        "#2a9d8f",
        "Роман-эпопея желісімен қойылған екі бөлімді спектакль. Қазақ тілінде, орыс тіліндегі субтитрмен.",
    ),
    (
        "Дала симфониясы",
        "concert",
        2,
        20,
        20,
        25000,
        60000,
        "#7b5ea7",
        "Домбыра ансамблі мен симфониялық оркестрдің бірлескен концерті.",
    ),
    (
        "Ғарыш жолы — IMAX",
        "cinema",
        3,
        3,
        21,
        3500,
        6000,
        "#c9a227",
        "Қазақстандық ғылыми-фантастикалық фильмнің премьерасы. IMAX форматында.",
    ),
    ("Qazaq Stand Up: Жаңа маусым", "standup", 0, 6, 20, 7000, 12000, "#f4a259", "Қазақ тіліндегі стендап кеші. 18+."),
    (
        "Футбол: Қала кубогы финалы",
        "sport",
        4,
        15,
        18,
        3000,
        8000,
        "#3d8bd4",
        "Қалалық әуесқой лиганың финалдық ойыны.",
    ),
    ("Қыз Жібек. Мюзикл", "theatre", 1, 26, 18, 5000, 12000, "#d1495b", "Халық дастаны негізіндегі заманауи мюзикл."),
    (
        "Jazz Night Astana",
        "concert",
        2,
        33,
        19,
        8000,
        18000,
        "#264653",
        "Қазақстандық және шетелдік джаз музыканттарының кеші.",
    ),
]


def seed(db: Session) -> None:
    if not db.scalar(select(User).where(User.email == settings.admin_email)):
        db.add(
            User(
                email=settings.admin_email,
                name="Admin",
                password_hash=hash_password(settings.admin_password),
                is_admin=True,
            )
        )
    if settings.seed_demo_data and not db.scalar(select(Venue.id).limit(1)):
        venues = [Venue(name=n, city=c, address=a, rows=r, seats_per_row=s) for n, c, a, r, s in VENUES]
        db.add_all(venues)
        db.flush()
        today = utcnow().replace(minute=0, second=0, microsecond=0)
        for title, category, venue_idx, days, hour, price, vip, accent, desc in EVENTS:
            db.add(
                Event(
                    title=title,
                    description=desc,
                    category=category,
                    venue_id=venues[venue_idx].id,
                    starts_at=(today + timedelta(days=days)).replace(hour=hour),
                    price=price,
                    vip_price=vip,
                    vip_rows=2,
                    accent=accent,
                )
            )
    db.commit()
