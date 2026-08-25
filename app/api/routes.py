from flask import Blueprint, jsonify

from app.models import Post

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


def serialize_post(post, include_body=False):
    data = {
        "id": post.id,
        "title": post.title,
        "slug": post.slug,
        "author": post.author.username,
        "created_at": post.created_at.isoformat(),
    }
    if include_body:
        data["body"] = post.body
    return data


@api_bp.route("/posts")
def list_posts():
    posts = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).all()
    return jsonify([serialize_post(post) for post in posts])


@api_bp.route("/posts/<slug>")
def get_post(slug):
    post = Post.query.filter_by(slug=slug, published=True).first_or_404()
    return jsonify(serialize_post(post, include_body=True))
