// CHIKE WhatsApp bridge: Baileys <-> the existing webhook handler.
//
// Inbound  : messages.upsert -> POST WEBHOOK_URL in the SAME shape Wappfly used, so
//            handler_core.parse_webhook and everything behind it are unchanged.
// Outbound : POST /send {to,text} -> acknowledged ONLY on WhatsApp's delivery receipt.
// State    : every field of /state is set from the library's own events, never inferred.
import http from "node:http";
import QRCode from "qrcode";
import { makeKv, useKvAuthState } from "./authstate.mjs";
import { resolveWaVersion, backoffSeconds } from "./waversion.mjs";
import { createPacer, pacerConfig } from "./pacer.mjs";
import { extractInbound, mediaKindOf, wantsReceiptWait } from "./inbound.mjs";
import { handleInbound, retryTick, recoverOrphans, newCounters, inboundSummary, RETRY_TICK_S } from "./forward.mjs";
import pino from "pino";
import makeWASocket, {
  DisconnectReason, fetchLatestBaileysVersion, fetchLatestWaWebVersion, Browsers,
} from "@whiskeysockets/baileys";

const PORT = Number(process.env.PORT || 8080);
// Auth state lives in a Modal Dict, reached through the Python supervisor on localhost. NOT a
// Volume: Volumes need explicit commits, so a preemption could lose recent key updates.
const KV = process.env.KV_URL || "http://127.0.0.1:8081";
const CTL_TOKEN = process.env.CTL_TOKEN || "";
const ADMIN_TOKEN = process.env.BRIDGE_ADMIN_TOKEN || "";
const SEND_TOKEN = process.env.BRIDGE_SEND_TOKEN || "";
const WEBHOOK_URL = process.env.WEBHOOK_URL || "";
const RECEIPT_WAIT_MS = Number(process.env.RECEIPT_WAIT_MS || 20000);
// The ceiling is how long a send may wait for its delivery receipt before it is FLAGGED.
// Measured 2026-11-11, five sends to a recipient who confirmed receiving every one: receipt lags of
// 3s, 7s, 10s, 178s and 1298s (21.6 minutes). So 10 minutes cried wolf at the first sample, and
// 30 minutes would have cleared the longest by a narrow margin. 60 minutes sits ~2.8x above the
// observed maximum; /state reports the live lag distribution (median, max, count) so this is a
// number to revisit against data, not to guess.
const PENDING_FLAG_S = Number(process.env.PENDING_FLAG_S || 3600);
// Outbound pacing (item G): minimum gap + random jitter between sends, bounded wait. The ceilings in modal_whatsapp.py stay the hard brake.
const pacer = createPacer(pacerConfig(process.env));
// Baileys 7.0.0-rc14 is a RELEASE CANDIDATE, pinned exactly in package.json. WhatsApp changes its
// protocol without notice, so the library can break underneath us; /state shows the library's own
// disconnect reasons so that shows up as an alert rather than as silence.
const log = pino({ level: process.env.LOG_LEVEL || "warn" });

const now = () => Math.floor(Date.now() / 1000);
const S = {
  connection: "starting",          // starting | connecting | qr | open | close | logged_out
  last_event: null, last_event_ts: null,
  last_disconnect: null,           // {code, name, ts}
  disconnects: [],                 // unix ts of every close, for the "more than 3/day" criterion
  reconnect_attempts: 0, next_reconnect_ts: null,
  connected_since_ts: null,
  last_inbound_ts: null, last_outbound_ts: null, last_receipt_ts: null,
  qr: null, qr_ts: null, me: null, started_ts: now(),
};
const LEDGER = new Map();          // id -> {to, ts, status, receipt_ts}
const STATUS = { 2: "server_ack", 3: "delivered", 4: "read", 5: "read" };
let sock = null;
let stopping = false;

function ev(name) { S.last_event = name; S.last_event_ts = now(); }
function codeName(code) {
  return Object.entries(DisconnectReason).find(([, v]) => v === code)?.[0] || String(code);
}

const kv = makeKv(KV, CTL_TOKEN);

