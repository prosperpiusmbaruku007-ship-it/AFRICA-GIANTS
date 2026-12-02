import test from "node:test";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import path from "node:path";

// FORWARD_PATH lets tests/test_bridge_forward.py run THIS file against a deliberately broken copy (a plant): every test below must be able to fail.
const mod = await import(process.env.FORWARD_PATH ? pathToFileURL(path.resolve(process.env.FORWARD_PATH)).href : "./forward.mjs");
const { classifyResult, deliver, handleInbound, retryTick, planRetries, nextAttemptDelayS, newCounters, inboundSummary, recoverOrphans, DELAYS_MS, INBOUND_TTL_S } = mod;

const CONNECT_TIMEOUT = { error: "fetch failed: Connect Timeout Error (attempted address: x:443, timeout: 10000ms)" };   // the 2026-12-02 17:33 EAT failure
const OK = { http: 200, json: { status: "ok" } };

// ---- classification ----
test("a network error or timeout is RETRIED, never final", () => {
  assert.equal(classifyResult(CONNECT_TIMEOUT).action, "retry");
  assert.equal(classifyResult({ error: "aborted" }).action, "retry");
});
test("only a webhook that says it HAS the message is final", () => {
  for (const st of ["ok", "ignored", "duplicate"]) assert.equal(classifyResult({ http: 200, json: { status: st } }).action, "done");
});
test("a 200 that is not a final status is kept and retried (error, unauthorized, unreadable, missing)", () => {
  for (const j of [{ status: "error" }, { status: "unauthorized" }, { status: 5 }, {}, null, "html"]) assert.equal(classifyResult({ http: 200, json: j }).action, "retry", JSON.stringify(j));
});
test("server-side and rate-limit statuses are retried", () => {
  for (const c of [408, 425, 429, 500, 502, 503, 504, 599]) assert.equal(classifyResult({ http: c, json: null }).action, "retry", String(c));
  assert.equal(classifyResult({ http: 302, json: null }).action, "retry");
});
test("another client error is a deliberate drop WITH a reason", () => {
  for (const c of [400, 401, 403, 404, 413]) { const r = classifyResult({ http: c }); assert.equal(r.action, "drop"); assert.equal(r.reason, "http_" + c); }
});
test("garbage results are retried, never dropped or accepted", () => {
  for (const r of [undefined, null, 5, "x", {}, { http: "200" }, { http: 1.5 }]) assert.equal(classifyResult(r).action, "retry");
});

// ---- deliver ----
const seq = (results) => { let i = 0; return async () => { const r = results[Math.min(i, results.length - 1)]; i++; if (r instanceof Error) throw r; return r; }; };
const noSleep = () => { const slept = []; return { slept, sleep: async (ms) => { slept.push(ms); } }; };

test("first-try success: one attempt, no sleep", async () => {
  const { slept, sleep } = noSleep();
  assert.deepEqual(await deliver({ attempt: seq([OK]), sleep }), { outcome: "delivered", attempts: 1, reason: "webhook_ok" });
  assert.deepEqual(slept, []);
});
test("THE 2026-12-02 FAILURE: a connect timeout, then the webhook is up -> delivered on a retry, after the backoff", async () => {
  const { slept, sleep } = noSleep();
  const r = await deliver({ attempt: seq([CONNECT_TIMEOUT, OK]), sleep });
  assert.equal(r.outcome, "delivered"); assert.equal(r.attempts, 2); assert.deepEqual(slept, [DELAYS_MS[1]]);
});
test("a thrown attempt is treated as a network failure, not a crash", async () => {
  const { sleep } = noSleep();
  assert.equal((await deliver({ attempt: seq([new Error("boom"), OK]), sleep })).outcome, "delivered");
});
test("an endlessly failing webhook ends PENDING after every scheduled attempt, with the last reason (never lost)", async () => {
  const { slept, sleep } = noSleep();
  const r = await deliver({ attempt: seq([CONNECT_TIMEOUT]), sleep });
  assert.equal(r.outcome, "pending"); assert.equal(r.attempts, DELAYS_MS.length); assert.match(r.reason, /^network:/);
  assert.deepEqual(slept, DELAYS_MS.slice(1));
});
test("a non-retryable status stops at once and is a drop with its reason", async () => {
  const { slept, sleep } = noSleep();
  const r = await deliver({ attempt: seq([{ http: 400 }, OK]), sleep });
  assert.deepEqual(r, { outcome: "dropped", attempts: 1, reason: "http_400" }); assert.deepEqual(slept, []);
});

