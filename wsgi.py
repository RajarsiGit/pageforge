import os

from app import create_app
from app.extensions import db

on_vercel = bool(os.environ.get("VERCEL"))
app = create_app(os.environ.get("FLASK_ENV", "production" if on_vercel else "development"))

if on_vercel:
    # Vercel's Flask runtime imports this module per cold start instead of
    # running a separate migration step, so make sure tables exist here.
    with app.app_context():
        db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
