"""Socket.io: JWT on connect, broadcast live stats to admins when votes change."""
from flask_socketio import SocketIO, emit

from app.auth import verify_token
from app.stats_service import get_stats

socketio = SocketIO(cors_allowed_origins="*", async_mode="threading")


def _token_from_auth(auth) -> str | None:
    if isinstance(auth, dict):
        return auth.get("token")
    return None


@socketio.on("connect")
def on_connect(auth):
    """
    Reject unauthorized clients without calling disconnect() during connect
    (that breaks Werkzeug's websocket handshake with 'write() before start_response').
    """
    token = _token_from_auth(auth)
    if not token or not verify_token(token):
        return False
    emit("stats", get_stats())
    return True


def emit_stats_update() -> None:
    socketio.emit("stats", get_stats())
