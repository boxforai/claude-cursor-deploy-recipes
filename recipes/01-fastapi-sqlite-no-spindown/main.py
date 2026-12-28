import os
import sqlite3
import time
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel

DATA_DIR = Path("/data") if Path("/data").is_dir() and os.access("/data", os.W_OK) else Path("./local_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "events.sqlite3"

def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, note TEXT NOT NULL, created_at REAL NOT NULL)"
    )
    return conn

app = FastAPI(title="Stateful FastAPI + /data SQLite WAL (Zero 15m Spin-Down)")

class EventIn(BaseModel):
    kind: str = "deploy"
    note: str

@app.get("/health")
def health():
    with get_db() as conn:
        mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
        count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    return {"ok": True, "db_path": str(DB_PATH), "journal_mode": mode, "rows": count}

@app.post("/events")
def add_event(item: EventIn):
    now = time.time()
    with get_db() as conn:
        cur = conn.execute("INSERT INTO events (kind, note, created_at) VALUES (?, ?, ?)", (item.kind, item.note, now))
        conn.commit()
        return {"id": cur.lastrowid, "kind": item.kind, "note": item.note, "created_at": now}

@app.get("/events")
def list_events():
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute("SELECT id, kind, note, created_at FROM events ORDER BY id DESC LIMIT 50")]
    return {"events": rows, "persistent_mount": str(DB_PATH).startswith("/data/")}
