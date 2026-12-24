# -*- coding: utf-8 -*-
"""v21 phase 0, section B1: per-row taxonomy of the 46 gate rows 'fact shown, answer still wrong' (the replay's in_top4_selected judge-wrong set). The CODE per row is a hand read of the stored v20 reply against the shown facts and the gold; the v19 verdict, the
v19 / v20 shown-fact counts and the totals are computed from stored artifacts. T8 rows are FLAGGED (stale gold / judge false-alarm candidate), NOT adjudicated. Non-sealed data only. Run: python -I eval/controls/v21_phase0/b1_gate46_taxonomy.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
S = os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24")
CODES = {
    "T1": "wrong number / rate", "T2": "wrong rule, condition or polarity", "T3": "incomplete (missed one of several facts or limbs)", "T4": "mixed up two facts",
    "T5": "answered a different question (restated the fact, did not compute or did not answer the asked limb)", "T6": "garbled text or language", "T7": "abstained or evaded although the fact was shown",
    "T8": "stale gold / judge false-alarm CANDIDATE (flagged, not adjudicated)", "T9": "pipeline: wrong route or ask (slot extractor / clarification) before the writer", "T10": "correct statement followed by a spurious 'Sina taarifa ...' tail",
}
ROW = {
    "eval_004": ("T6", "reply says 18% then a garbled sentence about the 16% ('ilianguza ... ndefu, see also VAT Act'); the shown fact states the 16% exception"),
    "eval_006": ("T5", "restates both thresholds; does not compute 200M / 25M = 8 months"),
    "eval_007": ("T5", "same canned threshold sentence; does not compute 100M / 20M = 5 months"),
    "eval_010": ("T5", "same canned threshold sentence; does not compute 200M - 180M"),
    "eval_011": ("T3", "gives the services rate and 'Sheria ya Fedha 2025'; omits the goods rate 3% the gold asks for"),
    "eval_018": ("T8", "reply says the 16% was set by the Finance Act and TRA has not announced its start: consistent with the fact and the gold"),
    "eval_019": ("T8", "reply is correct and complete (no for 6 months, 12-month limb flagged); identical to the v19 reply"),
    "eval_030": ("T8", "reply states the certificate timing the fact gives; does not say 'Hapana' but the content matches"),
    "eval_032": ("T8", "reply states 6% since 1 Jul 2025, the gold's figure; judge wrong 5/5 in v19 and v20 on near-identical replies"),
    "eval_035": ("T5", "gives the formula, not 6% x 3,000,000 = 180,000"),
    "eval_036": ("T7", "abstained although vat_withholding_agent_who (the three qualifying buyers) was shown"),
    "eval_038": ("T5", "restates the two rates with a garbled tail; does not give the 3-point difference"),
    "eval_039": ("T8", "starts 'Hapana', states 3% goods and 6% services; one garbled phrase; judge split 3 wrong / 2 correct"),
    "eval_043": ("T2", "answers 'Ndiyo' to whether an ordinary company is automatically a qualifying buyer; the shown fact lists only the Ministry, retaining government bodies and CG-designated persons"),
    "eval_045": ("T8", "reply is the served fact naming the Ministry responsible for finance; v19 abstained on this row"),
    "eval_046": ("T8", "reply lists who is a withholding agent (the served fact); the gold defines the role differently; both are consistent"),
    "eval_047": ("T6", "both dates present but muddled ('siku ile ile VAT inayopewa', remittance 'tarehe 1 Julai 2026')"),
    "eval_049": ("T3", "states the agent remains liable and can recover from the payee; the gold also names interest and penalties"),
    "eval_055": ("T6", "garbled sentence ('lakini ilitangazoe 2015') after the 18% rate; the fact states the 16% exception"),
    "eval_069": ("T7", "abstained although efd_tra_closure_authority was shown"),
    "eval_072": ("T5", "gives the form number and the 28-day period, not the frequency (once a year) that the question asks"),
    "eval_073": ("T5", "lists the three legal structures; does not say a business name has one owner"),
    "eval_075": ("T5", "lists the three legal structures; does not say a sole trader must register the business name"),
    "eval_095": ("T6", "correct 20% (10 + 10) followed by a nonsense website sentence ('nssf.go.tz (si nssf.go.tz)')"),
    "eval_096": ("T7", "abstained although nssf_register_employees_without_delay was shown"),
    "eval_120": ("T10", "range 80,000 to 765,900 stated, then 'Sina taarifa kuhusu kima cha chini'; v19 had no tail and was judged correct. Gold also says 'mining/energy' (stale, Section 11)"),
    "eval_134": ("T8", "reply is the served fact (2.5% / 100,000 / 300,000); the gold is a vague 'interest and fines, confirm with TRA'"),
    "eval_148": ("T8", "reply says wholesale and retail are barred for non-citizens with the exceptions; no explicit 'Ndiyo'"),
    "eval_159": ("T10", "gives the full name and 28 Jul 2025, then 'Sina taarifa kuhusu tarehe ya kumekatazwa'; the question asks one date or two"),
    "eval_208": ("T8", "duplicate of eval_019; reply correct and complete"),
    "eval_217": ("T8", "reply is the served fact (a representative above 20, no special officer); the gold says the threshold is unverified: stale-gold candidate (Section 11)"),
    "eval_240": ("T7", "soft non-answer ('tazama Amri hiyo') although gn605a_average_increase (33.4%) was shown"),
    "eval_268": ("T10", "restates the threshold, computes the customer-number is irrelevant, then says 'Sina taarifa kuhusu kizingiti' and a nonsense clause; v19 correct"),
    "eval_278": ("T5", "canned threshold sentence; ignores the KES currency in the question"),
    "eval_281": ("T9", "engine:paye:ask asks for a salary the question already gave ('unafika TZS 920,000 hivi')"),
    "eval_315": ("T5", "restates 3% / 15% and 6% / 12%; does not give the 6% rate for the invoice or 180,000"),
    "eval_318": ("T9", "three-part question; the reply computes SDL and NSSF then asks the user for the VAT period, although the question gave TZS 205,000,000 against the 200M annual threshold"),
    "eval_328": ("T8", "arithmetic is correct (300,000 and 240,000); the gold's remittance 'tarehe 20' conflicts with the indexed FA2026 rule (10 days after the period): stale-gold candidate"),
    "eval_334": ("T9", "engine:paye:ask asks for a salary the question already gave (600,000 + allowance + bonus)"),
    "eval_338": ("T5", "restates the split; does not answer the false premise 'withholding is 18%?' with Hapana"),
    "eval_343": ("T5", "restates the reporting chain; does not deny the false '30 days' premise"),
    "eval_366": ("T6", "first sentence right (200M requires registration), then a garbled second sentence ('ilitakoidhinisha VAT'); v19 correct"),
    "eval_376": ("T5", "gives a worked SDL example for 12 employees; does not say TZS 0 with no employees"),
    "eval_381": ("T10", "states the 200M threshold, then 'Sina taarifa kuhusu kiwango cha VAT'; the 6-month threshold is missing"),
    "eval_382": ("T10", "states 80,000 to 765,900 and 175,000, then 'Sina taarifa kuhusu kima cha juu'"),
    "eval_397": ("T5", "restates 6% and the 12% split; does not compute 300,000 and omits the remittance rule"),
}
h = json.load(open(os.path.join(S, "hand_map_judge_wrong_out.json"), encoding="utf-8"))
sel = sorted(i for i, r in h["rows"].items() if r["category"] == "in_top4_selected")
assert set(sel) == set(ROW), (set(sel) ^ set(ROW))
B = "eval/results/runs/qwen17_v%s_vllm_awq_%s/"
j19 = json.load(open(os.path.join(REPO, B % ("19", "20261219T064144Z") + "judge_gate400_vllm_awq.json"), encoding="utf-8"))["per_id"]
g19 = json.load(open(os.path.join(REPO, B % ("19", "20261219T064144Z") + "eval_out_gpu1/gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
g20 = json.load(open(os.path.join(REPO, B % ("20", "20261224T152557Z") + "eval_out_gpu1/gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
rep = json.load(open(os.path.join(S, "retrieval_replay_2026_12_24.json"), encoding="utf-8"))["rows"]
rows = {}
for i in sel:
    n19 = ((g19[i].get("v2") or {}).get("phrase") or {}).get("n_facts")
    n20 = ((g20[i].get("v2") or {}).get("phrase") or {}).get("n_facts")
    rows[i] = {"code": ROW[i][0], "note": ROW[i][1], "v19_judge": j19[i]["verdict"], "v19_right": j19[i]["verdict"] == "correct", "v19_n_facts_shown": n19, "v20_n_facts_shown": n20, "v20_shown_keys": rep[i]["shown_keys"], "v20_path": g20[i]["path"]}
cnt = collections.Counter(r["code"] for r in rows.values())
v19right = collections.Counter(r["code"] for r in rows.values() if r["v19_right"])
out = {"codes": CODES, "n": len(rows), "by_code": dict(sorted(cnt.items())), "by_code_v19_was_right": dict(sorted(v19right.items())), "v19_right_total": sum(v19right.values()),
       "new_in_v20_ids": sorted(i for i, r in rows.items() if r["v19_right"]), "note_v19_facts": "which facts v19 showed is NOT stored for the gate rows (only phrase.n_facts where the writer's answer was accepted); the counts above are those", "rows": rows}
json.dump(out, open(os.path.join(HERE, "b1_gate46_taxonomy_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("n", "by_code", "by_code_v19_was_right", "v19_right_total", "new_in_v20_ids")}, ensure_ascii=False, indent=1))
