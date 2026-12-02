# -*- coding: utf-8 -*-
"""POST-DEPLOY WARM (founder, 2026-12-03): run this after EVERY chike-inference (and chike-core) deploy so the first user never pays the 2-3 minute GPU-snapshot creation.

A new deploy has no snapshot yet: the first cold start of chike-core builds it (measured 120-243 s); later cold starts restore it (18 s). This calls chike-core (the snapshot class) and chike-inference once,
reports which path each took, and exits non-zero on any failure or on a restore that fell back, so a deploy step that depends on it cannot silently pass.
  python scripts/post_deploy_warm.py [--core-app chike-core] [--no-inference]
Never sends a participant message and uses no participant text."""
import argparse
import sys
import time

CREATION_THRESHOLD_S = 60.0       # a cold start slower than this was a snapshot CREATION (or a fallback load), not a restore (measured: restore 18 s, creation 120-243 s)


def interpret(health, cold_start_s):
    """-> (ok: bool, verdict: str). PURE. `health` is CoreQwen.health(). A restore that FELL BACK is not ok (it needs a look); a slow snapshot start is ok but says it was a creation."""
    if not isinstance(health, dict):
        return False, "no health answer"
    if health.get("restore") == "fallback":
        return False, f"snapshot restore FELL BACK to a normal load: {health.get('fallback_reason')}"
    if health.get("restore") != "snapshot":
        return False, f"unexpected restore path {health.get('restore')!r} (expected the snapshot class)"
    if cold_start_s > CREATION_THRESHOLD_S:
        return True, f"warm after {cold_start_s:.0f} s: this was the snapshot CREATION for this deploy; the next cold start restores in about 18 s"
    return True, f"warm after {cold_start_s:.0f} s: restored from the snapshot"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--core-app", default="chike-core")
    ap.add_argument("--no-inference", action="store_true")
    a = ap.parse_args(argv)
    import modal
    ok_all = True
    try:
        t0 = time.time()
        h = modal.Cls.from_name(a.core_app, "CoreQwen")().health.remote()
        ok, verdict = interpret(h, time.time() - t0)
        print(f"[warm] {a.core_app}: {verdict}")
        ok_all = ok_all and ok
    except Exception as e:                                           # noqa: BLE001
        print(f"[warm] {a.core_app}: FAILED ({type(e).__name__}: {str(e)[:120]})")
        ok_all = False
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
