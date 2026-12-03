# -*- coding: utf-8 -*-
"""POST-DEPLOY WARM and NATURAL COLD-START CHECK (rewritten 2026-12-03, founder decision 6).

WHAT CHANGED AND WHY. The first version cycled: call chike-core, STOP its container, call again, up to four times, to push Modal through the "2-3 snapshots per GPU type" it documents
(modal.com/docs/guide/memory-snapshots). Reading the container logs on 2026-12-02 showed that loop was itself the problem: all 8 restores it triggered FAILED ("failed to restore container from snapshot
with exit code 137 ... Will retry with no snapshots", 106-318 s per start) while a start after a NATURAL idle scale-down took 46 s with a clean restore, and three concurrent restores from ordinary traffic
also succeeded (eval/results/natural_cold_start_2026_12_02.json). A forced stop-then-restart is not what a participant causes, so it is not what a check should do.

NOW: ONE natural start per iteration. No container is ever stopped. The verdict comes from the LOGS, not from how long the call took (duration cannot tell a restore from a failed restore that fell back to a
full load, and the container's own `health().restore` reports "snapshot" in both cases): "Restoring Function from memory snapshot" with no "failed to restore container" = restored.
  python scripts/post_deploy_warm.py                       one start (right after a chike-core deploy it may legitimately BUILD the snapshot: reported, not failed)
  python scripts/post_deploy_warm.py --repeat 4            wait for a NATURAL scale-down (the app has no running container) between starts, then measure again; a second build is a failure
Exit 1 on any failure, any failed restore, any start whose logs cannot be read, or a repeated build. NEVER pipe it: the shell reports the last command's exit code (the 2026-12-02 'exit 0' was `tail`'s).
It uses no participant text and sends no participant message."""
import argparse
import json
import math
import subprocess
import sys
import time

CREATION_THRESHOLD_S = 60.0       # a cold start slower than this loaded or built something (the log verdict, not this number, decides what)
RESTORING = "Restoring Function from memory snapshot"
RESTORE_FAILED = "failed to restore container from snapshot"
CREATING = "Creating GPU memory snapshot"


def interpret(health, cold_start_s, mode="snapshot"):
    """-> (ok: bool, verdict: str). PURE. A restore that FELL BACK inside the container is not ok; the duration is reported, never used to guess the cause.
    mode "plain" (production since 2026-12-03, founder decision 4: no snapshot attempt): the container must report the plain compile-cache load ("cold_load")."""
    if not isinstance(health, dict):
        return False, "no health answer"
    if mode == "plain":
        if health.get("restore") != "cold_load":
            return False, f"unexpected restore path {health.get('restore')!r} (expected the plain compile-cache start)"
        return True, f"started in {cold_start_s:.0f} s (plain compile-cache start)"
    if health.get("restore") == "fallback":
        return False, f"snapshot restore FELL BACK to a normal load: {health.get('fallback_reason')}"
    if health.get("restore") != "snapshot":
        return False, f"unexpected restore path {health.get('restore')!r} (expected the snapshot class)"
    return True, f"started in {cold_start_s:.0f} s"


def classify_logs(text):
    """-> {"restore_attempts", "restore_failures", "snapshot_creations", "verdict"}. PURE. verdict: failed_to_restore | restored | snapshot_built | unknown.
    failed_to_restore wins: Modal retries without a snapshot, so a failed restore is followed by a working (slow) container and the call still succeeds."""
    t = text or ""
    n_try, n_fail, n_make = t.count(RESTORING), t.count(RESTORE_FAILED), t.count(CREATING)
    verdict = "failed_to_restore" if n_fail else "restored" if n_try else "snapshot_built" if n_make else "unknown"
    return {"restore_attempts": n_try, "restore_failures": n_fail, "snapshot_creations": n_make, "verdict": verdict}


def core_container_ids(listing, app_name):
    """The container ids of `app_name` in a `modal container list --json` listing. PURE. Anything malformed is skipped."""
    out = []
    for c in listing or ():
        if isinstance(c, dict) and c.get("app_name") == app_name and isinstance(c.get("container_id"), str):
            out.append(c["container_id"])
    return out


def _running(app_name):
    r = subprocess.run([sys.executable, "-m", "modal", "container", "list", "--json"], capture_output=True, text=True, timeout=60)
    return core_container_ids(json.loads(r.stdout or "[]"), app_name)


