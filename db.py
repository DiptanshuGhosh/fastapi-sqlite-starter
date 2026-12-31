import os
import secrets
import sqlite3
from contextlib import contextmanager

DB_PATH = os.getenv("RELAYMESH_DB", "relaymesh.db")
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no look-alikes (0/O, 1/I)


@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA synchronous=FULL")
    try:
        with conn:  # commits on success, rolls back on error
            yield conn
    finally:
        conn.close()


def init_db():
    with connect() as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id         TEXT PRIMARY KEY,
                code       TEXT UNIQUE NOT NULL,
                kind       TEXT NOT NULL,
                severity   INTEGER NOT NULL,
                people     INTEGER NOT NULL,
                landmark   TEXT NOT NULL,
                status     TEXT NOT NULL DEFAULT 'new',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")


def add_report(report_id, kind, severity, people, landmark):
    """Save a report and return its tracking code. Safe to retry with the same id."""
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")  # one writer at a time
        row = c.execute("SELECT code FROM reports WHERE id = ?", (report_id,)).fetchone()
        if row:
            return row["code"]
        while True:
            code = "".join(secrets.choice(ALPHABET) for _ in range(6))
            if not c.execute("SELECT 1 FROM reports WHERE code = ?", (code,)).fetchone():
                break
        c.execute(
            "INSERT INTO reports (id, code, kind, severity, people, landmark) VALUES (?,?,?,?,?,?)",
            (report_id, code, kind, severity, people, landmark),
        )
        return code


def get_status(code):
    with connect() as c:
        row = c.execute("SELECT code, status FROM reports WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None


def list_reports():
    with connect() as c:
        rows = c.execute("SELECT * FROM reports ORDER BY severity DESC, created_at")
        return [dict(r) for r in rows]


def set_status(code, status):
    with connect() as c:
        return c.execute("UPDATE reports SET status = ? WHERE code = ?", (status, code)).rowcount > 0
