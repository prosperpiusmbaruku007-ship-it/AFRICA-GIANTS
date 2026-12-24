# -*- coding: utf-8 -*-
"""Hand-mapping of the 44 judge-wrong gate rows the retrieval replay left `unmapped`, merged with the replay's own categories for the other 52, plus three corrections to the 2026-12-19 hand map. Offline, non-sealed data only.
Every expected key is asserted to exist in the pinned v20.1 index; the category is then derived MECHANICALLY from the replay's stored top-4 / shown keys (not typed in), so a typo in a key cannot silently pick a category.
Categories: in_top4_selected / in_top4_not_selected / not_in_top4 / ABSENT_from_index / UNCLEAR. A multi-limb gold is mapped to the limb the reply lacked, and the note says so.
Writes hand_map_judge_wrong_out.json (ids, keys, categories, short notes; no question / gold / reply text). Run: python -I eval/controls/stage2_v20_diagnosis_2026_12_24/hand_map_judge_wrong.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402

KEYS = set(build_fact_texts()[1])
RD = json.load(open(os.path.join(HERE, "retrieval_replay_2026_12_24.json"), encoding="utf-8"))
ROWS = RD["rows"]
REC = json.load(open(os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z", "eval_out_gpu1", "gate400_vllm_awq.json"), encoding="utf-8"))["rows"]

# id -> (expected keys | "ABSENT" | "UNCLEAR", note)
NEW = {
    "eval_006": (["vat_required_from_first_day_of_month"], "arithmetic on the 200M annual threshold; fact shown"),
    "eval_007": (["vat_required_from_first_day_of_month"], "states both thresholds; shown"),
    "eval_011": (["vat_withholding_goods", "vat_withholding_services"], "Finance Act 2025 + 3% / 6%; shown"),
    "eval_016": ("ABSENT", "no row says an unregistered business may not charge VAT"),
    "eval_018": (["vat_reduced_rates"], "states 16% B2C not yet started by TRA; the reply appears consistent with it (judge false alarm candidate, not adjudicated)"),
    "eval_019": (["vat_required_from_first_day_of_month"], "states the 100M / 6-month threshold; shown"),
    "eval_027": (["vat_withholding_formula_correct"], "invoice + 18% split + withholding formula; rank 4, not shown; the reply abstained"),
    "eval_029": (["vat_refund_when"], "refund / carry forward; proxy rank 9"),
    "eval_030": (["vat_withholding_certificate_timing"], "shown; the reply appears consistent (judge false alarm candidate)"),
    "eval_038": (["vat_withholding_goods", "vat_withholding_services"], "difference 6 minus 3; both shown"),
    "eval_039": (["vat_withholding_goods", "vat_withholding_services"], "both shown"),
    "eval_040": ("UNCLEAR", "gold: withholding does not affect the right to claim input VAT; the nearest row (certificate_needed_to_subtract) is about subtracting the withheld amount, not input VAT"),
    "eval_043": (["vat_withholding_agent_who"], "who qualifies; shown; the reply said Ndiyo"),
    "eval_049": (["wht_agent_failure_to_withhold"], "agent liable for tax not withheld; shown (general WHT row, not VAT-specific)"),
    "eval_057": (["efd_device_failure_steps"], "report then manual receipts; the gold says TRA permission first, so the row only partly matches"),
    "eval_069": (["efd_tra_closure_authority"], "penalty / TRA powers; shown; the reply abstained"),
    "eval_072": (["company_annual_return_deadline"], "once a year; shown"),
    "eval_073": (["brela_business_structures"], "sole proprietorship = one owner; shown"),
    "eval_074": ("UNCLEAR", "gold: two documents (BRELA certificate + TIN); only tra_company_return_filer relates (BRELA number is the company TIN), not a statement of the two documents"),
    "eval_096": (["nssf_register_employees_without_delay"], "employer must register employees; shown; the reply abstained"),
    "eval_108": (["nssf_penalty"], "5% per month; rank beyond 4 (top-4 had the WCF 2% interest row instead)"),
    "eval_120": (["GN605A_rate_range"], "range 80,000 to 765,900; shown; the gold calls the top 'mining/energy' (mining is 695,000 per Section 11), so the GOLD is stale: wrong-gold candidate, not adjudicated"),
    "eval_132": ("ABSENT", "no row on back pay / what to do after underpaying below GN 605A"),
    "eval_142": ("ABSENT", "no row holds the GN 487A enforcement-exercise dates"),
    "eval_143": ("ABSENT", "no row holds the GN 487A enforcement-exercise dates"),
    "eval_153": ("UNCLEAR", "gold: GN 487A concerns non-citizens only; gn487a_mgeni_cap357_definition defines non-citizen but no row states citizens are unaffected"),
    "eval_155": ("ABSENT", "no row holds the GN 487A enforcement-exercise dates; the reply abstained"),
    "eval_159": (["gn487a_effective_date"], "28 Jul 2025; shown"),
    "eval_208": (["vat_required_from_first_day_of_month"], "duplicate of eval_019; shown"),
    "eval_217": (["OSHA_safety_officer_threshold"], "no special officer required, a representative above 20; shown; CLAUDE.md Section 11 already flags the gold as stale: wrong-gold candidate, not adjudicated"),
    "eval_268": (["vat_registration_threshold_annual"], "threshold is turnover, not customers; shown"),
    "eval_281": (["paye_bands_with_examples"], "PAYE bands; shown; the reply asked for a salary that the question gave"),
    "eval_300": ("UNCLEAR", "gold is a no-memory clarification, no fact is expected"),
    "eval_315": (["vat_withholding_services"], "6% services; shown"),
    "eval_318": (["vat_registration_threshold_annual"], "three-part question; the VAT limb needs the 200M threshold; shown"),
    "eval_326": (["paye_nonresident_flat_rate"], "resident limb is shown (paye_bands_monthly_2025_26); the non-resident 15% limb is not in the top 4"),
    "eval_328": (["vat_withholding_goods", "vat_withholding_services"], "3% and 6%; shown"),
    "eval_332": (["gn487a_prohibited_activity_1", "gn487a_penalty_noncitizen", "gn487a_penalty_citizen_facilitator"], "wholesale prohibited + fine / citizen helper; only the imprisonment limbs are shown"),
    "eval_334": (["paye_bands_monthly_2025_26"], "bands; shown; allowances / bonus limb (paye_base_employment_income) is not in the top 4; the reply asked for a salary that the question gave"),
    "eval_366": (["vat_required_from_first_day_of_month"], "'yamefikia' (reaches); shown"),
    "eval_375": ("ABSENT", "no row says no VAT is withheld when the supplier charges none"),
    "eval_376": (["sdl_threshold"], "SDL from 10 employees; shown"),
    "eval_381": (["vat_required_from_first_day_of_month"], "states both thresholds; shown; the reply said it had no information"),
    "eval_397": (["vat_withholding_services"], "6% services; shown"),
}
# corrections to the 2026-12-19 hand map (it said ABSENT; the index row exists): each verified by reading the row against the gold
CORRECT = {
    "eval_036": (["vat_withholding_agent_who"], "CORRECTS the 2026-12-19 'ABSENT': the row lists exactly the three qualifying buyers; shown; the reply abstained"),
    "eval_045": (["vat_withholding_agent_who"], "CORRECTS the 2026-12-19 'ABSENT': the row names the Ministry responsible for finance; shown; the reply appears consistent (judge false alarm candidate)"),
    "eval_058": (["efd_customer_must_demand_receipt"], "CORRECTS the 2026-12-19 'ABSENT': the row says the receipt holder must demand it; not in the top 4"),
}
un = set(json.load(open(os.path.join(REPO, "scratch", "unmapped44.json")))) if os.path.exists(os.path.join(REPO, "scratch", "unmapped44.json")) else {i for i in RD["judge_wrong_ids"] if ROWS[i]["category"] == "unmapped"}
assert un == set(NEW), "the hand map must cover exactly the 44 unmapped judge-wrong rows"


def category(i, exp):
    if exp == "ABSENT":
        return "ABSENT_from_index"
    if exp == "UNCLEAR":
        return "UNCLEAR"
    assert all(k in KEYS for k in exp), (i, [k for k in exp if k not in KEYS])
    r = ROWS[i]
    top4 = [t["key"] for t in r["top4"]]
    # a retrieval-only entry serves a successor's text, so key equality is enough here (the 44 keys are all real fact keys)
    if not any(k in top4 for k in exp):
        return "not_in_top4"
    return "in_top4_selected" if any(k in r["shown_keys"] for k in exp) else "in_top4_not_selected"


def abstained(i):
    rp = REC[i]["reply"]
    return ("Sina uhakika" in rp[:40]) or (":unsure" in REC[i]["path"]) or REC[i]["action"] != "answer"


final, notes, source = {}, {}, {}
for i in RD["judge_wrong_ids"]:
    if i in NEW:
        exp, note = NEW[i]
        source[i] = "hand_mapped_2026_12_24"
    elif i in CORRECT:
        exp, note = CORRECT[i]
        source[i] = "correction_of_2026_12_19_map"
    else:
        c = ROWS[i]["category"]
        final[i] = c
        source[i] = "replay_2026_12_19_map"
        notes[i] = ""
        continue
    final[i] = category(i, exp)
    notes[i] = note
assert len(final) == 96
cnt = collections.Counter(final.values())
ab = {i: abstained(i) for i in final}
by_cat_ab = {c: {"rows": sum(1 for i in final if final[i] == c), "abstained": sum(1 for i in final if final[i] == c and ab[i])} for c in cnt}
sel = [i for i in final if final[i] == "in_top4_selected"]
TRACK_A = sorted(i for i in sel if ab[i])
TRACK_B = sorted(i for i in final if final[i] in ("ABSENT_from_index", "not_in_top4", "in_top4_not_selected"))
SHOWN_ANSWERED_WRONG = sorted(i for i in sel if not ab[i])
UNCL = sorted(i for i in final if final[i] == "UNCLEAR")
PASS, TOTAL, BAR = 271, 368, 0.8189
need = -(-int(BAR * TOTAL * 1000) // 1000)  # ceil(0.8189 * 368)
need = int(-(-BAR * TOTAL // 1))
res = {
    "final_categories_of_96": dict(cnt), "abstained_by_category": by_cat_ab,
    "split": {"missing_from_index": cnt["ABSENT_from_index"], "not_retrieved_not_in_top4": cnt["not_in_top4"], "retrieved_not_selected": cnt["in_top4_not_selected"],
              "retrieved_and_shown_but_wrong": cnt["in_top4_selected"], "unclear": cnt["UNCLEAR"]},
    "track_A_over_abstention_ids": TRACK_A, "track_A_n": len(TRACK_A), "shown_but_answered_wrong_ids": SHOWN_ANSWERED_WRONG, "shown_but_answered_wrong_n": len(SHOWN_ANSWERED_WRONG),
    "track_B_ids": TRACK_B, "track_B_n": len(TRACK_B), "unclear_ids": UNCL,
    "judge400_upper_now": {"pass": PASS, "total": TOTAL, "acc": round(PASS / TOTAL, 4), "bar_live": BAR, "rows_needed_for_bar": need, "gap_rows": need - PASS},
    "UPPER_BOUNDS_if_every_row_were_recovered": {
        "track_B_only": {"pass": PASS + len(TRACK_B), "acc": round((PASS + len(TRACK_B)) / TOTAL, 4)},
        "track_A_only": {"pass": PASS + len(TRACK_A), "acc": round((PASS + len(TRACK_A)) / TOTAL, 4)},
        "A_and_B": {"pass": PASS + len(TRACK_A) + len(TRACK_B), "acc": round((PASS + len(TRACK_A) + len(TRACK_B)) / TOTAL, 4)},
        "A_and_B_and_every_unclear": {"pass": PASS + len(TRACK_A) + len(TRACK_B) + len(UNCL), "acc": round((PASS + len(TRACK_A) + len(TRACK_B) + len(UNCL)) / TOTAL, 4)},
        "caveat": "UPPER bounds: assumes every recovered row becomes judged-correct; the judge is gold-relative and the gold of some rows is stale or the judge a false alarm (eval_120, eval_217 wrong-gold candidates; eval_018, eval_030, eval_045 false-alarm candidates), so some of these rows would not move."},
    "absent_rows": {i: notes[i] for i in sorted(final) if final[i] == "ABSENT_from_index" and source[i] != "replay_2026_12_19_map"},
    "rows": {i: {"category": final[i], "source": source[i], "abstained": ab[i], "note": notes[i]} for i in sorted(final)}}
json.dump(res, open(os.path.join(HERE, "hand_map_judge_wrong_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("rows", "absent_rows")}, ensure_ascii=False, indent=1))

# ---- extra reads: where the v20-only wrong rows fall, gate-wide abstention v19 vs v20, and the path of the shown-but-answered-wrong rows
V19 = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z", "eval_out_gpu1", "gate400_vllm_awq.json")
R19 = json.load(open(V19, encoding="utf-8"))["rows"]
d = json.load(open(os.path.join(HERE, "diagnosis_out.json"), encoding="utf-8"))
newly = d["c_judge400"]["wrong_v20_not_v19"]
absn = lambda R: sum(1 for r in R.values() if ("Sina uhakika" in r["reply"][:40]) or (":unsure" in r["path"]) or r["action"] != "answer")  # noqa: E731
res["v20_only_wrong_27_by_category"] = dict(collections.Counter(final[i] for i in newly))
res["gate_wide_non_answers"] = {"v19": absn(R19), "v20": absn(REC)}
res["shown_but_answered_wrong_by_path"] = dict(collections.Counter(REC[i]["path"].split(":card")[0] for i in SHOWN_ANSWERED_WRONG).most_common())
res["abstained_among_96_all_categories"] = sum(ab.values())
json.dump(res, open(os.path.join(HERE, "hand_map_judge_wrong_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in ("v20_only_wrong_27_by_category", "gate_wide_non_answers", "shown_but_answered_wrong_by_path", "abstained_among_96_all_categories", "track_B_n", "UPPER_BOUNDS_if_every_row_were_recovered", "judge400_upper_now", "absent_rows")}, ensure_ascii=False, indent=1))
