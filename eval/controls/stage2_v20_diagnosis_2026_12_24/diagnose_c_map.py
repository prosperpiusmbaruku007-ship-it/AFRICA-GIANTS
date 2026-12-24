# -*- coding: utf-8 -*-
"""(c) judge400 gap vs retrieval, from STORED artifacts only: the v20 judge verdicts intersected with the 2026-12-19 hand-mapped expected-fact table (eval/controls/stage2_diagnosis_2026_12_19/expected_fact_map.json,
which covers only the 86 live-right / v19-wrong rows). No retrieval is replayed here (that needs the e5 model; planned, not run). Writes diagnosis_c_map_out.json beside it.
Run: python -I eval/controls/stage2_v20_diagnosis_2026_12_24/diagnose_c_map.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
m = json.load(open(os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19", "expected_fact_map.json"), encoding="utf-8"))
d = json.load(open(os.path.join(HERE, "diagnosis_out.json"), encoding="utf-8"))
j = json.load(open(os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z", "judge_gate400_vllm_awq.json"), encoding="utf-8"))["per_id"]
wrong = [k for k, v in j.items() if v["verdict"] == "wrong"]


def cls(k):
    if k not in m or k.startswith("_"):
        return "not_in_map"
    return v if (v := m[k]) in ("ABSENT", "UNCLEAR") else "MAPPED_in_index"


out = {"wrong_n": len(wrong), "wrong_by_map_class": dict(collections.Counter(cls(k) for k in wrong)),
       "v20_only_wrong_n": len(d["c_judge400"]["wrong_v20_not_v19"]), "v20_only_wrong_by_map_class": dict(collections.Counter(cls(k) for k in d["c_judge400"]["wrong_v20_not_v19"])),
       "note": "MAPPED_in_index = a hand-read index row states the gold (retrieval COULD have served it); ABSENT = no index row states it (content gap, not retrieval); UNCLEAR counted separately; not_in_map = the 2026-12-19 map never covered the row (it covered only live-right/v19-wrong rows), so retrieval for it is UNKNOWN. Whether a MAPPED fact was in the v20 top-4 is NOT stored for any gate row: it needs the retrieval replay."}
json.dump(out, open(os.path.join(HERE, "diagnosis_c_map_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