// ---- handleInbound: the whole invariant, with fake I/O ----
function world(results, over = {}) {
  const stored = new Map(), pending = new Map(), active = new Set(), logs = [], counters = newCounters(); let t = 1000;
  const store = { put: async (k, v) => { if (over.storeDown) throw new Error("kv down"); stored.set(k, JSON.parse(JSON.stringify(v))); }, del: async (k) => { if (over.storeDown) throw new Error("kv down"); stored.delete(k); } };
  const calls = []; const next = seq(results);
  const post = async (b) => { calls.push(b); return next(); };
  return { stored, pending, active, logs, counters, store, post, calls, now: () => t, tick: (s) => { t += s; }, log: (l) => logs.push(l), sleep: async () => {} };
}
const BODY = { text: "ndiyo", remoteJid: "255700000001@s.whatsapp.net" };
const run = (w, id = "M1") => handleInbound({ id, body: BODY, store: w.store, post: w.post, sleep: w.sleep, now: w.now, counters: w.counters, pending: w.pending, active: w.active, log: w.log });

test("a delivered message leaves NO record behind and is counted once", async () => {
  const w = world([OK]); const r = await run(w);
  assert.equal(r.outcome, "delivered"); assert.equal(w.stored.size, 0); assert.equal(w.pending.size, 0); assert.equal(w.counters.delivered, 1);
});
test("the record is written BEFORE the first attempt (a crash mid-retry must leave a trace)", async () => {
  const w = world([OK]); const order = [];
  const store = { put: async () => { order.push("put"); }, del: async () => { order.push("del"); } };
  const post = async () => { order.push("post"); return OK; };
  await handleInbound({ id: "M2", body: {}, store, post, sleep: w.sleep, now: w.now, counters: w.counters, pending: w.pending, active: w.active, log: w.log });
  assert.deepEqual(order, ["put", "post", "del"]);
});
test("a message that keeps failing is HELD (memory + durable metadata) and says so in the log", async () => {
  const w = world([CONNECT_TIMEOUT]); const r = await run(w);
  assert.equal(r.outcome, "pending"); assert.equal(w.pending.size, 1); assert.equal(w.stored.get("in:M1").status, "pending");
  assert.ok(w.logs.some((l) => l.includes("PENDING") && l.includes("M1")));
  assert.equal(w.counters.delivered, 0);
});
test("a deliberate drop is LOGGED with its reason and COUNTED, and leaves no record", async () => {
  const w = world([{ http: 404 }]); const r = await run(w);
  assert.equal(r.outcome, "dropped"); assert.equal(w.counters.dropped.http_404, 1); assert.equal(w.stored.size, 0);
  assert.ok(w.logs.some((l) => l.includes("DELIBERATE DROP") && l.includes("http_404")));
});
test("a store outage does NOT stop delivery, and is counted", async () => {
  const w = world([OK], { storeDown: true }); const r = await run(w);
  assert.equal(r.outcome, "delivered"); assert.ok(w.counters.persist_failed >= 1);
});
test("EVERY message ends in exactly one outcome (delivered | pending | dropped), whatever the webhook does", async () => {
  const scripts = [[OK], [CONNECT_TIMEOUT], [CONNECT_TIMEOUT, OK], [{ http: 503 }, { http: 503 }, OK], [{ http: 400 }], [{ http: 200, json: { status: "error" } }], [new Error("x")], [{ http: 200, json: { status: "duplicate" } }]];
  for (const s of scripts) {
    const w = world(s); const r = await run(w);
    assert.ok(["delivered", "pending", "dropped"].includes(r.outcome), JSON.stringify(s));
    const held = w.pending.has("in:M1"), dropped = Object.keys(w.counters.dropped).length > 0, delivered = w.counters.delivered === 1;
    assert.equal([held, dropped, delivered].filter(Boolean).length, 1, "exactly one of held / dropped-and-counted / delivered: " + JSON.stringify(s));
  }
});

