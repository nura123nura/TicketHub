import re
import uuid

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_user_books_and_pays(page: Page, base_url: str):
    email = f"e2e-{uuid.uuid4().hex[:8]}@example.kz"
    page.goto(f"{base_url}/register")
    page.fill("input[name=name]", "E2E User")
    page.fill("input[name=email]", email)
    page.fill("input[name=password]", "qwerty123")
    page.click("button[type=submit]")

    page.locator("[data-testid=event-card]").first.click()
    free = page.locator(".seat:not([disabled])").nth(30)
    free.click()
    expect(page.locator("#book-btn")).to_be_enabled()
    page.click("#book-btn")

    expect(page).to_have_url(re.compile(r"/checkout$"))
    page.click("[data-testid=pay]")
    expect(page.locator("[data-testid=booking-code]")).to_be_visible()
    expect(page.locator(".ticket__qr svg")).to_have_count(1)


def test_assistant_answers(page: Page, base_url: str):
    page.goto(base_url)
    page.click("#chat-toggle")
    page.fill("#chat-form input", "Как вернуть билет?")
    page.press("#chat-form input", "Enter")
    expect(page.locator(".msg--bot").last).to_contain_text("24")
