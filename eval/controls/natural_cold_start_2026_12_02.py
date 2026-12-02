# -*- coding: utf-8 -*-
"""NATURAL cold start of chike-core (step 3 experiment, 2026-12-02): NO forced stop. Waits out scaledown_window (600 s) with zero traffic, then times ONE call to CoreQwen().health and reports the
container's own restore field. Tests the hypothesis that the warm script's stop-then-restart cycles (not Modal's normal scale-to-zero) are what make the snapshot restore fail (exit 137).
Artifact written before and after the call. python eval/controls/natural_cold_start_2026_12_02.py [idle_seconds]"""
import json, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = "eval/results/natural_cold_start_2026_12_02.json"
idle = int(sys.argv[1]) if len(sys.argv) > 1 else 700
rec = {"idle_s": idle, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
json.dump(rec, open(OUT, "w", encoding="utf-8"), indent=1)
time.sleep(idle)
import modal
t0 = time.time()
try:
    h = modal.Cls.from_name("chike-core", "CoreQwen")().health.remote()
    rec.update({"seconds": round(time.time() - t0, 1), "health": {k: h.get(k) for k in ("restore", "fallback_reason", "wake_s", "load_s", "vllm", "gpu")}})
except Exception as e:                                                     # noqa: BLE001
    rec.update({"seconds": round(time.time() - t0, 1), "error": f"{type(e).__name__}: {str(e)[:200]}"})
rec["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
json.dump(rec, open(OUT, "w", encoding="utf-8"), indent=1)
print(json.dumps(rec, indent=1))