// ---- the retrier ----
test("a pending message is delivered by the retrier once the webhook is back, and its record is removed", async () => {
  const w = world([CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, OK]);
  await run(w); assert.equal(w.pending.size, 1);
  w.tick(3600);
  const s = await retryTick({ pending: w.pending, store: w.store, post: w.post, now: w.now, counters: w.counters, log: w.log });
  assert.equal(s.retried, 1); assert.equal(w.pending.size, 0); assert.equal(w.stored.size, 0); assert.equal(w.counters.retried_ok, 1); assert.equal(w.counters.delivered, 1);
});
test("the retrier re-sends the ORIGINAL body (the text only the memory holds)", async () => {
  const w = world([CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, CONNECT_TIMEOUT, OK]);
  await run(w); w.tick(3600);
  await retryTick({ pending: w.pending, store: w.store, post: w.post, now: w.now, counters: w.counters, log: w.log });
  assert.deepEqual(w.calls[w.calls.length - 1], BODY);
});
test("a still-failing retry stays pending with a LATER next attempt (backoff), never dropped early", async () => {
  const w = world([CONNECT_TIMEOUT]); await run(w);
  const first = [...w.pending.values()][0].next_ts; w.tick(3600);
  await retryTick({ pending: w.pending, store: w.store, post: w.post, now: w.now, counters: w.counters, log: w.log });
  assert.equal(w.pending.size, 1); assert.ok([...w.pending.values()][0].next_ts > first); assert.equal(Object.keys(w.counters.dropped).length, 0);
});
test("a row that is not due yet is NOT retried, and an in-flight row is not retried twice", () => {
  const p = new Map([["in:a", { ts: 1000, next_ts: 5000 }], ["in:b", { ts: 1000, next_ts: 0, inflight: true }], ["in:c", { ts: 1000, next_ts: 0 }]]);
  assert.deepEqual(planRetries(p, 2000), { due: ["in:c"], expired: [] });
});
test("after the TTL the message is dropped DELIBERATELY: logged, counted with the reason, record removed", async () => {
  const w = world([CONNECT_TIMEOUT]); await run(w); w.tick(INBOUND_TTL_S + 10);
  await retryTick({ pending: w.pending, store: w.store, post: w.post, now: w.now, counters: w.counters, log: w.log });
  assert.equal(w.pending.size, 0); assert.equal(w.stored.size, 0); assert.equal(w.counters.dropped["expired_after_24h"], 1);
  assert.ok(w.logs.some((l) => l.includes("DELIBERATE DROP") && l.includes("expired")));
});
test("a row just under the TTL is still retried", () => {
  const p = new Map([["in:z", { ts: 0, next_ts: 0 }]]);
  assert.deepEqual(planRetries(p, INBOUND_TTL_S - 1), { due: ["in:z"], expired: [] });
});
test("backoff grows and is capped", () => {
  const a = nextAttemptDelayS(DELAYS_MS.length), b = nextAttemptDelayS(DELAYS_MS.length + 3), c = nextAttemptDelayS(DELAYS_MS.length + 40);
  assert.ok(a < b && b <= c && c === 300);
});
test("the /state summary reports pending, oldest and drops, so a stuck inbound is VISIBLE", async () => {
  const w = world([CONNECT_TIMEOUT]); await run(w); w.tick(120);
  const s = inboundSummary(w.pending, w.counters, w.now());
  assert.equal(s.pending, 1); assert.ok(s.oldest_pending_s >= 120); assert.equal(s.received, 1); assert.equal(s.dropped_total, 0);
});

