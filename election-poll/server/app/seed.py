"""Seeder: default admin user and up to 5 election nominees (idempotent)."""
import bcrypt

from app.config import ADMIN_PASSWORD, ADMIN_USERNAME
from app.db import get_db, migrate

DEFAULT_NOMINEES = [
    "Avery Chen",
    "Jordan Mills",
    "Riley Patel",
    "Casey Nguyen",
    "Morgan Brooks",
]


def run_seed() -> None:
    migrate()
    with get_db() as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM nominees").fetchone()["c"]
        if count == 0:
            for i, name in enumerate(DEFAULT_NOMINEES):
                conn.execute(
                    "INSERT INTO nominees (name, sort_order) VALUES (?, ?)",
                    (name, i),
                )
            print(f"Seeded {len(DEFAULT_NOMINEES)} nominees.")
        else:
            print("Nominees already present; skipping nominee seed.")

        admin = conn.execute(
            "SELECT id FROM users WHERE username = ?", (ADMIN_USERNAME,)
        ).fetchone()
        if not admin:
            password_hash = bcrypt.hashpw(
                ADMIN_PASSWORD.encode(), bcrypt.gensalt()
            ).decode()
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (ADMIN_USERNAME, password_hash, "admin"),
            )
            print(f'Seeded admin user "{ADMIN_USERNAME}". Change password in production.')
        else:
            print("Admin user already exists; skipping user seed.")


if __name__ == "__main__":
    run_seed()
