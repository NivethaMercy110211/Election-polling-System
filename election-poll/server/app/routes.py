"""HTTP routes: public nominees, session-scoped voting, admin login and stats."""
import uuid

from flask import Blueprint, jsonify, request, session

from app.auth import sign_token, verify_admin, verify_token
from app.stats_service import get_stats

api = Blueprint("api", __name__)


@api.get("/health")
def health():
    return jsonify({"ok": True})


@api.get("/nominees")
def nominees():
    from app.db import get_db

    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, name, sort_order FROM nominees ORDER BY sort_order ASC, id ASC"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@api.get("/stats")
def stats():
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else None
    if not token:
        return jsonify({"error": "Missing token"}), 401
    claims = verify_token(token)
    if not claims:
        return jsonify({"error": "Invalid token"}), 401
    return jsonify(get_stats())


@api.post("/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    user = verify_admin(username, password)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    token = sign_token(user)
    return jsonify({"token": token, "username": user["username"]})


@api.post("/vote")
def vote():
    from app.db import get_db
    from app.socket_events import emit_stats_update

    data = request.get_json(silent=True) or {}
    nominee_id = data.get("nomineeId")
    if not nominee_id:
        return jsonify({"error": "nomineeId required"}), 400

    session_id = session.get("pollSessionId")
    if not session_id:
        session_id = str(uuid.uuid4())
        session["pollSessionId"] = session_id

    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM votes WHERE session_id = ?", (session_id,)
        ).fetchone()
        if existing:
            return jsonify({"error": "You have already voted in this session."}), 403

        nominee = conn.execute(
            "SELECT id FROM nominees WHERE id = ?", (nominee_id,)
        ).fetchone()
        if not nominee:
            return jsonify({"error": "Invalid nominee"}), 400

        try:
            conn.execute(
                "INSERT INTO votes (nominee_id, session_id) VALUES (?, ?)",
                (nominee_id, session_id),
            )
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return jsonify({"error": "You have already voted in this session."}), 403
            raise

    emit_stats_update()
    return jsonify({"ok": True, "message": "Vote recorded"})


@api.get("/vote-status")
def vote_status():
    from app.db import get_db

    session_id = session.get("pollSessionId")
    if not session_id:
        return jsonify({"hasVoted": False})
    with get_db() as conn:
        row = conn.execute(
            "SELECT id FROM votes WHERE session_id = ?", (session_id,)
        ).fetchone()
    return jsonify({"hasVoted": bool(row)})