def wait_scaled_down(app_name, timeout_s=1500, poll_s=15):
    """Block until `app_name` has NO running container, WITHOUT stopping anything (the app's own scaledown_window does it). True when gone, False on timeout. A start measured while a container was alive is a WARM call."""
    end = time.time() + timeout_s
    while time.time() < end:
        if not _running(app_name):
            return True
        time.sleep(poll_s)
    return False


def _fetch_logs(app_name, minutes):
    """The app's recent logs as text ('' when they cannot be read: the caller reports 'unknown', never assumes)."""
    try:
        r = subprocess.run([sys.executable, "-m", "modal", "app", "logs", app_name, "--since", f"{max(1, int(minutes))}m"], capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace")
        return (r.stdout or "") + (r.stderr or "")
    except Exception:                                                # noqa: BLE001
        return ""


def one_start(core_app, index, first, mode="snapshot"):
    """One natural start, timed, with its log verdict. -> dict (never raises)."""
    import modal
    rec = {"start": index}
    t0 = time.time()
    try:
        h = modal.Cls.from_name(core_app, "CoreQwen")().health.remote()
        rec["seconds"] = round(time.time() - t0, 1)
        rec["health"] = {k: h.get(k) for k in ("restore", "fallback_reason", "wake_s", "load_s")} if isinstance(h, dict) else None
        ok, verdict = interpret(h, rec["seconds"], mode)
    except Exception as e:                                           # noqa: BLE001
        rec["seconds"] = round(time.time() - t0, 1)
        return {**rec, "ok": False, "verdict": f"FAILED ({type(e).__name__}: {str(e)[:120]})"}
    logs = classify_logs(_fetch_logs(core_app, math.ceil(rec["seconds"] / 60) + 2))
    rec["logs"] = logs
    lv = logs["verdict"]
    if mode == "plain":
        if lv == "unknown":
            verdict += ": the logs show no restore attempt and no snapshot build (as expected for the plain class)"
        else:
            ok, verdict = False, f"{verdict}: the logs show snapshot activity ({lv}) on a class that must make no snapshot attempt"
    elif lv == "failed_to_restore":
        ok, verdict = False, f"{verdict}: the logs show a FAILED RESTORE ({logs['restore_failures']}x); Modal fell back to a full load"
    elif lv == "unknown":
        ok, verdict = False, f"{verdict}: the logs show neither a restore nor a snapshot build: cannot verify"
    elif lv == "snapshot_built":
        if first:
            verdict += ": BUILT a snapshot (expected right after a chike-core deploy)"
        else:
            ok, verdict = False, f"{verdict}: BUILT a snapshot again on a later start (the snapshot is not being kept)"
    else:
        verdict += ": restored from a snapshot (verified in the logs)"
    return {**rec, "ok": ok, "verdict": verdict}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--core-app", default="chike-core")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--no-inference", action="store_true")
    ap.add_argument("--mode", choices=["plain", "snapshot"], default="plain", help="plain: production since 2026-12-03 (no snapshot attempt); snapshot: the retired snapshot class")
    ap.add_argument("--out", default=None, help="write the result artifact here after EVERY start")
    a = ap.parse_args(argv)
    ok_all, starts = True, []
    for i in range(1, max(1, a.repeat) + 1):
        if i > 1:
            print(f"[warm] waiting for a natural scale-down of {a.core_app} (nothing is stopped)", flush=True)
            if not wait_scaled_down(a.core_app):
                print(f"[warm] {a.core_app} did not scale down in time: the next start would be WARM, not cold; aborting")
                ok_all = False
                break
        rec = one_start(a.core_app, i, first=(i == 1), mode=a.mode)
        starts.append(rec)
        print(f"[warm] {a.core_app} start {i}: {'ok' if rec['ok'] else 'FAIL'} - {rec['verdict']}", flush=True)
        if a.out:
            with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"core_app": a.core_app, "starts": starts}, f, ensure_ascii=False, indent=1)
        if not rec["ok"]:
            ok_all = False
    if not a.no_inference:
        try:
            import modal
            t0 = time.time()
            ident = modal.Cls.from_name("chike-inference", "ChikeModel")().served_index_identity.remote()
            print(f"[warm] chike-inference: warm after {time.time() - t0:.0f} s, build {ident.get('build')}, {ident.get('rag_rows_loaded')} index rows")
        except Exception as e:                                       # noqa: BLE001
            print(f"[warm] chike-inference: FAILED ({type(e).__name__}: {str(e)[:120]})")
            ok_all = False
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
