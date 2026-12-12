import json
import logging
from dataclasses import dataclass

import httpx

from app.config import settings

log = logging.getLogger("tickethub.assistant")

INTENTS = ("greeting", "refund", "payment", "ticket_access", "seats", "schedule", "account", "contact", "other")

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

SYSTEM_PROMPT = """You are the customer support assistant of TicketHub, an online ticket booking service in Kazakhstan.
Answer in the same language as the user's message (Kazakh, Russian or English). Be short: 1-3 sentences.
Use only the service rules and the event list below. If the answer is not there, say you do not know
and suggest writing to support@tickethub.kz. Never invent prices, dates, discounts or policies.

Service rules:
- Seats are chosen on the hall map on the event page. The first rows are VIP and cost more.
- Up to 6 seats per booking. Selected seats are held for 10 minutes until payment.
- Payment is by card. If money was charged but no ticket appeared, send the booking code to support@tickethub.kz.
- Paid tickets are on the "My tickets" page. Each seat has its own QR code shown at the entrance.
- A ticket can be refunded on the "My tickets" page if the event starts in more than 24 hours.
  Money returns to the card in 3-5 business days. Less than 24 hours before the event refunds are not possible.
- Doors usually open one hour before the start.
- Registration needs a name, email and a password of at least 8 characters.
- Support: support@tickethub.kz, +7 700 000 00 00, daily 09:00-21:00.

Upcoming events:
{events}

Return JSON with two fields:
"intent": one of greeting, refund, payment, ticket_access, seats, schedule, account, contact, other
"answer": your reply to the user
"""

UNAVAILABLE = {
    "kk": "Кешіріңіз, AI-көмекші қазір қолжетімсіз. Сұрағыңызды support@tickethub.kz поштасына жазыңыз.",
    "ru": "Извините, AI-помощник сейчас недоступен. Напишите, пожалуйста, на support@tickethub.kz.",
    "en": "Sorry, the AI assistant is unavailable right now. Please write to support@tickethub.kz.",
}


@dataclass
class Reply:
    intent: str
    answer: str
    source: str


def parse_reply(raw: str) -> tuple[str, str]:
    data = json.loads(raw)
    intent = str(data.get("intent", "other")).strip().lower()
    answer = str(data.get("answer", "")).strip()
    if not answer:
        raise ValueError("empty answer")
    return (intent if intent in INTENTS else "other"), answer


def ask_gemini(question: str, events: str, api_key: str, model: str, timeout: float = 15.0) -> tuple[str, str]:
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT.format(events=events or "none")}]},
        "contents": [{"role": "user", "parts": [{"text": question[:500]}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 400, "responseMimeType": "application/json"},
    }
    response = httpx.post(
        API_URL.format(model=model),
        headers={"x-goog-api-key": api_key},
        json=payload,
        timeout=timeout,
    )
    response.raise_for_status()
    raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return parse_reply(raw)


def answer(question: str, lang: str, events: str = "") -> Reply:
    question = question.strip()
    if not settings.gemini_api_key:
        log.warning("GEMINI_API_KEY is not set")
        return Reply(intent="unavailable", answer=UNAVAILABLE[lang], source="error")
    try:
        intent, text = ask_gemini(question, events, settings.gemini_api_key, settings.gemini_model)
    except httpx.HTTPStatusError as err:
        log.warning("Gemini API error %s: %s", err.response.status_code, err.response.text[:300])
        return Reply(intent="unavailable", answer=UNAVAILABLE[lang], source="error")
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as err:
        log.warning("Gemini API unavailable: %r", err)
        return Reply(intent="unavailable", answer=UNAVAILABLE[lang], source="error")
    return Reply(intent=intent, answer=text, source="gemini")
