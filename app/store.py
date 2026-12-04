"""Local SQLite store, so the recruiter dashboard works even without Google Sheets."""
import json
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("DB_PATH", Path(__file__).resolve().parent.parent / "data" / "screener.db"))


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute(
        """CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT, job_title TEXT, received_at TEXT, source TEXT, filename TEXT,
            candidate_name TEXT, candidate_email TEXT, overall_score INTEGER, recommendation TEXT,
            payload TEXT)"""
    )
    return c


def save(rec: dict) -> int:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO candidates (job_id, job_title, received_at, source, filename, candidate_name, candidate_email,"
            " overall_score, recommendation, payload) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (rec["job_id"], rec["job_title"], rec["received_at"], rec["source"], rec["filename"],
             rec["candidate_name"], rec.get("candidate_email"), rec["overall_score"], rec["recommendation"],
             json.dumps(rec)),
        )
        return cur.lastrowid


def ranked(job_id: str | None = None) -> list[dict]:
    q = "SELECT payload FROM candidates"
    args: tuple = ()
    if job_id:
        q += " WHERE job_id = ?"
        args = (job_id,)
    q += " ORDER BY overall_score DESC, id ASC"
    with _conn() as c:
        return [json.loads(r["payload"]) for r in c.execute(q, args)]


def clear():
    with _conn() as c:
        c.execute("DELETE FROM candidates")
