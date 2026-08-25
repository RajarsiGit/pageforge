def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome to your Flask app" in response.data


def test_about(client):
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About" in response.data


def test_contact_get(client):
    response = client.get("/contact")
    assert response.status_code == 200


def test_contact_post_valid(client):
    response = client.post(
        "/contact",
        data={"name": "Rajarsi", "email": "raj@example.com", "message": "Hello"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Thanks for reaching out" in response.data


def test_contact_post_missing_fields(client):
    response = client.post("/contact", data={"name": "", "email": "", "message": ""})
    assert response.status_code == 200
    assert b"required" in response.data.lower()


def test_404(client):
    response = client.get("/nonexistent-page")
    assert response.status_code == 404
