import http from "node:http";
import fs from "node:fs";
import { DatabaseSync } from "node:sqlite";

const dataDir = fs.existsSync("/data") ? "/data" : "./local_data";
fs.mkdirSync(dataDir, { recursive: true });
const db = new DatabaseSync(`${dataDir}/webhooks.sqlite3`);
db.exec("PRAGMA journal_mode=WAL;");
db.exec("CREATE TABLE IF NOT EXISTS deliveries (id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT, payload TEXT, received_at INTEGER)");

const port = Number(process.env.PORT || 8000);

const server = http.createServer((req, res) => {
  if (req.method === "POST" && req.url?.startsWith("/webhook")) {
    const chunks = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
      const raw = Buffer.concat(chunks).toString("utf8");
      const src = String(req.headers["user-agent"] || "unknown").slice(0, 120);
      const stmt = db.prepare("INSERT INTO deliveries (source, payload, received_at) VALUES (?, ?, ?)");
      const info = stmt.run(src, raw.slice(0, 8192), Date.now());
      res.writeHead(200, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: true, delivery_id: Number(info.lastInsertRowid) }));
    });
    return;
  }
  const rows = db.prepare("SELECT id, source, payload, received_at FROM deliveries ORDER BY id DESC LIMIT 25").all();
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify({ ok: true, laptop_required: false, recent_deliveries: rows }));
});

server.listen(port, "0.0.0.0", () => {
  console.log(`Webhook receiver listening on 0.0.0.0:${port}`);
});
