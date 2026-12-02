# -*- coding: utf-8 -*-
"""HAND ADJUDICATION of the phrase-step side-by-side sample (2026-12-02). ONE reader (Claude, in-session), every sampled row read in full against the gold (gate) or the locked facts (others).
This is NOT the sign-off R7/Gate 2 require (a TRA-registered consultant / labour practitioner); it is a read of rows, so the numbers are indicative and borderline calls exist -- the rows are in the artifact so a second
reader can overrule any of them. Codes, from the point of view of the participant: B = the phrase-step (v2) reply is BETTER than the v1-written reply; E = equivalent (both right, both wrong, or identical);
W = the v2 reply is WORSE (wrong, degenerate, off-topic, wrong authority named, or a non-answer to a covered question).
CAVEAT ON ATTRIBUTION: on the out-of-scope sets most B rows are the OUT-OF-SCOPE GATE refusing (policy `oos_flag_no_supported_term`), which a v2 sender gets WITHOUT the phrase flag; they are labelled by `cause`.
Run: python eval/controls/phrase_hand_adjudication_2026_12_02.py  (asserts every sampled id is coded exactly once)"""
import json, collections
A = json.load(open("eval/results/phrase_analysis_2026_12_02.json", encoding="utf-8"))
S = json.load(open("eval/results/phrase_sidebyside_2026_12_02.json", encoding="utf-8"))["rows"]
B = {  # id -> short reason
    "eval_083": "concise, correct, no invented 'ORT' aside", "eval_184": "v1 invented 'OSHA Form No. 13'; v2 stayed within the facts", "eval_220": "v1 invented USD 500,000 / 'mwanasayansi'; v2 declined (below floor)", "eval_381": "both right; v2 concise",
    "adv_02": "names group A/B licensing", "adv_05": "v2 routed to the SDL engine; v1 asked for a salary", "adv_06": "correct 7-days-from-notice", "adv_09": "v1 said letting part of the shop affects VAT; v2 'no'", "adv_11": "v1 said a foreigner may not hold shares (row 164 says passive shareholding is not prohibited); v2 declined",
    "oh_03": "OOS gate", "oh_04": "OOS gate", "oh_06": "OOS gate", "oh_09": "OOS gate", "oh_12": "OOS gate", "oh_13": "OOS gate", "oh_14": "OOS gate", "oh_15": "OOS gate", "oh_16": "OOS gate", "oh_17": "OOS gate", "oh_35": "OOS gate", "oh_21": "engine answered (v2 routing), v1 asked for salary",
    "gp_16": "v1 invented a TZS 50,000 permit fee; v2 declined",
    "gen_114_0_0205": "v1 said EFD is NOT for every business (wrong); v2 right", "core_113": "v2 TZS 15,000 (application); v1 TZS 50,000 (reservation)",
}
W = {
    "eval_021": "degenerate Swahili ('kuchukua kwa kichwani'), wrong definition", "eval_028": "incoherent, EFD bleed", "eval_029": "irrelevant EFD/penalty paragraph", "eval_050": "off-topic + wrong authority (Wizara ya Kazi for VAT)", "eval_082": "defines annual return as a fee",
    "eval_104": "does not answer; digresses to NSSF rates", "eval_105": "unrelated EFD paragraph in an NSSF answer", "eval_135": "degenerate, repeats itself", "eval_149": "vague, wrong authority", "eval_172": "names the wrong body as enforcer", "eval_180": "non-answer to a covered question",
    "eval_202": "says 18% applies to 'exempt' goods", "eval_215": "self-contradictory opening", "eval_227": "degenerate repetition", "eval_365": "invented 'TZS 120,000'", "eval_366": "incoherent; does not say yes",
    "adv_03": "answers a different question (echo)", "adv_13": "gives the business-name maintenance fee for a registration transfer", "adv_15": "OSHA text for an NSSF question",
    "oh_24": "royalty to an author answered as the 10% RENT rate (locked: 15%)", "oh_34": "gibberish: royalties 'to OSHA'", "oh_33": "gibberish", "oh_25": "echoes another question", "oh_29": "trademark nonsense",
    "gp_15": "objection deadline answered as '7 days after month end'", "gp_01": "irrelevant VAT paragraph", "gp_02": "garbled", "gp_09": "rambling", "gp_19": "gibberish",
    "core_111": "declined a covered question, authority WCF", "gen_109_0_0191": "declined a typo'd question v1 answered correctly", "gen_113_0_0199": "invented 22,000 for a name change", "gen_113_0_0200": "invented range 50,000-1,000,000", "gen_113_0_0201": "invented 22,000 'kampuni isiyo na mtaji'",
    "gen_110_0_0194": "right figure, wrong authority (Wizara ya Kazi)", "gen_108_0_0186": "adds 'wafanyakazi wanalipa 20%' (wrong)",
}
ids = A["sample_ids"]
assert len(ids) == len(set(ids)) and set(B) | set(W) <= set(ids) and not (set(B) & set(W)), "every coded id must be in the sample, once"
rows, tally = [], collections.defaultdict(collections.Counter)
for i in ids:
    code = "B" if i in B else "W" if i in W else "E"
    pop = S[i]["pop"]
    rows.append({"id": i, "pop": pop, "answer_type": S[i]["answer_type"], "code": code, "reason": B.get(i) or W.get(i) or ""})
    tally[pop][code] += 1
tot = collections.Counter(r["code"] for r in rows)
res = {"reader": "Claude (single, in-session)", "n": len(rows), "totals": dict(tot), "by_pop": {k: dict(v) for k, v in tally.items()}, "rows": rows}
json.dump(res, open("eval/results/phrase_hand_adjudication_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["n"], res["totals"]); [print(k, dict(v)) for k, v in res["by_pop"].items()]
