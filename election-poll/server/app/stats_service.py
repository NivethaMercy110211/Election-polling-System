"""Aggregates vote totals for REST and Socket.io payloads."""
from app.db import get_db, row_to_dict


def get_stats() -> dict:
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT n.id, n.name, n.sort_order,
                   COALESCE(COUNT(v.id), 0) AS vote_count
            FROM nominees n
            LEFT JOIN votes v ON v.nominee_id = n.id
            GROUP BY n.id
            ORDER BY n.sort_order ASC, n.id ASC
            """
        ).fetchall()
        total_row = conn.execute("SELECT COUNT(*) AS c FROM votes").fetchone()

    nominees = [
        {
            "id": r["id"],
            "name": r["name"],
            "voteCount": r["vote_count"],
        }
        for r in rows
    ]
    total = row_to_dict(total_row)["c"] if total_row else 0
    return {"totalVotes": total, "nominees": nominees}
