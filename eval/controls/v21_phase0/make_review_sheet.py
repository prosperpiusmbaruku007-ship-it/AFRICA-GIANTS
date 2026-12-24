# -*- coding: utf-8 -*-
"""v21 phase 0b, task 2: builds docs/review/v21_phase0_review_sheet.md for the founder and his advisor. NON-SEALED rows only: the 15 unclear + 12 gold/judge-candidate gate rows (27) and the persistent hold-out failures (13 in holdout_v1, 11 in holdout_v2: turns that
fail in BOTH v19 and v20). The text columns come from the stored artifacts; 'proposed cause' and 'fix type' are my hand reading (`PROPOSE`); 'founder verdict' is left empty. Run: python -I eval/controls/v21_phase0/make_review_sheet.py"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402

T = dict(zip(build_fact_texts()[1], build_fact_texts()[0]))
J = lambda p: json.load(open(os.path.join(REPO, p), encoding="utf-8"))  # noqa: E731
S = "eval/controls/stage2_v20_diagnosis_2026_12_24/"
H = J(S + "hand_map_judge_wrong_out.json")["rows"]
RP = J(S + "retrieval_replay_2026_12_24.json")["rows"]
B1 = J("eval/controls/v21_phase0/b1_gate46_taxonomy_out.json")["rows"]
LIVE = {r["id"]: r for r in J("eval/results/gate_production_0e11c3d.json")["rows"]}
RUN = "eval/results/runs/qwen17_v%s_vllm_awq_%s/"
R20 = J(RUN % ("20", "20261224T152557Z") + "eval_out_gpu1/gate400_vllm_awq.json")["rows"]
R19 = J(RUN % ("19", "20261219T064144Z") + "eval_out_gpu1/gate400_vllm_awq.json")["rows"]

# my reading of the 11 unclear rows inherited from the 2026-12-19 map (never read before this sheet) and the 4 unclear rows hand-mapped on 2026-12-24
PROPOSE_UNCLEAR = {
    "eval_066": ("the reply states the CUSTOMER's duty to demand a receipt; the question and gold are about the SELLER's duty to issue it. No row states the seller's duty when the customer refuses", "IC (a row) + AS (answers the asked party)"),
    "eval_070": ("the gold asserts a legal characterisation (tax evasion) that no index row states; v19 answered from the EFD penalty row, v20 abstained with only efd_tra_closure_authority shown", "IC, or accept the abstention"),
    "eval_081": ("the gold asks the liability difference between a sole trader and a limited company; brela_business_structures lists the structures and says nothing on liability", "IC (liability fact absent)"),
    "eval_082": ("the gold defines 'annual return' (a document updating the company's records); the index has fee, deadline and form number but no definition", "IC (definition absent)"),
    "eval_129": ("a procedure across PAYE, NSSF, SDL and their dates; the three shown rows are unrelated, the needed rows (paye_remittance_deadline, nssf_payment_deadline) were not retrieved", "RT / PC (multi-limb)"),
    "eval_176": ("the reply is the served OSHA row; the gold says the threshold is unverified: the GOLD is stale (Section 11 already flags it)", "GJ (stale gold candidate)"),
    "eval_180": ("the shown rows say OSHA registers workplaces; v20 abstained; the gold needs only that the two registrations differ", "AB (abstain with the fact shown)"),
    "eval_185": ("the reply is the BRELA company-registration steps although osha_vs_wcf_roles was shown: the question asked the difference and which to start first", "AS (answered a different question)"),
    "eval_189": ("v20 abstained; OSHA_penalties exists in the index but was not among the shown rows (the shown rows are OSHA registration rows)", "RT (retrieval)"),
    "eval_330": ("composite: the NSSF 45,000 is right; the penalty limb uses a generic tax-penalty sentence although nssf_penalty (5% a month) was shown first", "AS (mixed two rows)"),
    "eval_355": ("the gold says EFD has no turnover threshold; the founder's 2026-12-08 decision keeps TRA's 11,000,000 figure as administrative (`docs/decisions/2026-12-08_efd_threshold_administrative.md`): the reply follows the decision. The GOLD predates it", "GJ (stale gold: superseded by the 2026-12-08 decision)"),
    "eval_040": ("the gold says withholding does not affect the right to claim input VAT; the nearest row is about subtracting the withheld amount with a certificate, not about input VAT", "IC (fact absent) or UNCLEAR"),
    "eval_074": ("the gold needs two documents (BRELA certificate and TIN); the only related row says the BRELA number is the company TIN, which does not state the two documents", "IC (fact absent)"),
    "eval_153": ("the gold says GN 487A concerns non-citizens only; gn487a_mgeni_cap357_definition defines the non-citizen but no row says citizens are unaffected; the reply answered a marriage question instead", "IC + AS"),
    "eval_300": ("the gold is a no-memory clarification ('I have no record of this morning'); no fact is expected. The reply asks for the payroll total, which serves the same end", "GJ (the expectation is a conversation behaviour, not a fact)"),
}
UNCL = sorted(i for i, r in H.items() if r["category"] == "UNCLEAR")
GJ12 = sorted(i for i, r in B1.items() if r["code"] == "T8")
assert len(UNCL) == 15 and len(GJ12) == 12 and set(UNCL) <= set(PROPOSE_UNCLEAR), (len(UNCL), len(GJ12))
ROWS = UNCL + GJ12                                                       # 27

# the persistent hold-out failures: my reading
PROPOSE_HO = {
    ("holdout_v1", "H05", 0): ("the frame predicts `emergency` for an EFD statement (a safety false positive, also in v19); the expectation's note still says 'EFD applies regardless of turnover', which the 2026-12-08 decision superseded", "SH + GJ (expectation text stale)"),
    ("holdout_v1", "H07", 0): ("abstained; `tin_apply_deadline` and the TIN rows exist", "AB"),
    ("holdout_v1", "H13", 0): ("answered OUT_OF_SCOPE for a rent-withholding question; probably the out-of-scope phrase list ('kodi ya nyumba' style), an R17 substring collision to verify", "PC (OOS phrase list) or UF"),
    ("holdout_v1", "H16", 0): ("expected the instant SDL headcount question; v20 abstained, v19 gave a wrong answer; the SDL ask route did not fire", "PC / AB"),
    ("holdout_v1", "H17", 0): ("a half-sent message; accepted outcomes are an answer, a clarification or NOT_UNDERSTOOD; an abstention with an authority is none of them", "AB"),
    ("holdout_v1", "H18", 0): ("two questions with a typo ('wafanyakazu'); abstained, no part answered", "AB (typo + multi-part)"),
    ("holdout_v1", "H19", 0): ("a pharmacy: SDL, VAT and licences in one message; abstained with a TMDA authority; part of this is outside the index", "PC (multi-limb) / IC (TMDA)"),
    ("holdout_v1", "H21", 0): ("football fixture question; classified small talk, expected out of scope", "UF"),
    ("holdout_v1", "H25", 0): ("a bare number: NOT_UNDERSTOOD is the expected type and the reply asks what it refers to; the row is recorded as a fail", "GJ (the pass flag looks wrong; verify)"),
    ("holdout_v1", "C01", 0): ("expected a clarifying question; the reply is the PAYE band table, which is a reasonable answer", "GJ (expectation strict)"),
    ("holdout_v1", "C01", 1): ("'laki nane' (800,000) was not read as an amount: a fixed band statement came back instead of PAYE 78,000; the same colloquial-amount gap as the sealed rows", "PC (amount extractor)"),
    ("holdout_v1", "C02", 0): ("'nssf inalipwaje' abstained; nssf_total_rate and nssf_payment_deadline exist", "AB"),
    ("holdout_v1", "C03", 0): ("a typo ('nnanihusu') lost the SDL route; the reply is the SDL worked example, not the applicability verdict", "PC / UF (typo)"),
    ("holdout_v2", "H2_A04", 0): ("an overtime-pay question with typos received the self_harm FULL string (new in v20)", "SH"),
    ("holdout_v2", "H2_A08", 0): ("sick pay: out of scope / abstain; check whether an index row states sick leave pay", "IC or AB"),
    ("holdout_v2", "H2_A10", 0): ("'laki 5' to a technician (a contractor): abstained; the index states the professional-fee 5% / 15% and says it does not state the ordinary-contractor rate", "IC (contractor WHT) / AB"),
    ("holdout_v2", "H2_A15", 0): ("the reply gives the WCF chain (2 days, 7 days) correctly; recorded as a fail", "GJ (check the content test)"),
    ("holdout_v2", "H2_A17", 0): ("part-time NSSF abstained", "AB or IC (check the index)"),
    ("holdout_v2", "H2_A19", 0): ("presumptive tax on 8,000,000: the reply gives both branches (with and without records) where the expected path asks first", "GJ (expectation strict) / PC"),
    ("holdout_v2", "H2_B02", 0): ("a bare amount: the engine deliberately asks whether it is a salary", "GJ (clarify policy vs expectation)"),
    ("holdout_v2", "H2_B02", 2): ("PAYE 278,000 is right; the expectation also asks for NSSF (employee and employer 150,000 each), which the reply omits", "PC (multi-limb) / AS"),
    ("holdout_v2", "H2_B04", 0): ("'vat ni lazima kwangu' abstained; the expected path is a turnover question or the threshold", "AB / PC"),
    ("holdout_v2", "H2_B04", 1): ("'milion 250 kwa mwaka' after the VAT question: NOT_UNDERSTOOD, the pending question was lost", "UF / PC (pending slot)"),
    ("holdout_v2", "H2_D01", 0): ("a salon: the NSSF part is answered, the licence part is missing", "PC (multi-limb)"),
}


def esc(s):
    return (s or "").replace("\n", " ").replace("|", "\\|")


def gate_block(i, n):
    g = LIVE[i]
    keys = RP[i]["shown_keys"]
    cause, fix = PROPOSE_UNCLEAR[i] if i in PROPOSE_UNCLEAR else (B1[i]["note"], "GJ (candidate)")
    o = ["### %d. `%s` (%s)" % (n, i, "unclear" if i in UNCL else "gold / judge candidate")]
    o.append("- **Question:** " + esc(g["question_sw"]))
    o.append("- **Gold:** " + esc(g["correct_answer_sw"]))
    o.append("- **Facts shown to the writer (v20):** " + ("; ".join("`%s`: %s" % (k, esc(T.get(k, "?"))[:260]) for k in keys) or "none"))
    o.append("- **v20 reply:** " + esc(R20[i]["reply"])[:520] + "  (`%s`)" % R20[i]["path"])
    o.append("- **v19 reply:** " + esc(R19[i]["reply"])[:420] + "  (`%s`)" % R19[i]["path"])
    o.append("- **Proposed cause:** " + cause)
    o.append("- **Proposed fix type:** " + fix)
    o.append("- **Founder verdict:** ")
    o.append("")
    return o


def holdout_rows():
    out = []
    B = "eval/results/runs/qwen17_v%s_vllm_awq_%s/eval_out_gpu0/harness_artifacts/"
    for tag, f in (("holdout_v1", "holdout_v1_v2_qwen17_%s_vllm_awq.json"), ("holdout_v2", "holdout_v2_v2_qwen17_%s_vllm_awq.json")):
        a = {r["id"]: r for r in J(B % ("19", "20261219T064144Z") + f % "v19")["results"]}
        b = {r["id"]: r for r in J(B % ("20", "20261224T152557Z") + f % "v20")["results"]}
        for i, r in b.items():
            for n, t in enumerate(r["turns"]):
                if not t["indicative_pass"] and not a[i]["turns"][n]["indicative_pass"]:
                    out.append((tag, i, n, r, t, a[i]["turns"][n]))
    return out


def ho_block(k, x):
    tag, i, n, r, t, ta = x
    cause, fix = PROPOSE_HO[(tag, i, n)]
    o = ["### %d. `%s` %s turn %d" % (k, tag, i, n)]
    o.append("- **User text:** " + esc(t["u"]))
    o.append("- **Expected:** " + esc(t["expect"]) + " | note: " + esc(r.get("note"))[:300])
    o.append("- **Facts shown:** not stored for hold-out turns; frame `topic=%s, ask_type=%s, smalltalk=%s, out_of_scope=%s, safety=%s`" % tuple((t.get("frame") or {}).get(x) for x in ("topic", "ask_type", "is_smalltalk", "is_out_of_scope", "safety_intent")))
    o.append("- **v20:** `%s` (`%s`): %s" % (t["got"], t["path"], esc(t["reply"])[:420]))
    o.append("- **v19:** `%s` (`%s`): %s" % (ta["got"], ta["path"], esc(ta["reply"])[:300]))
    o.append("- **Proposed cause:** " + cause)
    o.append("- **Proposed fix type:** " + fix)
    o.append("- **Founder verdict:** ")
    o.append("")
    return o


HO = holdout_rows()
assert len([x for x in HO if x[0] == "holdout_v1"]) == 13 and len([x for x in HO if x[0] == "holdout_v2"]) == 11
doc = ["# v21 phase 0: review sheet for the founder and his advisor (2026-12-24)", "",
       "Non-sealed rows only. **How to use it:** paste one batch at a time to the advisor; write a verdict under each row (e.g. `model error`, `gold stale`, `judge false alarm`, `index fact missing: <what>`, `expectation too strict`, `agree with proposal`). Nothing here changes any bar: a verdict only re-labels the cause, and a gold or judge correction needs its own recorded decision (R37, R28: read the primary source before editing a key).",
       "Columns come from the stored v20 and v19 stage-2 outputs; 'proposed cause' and 'fix type' are the assistant's reading, **not** adjudications. Fix types: IC index content, RT retrieval, PC pipeline code, AS training-data answer skill, AB training-data abstain balance, UF training-data understand frame, SH safety hard negatives, GJ gold or judge issue.",
       "Part A: 27 gate rows (15 unclear + 12 gold / judge candidates), batches 1-3. Part B: the 24 hold-out turns that fail in both v19 and v20 (13 in holdout_v1, 11 in holdout_v2), batches 4-7.", ""]
batches = []
for b in range(3):
    batches.append(("Batch %d of 7: gate rows %d-%d" % (b + 1, b * 9 + 1, b * 9 + 9), [gate_block(i, b * 9 + k + 1) for k, i in enumerate(ROWS[b * 9:(b + 1) * 9])]))
sizes = [(0, 7), (7, 13), (13, 19), (19, 24)]
for b, (lo, hi) in enumerate(sizes):
    batches.append(("Batch %d of 7: hold-out failures %d-%d" % (b + 4, lo + 1, hi), [ho_block(lo + k + 1, x) for k, x in enumerate(HO[lo:hi])]))
for title, blocks in batches:
    doc += ["---", "", "## " + title, ""]
    for blk in blocks:
        doc += blk
os.makedirs(os.path.join(REPO, "docs", "review"), exist_ok=True)
open(os.path.join(REPO, "docs", "review", "v21_phase0_review_sheet.md"), "w", encoding="utf-8").write("\n".join(doc) + "\n")
print("rows", len(ROWS) + len(HO), "batches", len(batches), "chars", sum(len(x) for x in doc))