// ---- privacy and restart ----
test("PRIVACY: neither the text nor the sender ever reaches the durable store (delivered, pending, retried or dropped)", async () => {
  for (const results of [[OK], [CONNECT_TIMEOUT], [{ http: 400 }]]) {
    const w = world(results); const everWritten = [];
    const store = { put: async (k, v) => { everWritten.push(JSON.stringify(v)); w.stored.set(k, v); }, del: async (k) => { w.stored.delete(k); } };
    await handleInbound({ id: "P1", body: BODY, store, post: w.post, sleep: w.sleep, now: w.now, counters: w.counters, pending: w.pending, active: w.active, log: w.log });
    if (w.pending.size) { w.tick(3600); await retryTick({ pending: w.pending, store, post: w.post, now: w.now, counters: w.counters, log: w.log }); }
    assert.ok(everWritten.length >= 1);
    for (const j of everWritten) { assert.ok(!j.includes("ndiyo"), "message text in the store: " + j); assert.ok(!j.includes("2557"), "sender in the store: " + j); assert.ok(!j.includes("body"), "a body field in the store: " + j); }
  }
});
test("the in-memory pending row DOES carry the body (it is what the retry sends)", async () => {
  const w = world([CONNECT_TIMEOUT]); await run(w);
  assert.equal([...w.pending.values()][0].body.text, "ndiyo");
});
test("RESTART: a durable record no live process carries is ACCOUNTED (logged, counted lost_on_restart, removed), never silent", async () => {
  const w = world([OK]); const stored = { "in:OLD1": { ts: 1, attempts: 5, status: "pending" }, "in:OLD2": { ts: 2, attempts: 1, status: "forwarding" }, "7:notinbound": { ts: 3 } };
  for (const k of Object.keys(stored)) w.stored.set(k, stored[k]);
  const n = await recoverOrphans({ stored, pending: w.pending, active: w.active, store: w.store, counters: w.counters, log: w.log });
  assert.equal(n, 2); assert.equal(w.counters.dropped.lost_on_restart, 2);
  assert.ok(!w.stored.has("in:OLD1") && !w.stored.has("in:OLD2")); assert.ok(w.stored.has("7:notinbound"), "an OUTBOUND ledger row must be left alone");
  assert.equal(w.logs.filter((l) => l.includes("lost_on_restart")).length, 2);
});
test("a record this process is carrying (pending or in-flight) is NOT an orphan (a reconnect must not touch live messages)", async () => {
  const w = world([CONNECT_TIMEOUT]); await run(w, "LIVE1");
  w.active.add("in:LIVE2");
  const stored = { "in:LIVE1": { ts: 1 }, "in:LIVE2": { ts: 1 } };
  assert.equal(await recoverOrphans({ stored, pending: w.pending, active: w.active, store: w.store, counters: w.counters, log: w.log }), 0);
  assert.equal(Object.keys(w.counters.dropped).length, 0);
});
test("the in-flight marker is set during forwarding and cleared afterwards", async () => {
  const w = world([OK]); let during = null;
  const post = async () => { during = w.active.has("in:A1"); return OK; };
  await handleInbound({ id: "A1", body: {}, store: w.store, post, sleep: w.sleep, now: w.now, counters: w.counters, pending: w.pending, active: w.active, log: w.log });
  assert.equal(during, true); assert.equal(w.active.size, 0);
});
test("the in-flight marker is cleared even when the store blows up mid-way", async () => {
  const w = world([OK]);
  const store = { put: async () => { throw new Error("kv down"); }, del: async () => { throw new Error("kv down"); } };
  await handleInbound({ id: "A2", body: {}, store, post: async () => OK, sleep: w.sleep, now: w.now, counters: w.counters, pending: w.pending, active: w.active, log: w.log });
  assert.equal(w.active.size, 0);
});
