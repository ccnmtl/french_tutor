from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# Local development convenience only.
load_dotenv(BASE_DIR / ".env", override=False)


def create_app() -> Flask:
    app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    from french_tutor import smoke  # noqa: F401
    from french_tutor.smoketest import bp as smoketest_bp
    app.register_blueprint(smoketest_bp)

    return app


app = create_app()
