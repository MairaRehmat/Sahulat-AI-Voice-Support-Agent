import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "sahulat_history.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            user_message TEXT NOT NULL,
            assistant_response TEXT NOT NULL,
            tools_json TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            summary TEXT NOT NULL,
            customer_id TEXT
        )""")

def save_conversation(user_message, response, tools):
    with connect() as conn:
        conn.execute("INSERT INTO conversations(created_at,user_message,assistant_response,tools_json) VALUES(?,?,?,?)",
                     (datetime.now(timezone.utc).isoformat(), user_message, response, json.dumps(tools, ensure_ascii=False)))

def create_ticket(ticket_id, priority, summary, customer_id=None):
    with connect() as conn:
        conn.execute("INSERT INTO tickets VALUES(?,?,?,?,?,?)",
                     (ticket_id, datetime.now(timezone.utc).isoformat(), priority, "Open", summary, customer_id))

def get_tickets():
    with connect() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()]

def get_history(limit=50):
    limit = max(1, min(int(limit), 200))
    with connect() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM conversations ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]