// ---- inbound forwarding (forward.mjs). Message TEXT stays in this process's memory; the durable record (the ledger Dict, key `in:<id>`) is metadata only, so FUTA has nothing to purge. ----
const INBOUND = new Map();             // "in:<id>" -> pending row (carries the body)
const INBOUND_ACTIVE = new Set();      // ids being forwarded right now (a reconnect must not treat them as orphans)
const INBOUND_COUNTERS = newCounters();
const INBOUND_CHAINS = new Map();      // remoteJid -> promise: per-sender ordering
let inboundRecovered = false;
const inboundLog = (line) => console.log(line);
const capped = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error("store timeout")), ms))]);
const inboundStore = { put: (k, v) => capped(kv.ledgerPut(k, v), 3000), del: (k) => capped(kv.ledgerDel(k), 3000) };
async function postWebhook(body) {
  try {
    const r = await fetch(WEBHOOK_URL, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body), signal: AbortSignal.timeout(30000) });
    let j = null; try { j = await r.json(); } catch { /* unreadable body: classified as retryable */ }
    if (!r.ok) ev("webhook_http_" + r.status);
    return { http: r.status, json: j };
  } catch (e) {
    ev("webhook_error"); log.error(e);
    return { error: [e?.message, e?.cause?.code || e?.cause?.message].filter(Boolean).join(": ").slice(0, 120) };
  }
}

