from tests.test_auth import register
from tests.test_blog import create_post


def test_api_posts_list_and_detail(client):
    register(client)
    create_post(client, title="API Post", body="Body text.")

    response = client.get("/api/v1/posts")
    assert response.status_code == 200
    data = response.get_json()
    assert any(post["title"] == "API Post" for post in data)

    response = client.get("/api/v1/posts/api-post")
    assert response.status_code == 200
    assert response.get_json()["body"] == "Body text."


def test_api_unknown_post_returns_json_404(client):
    response = client.get("/api/v1/posts/does-not-exist")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Not found"}
