import re
from dataclasses import dataclass

import httpx

from app.config import settings

INTENTS = ("refund", "payment", "ticket_access", "seats", "schedule", "account", "contact", "other")

KEYWORDS: dict[str, tuple[str, ...]] = {
    "refund": (
        "қайтар",
        "қайтару",
        "ақшамды",
        "бас тарт",
        "возврат",
        "вернуть",
        "верните",
        "отмен",
        "refund",
        "cancel",
        "money back",
    ),
    "payment": (
        "төле",
        "төлем",
        "карта",
        "kaspi",
        "каспи",
        "оплат",
        "платеж",
        "списал",
        "pay",
        "card",
        "charged",
    ),
    "ticket_access": (
        "билетім",
        "билет қайда",
        "qr",
        "кьюар",
        "почта",
        "не пришел",
        "не пришёл",
        "где билет",
        "where is my ticket",
        "lost",
        "email",
        "жоғалт",
        "кіре",
        "вход",
        "entrance",
    ),
    "seats": ("орын", "қатар", "vip", "мест", "ряд", "seat", "row", "сахна"),
    "schedule": (
        "қашан",
        "уақыт",
        "басталады",
        "сағат",
        "когда",
        "во сколько",
        "начало",
        "when",
        "start",
        "time",
        "мекенжай",
        "адрес",
        "address",
        "где проходит",
    ),
    "account": (
        "құпиясөз",
        "аккаунт",
        "тіркел",
        "кіре алмай",
        "пароль",
        "аккаунт",
        "регистрац",
        "войти",
        "password",
        "account",
        "sign in",
        "login",
    ),
    "contact": ("байланыс", "телефон", "оператор", "менеджер", "связ", "поддержк", "contact", "support", "human"),
}

ANSWERS: dict[str, dict[str, str]] = {
    "refund": {
        "kk": "Іс-шараға 24 сағаттан көп уақыт қалса, «Менің билеттерім» бетінде «Қайтару» батырмасын басыңыз. Ақша 3–5 жұмыс күнінде картаға қайтады.",
        "ru": "Если до события больше 24 часов, нажмите «Вернуть» на странице «Мои билеты». Деньги вернутся на карту за 3–5 рабочих дней.",
        "en": "If the event is more than 24 hours away, press “Refund” on the My tickets page. Money returns to your card in 3–5 business days.",
    },
    "payment": {
        "kk": "Төлем картамен жүргізіледі. Ақша алынып, билет шықпаса, брондау кодын support@tickethub.kz поштасына жіберіңіз — 1 сағат ішінде тексереміз.",
        "ru": "Оплата проходит картой. Если деньги списались, а билета нет, отправьте код брони на support@tickethub.kz — проверим в течение часа.",
        "en": "We accept card payments. If you were charged but got no ticket, send the booking code to support@tickethub.kz and we will check within an hour.",
    },
    "ticket_access": {
        "kk": "Барлық төленген билеттер «Менің билеттерім» бетінде тұрады. Билетті ашып, кіре берісте QR-кодты көрсетсеңіз болды.",
        "ru": "Все оплаченные билеты лежат на странице «Мои билеты». Откройте билет и покажите QR-код на входе.",
        "en": "All paid tickets are on the My tickets page. Open the ticket and show the QR code at the entrance.",
    },
    "seats": {
        "kk": "Орынды іс-шара бетіндегі зал схемасынан таңдайсыз. Алғашқы қатарлар — VIP. Бір брондауда 6 орынға дейін алуға болады.",
        "ru": "Места выбираются на схеме зала на странице события. Первые ряды — VIP. В одной брони до 6 мест.",
        "en": "Pick seats on the hall map on the event page. Front rows are VIP. Up to 6 seats per booking.",
    },
    "schedule": {
        "kk": "Күні, уақыты және мекенжайы әр іс-шараның бетінде көрсетілген. Есік әдетте басталудан 1 сағат бұрын ашылады.",
        "ru": "Дата, время и адрес указаны на странице события. Вход обычно открывается за час до начала.",
        "en": "Date, time and address are on each event page. Doors usually open one hour before the start.",
    },
    "account": {
        "kk": "Кіру үшін тіркелген email мен құпиясөзді енгізіңіз. Құпиясөзді ұмытсаңыз, support@tickethub.kz-ке жазыңыз.",
        "ru": "Для входа используйте email и пароль из регистрации. Если забыли пароль, напишите на support@tickethub.kz.",
        "en": "Sign in with the email and password you registered with. Forgot the password? Write to support@tickethub.kz.",
    },
    "contact": {
        "kk": "Қолдау қызметі: support@tickethub.kz, +7 700 000 00 00 (күн сайын 09:00–21:00).",
        "ru": "Поддержка: support@tickethub.kz, +7 700 000 00 00 (ежедневно 09:00–21:00).",
        "en": "Support: support@tickethub.kz, +7 700 000 00 00 (daily 09:00–21:00).",
    },
    "other": {
        "kk": "Кешіріңіз, сұрақты түсінбедім. Билет, төлем, қайтару немесе орын туралы сұраңыз, не support@tickethub.kz-ке жазыңыз.",
        "ru": "Не совсем понял вопрос. Спросите про билеты, оплату, возврат или места, либо напишите на support@tickethub.kz.",
        "en": "Sorry, I did not get that. Ask about tickets, payment, refunds or seats, or write to support@tickethub.kz.",
    },
}

