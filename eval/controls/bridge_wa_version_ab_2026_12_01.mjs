// 2026-12-01 EVIDENCE (R18): A/B of the bridge's advertised WhatsApp Web version, run locally. Usage: node eval/controls/bridge_wa_version_ab_2026_12_01.mjs <new|old> <seconds> connect  -> eval/results/bridge_wa_version_ab_2026_12_01.json (one entry per arm)
// Without the `connect` argument it is the plain LISTEN-ONLY boot (the socket stays idle). LISTEN-ONLY local boot of the bridge against an ISOLATED, EMPTY, in-memory auth store (never the real session, never a pairing, no messages sent).
// A new unpaired client either gets a QR from WhatsApp (handshake accepted) or is refused (close 405 = version rejected). Run once per arm.
import http from "node:http";
import { spawn } from "node:child_process";
import fs from "node:fs";

import path from "node:path";
import { fileURLToPath } from "node:url";
const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const BRIDGE = path.join(REPO, "chike-whatsapp", "bridge");
const OUT = path.join(REPO, "eval", "results", "bridge_wa_version_ab_2026_12_01.json");
const arm = process.argv[2];                       // "new" = real server.mjs ; "old" = a scratch copy pinned to the old repo constant
const secondsToWatch = Number(process.argv[3] || 45);
const script = arm === "old" ? "server_old_arm.mjs" : "server.mjs";
if (arm === "old") {
  const s = fs.readFileSync(`${BRIDGE}/server.mjs`, "utf8");
  if (!s.includes("const version = wv.version;")) throw new Error("patch target missing");
  fs.writeFileSync(`${BRIDGE}/${script}`, s.replace("const version = wv.version;", "const version = [2, 3000, 1043857760]; S.wa_version = '2.3000.1043857760'; S.wa_version_source = 'FORCED_OLD_CONSTANT';"));
}
const store = {}, ledger = {};
const kv = http.createServer((req, res) => {
  let b = ""; req.on("data", (c) => (b += c)); req.on("end", () => {
    const j = b ? JSON.parse(b) : {};
    const out = (o) => { res.writeHead(200, { "content-type": "application/json" }); res.end(JSON.stringify(o)); };
    if (req.url === "/kv/all") return out({ items: store });
    if (req.url === "/kv/setmany") { Object.assign(store, j.items); return out({ ok: true }); }
    if (req.url === "/kv/delmany") { (j.keys || []).forEach((k) => delete store[k]); return out({ ok: true }); }
    if (req.url === "/kv/clear") { for (const k of Object.keys(store)) delete store[k]; return out({ ok: true }); }
    if (req.url === "/ledger/all") return out({ items: ledger });
    if (req.url === "/ledger/put") { ledger[j.id] = j.row; return out({ ok: true }); }
    if (req.url === "/ledger/del") { delete ledger[j.id]; return out({ ok: true }); }
    res.writeHead(404); res.end("{}");
  });
});
await new Promise((r) => kv.listen(18081, "127.0.0.1", r));
const env = { ...process.env, PORT: "18080", KV_URL: "http://127.0.0.1:18081", CTL_TOKEN: "local-ctl", BRIDGE_ADMIN_TOKEN: "local-admin", BRIDGE_SEND_TOKEN: "local-send", LOG_LEVEL: "info" };
const child = spawn(process.execPath, [script], { cwd: BRIDGE, env, stdio: ["ignore", "pipe", "pipe"] });
let lines = [];
const grab = (d) => d.toString().split("\n").filter(Boolean).forEach((l) => lines.push(l));
child.stdout.on("data", grab); child.stderr.on("data", grab);
const get = async () => { try { return await (await fetch("http://127.0.0.1:18080/state?token=local-admin")).json(); } catch { return null; } };
const seen = [];
if (process.argv[4] === "connect") {                       // the ISOLATED unpaired handshake (throwaway identity, empty in-memory store)
  await new Promise((r) => setTimeout(r, 1500));
  const r = await fetch("http://127.0.0.1:18080/_ctl/connect", { method: "POST", headers: { "x-ctl": "local-ctl" } });
  console.log("connect ->", r.status);
}
for (let i = 0; i < secondsToWatch; i += 3) {
  await new Promise((r) => setTimeout(r, 3000));
  const s = await get();
  if (s) seen.push({ t: i + 3, connection: s.connection, last_event: s.last_event, wa_version: s.wa_version, source: s.wa_version_source, attempts: s.reconnect_attempts, next_in: s.next_reconnect_in_s, has_qr: s.has_qr, last_close: s.last_disconnect && s.last_disconnect.name });
}
child.kill();
kv.close();
if (arm === "old") fs.unlinkSync(`${BRIDGE}/${script}`);
const uniq = []; for (const r of seen) { const k = JSON.stringify({ ...r, t: 0, next_in: 0 }); if (!uniq.length || uniq[uniq.length - 1].k !== k) uniq.push({ k, r }); }
console.log(`ARM ${arm}: states over ${secondsToWatch}s (changes only):`);
for (const u of uniq) console.log("  ", JSON.stringify(u.r));
console.log("log lines mentioning version/405/stream (sanitised):");
lines.filter((l) => /wa_version|405|stream|Connection Failure|connecting with/.test(l)).slice(0, 6).forEach((l) => console.log("  ", l.replace(/[0-9]{9,}@[a-z.]+/g, "<jid>").slice(0, 300)));
let art = {}; try { art = JSON.parse(fs.readFileSync(OUT, "utf8")); } catch {}
art._what = "Unpaired throwaway client, isolated empty in-memory auth store; never the real session. new = server.mjs as committed; old = a temporary copy pinned to the old repo constant.";
art[arm] = { seconds: secondsToWatch, connect: process.argv[4] === "connect", states: uniq.map((u) => u.r), close_405_seen: seen.some((r) => r.last_close === "405"), qr_seen: seen.some((r) => r.has_qr) };
fs.writeFileSync(OUT, JSON.stringify(art, null, 1));
process.exit(0);
