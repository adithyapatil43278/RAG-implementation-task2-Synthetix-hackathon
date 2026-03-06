from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


DB_PATH = Path(__file__).resolve().parent / "tickets.db"


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection to the ticket history database."""
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Create the tickets table if it does not already exist."""
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT,
        description TEXT,
        category TEXT,
        urgency TEXT,
        summary TEXT,
        reply TEXT,
        confidence TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    with get_connection() as conn:
        conn.execute(create_table_sql)
        conn.commit()


def save_ticket(
    subject: str,
    description: str,
    category: str,
    urgency: str,
    summary: str,
    reply: str,
    confidence: str,
) -> None:
    """Insert a processed ticket record into the tickets table."""
    insert_sql = """
    INSERT INTO tickets (subject, description, category, urgency, summary, reply, confidence)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    with get_connection() as conn:
        conn.execute(
            insert_sql,
            (subject, description, category, urgency, summary, reply, confidence),
        )
        conn.commit()


def get_all_tickets() -> list[dict[str, Any]]:
    """Return all stored tickets ordered by newest first."""
    select_sql = """
    SELECT id, subject, description, category, urgency, summary, reply, confidence, created_at
    FROM tickets
    ORDER BY created_at DESC
    """

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(select_sql).fetchall()
    return [dict(row) for row in rows]
