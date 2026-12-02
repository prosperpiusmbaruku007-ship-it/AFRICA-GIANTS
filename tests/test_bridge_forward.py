# -*- coding: utf-8 -*-
"""Bridge inbound FORWARDING: retry, durable record, no silent loss (founder, 2026-12-02).

Live 2026-12-02 17:33 EAT: "ndiyo" got no reply. The bridge forwarded each inbound message with ONE fetch; one connect timeout (10 s, a cold webhook) lost it, and nothing recorded that it ever existed.
The node tests in chike-whatsapp/bridge/forward.test.mjs run here and EACH LIMB IS PLANTED (R26): a deliberately broken copy of forward.mjs must make them FAIL. Plus the wiring (what server.mjs actually
calls), the cross-language contract (the statuses the webhook can return vs what the bridge treats as final), and the image check (the new module must ship, or server.mjs crashes at import and the
WhatsApp front door goes down)."""
import os
import re
import shutil
import subprocess

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BRIDGE = os.path.join(_ROOT, "chike-whatsapp", "bridge")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

_SRC = open(os.path.join(_BRIDGE, "forward.mjs"), encoding="utf-8").read().replace("\r\n", "\n")
_SERVER = open(os.path.join(_BRIDGE, "server.mjs"), encoding="utf-8").read().replace("\r\n", "\n")
_MW = open(os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


def _node_tests(forward_path=None):
    env = dict(os.environ)
    if forward_path:
        env["FORWARD_PATH"] = forward_path
    return subprocess.run([NODE, "--test", "forward.test.mjs"], cwd=_BRIDGE, env=env, capture_output=True, text=True, timeout=180)


def test_node_forward_tests_pass():
    r = _node_tests()
    assert r.returncode == 0, r.stdout[-1800:] + r.stderr[-500:]


_MUTANTS = {
    "no_retry_at_all": ("export const DELAYS_MS = [0, 1500, 4000, 10000, 25000];", "export const DELAYS_MS = [0];"),
    "a_network_error_is_final": ('if (r.error) return { action: "retry", reason: "network:"', 'if (r.error) return { action: "done", reason: "network:"'),
    "any_200_counts_as_delivered": ('if (typeof st === "string" && FINAL_OK.has(st)) return { action: "done", reason: "webhook_" + st };', 'return { action: "done", reason: "webhook_any" };'),
    "other_4xx_is_retried_forever": ('return { action: "drop", reason: "http_" + code };', 'return { action: "retry", reason: "http_" + code };'),
    "5xx_is_dropped": ("if (code === 408 || code === 425 || code === 429 || code >= 500) return { action: \"retry\"", "if (code === 408 || code === 425 || code === 429) return { action: \"retry\""),
    "no_record_before_the_first_attempt": ("  try { await store.put(key, meta(row)); } catch (e) { counters.persist_failed++; log(`[inbound] record not persisted (${(e && e.message) || e})`); }\n", ""),
    "the_body_is_written_to_the_store": ("  try { await store.put(key, meta(row)); } catch (e) { counters.persist_failed++; log(`[inbound] record not persisted", "  try { await store.put(key, { ...row }); } catch (e) { counters.persist_failed++; log(`[inbound] record not persisted"),
    "the_pending_record_keeps_the_body": ("  try { await store.put(key, meta(row)); } catch (e) { counters.persist_failed++; log(`[inbound] pending record not persisted", "  try { await store.put(key, { ...row }); } catch (e) { counters.persist_failed++; log(`[inbound] pending record not persisted"),
    "a_failing_message_is_not_held": ("  pending.set(key, row);\n", ""),
    "a_drop_is_not_counted": ("    countDrop(counters, r.reason);\n    log(`[inbound] DELIBERATE DROP id=${id}", "    log(`[inbound] DELIBERATE DROP id=${id}"),
    "a_drop_is_not_logged": ("    log(`[inbound] DELIBERATE DROP id=${id} reason=${r.reason} attempts=${r.attempts}`);\n", ""),
    "a_delivered_record_is_left_behind": ("    try { await store.del(key); } catch { /* the record is harmless", "    try { } catch { /* the record is harmless"),
    "the_ttl_is_ignored": ("if (nowS - row.ts > ttl) { expired.push(key); continue; }", "if (false) { expired.push(key); continue; }"),
    "an_expiry_is_not_counted": ('    countDrop(counters, "expired_after_" + INBOUND_TTL_S / 3600 + "h");\n', ""),
    "an_inflight_row_is_retried_twice": ("if (!row.inflight && row.next_ts <= nowS) due.push(key);", "if (row.next_ts <= nowS) due.push(key);"),
    "no_backoff": ("return Math.min(RETRY_CAP_S, RETRY_TICK_S * 2 ** k);", "return RETRY_TICK_S;"),
    "the_retry_resends_nothing": ("deliver({ attempt: () => post(row.body), sleep: async () => {}, delays: [0] })", "deliver({ attempt: () => post({}), sleep: async () => {}, delays: [0] })"),
    "the_summary_hides_pending": ("pending: pending.size, oldest_pending_s: oldest,", "pending: 0, oldest_pending_s: oldest,"),
    "an_orphan_is_not_counted": ('    countDrop(counters, "lost_on_restart");\n', ""),
    "a_live_message_is_treated_as_an_orphan": ('if (!key.startsWith("in:") || pending.has(key) || (active && active.has(key))) continue;', 'if (!key.startsWith("in:")) continue;'),
    "an_outbound_row_is_treated_as_an_orphan": ('if (!key.startsWith("in:") || pending.has(key) || (active && active.has(key))) continue;', 'if (pending.has(key) || (active && active.has(key))) continue;'),
    "the_inflight_marker_is_never_cleared": ("  } finally { if (active) active.delete(key); }", "  } finally { }"),
}


@pytest.mark.parametrize("name", sorted(_MUTANTS))
def test_PLANT_each_limb_can_fail(name, tmp_path):
    a, b = _MUTANTS[name]
    assert _SRC.count(a) == 1, f"the plant for {name} no longer matches the source ({_SRC.count(a)} matches): update it, do not delete it"
    broken = tmp_path / "forward_broken.mjs"
    broken.write_text(_SRC.replace(a, b), encoding="utf-8")
    r = _node_tests(str(broken))
    assert r.returncode != 0, f"the node tests PASSED against a broken copy ({name}): they cannot fail on this limb"


# -- wiring: what the deployed server actually calls ---------------------------------------------------------------------------------------------------

def test_the_server_forwards_through_forward_mjs_and_the_old_single_fetch_is_gone():
    assert 'from "./forward.mjs"' in _SERVER and "handleInbound(" in _SERVER and "retryTick(" in _SERVER and "recoverOrphans(" in _SERVER
    assert _SERVER.count("fetch(WEBHOOK_URL") == 1, "the webhook must be called from ONE place (postWebhook), which handleInbound drives"
    start = _SERVER.index("async function postWebhook")
    assert _SERVER.index("fetch(WEBHOOK_URL") > start and _SERVER.index("fetch(WEBHOOK_URL") < start + 400
    assert 'catch (e) { ev("webhook_error"); log.error(e); }\n    }' not in _SERVER, "the count-and-forget catch that lost the message is still in the upsert loop"


def test_messages_from_one_sender_are_forwarded_in_order():
    assert "INBOUND_CHAINS" in _SERVER and "prev.then(" in _SERVER


def test_the_retrier_runs_on_a_timer_and_cannot_keep_a_stopping_process_alive():
    m = re.search(r"setInterval\(\(\) => \{ retryTick\(.*?RETRY_TICK_S \* 1000\)\.unref\(\);", _SERVER, re.S)
    assert m, "no unref'd setInterval driving retryTick"


def test_orphan_accounting_runs_once_per_process_not_on_every_reconnect():
    assert "inboundRecovered" in _SERVER and "if (!inboundRecovered)" in _SERVER and "inboundRecovered = true" in _SERVER


def test_inbound_records_are_kept_out_of_the_outbound_ledger_and_its_summary():
    assert 'id.startsWith("in:")' in _SERVER and "inStored[id] = row; continue;" in _SERVER


def test_state_reports_the_inbound_summary():
    assert "inbound: inboundSummary(INBOUND, INBOUND_COUNTERS, t)" in _SERVER


def test_the_post_has_a_timeout_and_reports_a_network_error_as_data_not_a_throw():
    seg = _SERVER[_SERVER.index("async function postWebhook"):_SERVER.index("async function postWebhook") + 900]
    assert "AbortSignal.timeout(" in seg and "return { error:" in seg and "return { http: r.status, json: j }" in seg


def test_the_store_calls_cannot_hang_forwarding():
    assert "capped(kv.ledgerPut(k, v), 3000)" in _SERVER and "capped(kv.ledgerDel(k), 3000)" in _SERVER


# -- image: the new module ships ---------------------------------------------------------------------------------------------------------------------

def test_the_bridge_image_ships_the_whole_directory_so_forward_mjs_is_in_it():
    mb = open(os.path.join(_BRIDGE, "modal_bridge.py"), encoding="utf-8").read()
    assert 'add_local_dir(_HERE, "/app"' in mb
    ignore = re.search(r'add_local_dir\(_HERE, "/app".*?ignore=\[(.*?)\]', mb, re.S).group(1)
    assert ".mjs" not in ignore and "forward" not in ignore, "an ignore pattern would drop forward.mjs from the image: server.mjs would crash at import"
    assert os.path.exists(os.path.join(_BRIDGE, "forward.mjs"))


# -- cross-language contract: what the webhook returns vs what the bridge treats as final ----------------------------------------------------------------

def _webhook_statuses():
    import ast
    tree = ast.parse(_MW)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "webhook")
    out = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict):
            for k, v in zip(n.value.keys, n.value.values):
                if isinstance(k, ast.Constant) and k.value == "status" and isinstance(v, ast.Constant):
                    out.add(v.value)
    return out


def test_every_status_the_webhook_can_return_is_classified_by_the_bridge_as_the_webhook_intends():
    statuses = _webhook_statuses()
    assert statuses == {"ok", "ignored", "duplicate", "unauthorized", "error"}, statuses
    final = set(re.search(r'const FINAL_OK = new Set\(\[(.*?)\]\)', _SRC).group(1).replace('"', "").replace(" ", "").split(","))
    assert final == {"ok", "ignored", "duplicate"}
    assert statuses - final == {"unauthorized", "error"}, "the two statuses that mean 'NOT handled' must be the ones the bridge retries"
