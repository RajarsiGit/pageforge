import re

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.blog.forms import PostForm
from app.extensions import db
from app.models import Post

blog_bp = Blueprint("blog", __name__, url_prefix="/blog")


def slugify(title):
    base_slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "post"
    slug = base_slug
    suffix = 1
    while Post.query.filter_by(slug=slug).first():
        suffix += 1
        slug = f"{base_slug}-{suffix}"
    return slug


@blog_bp.route("/")
def index():
    posts = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).all()
    return render_template("blog/index.html", title="Blog", posts=posts)


@blog_bp.route("/<slug>")
def detail(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    is_author = current_user.is_authenticated and post.author_id == current_user.id
    if not post.published and not is_author:
        abort(404)
    return render_template("blog/detail.html", title=post.title, post=post)


@blog_bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    form = PostForm()
    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            slug=slugify(form.title.data),
            body=form.body.data,
            published=form.published.data,
            author_id=current_user.id,
        )
        db.session.add(post)
        db.session.commit()
        flash("Post published.", "success")
        return redirect(url_for("blog.detail", slug=post.slug))
    return render_template("blog/form.html", title="New post", form=form)


@blog_bp.route("/<slug>/edit", methods=["GET", "POST"])
@login_required
def edit(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author_id != current_user.id:
        abort(403)

    form = PostForm(obj=post)
    if form.validate_on_submit():
        post.title = form.title.data
        post.body = form.body.data
        post.published = form.published.data
        db.session.commit()
        flash("Post updated.", "success")
        return redirect(url_for("blog.detail", slug=post.slug))
    return render_template("blog/form.html", title="Edit post", form=form, post=post)
