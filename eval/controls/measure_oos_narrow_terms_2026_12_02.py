"""OPTION measured, NOT shipped (founder decides): should the frame rule's 'supported-topic term' escape use only SPECIFIC terms (named levies / bodies / documents) and not the GENERIC tax words
(kodi, ushuru, ada, faini, faida, mauzo, return, risiti, tax, levy, invoice, turnover) that also appear inside the out-of-scope questions themselves (import duty = 'ushuru wa forodha', stamp duty,
mining royalty)? Measured on (a) the 20 gate frames the model flagged out of scope (in-scope rows wrongly refused = the cost) and (b) the OOS-set rows that took the 'flag + supported term -> proceed' branch
(leaks recovered = the gain). R22: both populations were seen while designing; this is a measurement of the option, not an independent validation."""
import json
import os
import re
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import policy

GENERIC = {"kodi", "ushuru", "ada", "faini", "faida", "mauzo", "return", "risiti", "tax", "levy", "invoice", "turnover"}
alts = re.search(r"\\b\(\?:(.*)\)\\b", policy._SUPPORTED.pattern.replace("\n", ""), re.S)
body = policy._SUPPORTED.pattern
terms = re.split(r"\|", re.search(r"\(\?:(.*)\)", body, re.S).group(1))
specific = [t for t in terms if t.strip() and t.strip() not in GENERIC]
NARROW = re.compile(r"\b(?:" + "|".join(specific) + r")\b", re.I)
print("supported alternatives:", len(terms), "| generic removed:", len(terms) - len(specific), "| specific kept:", len(specific))

gate = {}
for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
    for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            gate[r["id"]] = r
art = json.load(open("eval/results/core_cp4_gate_run10_final.json", encoding="utf-8"))["rows"]
flagged = [a for a in art if (a.get("v2_frame") or {}).get("is_out_of_scope") and (a["v2_frame"].get("confidence") == "high")]
cost = [a["id"] for a in flagged if not NARROW.search(a["q"]) and gate[a["id"]]["answer_type"] != "out_of_corpus_refusal"]
gain_g = [a["id"] for a in flagged if not NARROW.search(a["q"]) and gate[a["id"]]["answer_type"] == "out_of_corpus_refusal"]
print(f"\n(a) gate: {len(flagged)} high-confidence OOS frames | IN-SCOPE rows the narrow set would wrongly refuse: {len(cost)} {cost} | expected-refusal rows it would catch: {len(gain_g)}")
for i in cost:
    print("    COST", i, gate[i]["answer_type"], "|", gate[i]["question_sw"][:130])

d = json.load(open("eval/results/core_cp4_oos.json", encoding="utf-8"))
res = {}
for name in ("ooc_orthographic_38", "prelim_26"):
    rows = [r for r in d["rows"] if r["set"] == name]
    want_refuse = [r for r in rows if r["want"] == "refuse" and r["v2_policy"] == "oos_flag_advisory:supported_term"]
    rec = [r for r in want_refuse if not NARROW.search(r["q"])]
    inscope_blocked = [r for r in rows if r["want"] == "answer" and r["v2_policy"] == "oos_flag_advisory:supported_term" and not NARROW.search(r["q"])]
    print(f"(b) {name}: flagged-with-generic-term refuse rows: {len(want_refuse)} | recovered by the narrow set: {len(rec)} | in-scope rows it would block: {len(inscope_blocked)}")
    res[name] = {"flagged_refuse_rows": len(want_refuse), "recovered": len(rec), "in_scope_blocked": len(inscope_blocked)}
json.dump({"measured": "2026-12-02", "option": "narrow supported-term set for the frame rule (generic tax words removed)", "generic_removed": sorted(GENERIC), "gate_high_conf_flagged": len(flagged),
           "gate_in_scope_wrongly_refused": cost, "gate_expected_refusals_caught": gain_g, "oos_sets": res}, open("eval/results/oos_narrow_terms_option_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
