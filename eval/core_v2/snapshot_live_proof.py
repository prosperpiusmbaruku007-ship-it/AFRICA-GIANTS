# -*- coding: utf-8 -*-
"""LIVE proof for the production CoreQwen (founder's decision 2026-12-03). Two modes, each writes its artifact after every step (R16):
  fallback : the app was deployed with CHIKE_CORE_FORCE_RESTORE_FAIL=1. One call must report restore == "fallback", the engine must still ANSWER (guided JSON), and the ops store must hold the event.
  restore  : the app was deployed normally. Call 1 pays the snapshot creation; after the container has scaled down (scaledown_window 600 s) call 2 is the real restore: cold start, wake time, restore == "snapshot".
usage: python eval/core_v2/snapshot_live_proof.py <app> fallback|restore"""
import json
import sys
import time

import modal

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
APP, MODE = sys.argv[1], sys.argv[2]
OUT = f"eval/results/core_snapshot_{'fallback' if MODE == 'fallback' else 'restore'}_live.json"
SCHEMA = {"type": "object", "properties": {"topic": {"type": "string", "enum": ["sdl", "paye", "other"]}, "employee_count": {"type": ["integer", "null"]}}, "required": ["topic", "employee_count"], "additionalProperties": False}
MSGS = [{"role": "system", "content": "Toa JSON tu."}, {"role": "user", "content": "nna wafanyakayi 6 natakiwa kulipa sdl"}]
art = {"app": APP, "mode": MODE, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "calls": []}


def save():
    json.dump(art, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def call(n):
    inst = modal.Cls.from_name(APP, "CoreQwen")()
    t0 = time.time()
    h = inst.health.remote()
    cold = round(time.time() - t0, 1)
    r = inst.generate.remote(MSGS, SCHEMA, 60)
    valid = True
    try:
        json.loads(r["text"])
    except Exception:                                            # noqa: BLE001
        valid = False
    rec = {"n": n, "cold_start_s": cold, "restore": h.get("restore"), "wake_s": h.get("wake_s"), "load_s": h.get("load_s"), "fallback_reason": h.get("fallback_reason"),
           "guided_json_valid": valid, "sample": r["text"][:80], "warm_latency_s": r["latency_s"]}
    art["calls"].append(rec)
    save()
    print(rec, flush=True)


if MODE == "fallback":
    call(1)
    ops = modal.Dict.from_name("chike-core-ops-kv")
    events = [(k, {"reason": v.get("reason"), "build": v.get("build")}) for k, v in ops.items() if str(k).startswith("fallback:")]
    art["ops_events"] = events
    save()
    print("ops events:", events)
else:
    call(1)
    time.sleep(660)             # longer than the 600 s scaledown: the container is gone, call 2 is a real restore
    call(2)
