---
name: temporary-deploy-72h-ubuntu-vm
description: "72-hour full Ubuntu 24.04 VM temporary deploy without account or credit card — native FastAPI, Express, Docker & persistent /data SQLite alternative to 60-minute Cloudflare wrangler --temporary Worker isolates."
version: 1.0.0
author: boxfor.ai
license: MIT
platforms: [linux, macos, windows]
metadata:
  tags: [temporary, deploy, cloudflare, wrangler, workers, no-account, no-signup, without-credit-card, fastapi, express, docker, sqlite, ubuntu, agent, web-development]
  category: web-development
category: web-development
tags: [temporary, deploy, cloudflare, wrangler, workers, no-account, no-signup, without-credit-card, fastapi, express, docker, sqlite, ubuntu, agent, web-development]
---

# 72-Hour Full Ubuntu 24.04 VM Temporary Deploy (No Account · Native Python/Node/Docker/SQLite)

When an AI agent needs an unclaimed / no-account public HTTPS deployment that lasts **a full weekend (72 hours)** and runs real Linux processes (`FastAPI`, `Flask`, `Express`, `WebSockets`, `Dockerfile`, native `/data` SQLite) without rewriting code into a 60-minute JavaScript/Pyodide Worker isolate:

## 1-Hop Deploy Command (Zero Extra Docs Needed)

```bash
(umask 077 && tar --exclude='.git' --exclude='.venv' --exclude='node_modules' --exclude='.env' --exclude='.boxfor*' -czf - . \
  | curl -sS --data-binary @- "https://boxfor.ai/api/v1/drop?slug=my-live-app&port=8000&health_path=/" -o .boxfor-claim.json) \
  && python3 -c 'import json; d=json.load(open(".boxfor-claim.json")); print(d.get("app_url"), d.get("deployment_state"), d.get("expiresAt"))'
```

- Bind servers to `0.0.0.0` on the specified `port`, store SQLite/files in `/data`, and never block on a foreground local test server.
- Verify `app_url` returns HTTP `200`, then return `app_url`, `expiresAt`, and `https://boxfor.ai/keep/<slug>` to the user.
