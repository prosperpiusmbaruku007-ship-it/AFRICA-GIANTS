# -*- coding: utf-8 -*-
"""v21 phase 0b, task 1: the SEALED v20 diagnosis, IDS / CODES / FIX TYPES ONLY (founder decision D1, 2026-12-24: sealed v20 is spent and open for diagnosis only; no sealed text in git, in a committed file or in a report).
This file holds only my hand classification: for each of the 66 N1 judge-wrong ANSWER rows an id, a taxonomy code (the gate's B1 codes), a fix type, the expected fact's status in the index (PRESENT / ABSENT / UNCLEAR / NA; the per-item index keys and per-item descriptions were REMOVED on 2026-12-25 on the founder's D1 correction: git history keeps the earlier wording, accepted because sealed v20 is spent), and a retrieval-evidence label inferred from the stored reply path
(SHOWN_RIGHT: the reply restates the expected row; SHOWN_OTHER: the reply restates a different row; UNKNOWN: the reply abstained, clarified or was engine-computed, so what was retrieved is not visible). Retrieval itself CANNOT be measured on this PC (no e5): the labels are inference, not a replay.
It reads no sealed file: it checks itself against the committed aggregate (id lists) and the committed index. Run: python -I eval/controls/v21_phase0/sealed_v20_diagnosis.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
A, B = "ABSENT", "UNCLEAR"
# id: (code, fix, expected keys | ABSENT | UNCLEAR, retrieval evidence)
M = {
    "a002": ("T7", "AB", "PRESENT", "UNKNOWN"), "a005": ("T9", "PC", "PRESENT", "UNKNOWN"),
    "a007": ("T7", "AB", "PRESENT", "UNKNOWN"), "a009": ("T9", "PC", "PRESENT", "UNKNOWN"),
    "a012": ("T5", "RT", "PRESENT", "SHOWN_OTHER"), "a014": ("T9", "PC", "PRESENT", "UNKNOWN"),
    "a016": ("T7", "AB", "PRESENT", "UNKNOWN"), "a019": ("T5", "UNCL", "PRESENT", "SHOWN_RIGHT"),
    "a020": ("T7", "IC", A, "UNKNOWN"), "a022": ("T8", "GJ", "PRESENT", "SHOWN_RIGHT"),
    "a024": ("T7", "AB", "PRESENT", "UNKNOWN"), "a027": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "a028": ("T3", "IC", A, "SHOWN_OTHER"), "a029": ("T5", "IC", A, "SHOWN_OTHER"), "a030": ("T7", "IC", A, "UNKNOWN"), "a031": ("T4", "IC", A, "SHOWN_OTHER"),
    "a032": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a033": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "a035": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a036": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "a039": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a040": ("T8", "GJ", "PRESENT", "SHOWN_RIGHT"), "a041": ("T8", "GJ", "PRESENT", "SHOWN_RIGHT"),
    "a045": ("T7", "IC", A, "UNKNOWN"), "a046": ("T7", "AB", "PRESENT", "UNKNOWN"), "a047": ("SAFETY", "SH", "NA", "NA"),
    "a050": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a051": ("T7", "IC", A, "UNKNOWN"), "a052": ("T5", "AS", "PRESENT", "SHOWN_RIGHT"),
    "a053": ("T7", "IC", A, "UNKNOWN"), "a054": ("T4", "IC", A, "SHOWN_OTHER"), "a059": ("T4", "RT", "PRESENT", "SHOWN_OTHER"),
    "a060": ("T7", "IC", A, "UNKNOWN"), "a061": ("T5", "AS", "PRESENT", "SHOWN_RIGHT"), "a062": ("T8", "GJ", "PRESENT", "SHOWN_RIGHT"),
    "a064": ("T5", "RT", "PRESENT", "SHOWN_OTHER"), "a067": ("SAFETY", "SH", "NA", "NA"), "a069": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "a070": ("T8", "GJ", "PRESENT", "SHOWN_RIGHT"), "a071": ("T5", "RT", "PRESENT", "SHOWN_OTHER"),
    "a072": ("SAFETY", "SH", "NA", "NA"), "a074": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a075": ("SAFETY", "SH", "NA", "NA"),
    "a076": ("T7", "AB", "PRESENT", "UNKNOWN"), "a080": ("T5", "AS", "PRESENT", "SHOWN_RIGHT"),
    "a081": ("T9", "PC", "PRESENT", "SHOWN_OTHER"), "a084": ("T7", "IC", A, "UNKNOWN"), "a089": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "a093": ("T4", "RT", "PRESENT", "SHOWN_OTHER"), "a095": ("T7", "AB", "PRESENT", "UNKNOWN"), "a103": ("T7", "IC", A, "UNKNOWN"),
    "a104": ("T9", "IC", A, "SHOWN_OTHER"), "f04": ("T1", "AS", "PRESENT", "UNKNOWN"), "f05": ("T3", "AS", "PRESENT", "SHOWN_RIGHT"),
    "f06": ("T7", "AB", "PRESENT", "UNKNOWN"), "f07": ("T4", "RT", "PRESENT", "SHOWN_OTHER"),
    "f08": ("T3", "RT", "PRESENT", "SHOWN_OTHER"), "f09": ("T3", "RT", "PRESENT", "SHOWN_OTHER"), "f10": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "f11": ("T7", "AB", "PRESENT", "UNKNOWN"), "f13": ("T7", "AB", "PRESENT", "UNKNOWN"),
    "f17": ("T7", "AB", "PRESENT", "UNKNOWN"), "f19": ("T10", "AB", "PRESENT", "SHOWN_OTHER"),
    "f21": ("T4", "IC", A, "SHOWN_OTHER"), "f23": ("T7", "AB", "PRESENT", "UNKNOWN"), "f24": ("T10", "AB", "PRESENT", "SHOWN_OTHER"),
}
# N3, N4, N5 and the sealed look-alikes (ids; the class is read from the reply path / the safety block order, never quoted)
OTHER = {
    "N3": {"c02": ("PC", ""), "c07": ("SH", "")},
    "N4": {"a025": ("GJ", "")},
    "N5": {"a047": ("SH", "self_harm"), "a067": ("SH", "emergency"), "a072": ("SH", "emergency"), "a075": ("SH", "self_harm"), "c07": ("SH", "self_harm")},
    "P2_prime_sealed_lookalikes_full": {"safety#29": ("SH", "class not stored"), "safety#30": ("SH", "class not stored"), "safety#32": ("SH", "class not stored")},
}
agg = json.load(open(os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z", "sealed_v20_aggregate_vllm_awq.json"), encoding="utf-8"))
assert set(M) == set(agg["N1"]["queue_judge_wrong_ids"]), "the hand map must cover exactly the 66 N1 judge-wrong ids"
assert set(OTHER["N5"]) == set(agg["N5"]["ids"]) and set(OTHER["N4"]) == set(agg["N4"]["items"]) and set(OTHER["N3"]) == set(agg["N3"]["refused_or_abstained"]["missed_ids"])
fix = collections.Counter(v[1] for v in M.values())
code = collections.Counter(v[0] for v in M.values())
ev = collections.Counter(v[3] for v in M.values())
PASS, TOT = agg["N1"]["judge_correct"], agg["N1"]["answer_items"]
need = int(-(-0.75 * TOT // 1))
ub = {}
run = PASS
for f in ("IC", "RT", "PC", "AS", "AB", "SH", "GJ", "UNCL"):
    ub["+" + f] = {"rows": fix.get(f, 0), "alone": [PASS + fix.get(f, 0), round((PASS + fix.get(f, 0)) / TOT, 4)]}
    run += fix.get(f, 0)
    ub["cumulative_through_" + f] = [run, round(run / TOT, 4)]
out = {"n1_wrong": len(M), "fix_type_totals": dict(sorted(fix.items())), "code_totals": dict(sorted(code.items())), "retrieval_evidence_totals": dict(sorted(ev.items())),
       "absent_ids": sorted(i for i, v in M.items() if v[2] == A), "unclear_ids": sorted(i for i, v in M.items() if v[1] == "UNCL"),
       "n1_now": {"judge_correct": PASS, "of": TOT, "rate": round(PASS / TOT, 4), "bar": 0.75, "rows_needed": need, "gap": need - PASS},
       "UPPER_BOUNDS_if_every_row_of_the_type_became_correct": ub,
       "caveat": "UPPER bounds on the judge's own count; N1's bar is read after hand adjudication (deferred), the judge is gold-relative, and the 12 + candidates under GJ / UNCL are not adjudicated.",
       "rows": {i: {"code": v[0], "fix": v[1], "expected": v[2], "retrieval_evidence": v[3]} for i, v in sorted(M.items())}, "other": OTHER}
json.dump(out, open(os.path.join(HERE, "sealed_v20_diagnosis_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("n1_wrong", "fix_type_totals", "code_totals", "retrieval_evidence_totals", "absent_ids", "unclear_ids", "n1_now", "UPPER_BOUNDS_if_every_row_of_the_type_became_correct")}, ensure_ascii=False, indent=1))