let connecting = false;
async function start() {
  if (connecting) return; connecting = true;
  const { state, saveCreds } = await useKvAuthState(kv);
  // The send ledger survives restarts: a message accepted just before a restart must still be
  // watched for its receipt and flagged, or "pending" becomes a silent loss.
  try {
    const inStored = {};
    for (const [id, row] of Object.entries(await kv.ledgerAll())) {
      if (id.startsWith("in:")) { inStored[id] = row; continue; }          // inbound metadata records: NOT outbound sends (kept out of LEDGER and its summary)
      if (now() - row.ts > 86400) { kv.ledgerDel(id).catch(() => {}); continue; }
      if (!LEDGER.has(id)) LEDGER.set(id, row);
    }
    if (!inboundRecovered) {                                               // ONCE per process: a reconnect re-runs start() and must not touch live messages
      inboundRecovered = true;
      const n = await recoverOrphans({ stored: inStored, pending: INBOUND, active: INBOUND_ACTIVE, store: inboundStore, counters: INBOUND_COUNTERS, log: inboundLog });
      if (n) ev("inbound_lost_on_restart");
    }
  } catch (e) { ev("ledger_load_error"); log.error(e); }
  // 2026-12-01: ask WhatsApp Web ITSELF for its current revision (waversion.mjs). `fetchLatestBaileysVersion()` returns a constant from the Baileys repo that WhatsApp stopped accepting (close 405).
  const wv = await resolveWaVersion({ fetchLive: () => fetchLatestWaWebVersion({}), fetchRepo: () => fetchLatestBaileysVersion() });
  const version = wv.version;
  S.wa_version = version ? version.join(".") : null; S.wa_version_source = wv.source; S.wa_version_error = wv.error;
  log.info({ wa_version: S.wa_version, source: wv.source, lookup_error: wv.error }, "connecting with WhatsApp Web version");
  S.connection = "connecting"; ev("connecting");
  sock = makeWASocket({
    version, auth: state, logger: log, browser: Browsers.ubuntu("Chike"),
    markOnlineOnConnect: false, syncFullHistory: false,
  });
  sock.ev.on("creds.update", saveCreds);

  sock.ev.on("connection.update", (u) => {
    if (u.qr) { S.qr = u.qr; S.qr_ts = now(); S.connection = "qr"; ev("qr"); }
    if (u.connection === "open") {
      S.connection = "open"; S.qr = null; S.reconnect_attempts = 0;
      S.next_reconnect_ts = null; S.connected_since_ts = now();
      S.me = sock.user?.id || null; ev("open");
    }
    if (u.connection === "close") {
      const code = u.lastDisconnect?.error?.output?.statusCode;
      S.last_disconnect = { code: code ?? null, name: codeName(code), ts: now() };
      // Only a close of a PAIRED session counts toward the "disconnects per day" revisit criterion:
      // QR-timeout closes before the scan are not lost connections.
      if (S.me) { S.disconnects.push(now()); S.disconnects = S.disconnects.filter((t) => t > now() - 86400); }
      S.connected_since_ts = null; ev("close:" + codeName(code));
      if (stopping) return;
      if (code === DisconnectReason.loggedOut) {
        S.connection = "logged_out";   // needs a new QR scan; reconnecting cannot help
        return;
      }
      S.connection = "close";
      // 440 = another socket took the session. Reconnecting at once starts a fight, so wait.
      // 2026-12-01: backoff up to ONE HOUR (waversion.mjs). The old 120 s cap retried ~249 times in 8 h against a 405 that reconnecting cannot fix.
      const wait = backoffSeconds(S.reconnect_attempts, code);
      S.reconnect_attempts += 1; S.next_reconnect_ts = now() + wait;
      connecting = false;
      setTimeout(() => start().catch((e) => { connecting = false; ev("start_error"); S.connection = "close"; log.error(e); }),
        wait * 1000);
    }
  });

  sock.ev.on("messages.upsert", async ({ messages, type }) => {
    if (type !== "notify") return;
    for (const m of messages) {
      if (!m.message || m.key.fromMe) continue;
      const { text, quotedId } = extractInbound(m.message);     // text rule unchanged; ADDS the id of a quoted message (reply-to-approve, 2026-11-28)
      S.last_inbound_ts = now();
      const mediaKind = text ? "" : mediaKindOf(m.message);       // an uncaptioned voice note / sticker / image / document / video is forwarded, not dropped (2026-12-07)
      if ((!text && !mediaKind) || !WEBHOOK_URL) continue;
      // Baileys v7 puts the phone JID in remoteJidAlt when remoteJid is a linked-ID; hand it
      // over in the field parse_webhook already reads, so replies go to the phone.
      const key = { remoteJid: m.key.remoteJid, fromMe: false, id: m.key.id };
      const alt = m.key.remoteJidAlt || m.key.participantAlt;
      if (alt) key.senderPn = alt;
      const body = { event: "messages.received",
        data: { messages: { key, conversation: text, messageTimestamp: m.messageTimestamp,
                            pushName: m.pushName, ...(quotedId ? { quotedId } : {}), ...(mediaKind ? { mediaKind } : {}) } } };
      // 2026-12-02: a SINGLE fetch with no retry lost a participant's "ndiyo" to one connect timeout (forward.mjs has the whole story). Every message now ends in exactly one outcome:
      // delivered, held pending and retried, or a deliberate drop that is logged and counted. Messages from ONE sender are forwarded in order (a retrying "SDL?" must not be overtaken by "6").
      const mid = m.key.id || ("noid-" + now() + "-" + Math.random().toString(36).slice(2, 8));
      const chainKey = m.key.remoteJid || "unknown";
      const prev = INBOUND_CHAINS.get(chainKey) || Promise.resolve();
      const job = prev.then(() => handleInbound({ id: mid, body, store: inboundStore, post: postWebhook, sleep: (ms) => new Promise((r) => setTimeout(r, ms)), now,
        counters: INBOUND_COUNTERS, pending: INBOUND, active: INBOUND_ACTIVE, log: inboundLog })).catch((e) => { ev("inbound_handler_error"); log.error(e); inboundLog(`[inbound] handler threw for id=${mid}: ${e?.message || e}`); });
      INBOUND_CHAINS.set(chainKey, job);
      job.finally(() => { if (INBOUND_CHAINS.get(chainKey) === job) INBOUND_CHAINS.delete(chainKey); });
    }
  });

  // The delivery receipt. status 2 = accepted by WhatsApp's server; 3 = reached the device.
  sock.ev.on("messages.update", (updates) => {
    for (const { key, update } of updates) {
      const row = LEDGER.get(key.id);
      if (!row || update.status == null) continue;
      const name = STATUS[update.status];
      if (!name) continue;
      if (update.status >= 3 && !row.receipt_ts) { row.receipt_ts = now(); S.last_receipt_ts = now(); }
      if (update.status > row.rank) { row.rank = update.status; row.status = name; kv.ledgerPut(key.id, row).catch(() => {}); }
    }
  });
}

