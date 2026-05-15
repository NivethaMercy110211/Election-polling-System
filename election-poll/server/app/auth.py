"""Admin authentication: bcrypt passwords and JWT for REST + Socket.io."""
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from app.config import JWT_EXPIRES_HOURS, JWT_SECRET
from app.db import get_db, row_to_dict


def verify_admin(username: str, password: str) -> dict[str, Any] | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    user = row_to_dict(row)
    if not user or user["role"] != "admin":
        return None
    if not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        return None
    return {"id": user["id"], "username": user["username"]}


def sign_token(user: dict[str, Any]) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRES_HOURS)
    # PyJWT 2.10+ requires `sub` to be a string (RFC 7519).
    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": "admin",
        "exp": exp,
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token if isinstance(token, str) else token.decode()


def verify_token(token: str) -> dict[str, Any] | None:
    if not token:
        return None
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        if claims.get("role") != "admin":
            return None
        return claims
    except jwt.PyJWTError:
        return None