PROMPT = """You classify customer messages for an online ticket booking service in Kazakhstan.
Messages can be in Kazakh, Russian or English.
Return exactly one label from this list and nothing else:
refund - wants money back or to cancel a ticket
payment - problems or questions about paying, cards, charges
ticket_access - where to find the ticket, QR code, entering the venue
seats - choosing seats, rows, VIP, hall layout
schedule - date, time, address of an event, doors opening
account - registration, sign in, password
contact - wants a human, phone, support contacts
other - anything else

Message: {question}
Label:"""


@dataclass
class Reply:
    intent: str
    answer: str
    source: str


def classify_keywords(text: str) -> str:
    lowered = text.lower()
    scores = {intent: 0 for intent in KEYWORDS}
    for intent, words in KEYWORDS.items():
        for word in words:
            if word in lowered:
                scores[intent] += 1
    best = max(scores, key=lambda k: scores[k])
    return best if scores[best] > 0 else "other"


def parse_label(raw: str) -> str:
    match = re.search(r"[a-z_]+", raw.strip().lower())
    label = match.group(0) if match else "other"
    return label if label in INTENTS else "other"


def classify_llm(text: str, api_key: str, model: str, timeout: float = 8.0) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": PROMPT.format(question=text[:500])}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 8},
    }
    response = httpx.post(url, params={"key": api_key}, json=payload, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    raw = data["candidates"][0]["content"]["parts"][0]["text"]
    return parse_label(raw)


def detect_lang(text: str, fallback: str) -> str:
    if re.search(r"[әғқңөұүһі]", text.lower()):
        return "kk"
    if re.search(r"[а-яё]", text.lower()):
        return "ru"
    if re.search(r"[a-z]", text.lower()):
        return "en"
    return fallback


def answer(question: str, lang: str) -> Reply:
    question = question.strip()
    reply_lang = detect_lang(question, lang)
    intent, source = None, "rules"
    if settings.gemini_api_key:
        try:
            intent = classify_llm(question, settings.gemini_api_key, settings.gemini_model)
            source = "llm"
        except (httpx.HTTPError, KeyError, IndexError, ValueError):
            intent = None
    if intent is None:
        intent = classify_keywords(question)
        source = "rules"
    return Reply(intent=intent, answer=ANSWERS[intent][reply_lang], source=source)