function toJid(to) {
  if (to.includes("@")) return to;
  const d = to.replace(/\D/g, "");
  return d ? d + "@s.whatsapp.net" : "";
}

async function send({ to, text, wait_receipt }) {
  if (S.connection !== "open" || !sock) return { code: 503, body: { ok: false, error: "not_connected", connection: S.connection } };
  const jid = toJid(String(to || ""));
  if (!jid || !text) return { code: 400, body: { ok: false, error: "bad_request" } };
  // Paced BEFORE sending, so a refusal means nothing was sent (429 is a clean, retryable failure, never a phantom pending).
  const slot = await pacer.acquire();
  if (!slot.ok) return { code: 429, body: { ok: false, error: "pacing_backlog", retry_after_s: Math.ceil(slot.retry_after_ms / 1000) } };
  let sent;
  try { sent = await sock.sendMessage(jid, { text: String(text) }); }
  catch (e) { return { code: 502, body: { ok: false, error: "send_threw:" + (e?.message || e).toString().slice(0, 120) } }; }
  const id = sent?.key?.id;
  if (!id) return { code: 502, body: { ok: false, error: "no_message_id" } };
  S.last_outbound_ts = now();
  const row = { to: jid, ts: now(), status: "sent", rank: 1, receipt_ts: null };
  LEDGER.set(id, row);
  kv.ledgerPut(id, row).catch(() => {});
  // A reviewer CARD push asks not to wait for the receipt (wait_receipt === false): it is reported as accepted-but-pending, exactly like a send whose receipt did not arrive in time, so the caller's
  // existing pending handling applies and nothing is resent. Every other send keeps waiting.
  if (!wantsReceiptWait({ wait_receipt })) return { code: 200, body: { ok: false, id, status: row.status, pending: true, waited: false } };
  const t0 = Date.now();
  while (Date.now() - t0 < RECEIPT_WAIT_MS && row.rank < 3) await new Promise((r) => setTimeout(r, 250));
  // ok is true ONLY on a delivery receipt. "server_ack" means WhatsApp took it, not that it arrived,
  // so it is reported as pending and the caller must NOT resend (that would duplicate).
  return { code: 200, body: { ok: row.rank >= 3, id, status: row.status, pending: row.rank < 3 } };
}

function ledgerSummary() {
  const t = now(); let pending = 0, oldest = 0, flagged = 0;
  for (const [id, r] of LEDGER) {
    if (t - r.ts > 86400) { LEDGER.delete(id); continue; }
    if (r.rank < 3) { pending++; oldest = Math.max(oldest, t - r.ts); if (t - r.ts > PENDING_FLAG_S) flagged++; }
  }
  const lags = [...LEDGER.values()].filter((r) => r.receipt_ts).map((r) => r.receipt_ts - r.ts).sort((a, b) => a - b);
  return { sent_24h: LEDGER.size, pending, oldest_pending_s: oldest, flagged_no_receipt: flagged,
           ceiling_s: PENDING_FLAG_S, receipts_24h: lags.length,
           receipt_lag_median_s: lags.length ? lags[Math.floor(lags.length / 2)] : null,
           receipt_lag_max_s: lags.length ? lags[lags.length - 1] : null };
}

function state() {
  const t = now();
  const ago = (x) => (x ? t - x : null);
  return {
    connection: S.connection, last_event: S.last_event, last_event_age_s: ago(S.last_event_ts),
    last_disconnect: S.last_disconnect, disconnects_24h: S.disconnects.length,
    reconnect_attempts: S.reconnect_attempts, next_reconnect_in_s: S.next_reconnect_ts ? Math.max(0, S.next_reconnect_ts - t) : null,
    wa_version: S.wa_version || null, wa_version_source: S.wa_version_source || null, wa_version_error: S.wa_version_error || null,
    connected_for_s: ago(S.connected_since_ts),
    since_inbound_s: ago(S.last_inbound_ts), since_outbound_s: ago(S.last_outbound_ts),
    since_receipt_s: ago(S.last_receipt_ts), uptime_s: t - S.started_ts,
    has_qr: !!S.qr, paired: !!S.me, outbound: ledgerSummary(), pacing: pacer.stats(),
    inbound: inboundSummary(INBOUND, INBOUND_COUNTERS, t),     // pending / oldest / dropped-with-reason: a stuck or lost inbound is VISIBLE
  };
}

