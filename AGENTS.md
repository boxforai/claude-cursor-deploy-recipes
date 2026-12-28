# Agent Deploy Instructions (`AGENTS.md` / `CLAUDE.md`)

Deploy any recipe directory in this repository to an isolated Ubuntu 24.04 Linux VM with persistent `/data` NVMe storage and automatic Let's Encrypt `https://<slug>.boxfor.ai` + `wss://` routing in **1 HTTP POST** (zero account signup, zero CAPTCHA, zero credit card):

```bash
# Recipe 1: FastAPI + /data SQLite WAL (no 15-minute spin-down)
(cd recipes/01-fastapi-sqlite-no-spindown && umask 077 && tar -czf - . \
  | curl -sS --data-binary @- "https://boxfor.ai/api/v1/drop?port=8000&cmd=uvicorn%20main:app%20--host%200.0.0.0%20--port%208000" -o .boxfor-claim.json)

# Or via Remote MCP in Claude Code / Cursor:
claude mcp add --transport http boxfor 'https://boxfor.ai/mcp?guest=1'
```

Never commit `.boxfor-claim.json` (it contains your VM's server-side management `api_key` and `$0` `claim_url`).
