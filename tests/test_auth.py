from tests.conftest import get_csrf


def test_home_lists_events(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.text.count('data-testid="event-card"') == 8


def test_filter_by_city(client):
    response = client.get("/", params={"city": "Шымкент"})
    assert response.text.count('data-testid="event-card"') == 1


def test_register_and_logout(client, register):
    csrf = register()
    assert "Менің билеттерім" in client.get("/").text
    client.post("/logout", data={"csrf": csrf})
    assert "Менің билеттерім" not in client.get("/").text


def test_duplicate_email_rejected(client, register):
    register()
    client.cookies.clear()
    token = get_csrf(client, "/register")
    response = client.post(
        "/register", data={"name": "X", "email": "aru@example.kz", "password": "qwerty123", "csrf": token}
    )
    assert response.status_code == 400


def test_short_password_rejected(client):
    token = get_csrf(client, "/register")
    response = client.post("/register", data={"name": "X", "email": "x@x.kz", "password": "123", "csrf": token})
    assert response.status_code == 400


def test_wrong_password(client, register):
    register()
    client.cookies.clear()
    token = get_csrf(client)
    response = client.post("/login", data={"email": "aru@example.kz", "password": "wrong-pass", "csrf": token})
    assert response.status_code == 401


def test_csrf_required(client):
    response = client.post("/login", data={"email": "a@a.kz", "password": "x"})
    assert response.status_code == 400


def test_admin_requires_rights(client, register):
    register()
    assert client.get("/admin").status_code == 403


def test_language_switch(client):
    client.get("/lang/en")
    assert "My tickets" not in client.get("/").text
    assert "Sign in" in client.get("/").text


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_unknown_page(client):
    assert client.get("/nope").status_code == 404
