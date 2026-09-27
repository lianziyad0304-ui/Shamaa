"""SQLite storage. One file, two tables, no ORM.

entries     — every line of every night. role is 'user', 'companion' or 'crisis'.
reflections — one row per ISO week, written by the Reflector.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    night      TEXT NOT NULL,
    role       TEXT NOT NULL CHECK (role IN ('user', 'companion', 'crisis')),
    text       TEXT NOT NULL,
    tags       TEXT NOT NULL DEFAULT '[]',
    flags      TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_entries_night ON entries (night, id);

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reflections (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    week_start TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    quotes     TEXT NOT NULL,
    thread     TEXT NOT NULL,
    closing    TEXT NOT NULL DEFAULT ''
);
"""


def connect(path: Path | str) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: Path | str) -> None:
    with connect(path) as conn:
        conn.executescript(SCHEMA)


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _row_to_entry(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "night": row["night"],
        "role": row["role"],
        "text": row["text"],
        "tags": json.loads(row["tags"] or "[]"),
        "flags": json.loads(row["flags"] or "{}"),
    }


def add_entry(path, night: str, role: str, text: str,
              tags: list[str] | None = None, flags: dict | None = None) -> int:
    with connect(path) as conn:
        cur = conn.execute(
            "INSERT INTO entries (created_at, night, role, text, tags, flags) VALUES (?,?,?,?,?,?)",
            (_now(), night, role, text,
             json.dumps(tags or [], ensure_ascii=False),
             json.dumps(flags or {}, ensure_ascii=False)),
        )
        return cur.lastrowid


def update_entry(path, entry_id: int, tags: list[str], flags: dict) -> None:
    with connect(path) as conn:
        conn.execute(
            "UPDATE entries SET tags = ?, flags = ? WHERE id = ?",
            (json.dumps(tags, ensure_ascii=False), json.dumps(flags, ensure_ascii=False), entry_id),
        )


def entries_for_night(path, night: str) -> list[dict]:
    with connect(path) as conn:
        rows = conn.execute(
            "SELECT * FROM entries WHERE night = ? ORDER BY id", (night,)
        ).fetchall()
    return [_row_to_entry(r) for r in rows]


def user_entries_between(path, start: str, end: str) -> list[dict]:
    """User-written lines with night in [start, end] inclusive, oldest first."""
    with connect(path) as conn:
        rows = conn.execute(
            "SELECT * FROM entries WHERE role = 'user' AND night BETWEEN ? AND ? ORDER BY id",
            (start, end),
        ).fetchall()
    return [_row_to_entry(r) for r in rows]


def all_nights(path) -> list[str]:
    """Distinct nights that have at least one user line, newest first."""
    with connect(path) as conn:
        rows = conn.execute(
            "SELECT DISTINCT night FROM entries WHERE role = 'user' ORDER BY night DESC"
        ).fetchall()
    return [r["night"] for r in rows]


def get_setting(path, key: str, default: str | None = None) -> str | None:
    with connect(path) as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(path, key: str, value: str) -> None:
    with connect(path) as conn:
        conn.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
            (key, value),
        )


def save_reflection(path, week_start: str, quotes: list[dict], thread: str, closing: str) -> None:
    with connect(path) as conn:
        conn.execute(
            """INSERT INTO reflections (week_start, created_at, quotes, thread, closing)
               VALUES (?,?,?,?,?)
               ON CONFLICT(week_start) DO UPDATE SET
                 created_at = excluded.created_at,
                 quotes = excluded.quotes,
                 thread = excluded.thread,
                 closing = excluded.closing""",
            (week_start, _now(), json.dumps(quotes, ensure_ascii=False), thread, closing),
        )


def get_reflection(path, week_start: str) -> dict | None:
    with connect(path) as conn:
        row = conn.execute(
            "SELECT * FROM reflections WHERE week_start = ?", (week_start,)
        ).fetchone()
    if row is None:
        return None
    return {
        "week_start": row["week_start"],
        "created_at": row["created_at"],
        "quotes": json.loads(row["quotes"]),
        "thread": row["thread"],
        "closing": row["closing"],
    }


def latest_reflection(path) -> dict | None:
    with connect(path) as conn:
        row = conn.execute(
            "SELECT week_start FROM reflections ORDER BY week_start DESC LIMIT 1"
        ).fetchone()
    return get_reflection(path, row["week_start"]) if row else None
