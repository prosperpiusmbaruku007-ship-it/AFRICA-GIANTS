// Inbound FORWARDING for the bridge: WhatsApp message -> our webhook, with RETRY and a DURABLE RECORD (founder, 2026-12-02).
//
// WHY THIS EXISTS. Live 2026-12-02 17:33 EAT: a participant's "ndiyo" got no reply at all. The bridge log held ONE line, `fetch failed: Connect Timeout Error ... chike-whatsapp-webhook ... timeout: 10000ms`.
// server.mjs forwarded each inbound message with a SINGLE fetch and, on any failure, only incremented a counter. WhatsApp had already delivered the message to the bridge, so nothing ever re-sent it:
// the participant's message was silently lost, and nothing recorded that it ever existed. The handler, FUTA and the model were never involved.
//
// THE INVARIANT (founder): every inbound message ends in EXACTLY ONE outcome -- delivered to the webhook, or held as a PENDING record that is retried, or a deliberate drop that is LOGGED and COUNTED
// with a reason. Never silence. This module is the only place that decides it, with every I/O dependency injected, so it is tested like the pacer (node tests, each limb planted).
//
// PRIVACY: the participant's TEXT is held in this process's MEMORY only. The durable record is METADATA ONLY (id, time, attempts, reason): no text, no sender. FUTA promises deletion of everything a
// participant sent, and FUTA deletes store by store; a store holding message text would have to join that machinery. The price is stated, not hidden: a message that is still pending at the instant
// the bridge process restarts is lost, and that is COUNTED and LOGGED (`lost_on_restart`), never silent (recoverOrphans). The stronger design (durable text + a FUTA store) is the founder's decision.
//
// Safe to retry because the webhook de-duplicates by WhatsApp message id (handler_core / modal_whatsapp): a retry of a message that was in fact processed is a no-op, never a second answer.

export const DELAYS_MS = [0, 1500, 4000, 10000, 25000];    // 5 attempts in the first ~40 s: a webhook container that is cold needs one or two of these
export const RETRY_TICK_S = 30;                            // the background retrier's tick
export const RETRY_CAP_S = 300;                            // spacing between background attempts grows to this
export const INBOUND_TTL_S = 86400;                        // a message is retried for 24 h, then dropped deliberately and loudly
const FINAL_OK = new Set(["ok", "ignored", "duplicate"]);  // webhook statuses that mean "it has this message and has dealt with it"

// result = { error } (network, timeout, abort) | { http, json }  ->  { action: "done" | "retry" | "drop", reason }
export function classifyResult(r) {
  if (!r || typeof r !== "object") return { action: "retry", reason: "no_result" };
  if (r.error) return { action: "retry", reason: "network:" + String(r.error).slice(0, 80) };
  const code = r.http;
  if (!Number.isInteger(code)) return { action: "retry", reason: "no_http_status" };
  if (code >= 200 && code < 300) {
    const st = r.json && typeof r.json === "object" ? r.json.status : undefined;
    if (typeof st === "string" && FINAL_OK.has(st)) return { action: "done", reason: "webhook_" + st };
    // 200 with {"status":"error"} (the handler failed AFTER accepting), {"status":"unauthorized"} (a token problem an operator can fix), or a body we cannot read: keep the message and retry.
    return { action: "retry", reason: "webhook_status_" + (typeof st === "string" ? st.slice(0, 30) : "unreadable") };
  }
  if (code === 408 || code === 425 || code === 429 || code >= 500) return { action: "retry", reason: "http_" + code };
  if (code >= 300 && code < 400) return { action: "retry", reason: "http_" + code };
  return { action: "drop", reason: "http_" + code };         // another 4xx: retrying the same body cannot succeed
}

export async function deliver({ attempt, sleep, delays = DELAYS_MS }) {
  let last = "no_attempt", n = 0;
  for (const d of delays) {
    if (d > 0) await sleep(d);
    n++;
    let res;
    try { res = await attempt(n); } catch (e) { res = { error: (e && e.message) || String(e) }; }
    const c = classifyResult(res);
    last = c.reason;
    if (c.action === "done") return { outcome: "delivered", attempts: n, reason: c.reason };
    if (c.action === "drop") return { outcome: "dropped", attempts: n, reason: c.reason };
  }
  return { outcome: "pending", attempts: n, reason: last };
}

export function nextAttemptDelayS(attemptsSoFar) {
  const k = Math.max(0, attemptsSoFar - DELAYS_MS.length);
  return Math.min(RETRY_CAP_S, RETRY_TICK_S * 2 ** k);
}

// What may be written to the durable store: everything EXCEPT the body.
export function meta(row) { return { kind: "inbound", ts: row.ts, attempts: row.attempts, status: row.status, next_ts: row.next_ts, reason: row.reason }; }

export function newCounters() { return { received: 0, delivered: 0, retried_ok: 0, persist_failed: 0, dropped: {} }; }
function countDrop(counters, reason) { counters.dropped[reason] = (counters.dropped[reason] || 0) + 1; }

// One inbound message. deps: { store:{put,del}, post(body)->result, sleep(ms), now()->s, counters, pending:Map, active:Set, log(line), delays? }
export async function handleInbound({ id, body, store, post, sleep, now, counters, pending, active, log, delays = DELAYS_MS }) {
  counters.received++;
  const key = "in:" + id;
  if (active) active.add(key);
  try {
    return await handleOne({ key, id, body, store, post, sleep, now, counters, pending, log, delays });
  } finally { if (active) active.delete(key); }
}

