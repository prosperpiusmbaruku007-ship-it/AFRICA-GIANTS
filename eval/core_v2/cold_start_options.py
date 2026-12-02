# -*- coding: utf-8 -*-
"""Cold-start options for chike-core (founder item 3, 2026-12-03). For each experiment class: call twice, with a gap longer than its (short) scaledown, so BOTH calls are real cold starts
(the first populates any cache/snapshot; the second is what a later cold start costs). Writes eval/results/core_cold_start_options.json after every call.
usage: python eval/core_v2/cold_start_options.py <app> <ExpClass> [...]"""
import json, os, sys, time, modal
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
APP, CLASSES = sys.argv[1], sys.argv[2:]
OUT = "eval/results/core_cold_start_options.json"
SCHEMA = {"type": "object", "properties": {"topic": {"type": "string", "enum": ["sdl", "paye", "other"]}, "employee_count": {"type": ["integer", "null"]}}, "required": ["topic", "employee_count"], "additionalProperties": False}
MSGS = [{"role": "system", "content": "Toa JSON tu."}, {"role": "user", "content": "nna wafanyakayi 6 natakiwa kulipa sdl"}]
art = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
def save(): json.dump(art, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for cls in CLASSES:
    rec = art.setdefault(cls, {"calls": []})
    inst = modal.Cls.from_name(APP, cls)()
    for i in range(2):
        t0 = time.time()
        h = inst.health.remote(); cold = round(time.time() - t0, 1)
        t1 = time.time(); r = inst.generate.remote(MSGS, SCHEMA, 60); first_req = round(time.time() - t1, 2)
        warm = [inst.generate.remote(MSGS, SCHEMA, 60)["latency_s"] for _ in range(3)]
        rec["calls"].append({"n": i + 1, "cold_start_s": cold, "load_s": h.get("load_s"), "wake_s": h.get("wake_s"), "first_request_s": first_req, "warm_latency_s": warm, "sample": r["text"][:80]}); save()
        print(cls, rec["calls"][-1], flush=True)
        if i == 0:
            time.sleep(60)      # longer than the 5 s scaledown: the container is gone, the next call is cold again
