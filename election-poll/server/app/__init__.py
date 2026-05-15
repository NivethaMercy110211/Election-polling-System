"""Flask application factory."""
from flask import Flask
from flask_cors import CORS

from app.config import PORT, SECRET_KEY
from app.db import migrate
from app.routes import api
from app.socket_events import socketio


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["PERMANENT_SESSION_LIFETIME"] = 604800  # 7 days

    CORS(app, supports_credentials=True, origins="*")

    migrate()
    app.register_blueprint(api, url_prefix="/api")

    socketio.init_app(app)
    return app


def run() -> None:
    app = create_app()
    socketio.run(app, host="0.0.0.0", port=PORT, allow_unsafe_werkzeug=True)