async function handleOne({ key, id, body, store, post, sleep, now, counters, pending, log, delays }) {
  const row = { kind: "inbound", ts: now(), body, attempts: 0, status: "forwarding", next_ts: 0, reason: null };
  // 1. DURABLE FIRST (metadata only). A store failure must not stop delivery, but it is COUNTED (a missing record is itself a signal).
  try { await store.put(key, meta(row)); } catch (e) { counters.persist_failed++; log(`[inbound] record not persisted (${(e && e.message) || e})`); }
  // 2. deliver, with retry.
  const r = await deliver({ attempt: () => post(body), sleep, delays });
  row.attempts += r.attempts; row.reason = r.reason;
  if (r.outcome === "delivered") {
    counters.delivered++;
    try { await store.del(key); } catch { /* the record is harmless: a re-send is a no-op at the webhook (dedupe) */ }
    return r;
  }
  if (r.outcome === "dropped") {
    countDrop(counters, r.reason);
    log(`[inbound] DELIBERATE DROP id=${id} reason=${r.reason} attempts=${r.attempts}`);
    try { await store.del(key); } catch { /* counted and logged above */ }
    return r;
  }
  // 3. still failing after the in-process attempts: HOLD it (text in memory, metadata durable) and let the retrier carry it.
  row.status = "pending"; row.next_ts = now() + nextAttemptDelayS(row.attempts);
  pending.set(key, row);
  try { await store.put(key, meta(row)); } catch (e) { counters.persist_failed++; log(`[inbound] pending record not persisted (${(e && e.message) || e})`); }
  log(`[inbound] PENDING id=${id} attempts=${row.attempts} reason=${r.reason}: the retrier will keep trying for ${INBOUND_TTL_S / 3600} h`);
  return r;
}

// Which pending rows to retry now, and which have outlived the TTL. PURE.
export function planRetries(pending, nowS, ttl = INBOUND_TTL_S) {
  const due = [], expired = [];
  for (const [key, row] of pending) {
    if (nowS - row.ts > ttl) { expired.push(key); continue; }
    if (!row.inflight && row.next_ts <= nowS) due.push(key);
  }
  return { due, expired };
}

// One tick of the background retrier. Every row ends the tick delivered, still pending (with a later next_ts), or expired and counted.
export async function retryTick({ pending, store, post, now, counters, log }) {
  const { due, expired } = planRetries(pending, now());
  for (const key of expired) {
    const row = pending.get(key);
    countDrop(counters, "expired_after_" + INBOUND_TTL_S / 3600 + "h");
    log(`[inbound] DELIBERATE DROP id=${key.slice(3)} reason=expired attempts=${row ? row.attempts : "?"}: undelivered for ${INBOUND_TTL_S / 3600} h`);
    pending.delete(key);
    try { await store.del(key); } catch { /* counted and logged above */ }
  }
  for (const key of due) {
    const row = pending.get(key);
    if (!row) continue;
    row.inflight = true;
    try {
      const r = await deliver({ attempt: () => post(row.body), sleep: async () => {}, delays: [0] });
      row.attempts += r.attempts; row.reason = r.reason;
      if (r.outcome === "delivered") { counters.delivered++; counters.retried_ok++; pending.delete(key); try { await store.del(key); } catch { /* harmless */ } log(`[inbound] delivered on retry id=${key.slice(3)} after ${row.attempts} attempts`); continue; }
      if (r.outcome === "dropped") { countDrop(counters, r.reason); log(`[inbound] DELIBERATE DROP id=${key.slice(3)} reason=${r.reason}`); pending.delete(key); try { await store.del(key); } catch { /* counted */ } continue; }
      row.next_ts = now() + nextAttemptDelayS(row.attempts);
      try { await store.put(key, meta(row)); } catch { counters.persist_failed++; }
    } finally { row.inflight = false; }
  }
  return { retried: due.length, expired: expired.length, still_pending: pending.size };
}

export function inboundSummary(pending, counters, nowS) {
  let oldest = 0;
  for (const row of pending.values()) oldest = Math.max(oldest, nowS - row.ts);
  return { received: counters.received, delivered: counters.delivered, retried_ok: counters.retried_ok, pending: pending.size, oldest_pending_s: oldest,
           persist_failed: counters.persist_failed, dropped: { ...counters.dropped }, dropped_total: Object.values(counters.dropped).reduce((a, b) => a + b, 0) };
}

// At process start: durable records that no live process is carrying are messages whose text died with the previous process. ACCOUNT for each (log, count, remove): never silence.
// `stored` = { "in:<id>": metadata, ... }; `pending` and `active` are THIS process's own (a reconnect re-runs start() but must not touch them).
export async function recoverOrphans({ stored, pending, active, store, counters, log }) {
  let n = 0;
  for (const key of Object.keys(stored || {})) {
    if (!key.startsWith("in:") || pending.has(key) || (active && active.has(key))) continue;
    n++;
    countDrop(counters, "lost_on_restart");
    log(`[inbound] DELIBERATE DROP id=${key.slice(3)} reason=lost_on_restart: the bridge restarted while this message was still undelivered; its text was memory-only (privacy) and is gone`);
    try { await store.del(key); } catch { /* counted and logged above */ }
  }
  return n;
}
