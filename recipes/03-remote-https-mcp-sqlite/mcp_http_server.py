import json
import os
import sqlite3
import time
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

DATA_DIR = Path("/data") if Path("/data").is_dir() and os.access("/data", os.W_OK) else Path("./local_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "notes_mcp.sqlite3"

def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("CREATE TABLE IF NOT EXISTS notes (key TEXT PRIMARY KEY, body TEXT NOT NULL, updated_at REAL NOT NULL)")
    return conn

app = FastAPI(title="Stateful Streamable-HTTP Remote MCP Server")

TOOLS = [
    {
        "name": "save_note",
        "description": "Persist a named note in durable /data SQLite WAL storage.",
        "inputSchema": {
            "type": "object",
            "properties": {"key": {"type": "string"}, "body": {"type": "string"}},
            "required": ["key", "body"],
        },
    },
    {
        "name": "read_note",
        "description": "Read a persisted note by key from durable /data SQLite WAL storage.",
        "inputSchema": {
            "type": "object",
            "properties": {"key": {"type": "string"}},
            "required": ["key"],
        },
    },
]

@app.get("/health")
def health():
    return {"ok": True, "mcp_endpoint": "/mcp", "db_path": str(DB_PATH)}

@app.post("/mcp")
async def mcp_rpc(req: Request):
    body = await req.json()
    rid = body.get("id")
    method = body.get("method")
    params = body.get("params") or {}
    if method == "initialize":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2025-06-18",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sqlite-notes-remote-mcp", "version": "1.0.0"},
            },
        })
    if method == "notifications/initialized":
        return JSONResponse({"jsonrpc": "2.0", "result": {}})
    if method == "tools/list":
        return JSONResponse({"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}})
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        with db() as conn:
            if name == "save_note":
                conn.execute(
                    "INSERT INTO notes (key, body, updated_at) VALUES (?, ?, ?) ON CONFLICT(key) DO UPDATE SET body=excluded.body, updated_at=excluded.updated_at",
                    (args["key"], args["body"], time.time()),
                )
                conn.commit()
                text = json.dumps({"saved": args["key"]})
            elif name == "read_note":
                row = conn.execute("SELECT body, updated_at FROM notes WHERE key = ?", (args["key"],)).fetchone()
                text = json.dumps({"key": args["key"], "body": row[0] if row else None, "updated_at": row[1] if row else None})
            else:
                return JSONResponse({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown tool {name}"}})
        return JSONResponse({"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": text}]}})
    return JSONResponse({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unsupported method {method}"}})
