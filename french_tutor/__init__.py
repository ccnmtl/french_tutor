import os
from pathlib import Path

from cachelib.file import FileSystemCache
from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory
from flask_session import Session

from french_tutor.config import require

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# Local development convenience only.
load_dotenv(BASE_DIR / ".env", override=False)


def init_sessions(app: Flask) -> None:
    session_dir = os.getenv('SESSION_DIR', str(BASE_DIR / 'flask_session'))
    app.config.update(
        SECRET_KEY=require('SECRET_KEY'),
        SESSION_TYPE='cachelib',
        SESSION_CACHELIB=FileSystemCache(session_dir, threshold=5000),
        PERMANENT_SESSION_LIFETIME=8 * 60 * 60,
        # Cookies ignore ports, so "session" would clash with other local apps.
        SESSION_COOKIE_NAME='french_tutor_session',
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=require('APP_BASE_URL').startswith('https://'),
    )
    Session(app)


def create_app() -> Flask:
    app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")
    init_sessions(app)

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    from french_tutor import auth
    from french_tutor import smoke  # noqa: F401
    from french_tutor.smoketest import bp as smoketest_bp
    auth.init_app(app)
    app.register_blueprint(smoketest_bp)

    return app
