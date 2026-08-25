import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _default_sqlite_uri():
    # Serverless platforms (e.g. Vercel) mount the project read-only and only
    # allow writes under /tmp, which is wiped between cold starts.
    if os.environ.get("VERCEL"):
        return "sqlite:////tmp/app.db"
    return f"sqlite:///{BASE_DIR / 'app.db'}"


class Config:
    """Base configuration with shared defaults."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    TEMPLATES_AUTO_RELOAD = False

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", _default_sqlite_uri())
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True


class DevelopmentConfig(Config):
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")

    @classmethod
    def validate(cls):
        if not cls.SECRET_KEY:
            raise ValueError("SECRET_KEY environment variable must be set in production")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
