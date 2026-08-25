def register(client, username="rajarsi", email="raj@example.com", password="supersecret1"):
    return client.post(
        "/auth/register",
        data={
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def test_register_creates_account(client):
    response = register(client)
    assert response.status_code == 200
    assert b"account has been created" in response.data


def test_register_duplicate_email_rejected(client):
    register(client)
    client.get("/auth/logout", follow_redirects=True)
    response = register(client, username="someoneelse")
    assert b"already registered" in response.data


def test_login_and_logout(client):
    register(client)
    client.get("/auth/logout", follow_redirects=True)

    response = client.post(
        "/auth/login",
        data={"email": "raj@example.com", "password": "supersecret1"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Logged in successfully" in response.data

    response = client.get("/auth/logout", follow_redirects=True)
    assert b"logged out" in response.data.lower()


def test_login_invalid_credentials(client):
    response = client.post(
        "/auth/login",
        data={"email": "nobody@example.com", "password": "wrong-password"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in response.data


def test_login_rejects_offsite_next_redirect(client):
    register(client)
    client.get("/auth/logout", follow_redirects=True)

    response = client.post(
        "/auth/login?next=https://evil.example.com/phish",
        data={"email": "raj@example.com", "password": "supersecret1"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_login_allows_safe_relative_next_redirect(client):
    register(client)
    client.get("/auth/logout", follow_redirects=True)

    response = client.post(
        "/auth/login?next=/blog/",
        data={"email": "raj@example.com", "password": "supersecret1"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/blog/"
