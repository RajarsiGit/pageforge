from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html", title="Home")


@main_bp.route("/health")
def health():
    return jsonify(status="ok"), 200


@main_bp.route("/about")
def about():
    return render_template("about.html", title="About")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        errors = []
        if not name:
            errors.append("Name is required.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if not message:
            errors.append("Message cannot be empty.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                "contact.html", title="Contact", name=name, email=email, message=message
            )

        # Placeholder for actual handling (email, DB, queue, etc.)
        flash("Thanks for reaching out! We'll get back to you soon.", "success")
        return redirect(url_for("main.contact"))

    return render_template("contact.html", title="Contact")
