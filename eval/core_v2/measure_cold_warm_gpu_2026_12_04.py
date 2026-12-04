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


def summarise(art):
    """PURE, re-runnable on the stored artifact (`--resummarise`). A container's lifetime is bounded by OBSERVATIONS only: lower = last_seen - first_seen, upper = the first poll after it (gone_by) - first_seen.
    NOT by the list's `start_time`: it reads 'Pending' at first sight and later changes (the first version of this summary used it and reported 0.0 GPU-seconds: wrong, found by reading the raw observations).
    chike-inference containers include short CPU web-tier ones; a lifetime under ~2.5 min is classed `short_cpu_like`, the long one `gpu_like`. This is an inference from lifetimes, stated as such."""
    obs = art["observations"]
    seen = {}
    for o in obs:
        for c in o.get("containers") or []:
            d = seen.setdefault(c["id"], {"app": c["app"], "first": o["t"], "last": o["t"]})
            d["last"] = o["t"]
    out = {}
    for cid, d in seen.items():
        gone = next((o["t"] for o in obs if o["t"] > d["last"] and o.get("containers") is not None), None)
        lo, hi = d["last"] - d["first"], (gone if gone is not None else d["last"]) - d["first"]
        kind = "gpu_like" if (d["app"] == "chike-core" or hi > 150) else "short_cpu_like"
        out[cid] = {"app": d["app"], "first_seen_t": d["first"], "last_seen_t": d["last"], "gone_by_t": gone, "lifetime_s_lower": round(lo, 1), "lifetime_s_upper": round(hi, 1), "class": kind}
    by = {}
    for v in out.values():
        if v["class"] == "gpu_like":
            lo, hi = by.get(v["app"], (0.0, 0.0))
            by[v["app"]] = (lo + v["lifetime_s_lower"], hi + v["lifetime_s_upper"])
    last_ask_end = max((t["start_t"] + t["secs"]) for t in art["turns"]) if art.get("turns") else None
    tails = {}
    for cid, v in out.items():
        if v["class"] == "gpu_like" and last_ask_end is not None:
            tails[v["app"]] = {"idle_tail_s_lower": round(v["last_seen_t"] - last_ask_end, 1), "idle_tail_s_upper": round((v["gone_by_t"] or v["last_seen_t"]) - last_ask_end, 1)}
    return {"containers": out, "gpu_minutes_by_app": {k: [round(lo / 60, 1), round(hi / 60, 1)] for k, (lo, hi) in by.items()},
            "gpu_minutes_total": [round(sum(lo for lo, _ in by.values()) / 60, 1), round(sum(hi for _, hi in by.values()) / 60, 1)], "idle_tail_after_last_question": tails, "last_question_answered_t": last_ask_end}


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
        art.update(summarise(art))
        save(art)
    print("GPU minutes by app (first-seen..gone-by bounds, resolution %s s):" % POLL_S, art["gpu_minutes_by_app"], "| total:", art["gpu_minutes_total"])
    return 0


if __name__ == "__main__":
    if "--resummarise" in sys.argv:                                  # offline, no GPU: recompute the summary from the stored raw observations
        _a = json.load(open(OUT, encoding="utf-8"))
        for k in ("gpu_seconds_by_app", "gpu_minutes_total_upper_bound"):
            _a.pop(k, None)
        _a.update(summarise(_a))
        save(_a)
        print(json.dumps({k: _a[k] for k in ("gpu_minutes_by_app", "gpu_minutes_total", "idle_tail_after_last_question", "last_question_answered_t")}, indent=1))
        sys.exit(0)
    sys.exit(main())
