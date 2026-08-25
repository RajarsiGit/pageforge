import pytest

from app import create_app
from config import ProductionConfig


def test_production_requires_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", None)
    with pytest.raises(ValueError):
        create_app("production")


def test_production_succeeds_with_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "a-real-secret")
    app = create_app("production")
    assert app.config["SECRET_KEY"] == "a-real-secret"
