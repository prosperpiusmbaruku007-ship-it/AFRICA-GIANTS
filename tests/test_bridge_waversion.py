# -*- coding: utf-8 -*-
"""Bridge WhatsApp Web version + reconnect backoff (2026-12-01 incident: close 405 for ~8 h, ~249 reconnects at <= 120 s, Baileys issue #2943). The node tests in chike-whatsapp/bridge/waversion.test.mjs are
run here and each limb is PLANTED (R26): a broken copy of waversion.mjs must make them FAIL. Plus the wiring check (R26, "what does production call"): server.mjs must connect with the RESOLVED version, not the
repo constant, and must reconnect through backoffSeconds, not a local formula."""
import os
import shutil
import subprocess

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BRIDGE = os.path.join(_ROOT, "chike-whatsapp", "bridge")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")


def _node_tests(path=None):
    env = dict(os.environ)
    if path:
        env["WAVERSION_PATH"] = "file:///" + path.replace("\\", "/")
    return subprocess.run([NODE, "--test", "waversion.test.mjs"], cwd=_BRIDGE, env=env, capture_output=True, text=True, timeout=120)


def test_node_waversion_tests_pass():
    r = _node_tests()
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]


_SRC = open(os.path.join(_BRIDGE, "waversion.mjs"), encoding="utf-8").read()
_MUTANTS = {
    "live_never_used":      ('if (r && r.isLatest === true && validVersion(r.version)) return { version: r.version, source: "wa_web", error: null };', "if (false) return { version: r.version, source: \"wa_web\", error: null };"),
    "not_latest_accepted":  ("r.isLatest === true && validVersion(r.version)", "validVersion(r.version)"),
    "version_not_validated": ("const validVersion = (v) => Array.isArray(v) && v.length === 3 && v.every((n) => Number.isInteger(n) && n > 0);", "const validVersion = (v) => !!v;"),
    "no_timeout":           ("return Promise.race([Promise.resolve(p), timer]).finally(() => clearTimeout(t));", "return Promise.resolve(p);"),
    "no_fallback":          ("if (r && validVersion(r.version)) return { version: r.version, source: \"baileys_repo\", error: liveError };", "if (false) return { version: r.version, source: \"baileys_repo\", error: liveError };"),
    "backoff_cap_120":      ("export const BACKOFF_CAP_S = 3600;", "export const BACKOFF_CAP_S = 120;"),
    "backoff_flat":         ("base * 2 ** Math.min(Math.max(0, attempts | 0), BACKOFF_MAX_EXPONENT)", "base"),
    "backoff_exponent_5":   ("export const BACKOFF_MAX_EXPONENT = 11;", "export const BACKOFF_MAX_EXPONENT = 5;"),
    "backoff_440_base":     ("const base = code === 440 ? 60 : 2;", "const base = 2;"),
}


@pytest.mark.parametrize("name", sorted(_MUTANTS))
def test_plant_each_limb_is_caught(name, tmp_path):
    old, new = _MUTANTS[name]
    assert _SRC.count(old) == 1, f"mutation target for {name} not found: the plant would be inert (R20)"
    p = tmp_path / "waversion_mutant.mjs"
    p.write_text(_SRC.replace(old, new), encoding="utf-8")
    r = _node_tests(str(p))
    assert r.returncode != 0, f"the node tests did NOT notice the '{name}' defect: that limb is not actually tested"


def _code(path):
    return "\n".join(ln for ln in open(path, encoding="utf-8").read().splitlines() if not ln.strip().startswith("//"))


def test_server_connects_with_the_resolved_version_and_backs_off_through_the_module():
    code = _code(os.path.join(_BRIDGE, "server.mjs"))
    assert 'from "./waversion.mjs"' in code and "resolveWaVersion" in code and "backoffSeconds" in code
    start = code[code.index("async function start()"):]
    assert "resolveWaVersion(" in start and "fetchLatestWaWebVersion" in start
    # the socket must be built with the RESOLVED version, and the repo constant must not be what reaches it
    assert "const version = wv.version;" in start and "version, auth: state" in start
    assert "const { version } = await fetchLatestBaileysVersion()" not in code, "the stale repo constant must not be the connect version"
    assert "backoffSeconds(S.reconnect_attempts, code)" in start
    assert "Math.min(120," not in code, "the 120 s backoff cap must be gone"


def test_state_reports_which_version_is_advertised():
    code = _code(os.path.join(_BRIDGE, "server.mjs"))
    st = code[code.index("function state()"):]
    assert "wa_version: S.wa_version" in st and "wa_version_source" in st and "next_reconnect_in_s" in st
