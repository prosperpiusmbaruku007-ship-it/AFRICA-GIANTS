# -*- coding: utf-8 -*-
"""POST-DEPLOY WARM (founder, 2026-12-03): run this after EVERY chike-inference (and chike-core) deploy so the first user never pays a GPU-snapshot build.

WHY IT CYCLES. Modal documents that Memory Snapshots are specific to the underlying worker type and that "GPU Functions need 2-3 snapshots per GPU type" (modal.com/docs/guide/memory-snapshots, "When are
Memory Snapshots updated?"): the first few cold starts after a deploy can each BUILD a snapshot (measured here: 117-243 s) before restores settle at about 18 s. One warm call is therefore not enough. This
calls chike-core, stops its (idle, pre-user) container, and calls again, until TWO CONSECUTIVE starts are restore-speed or the cycle budget is spent; it then warms chike-inference once. It exits non-zero on
a failure, on a restore that fell back, or when it could not reach two fast restores, so a deploy step that depends on it cannot silently pass.
  python scripts/post_deploy_warm.py [--core-app chike-core] [--cycles 4] [--no-stop] [--no-inference]
Run it BEFORE users: stopping a container cancels and reschedules whatever it is running. Never sends a participant message and uses no participant text."""
import argparse
import json
import subprocess
import sys
import time

CREATION_THRESHOLD_S = 60.0       # a cold start slower than this BUILT a snapshot (or fell back); measured restore: 18 s
RESTORE_FAST_S = 40.0             # a start faster than this was a restore


def interpret(health, cold_start_s):
    """-> (ok: bool, verdict: str). PURE. A restore that FELL BACK is not ok (it needs a look); a slow snapshot start is ok but says it was a build."""
    if not isinstance(health, dict):
        return False, "no health answer"
    if health.get("restore") == "fallback":
        return False, f"snapshot restore FELL BACK to a normal load: {health.get('fallback_reason')}"
    if health.get("restore") != "snapshot":
        return False, f"unexpected restore path {health.get('restore')!r} (expected the snapshot class)"
    if cold_start_s > CREATION_THRESHOLD_S:
        return True, f"started in {cold_start_s:.0f} s: a snapshot BUILD for this deploy / worker type"
    return True, f"started in {cold_start_s:.0f} s: restored from a snapshot"


def settled(history, fast_s=RESTORE_FAST_S):
    """True when the last TWO cold starts were both restore-speed. PURE."""
    return len(history) >= 2 and all(h < fast_s for h in history[-2:])


def core_container_ids(listing, app_name):
    """The container ids of `app_name` in a `modal container list --json` listing. PURE. Anything malformed is skipped."""
    out = []
    for c in listing or ():
        if isinstance(c, dict) and c.get("app_name") == app_name and isinstance(c.get("container_id"), str):
            out.append(c["container_id"])
    return out


def _stop_containers(app_name):
    r = subprocess.run([sys.executable, "-m", "modal", "container", "list", "--json"], capture_output=True, text=True, timeout=60)
    ids = core_container_ids(json.loads(r.stdout or "[]"), app_name)
    stopped = 0
    for cid in ids:
        # `--yes` is REQUIRED: `modal container stop` prompts and ABORTS SILENTLY in a non-interactive shell (the R16 trap, hit here on 2026-12-03). The OUTCOME is checked, never assumed.
        r = subprocess.run([sys.executable, "-m", "modal", "container", "stop", cid, "--yes"], capture_output=True, text=True, timeout=60)
        if r.returncode != 0 or "Aborted" in ((r.stdout or "") + (r.stderr or "")):
            raise RuntimeError(f"container stop did NOT stop ...{cid[-6:]}: {((r.stdout or '') + (r.stderr or ''))[:120]}")
        stopped += 1
    return stopped


def _wait_gone(app_name, timeout_s=150, poll_s=5):
    """Block until `app_name` has NO running container (a graceful stop takes a moment). True when gone, False on timeout. A start measured while a container was still alive is a WARM call, not a cold start."""
    end = time.time() + timeout_s
    while time.time() < end:
        r = subprocess.run([sys.executable, "-m", "modal", "container", "list", "--json"], capture_output=True, text=True, timeout=60)
        if not core_container_ids(json.loads(r.stdout or "[]"), app_name):
            return True
        time.sleep(poll_s)
    return False


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--core-app", default="chike-core")
    ap.add_argument("--cycles", type=int, default=4)
    ap.add_argument("--no-stop", action="store_true")
    ap.add_argument("--no-inference", action="store_true")
    a = ap.parse_args(argv)
    import modal
    ok_all, history = True, []
    for i in range(1, max(1, a.cycles) + 1):
        if not a.no_stop:
            try:
                n = _stop_containers(a.core_app)       # EVERY counted start must be COLD: stop what is running and wait until it is really gone
            except Exception as e:                     # noqa: BLE001
                print(f"[warm] {a.core_app}: FAILED to stop ({type(e).__name__}: {str(e)[:140]}); aborting")
                ok_all = False
                break
            if n:
                print(f"[warm] stopped {n} running container(s) before start {i}")
            if not _wait_gone(a.core_app):
                print(f"[warm] {a.core_app}: a container was still running after the wait: this start would be WARM, not cold; aborting")
                ok_all = False
                break
        try:
            t0 = time.time()
            h = modal.Cls.from_name(a.core_app, "CoreQwen")().health.remote()
            cold = time.time() - t0
            ok, verdict = interpret(h, cold)
            history.append(cold)
            print(f"[warm] {a.core_app} start {i}: {verdict}")
            if not ok:
                ok_all = False
                break
        except Exception as e:                                       # noqa: BLE001
            print(f"[warm] {a.core_app}: FAILED ({type(e).__name__}: {str(e)[:120]})")
            ok_all = False
            break
        if settled(history) or a.no_stop or i == a.cycles:
            break
    if ok_all and not a.no_stop and not settled(history):
        print(f"[warm] {a.core_app}: did NOT reach two consecutive restore-speed starts in {len(history)} cycle(s): {[round(x) for x in history]}")
        ok_all = False
    elif ok_all and settled(history):
        print(f"[warm] {a.core_app}: settled, last two starts {[round(x) for x in history[-2:]]} s")
    if not a.no_inference:
        try:
            t0 = time.time()
            ident = modal.Cls.from_name("chike-inference", "ChikeModel")().served_index_identity.remote()
            print(f"[warm] chike-inference: warm after {time.time() - t0:.0f} s, build {ident.get('build')}, {ident.get('rag_rows_loaded')} index rows")
        except Exception as e:                                       # noqa: BLE001
            print(f"[warm] chike-inference: FAILED ({type(e).__name__}: {str(e)[:120]})")
            ok_all = False
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
