from tests.test_auth import register


def create_post(client, title="Hello World", body="First post body.", published=True):
    data = {"title": title, "body": body}
    if published:
        data["published"] = "y"
    return client.post("/blog/new", data=data, follow_redirects=True)


def test_new_post_requires_login(client):
    response = client.get("/blog/new", follow_redirects=True)
    assert response.status_code == 200
    assert b"Log in" in response.data


def test_create_list_and_view_post(client):
    register(client)

    response = create_post(client)
    assert response.status_code == 200
    assert b"Hello World" in response.data

    response = client.get("/blog/")
    assert b"Hello World" in response.data

    response = client.get("/blog/hello-world")
    assert b"First post body." in response.data


def test_edit_post_requires_ownership(client):
    register(client, email="author@example.com")
    create_post(client)
    client.get("/auth/logout", follow_redirects=True)

    register(client, username="other", email="other@example.com")
    response = client.get("/blog/hello-world/edit")
    assert response.status_code == 403


def test_unpublished_post_not_in_public_index(client):
    register(client)
    create_post(client, title="Draft Post", published=False)

    response = client.get("/blog/")
    assert b"Draft Post" not in response.data
