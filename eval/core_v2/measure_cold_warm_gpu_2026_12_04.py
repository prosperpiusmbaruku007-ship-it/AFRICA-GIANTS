# -*- coding: utf-8 -*-
"""ONE PHONE-LIKE QUESTION, COLD THEN WARM, WITH THE GPU CONTAINERS' LIFETIMES OBSERVED (founder, 2026-12-04, after the scaledown_window 600 -> 150 s change). Committed BEFORE it runs (R18).

ESTIMATED GPU COST (R46, stated first): one cold start of chike-core (~134 s) and chike-inference (~70 s), one warm question, then two scaledown tails of 150 s: about 9 GPU-minutes in total, roughly $0.10.

WHAT IT MEASURES. `modal container list --json` is polled every POLL_S seconds from before the first question until no chike-core / chike-inference container is left (or the cap), and every observation is written to the
artifact immediately (R16: a dropped link costs a poll, not the run). From the observations: each container's first-seen and last-seen time, so GPU-seconds = (last_seen - start_time) per container. LIMITS, stated:
the container list gives only (id, app, start_time), so the chike-inference web tier (CPU) and its GPU class cannot be told apart by the list; chike-core has only a GPU class, so its figure is exact. The inference
number is therefore an UPPER bound for the GPU (it may include a short-lived CPU web container). Resolution is POLL_S.

QUESTIONS (live path exactly as the handler issues it for a v2 sender, cards OFF):
  cold  "W.C.F inalipwa na nani?"        -> also the live check of the authority fix: the reply must name WCF (wcf.go.tz), never 'mamlaka husika'
  warm  "SDL inalipwa tarehe ngapi?"     -> asked right after; must serve NO card (cards are off) and be much faster than the cold one
The replies and latencies are stored. No token, phone number or participant text is involved.
    python eval/core_v2/measure_cold_warm_gpu_2026_12_04.py  ->  eval/results/cold_warm_gpu_2026_12_04.json"""
import json
import os
import subprocess
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
import live_entry  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "cold_warm_gpu_2026_12_04.json")
POLL_S = 5
CAP_S = 900
APPS = ("chike-core", "chike-inference")
QUESTIONS = [("cold", "W.C.F inalipwa na nani?"), ("warm", "SDL inalipwa tarehe ngapi?")]


def containers():
    """[(id, app, start_time)] for the two GPU apps; raises on a failed list (the caller records the error and keeps polling)."""
    r = subprocess.run([sys.executable, "-m", "modal", "container", "list", "--json"], capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    rows = json.loads(r.stdout)
    return [(c.get("container_id"), c.get("app_name"), c.get("start_time")) for c in rows if c.get("app_name") in APPS]


def save(art):
    tmp = OUT + ".tmp"
    json.dump(art, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)


def main():
    art = {"harness": "eval/core_v2/measure_cold_warm_gpu_2026_12_04.py", "poll_s": POLL_S, "estimated_gpu_cost_usd": 0.10, "t0_epoch": time.time(), "observations": [], "turns": []}
    stop, state = threading.Event(), {"asks_done": False}
    lock = threading.Lock()

    def poll():
        quiet = 0
        while not stop.is_set():
            t = time.time()
            try:
                cs = containers()
                ob = {"t": round(t - art["t0_epoch"], 1), "containers": [{"id": i, "app": a, "start": s} for i, a, s in cs], "error": None}
            except Exception as e:                                   # noqa: BLE001  one poll lost, never the run
                cs, ob = None, {"t": round(t - art["t0_epoch"], 1), "containers": None, "error": repr(e)[:120]}
            with lock:
                art["observations"].append(ob)
                save(art)
            if state["asks_done"] and cs is not None:
                quiet = quiet + 1 if not cs else 0
                if quiet >= 2 or (t - art["t0_epoch"]) > CAP_S:
                    stop.set()
                    return
            elif (t - art["t0_epoch"]) > CAP_S:
                stop.set()
                return
            stop.wait(POLL_S)

    th = threading.Thread(target=poll, daemon=True)
    th.start()
    time.sleep(POLL_S + 1)                                           # at least one observation BEFORE the first question: the pre-existing state
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    for tag, q in QUESTIONS:
        t0 = time.time()
        try:
            o = live_entry.run_like_handler(model, q, None, cards=False)
            row = {"tag": tag, "u": q, "secs": round(time.time() - t0, 1), "start_t": round(t0 - art["t0_epoch"], 1), "path": o.get("path"), "reply": o.get("reply"), "model_calls": o.get("model_calls"), "error": None}
        except Exception as e:                                       # noqa: BLE001
            row = {"tag": tag, "u": q, "secs": round(time.time() - t0, 1), "start_t": round(t0 - art["t0_epoch"], 1), "path": None, "reply": None, "error": repr(e)[:160]}
        with lock:
            art["turns"].append(row)
            save(art)
        print(f"{tag}: {row['secs']} s, path={row['path']}, error={row['error']}", flush=True)
    state["asks_done"] = True
    th.join(timeout=CAP_S + 60)
    stop.set()
    with lock:
        # GPU-seconds per container: (last observation containing it) - (its start_time); start_time is the container's own, observations are ours.
        from datetime import datetime
        seen = {}
        for ob in art["observations"]:
            for c in ob.get("containers") or []:
                seen.setdefault(c["id"], {"app": c["app"], "start": c["start"], "last_t": ob["t"]})["last_t"] = ob["t"]
        t0 = art["t0_epoch"]
        first = next((ob for ob in art["observations"] if ob.get("containers") is not None), None)
        pre = {c["id"] for c in (first or {}).get("containers") or []}      # already running BEFORE the first question (e.g. a CPU web container started by a health check): counted only from our first observation
        out = {}
        for cid, v in seen.items():
            try:
                start_epoch = datetime.fromisoformat(v["start"]).timestamp()
            except Exception:                                        # noqa: BLE001
                continue
            if cid in pre:
                start_epoch = max(start_epoch, t0 + first["t"])
            out[cid] = {"app": v["app"], "pre_existing": cid in pre, "gpu_seconds_upper_bound": round((t0 + v["last_t"]) - start_epoch, 1)}
        art["containers"] = out
        by_app = {}
        for v in out.values():
            by_app[v["app"]] = round(by_app.get(v["app"], 0) + v["gpu_seconds_upper_bound"], 1)
        art["gpu_seconds_by_app"] = by_app
        art["gpu_minutes_total_upper_bound"] = round(sum(by_app.values()) / 60, 1)
        save(art)
    print("GPU seconds by app (upper bound, resolution %s s):" % POLL_S, by_app, "| total minutes:", art["gpu_minutes_total_upper_bound"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
