"""French AI Tutor web application.

Serves the browser front end in ``static/`` and, as later work lands, the
``/api`` endpoints it talks to.
"""
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# Local development convenience only. A deployed container gets its settings
# from the compose file's env_file, and override=False keeps those winning.
load_dotenv(BASE_DIR / ".env", override=False)


def create_app() -> Flask:
    # static_url_path="" serves static/css/style.css at /css/style.css, so the
    # pages' existing relative links keep working unchanged.
    app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/health")
    def health():
        # Used by the ALB target group, the Jenkins smoke test and CI. It must
        # stay cheap and must not need a signed-in user.
        return jsonify({"status": "ok"})

    return app


app = create_app()
