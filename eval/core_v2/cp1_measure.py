# -*- coding: utf-8 -*-
"""CP1 measurement: cold start, warm latency, VRAM for a chike-core class. Writes eval/results/core_cp1_<model>.json after each step (R16/R18)."""
import json, sys, time, modal
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
APP, CLS = sys.argv[1], sys.argv[2]
OUT = f"eval/results/core_cp1_{CLS}.json"
art = {"app": APP, "cls": CLS, "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
def save(): json.dump(art, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
inst = modal.Cls.from_name(APP, CLS)()
t0 = time.time(); art["health"] = inst.health.remote(); art["cold_start_s"] = round(time.time() - t0, 1); save()
art["vram"] = inst.vram.remote(); save()
SCHEMA = {"type": "object", "properties": {"topic": {"type": "string", "enum": ["sdl", "paye", "nssf", "vat", "other"]}, "employee_count": {"type": ["integer", "null"]}, "is_smalltalk": {"type": "boolean"}}, "required": ["topic", "employee_count", "is_smalltalk"], "additionalProperties": False}
msgs = [{"role": "system", "content": "Toa JSON tu: topic, employee_count, is_smalltalk."}, {"role": "user", "content": "nna wafanyakayi 6 natakiwa kulipa sdl"}]
art["warm_calls"] = []
for i in range(5):
    r = inst.generate.remote(msgs, SCHEMA, 120); art["warm_calls"].append(r); save()
art["warm_latency_s"] = sorted(c["latency_s"] for c in art["warm_calls"])
art["sample_output"] = art["warm_calls"][-1]["text"]; save()
print(json.dumps({k: art[k] for k in ("health", "cold_start_s", "vram", "warm_latency_s", "sample_output")}, ensure_ascii=False, indent=1))
