import logging

from flask import Flask, jsonify, request

from config import config_by_name


def create_app(config_name="development"):
    """Application factory."""
    config_class = config_by_name[config_name]
    if hasattr(config_class, "validate"):
        config_class.validate()

    app = Flask(__name__)
    app.config.from_object(config_class)

    register_extensions(app)
    register_blueprints(app)
    register_error_handlers(app)
    register_context_processors(app)
    register_security_headers(app)
    register_logging(app)
    register_cli(app)

    return app


def register_extensions(app):
    from app.extensions import csrf, db, login_manager

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)


def register_blueprints(app):
    from app.api.routes import api_bp
    from app.auth.routes import auth_bp
    from app.blog.routes import blog_bp
    from app.main.routes import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(blog_bp)
    app.register_blueprint(api_bp)


def register_error_handlers(app):
    from flask import render_template

    def wants_json():
        return request.path.startswith("/api/")

    @app.errorhandler(403)
    def forbidden(error):
        if wants_json():
            return jsonify(error="Forbidden"), 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        if wants_json():
            return jsonify(error="Not found"), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        if wants_json():
            return jsonify(error="Internal server error"), 500
        return render_template("errors/500.html"), 500


def register_context_processors(app):
    from datetime import datetime

    @app.context_processor
    def inject_current_year():
        return {"current_year": datetime.now().year}


def register_security_headers(app):
    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response


def register_logging(app):
    if not app.debug and not app.testing:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s in %(module)s: %(message)s"))
        app.logger.addHandler(handler)
        app.logger.setLevel(logging.INFO)


def register_cli(app):
    @app.cli.command("init-db")
    def init_db():
        """Create database tables."""
        from app.extensions import db

        db.create_all()
        print("Database initialized.")
