import test from "node:test";
import assert from "node:assert/strict";

// WAVERSION_PATH lets the python wrapper point these tests at a deliberately broken copy (R26: a green run must be a suite that CAN fail).
const { resolveWaVersion, backoffSeconds, BACKOFF_CAP_S } = await import(process.env.WAVERSION_PATH || "./waversion.mjs");

const LIVE = [2, 3000, 1056658690];
const REPO = [2, 3000, 1043857760];
const live = (v = LIVE, isLatest = true) => async () => ({ version: v, isLatest });
const repo = (v = REPO) => async () => ({ version: v, isLatest: true });

test("uses WhatsApp Web's own revision, not the repo constant, when both answer", async () => {
  const r = await resolveWaVersion({ fetchLive: live(), fetchRepo: repo() });
  assert.deepEqual(r.version, LIVE);
  assert.equal(r.source, "wa_web");
});

test("falls back to the repo constant when the live lookup reports it is not the latest", async () => {
  const r = await resolveWaVersion({ fetchLive: live(REPO, false), fetchRepo: repo() });
  assert.deepEqual(r.version, REPO);
  assert.equal(r.source, "baileys_repo");
  assert.ok(r.error, "the reason the live lookup was not used is recorded");
});

test("falls back when the live lookup throws (a blocked sw.js must not stop the bridge starting)", async () => {
  const r = await resolveWaVersion({ fetchLive: async () => { throw new Error("400 Bad Request"); }, fetchRepo: repo() });
  assert.equal(r.source, "baileys_repo");
  assert.match(r.error, /400/);
});

test("a hung live lookup is bounded by the timeout", async () => {
  const t0 = Date.now();
  const r = await resolveWaVersion({ fetchLive: () => new Promise(() => {}), fetchRepo: repo(), timeoutMs: 50 });
  assert.equal(r.source, "baileys_repo");
  assert.ok(Date.now() - t0 < 1500, "must not wait for the hung lookup");
});

test("malformed live versions are rejected", async () => {
  for (const bad of [undefined, null, [2, 3000], [2, 3000, "x"], [2, 3000, 0], [2, 3000, 1.5], "2.3000.1", []]) {
    const r = await resolveWaVersion({ fetchLive: async () => ({ version: bad, isLatest: true }), fetchRepo: repo() });   // NOT live(bad): an undefined argument would trigger live()'s default
    assert.equal(r.source, "baileys_repo", `accepted ${JSON.stringify(bad)}`);
  }
});

test("when both lookups fail the library default is used (version undefined), never a throw", async () => {
  const boom = async () => { throw new Error("offline"); };
  const r = await resolveWaVersion({ fetchLive: boom, fetchRepo: boom });
  assert.equal(r.version, undefined);
  assert.equal(r.source, "library_default");
});

test("backoff: the first reconnects are quick, then it doubles", () => {
  const z = () => 0;
  assert.deepEqual([0, 1, 2, 3, 4, 5].map((a) => backoffSeconds(a, 405, z)), [2, 4, 8, 16, 32, 64]);
});

test("backoff: reaches ONE HOUR and never exceeds it (the 2026-12-01 bridge retried every 120 s for 8 h)", () => {
  const z = () => 0;
  assert.ok(backoffSeconds(6, 405, z) > 120, "past the old 120 s cap");
  assert.equal(backoffSeconds(40, 405, z), BACKOFF_CAP_S);
  assert.equal(backoffSeconds(1e9, 405, z), BACKOFF_CAP_S);
  assert.equal(BACKOFF_CAP_S, 3600);
  assert.ok(backoffSeconds(40, 405, () => 0.999) <= BACKOFF_CAP_S + 2, "jitter is small");
});

test("backoff: 440 (another socket took the session) waits longer from the start; negative or odd attempts do not break it", () => {
  const z = () => 0;
  assert.equal(backoffSeconds(0, 440, z), 60);
  assert.equal(backoffSeconds(-5, 405, z), 2);
  assert.equal(backoffSeconds(undefined, 405, z), 2);
  assert.equal(backoffSeconds(10, 440, z), BACKOFF_CAP_S);
});
