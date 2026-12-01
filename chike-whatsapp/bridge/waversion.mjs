// Which WhatsApp Web version the bridge advertises, and how long it waits between failed connects. Pure (every fetcher and the clock are injected) so the tests exercise it with no network.
//
// 2026-12-01 INCIDENT. The bridge connected as WA Web 2.3000.1043857760 (what `fetchLatestBaileysVersion()` returns: it reads a CONSTANT out of the Baileys repo's Defaults/index.ts, and reports
// `isLatest: true` regardless). WhatsApp Web itself was at 2.3000.1056658690. From 00:19 UTC every new connection was refused with close code 405 (client too old) and the bridge retried ~249 times in
// ~8 h, because the backoff was capped at 120 s. Upstream: WhiskeySockets/Baileys issue #2943 ("fetchLatestBaileysVersion() returns the repo constant with isLatest: true, which can be rejected by
// WhatsApp with 405"). rc14 (29 Jul 2026) is the newest release, so there was nothing to upgrade to: the fix is to ask WhatsApp Web itself (`fetchLatestWaWebVersion`, which reads web.whatsapp.com/sw.js).

const validVersion = (v) => Array.isArray(v) && v.length === 3 && v.every((n) => Number.isInteger(n) && n > 0);

function withTimeout(p, ms) {
  let t;
  const timer = new Promise((_, rej) => { t = setTimeout(() => rej(new Error(`timed out after ${ms} ms`)), ms); });
  return Promise.race([Promise.resolve(p), timer]).finally(() => clearTimeout(t));
}

/**
 * The version to connect with. Order: (1) WhatsApp Web's own current revision, only if the lookup says it is the latest and the value is well formed; (2) the Baileys repo constant (what the bridge
 * used before) when (1) fails or times out, so a blocked sw.js can never stop the bridge from starting. Never throws.
 * @returns {Promise<{version:number[], source:"wa_web"|"baileys_repo", error:string|null}>}
 */
export async function resolveWaVersion({ fetchLive, fetchRepo, timeoutMs = 8000 }) {
  let liveError = null;
  try {
    const r = await withTimeout(fetchLive(), timeoutMs);
    if (r && r.isLatest === true && validVersion(r.version)) return { version: r.version, source: "wa_web", error: null };
    liveError = (r && r.error && (r.error.message || String(r.error))) || "live lookup did not return a latest version";
  } catch (e) {
    liveError = e && e.message ? e.message : String(e);
  }
  try {
    const r = await withTimeout(fetchRepo(), timeoutMs);
    if (r && validVersion(r.version)) return { version: r.version, source: "baileys_repo", error: liveError };
  } catch (e) {
    liveError = `${liveError}; repo lookup: ${e && e.message ? e.message : e}`;
  }
  // Both lookups failed: let the library use its own bundled default (version undefined).
  return { version: undefined, source: "library_default", error: liveError };
}

export const BACKOFF_CAP_S = 3600;
export const BACKOFF_MAX_EXPONENT = 11;

/**
 * Seconds to wait before the next connect, after `attempts` consecutive failures without a successful open. Doubles from 2 s (60 s for 440, "another socket took the session") up to ONE HOUR, so a
 * rejection that reconnecting cannot fix (405) stops hammering WhatsApp, while a blip still reconnects within seconds (attempts resets to 0 on a successful open).
 */
export function backoffSeconds(attempts, code, rand = Math.random) {
  const base = code === 440 ? 60 : 2;
  return Math.min(BACKOFF_CAP_S, base * 2 ** Math.min(Math.max(0, attempts | 0), BACKOFF_MAX_EXPONENT)) + Math.floor(rand() * 3);
}
