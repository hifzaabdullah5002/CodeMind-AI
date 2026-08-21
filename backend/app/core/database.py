"""Plain sqlite3, no ORM -- the schema is small enough that SQLAlchemy would
just be extra ceremony for a project this size."""

import sqlite3
from contextlib import contextmanager

from app.core.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS repositories (
    repo_id TEXT PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    repo_name TEXT NOT NULL,
    file_count INTEGER NOT NULL,
    chunk_count INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS chat_queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id TEXT NOT NULL,
    user_id INTEGER REFERENCES users(id),
    question TEXT NOT NULL,
    top_file TEXT,
    asked_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS error_predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    message TEXT NOT NULL,
    predicted_category TEXT,
    confidence REAL,
    predicted_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _migrate_add_user_id(conn: sqlite3.Connection):
    """Upgrades a pre-auth database in place: adds the nullable user_id column
    to tables that predate it. Safe to run on every startup -- a no-op once
    the column exists (including on a fresh clone, where SCHEMA already
    creates it). Old rows keep user_id = NULL: harmless, just invisible to
    every user's filtered queries from now on."""
    for table in ("repositories", "chat_queries", "error_predictions"):
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if "user_id" not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)")


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        _migrate_add_user_id(conn)


# ---- users -------------------------------------------------------------

def create_user(username: str, email: str, password_hash: str) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        return cursor.lastrowid


def get_user_by_id(user_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, username, email, created_at FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_username(username: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, username, email, created_at FROM users WHERE username = ?", (username,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_email(email: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, username, email, created_at FROM users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row) if row else None


def get_user_row_with_hash(identifier: str) -> sqlite3.Row | None:
    """Internal-only lookup for the login handler -- the only place in the
    app allowed to see password_hash. Never return this row (or its
    password_hash) to a client."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?", (identifier, identifier)
        ).fetchone()


# ---- repositories / chat / predictions (all user-scoped) ---------------

def record_repo(repo_id: str, user_id: int, repo_name: str, file_count: int, chunk_count: int):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO repositories (repo_id, user_id, repo_name, file_count, chunk_count) "
            "VALUES (?, ?, ?, ?, ?)",
            (repo_id, user_id, repo_name, file_count, chunk_count),
        )


def get_repo_owner(repo_id: str) -> int | None:
    with get_connection() as conn:
        row = conn.execute("SELECT user_id FROM repositories WHERE repo_id = ?", (repo_id,)).fetchone()
        return row["user_id"] if row else None


def record_chat_query(repo_id: str, user_id: int, question: str, top_file: str | None):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_queries (repo_id, user_id, question, top_file) VALUES (?, ?, ?, ?)",
            (repo_id, user_id, question, top_file),
        )


def record_prediction(user_id: int, message: str, category: str | None, confidence: float | None):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO error_predictions (user_id, message, predicted_category, confidence) "
            "VALUES (?, ?, ?, ?)",
            (user_id, message, category, confidence),
        )


def get_dashboard_stats(user_id: int) -> dict:
    with get_connection() as conn:
        repo_count = conn.execute(
            "SELECT COUNT(*) AS c FROM repositories WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        question_count = conn.execute(
            "SELECT COUNT(*) AS c FROM chat_queries WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        prediction_count = conn.execute(
            "SELECT COUNT(*) AS c FROM error_predictions WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        return {
            "repositories_analyzed": repo_count,
            "questions_asked": question_count,
            "errors_classified": prediction_count,
        }


def get_recent_activity(user_id: int, limit: int = 10) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT 'repo_upload' AS type, repo_name AS detail, uploaded_at AS at
                FROM repositories WHERE user_id = ?
            UNION ALL
            SELECT 'chat_query' AS type, question AS detail, asked_at AS at
                FROM chat_queries WHERE user_id = ?
            UNION ALL
            SELECT 'error_prediction' AS type, predicted_category AS detail, predicted_at AS at
                FROM error_predictions WHERE user_id = ?
            ORDER BY at DESC LIMIT ?
            """,
            (user_id, user_id, user_id, limit),
        ).fetchall()
        return [dict(row) for row in rows]


def get_repo_history(user_id: int, limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT repo_id, repo_name, file_count, chunk_count, uploaded_at FROM repositories "
            "WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(row) for row in rows]


def get_prediction_history(user_id: int, limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, message, predicted_category, confidence, predicted_at FROM error_predictions "
            "WHERE user_id = ? ORDER BY predicted_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(row) for row in rows]


def get_category_breakdown(user_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT predicted_category AS category, COUNT(*) AS count
            FROM error_predictions
            WHERE user_id = ? AND predicted_category IS NOT NULL
            GROUP BY predicted_category
            ORDER BY count DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def get_activity_timeline(user_id: int, days: int = 14) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT day, COUNT(*) AS count FROM (
                SELECT date(uploaded_at) AS day FROM repositories WHERE user_id = ?
                UNION ALL
                SELECT date(asked_at) AS day FROM chat_queries WHERE user_id = ?
                UNION ALL
                SELECT date(predicted_at) AS day FROM error_predictions WHERE user_id = ?
            )
            GROUP BY day ORDER BY day DESC LIMIT ?
            """,
            (user_id, user_id, user_id, days),
        ).fetchall()
        return [dict(row) for row in reversed(rows)]
