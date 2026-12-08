import os
import re

os.environ["DATABASE_URL"] = "sqlite:///./test_tickethub.db"
os.environ["GEMINI_API_KEY"] = ""

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(engine)


def get_csrf(client: TestClient, url: str = "/login") -> str:
    html = client.get(url).text
    return re.search(r'name="csrf" value="([^"]+)"', html).group(1)


@pytest.fixture()
def register(client):
    def _register(email: str = "aru@example.kz", password: str = "qwerty123"):
        token = get_csrf(client, "/register")
        response = client.post(
            "/register",
            data={"name": "Ару", "email": email, "password": password, "csrf": token},
            follow_redirects=False,
        )
        assert response.status_code == 303
        return get_csrf(client, "/")

    return _register