const json = (res, code, obj) => { res.writeHead(code, { "content-type": "application/json" }); res.end(JSON.stringify(obj)); };
const eq = (a, b) => a && b && a.length === b.length && Buffer.from(a).equals(Buffer.from(b));

const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, "http://x");
  const admin = eq(u.searchParams.get("token") || "", ADMIN_TOKEN);
  if (u.pathname === "/healthz") return json(res, 200, { up: true });
  if (u.pathname === "/state") return admin ? json(res, 200, state()) : json(res, 401, { error: "unauthorized" });
  if (u.pathname === "/admin/qr") {
    if (!admin) return json(res, 401, { error: "unauthorized" });
    let body;
    if (S.qr) body = `<img src="${await QRCode.toDataURL(S.qr, { width: 360 })}"><p>Scan: WhatsApp &gt; Linked devices &gt; Link a device</p>`;
    else if (S.connection === "open") body = `<p><b>Connected</b> as ${S.me ? S.me.split(":")[0].split("@")[0].slice(-4).padStart(8, "*") : "?"}. Nothing to scan.</p>`;
    else body = `<p>State: ${S.connection}. Waiting for a QR... this page refreshes.</p>`;
    res.writeHead(200, { "content-type": "text/html", "cache-control": "no-store" });
    return res.end(`<!doctype html><meta name=viewport content="width=device-width"><meta http-equiv=refresh content=4><body style="font-family:sans-serif;text-align:center">${body}</body>`);
  }
  // Local control from the Python supervisor, which alone decides when the socket may open
  // (it holds the lease). Never reachable without the per-process token.
  if (u.pathname === "/_ctl/connect" && req.method === "POST") {
    if (!eq(req.headers["x-ctl"] || "", CTL_TOKEN)) return json(res, 401, { error: "unauthorized" });
    start().catch((e) => { connecting = false; S.connection = "close"; ev("start_error"); console.error(e); });
    return json(res, 200, { ok: true });
  }
  if (u.pathname === "/admin/reset" && req.method === "POST") {
    // Forget the login (after a logout, or to re-pair on a new SIM). Destructive, so explicit.
    if (!admin || u.searchParams.get("confirm") !== "yes") return json(res, 401, { error: "unauthorized_or_unconfirmed" });
    await kv.clear(); json(res, 200, { ok: true, note: "auth wiped; process exits and restarts unpaired" });
    return setTimeout(() => process.exit(0), 300);
  }
  if (u.pathname === "/send" && req.method === "POST") {
    const auth = (req.headers.authorization || "").replace(/^Bearer /, "");
    if (!eq(auth, SEND_TOKEN)) return json(res, 401, { error: "unauthorized" });
    let raw = ""; for await (const c of req) raw += c;
    let p; try { p = JSON.parse(raw); } catch { return json(res, 400, { error: "bad_json" }); }
    const r = await send(p); return json(res, r.code, r.body);
  }
  json(res, 404, { error: "not_found" });
});

if (!ADMIN_TOKEN || !SEND_TOKEN || !CTL_TOKEN) { console.error("BRIDGE_ADMIN_TOKEN, BRIDGE_SEND_TOKEN and CTL_TOKEN are required"); process.exit(2); }
// Listening is NOT connecting: the socket opens only when the supervisor says it holds the lease.
S.connection = "idle";
server.listen(PORT, "0.0.0.0", () => console.log("bridge listening", PORT));
// The background retrier for inbound messages that could not be delivered in-process (forward.mjs). unref'd: it must never keep a stopping process alive.
setInterval(() => { retryTick({ pending: INBOUND, store: inboundStore, post: postWebhook, now, counters: INBOUND_COUNTERS, log: inboundLog }).catch((e) => { ev("inbound_retry_error"); log.error(e); }); }, RETRY_TICK_S * 1000).unref();
for (const sig of ["SIGTERM", "SIGINT"]) process.on(sig, () => { stopping = true; try { sock?.end(); } catch {} setTimeout(() => process.exit(0), 1500); });
