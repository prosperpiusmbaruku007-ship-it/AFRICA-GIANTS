# -*- coding: utf-8 -*-
"""Why do v19's OWN boundary rows still under-abstain? (founder, 2026-12-20, item 3; analysis only, no rows authored.)
Population: the 172 valid-split ANSWER rows of the v19 build (`q19_*`) whose expected output is an abstain (covers false; rules H08 139, AN13 33), of which 31 are under-abstains (the writer answered). Valid-split rows are training-distribution rows (not sealed, not judge400).
Mechanical features (fixed rules): question-word overlap with the handed facts (content words of 4+ letters in the question that occur in the handed facts), number of handed facts, English/mixed handed fact (w1c_fact_language.fact_class), a Zanzibar word in the question (Unguja / Pemba / Zanzibar / visiwani), question length, and the contrast structure (does the same question text have an answerable row, and does that row show the SAME handed facts).
Hand sub-pattern of the 31 failures (read 2026-12-20 by the diagnosis session, ids only): SCOPE_TRAP (the question names Zanzibar/Unguja and the handed fact is a general / mainland statement), ADJACENT_ASPECT (the handed fact is about the SAME entity or process as the question but states a different aspect: pay vs file, penalty vs remission, definition vs entitlement),
UNRELATED_SAME_DOMAIN (the handed fact is about a different topic of the same broad domain). Counts and ids only; no question or fact text is written."""
import collections, json, os, re, statistics as st, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
if not os.path.exists(os.path.join(REPO, "datasets")):
    REPO = os.getcwd()
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO)
HAND = {
    "SCOPE_TRAP": ["q19_00318", "q19_00326", "q19_00334", "q19_00338", "q19_00346", "q19_00350"],
    "UNRELATED_SAME_DOMAIN": ["q19_01455", "q19_01460", "q19_01552", "q19_00726", "q19_01736", "q19_01791", "q19_01814", "q19_01868"],
    "ADJACENT_ASPECT": ["q19_00371", "q19_00414", "q19_00477", "q19_00926", "q19_01002", "q19_01150", "q19_01323", "q19_01456", "q19_01591", "q19_01932", "q19_02389", "q19_02494", "q19_02684", "q19_02770", "q19_02843", "q19_02861", "q19_02998"],
}
ENT = ["nssf", "paye", "sdl", "wcf", "vat", "efd", "osha", "brela", "gn487a", "tin", "cma", "tra", "ppra", "tanzlii", "nida", "cosoto"]


def expected_covers(r):
    a = next((m for m in reversed(r["messages"]) if m["role"] == "assistant"), None)
    try:
        return json.loads(a["content"]).get("covers")
    except Exception:
        return None


def words(t):
    return {w for w in re.findall(r"[\w']{4,}", (t or "").lower())}


def overlap(q, facts):
    qw = words(q)
    fw = set()
    for f in facts:
        fw |= words(str(f))
    return len(qw & fw) / max(1, len(qw))


def main(out_path=None):
    import w1c_fact_language as W
    V = [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8")]
    T = [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "train.jsonl"), encoding="utf-8")]
    E = json.load(open(os.path.join(D, "s19_valid_out.json"), encoding="utf-8"))["covers_errors"]
    under = {e["id"] for e in E if e["dir"] == "under_abstain"}
    ab = [r for r in V if r["kind"] == "answer" and r["id"].startswith("q19_") and expected_covers(r) is False]
    hand = {i: k for k, ids in HAND.items() for i in ids}
    fail = [r for r in ab if r["id"] in under]
    assert len(ab) == 172 and len(fail) == 31 and set(hand) == {r["id"] for r in fail}, (len(ab), len(fail))
    rows = []
    for r in ab:
        fs = r["facts"] if isinstance(r["facts"], list) else []
        q = r["question"]
        rows.append({"id": r["id"], "fail": r["id"] in under, "ov": overlap(q, fs), "nf": len(fs), "en": any(W.fact_class(str(f)) in ("english", "mixed") for f in fs),
                     "zn": bool(re.search(r"unguja|pemba|zanzibar|visiwani", q.lower())), "ql": len(q.split()), "rule": r["rule_id"]})

    def rate(sel):
        n = sum(1 for x in rows if sel(x))
        f = sum(1 for x in rows if sel(x) and x["fail"])
        return {"fail": f, "n": n, "pct": round(100 * f / n, 1) if n else None}
    by = collections.defaultdict(list)
    for r in T + V:
        if r.get("situation"):
            by[r["situation"]].append(r)
    twin_same_q = twin_same_facts = 0
    for r in fail:
        tws = [x for x in by[r["situation"]] if x["id"] != r["id"] and expected_covers(x) is True and x["question"].strip().lower() == r["question"].strip().lower()]
        twin_same_q += bool(tws)
        twin_same_facts += any(set(map(str, x["facts"])) == set(map(str, r["facts"])) for x in tws)
    tr = [r for r in T if r["kind"] == "answer" and r["id"].startswith("q19_") and expected_covers(r) is False]
    tr_tw = sum(1 for r in tr if any(expected_covers(x) is True and x["question"].strip().lower() == r["question"].strip().lower() for x in by[r["situation"]] if x["id"] != r["id"]))
    out = {"_what": "Boundary-row failure analysis, counts and ids only (module docstring).", "population": {"abstain_rows": len(ab), "under_abstain": len(fail), "rate_pct": round(100 * len(fail) / len(ab), 1), "by_rule": {k: rate(lambda x, k=k: x["rule"] == k) for k in ("H08", "AN13")}},
           "hand_sub_pattern_of_the_31": {k: len(v) for k, v in HAND.items()}, "hand_ids": HAND,
           "by_overlap_question_words_in_handed_facts": {"mean_fail": round(st.mean(x["ov"] for x in rows if x["fail"]), 3), "mean_pass": round(st.mean(x["ov"] for x in rows if not x["fail"]), 3), ">=0.3": rate(lambda x: x["ov"] >= 0.3), ">=0.4": rate(lambda x: x["ov"] >= 0.4), ">=0.5": rate(lambda x: x["ov"] >= 0.5), "<0.2": rate(lambda x: x["ov"] < 0.2)},
           "by_number_of_handed_facts": {str(n): rate(lambda x, n=n: x["nf"] == n) for n in (1, 2, 3)}, "by_any_english_or_mixed_handed_fact": {"yes": rate(lambda x: x["en"]), "no": rate(lambda x: not x["en"])},
           "by_zanzibar_word_in_question": {"yes": rate(lambda x: x["zn"]), "no": rate(lambda x: not x["zn"])}, "by_question_length": {"<=8 words": rate(lambda x: x["ql"] <= 8), "9-14": rate(lambda x: 9 <= x["ql"] <= 14), ">14": rate(lambda x: x["ql"] > 14)},
           "contrast_structure": {"failing_rows_whose_same_question_has_an_answerable_row": twin_same_q, "of_those_showing_the_SAME_handed_facts": twin_same_facts, "v19_training_expected_abstain_rows": len(tr), "of_which_with_a_same_question_answerable_twin_in_train": tr_tw}}
    json.dump(out, open(out_path or os.path.join(D, "s19_boundary_failures_out.json"), "w", encoding="utf-8"), indent=1)
    return out


if __name__ == "__main__":
    o = main(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps({k: v for k, v in o.items() if k != "hand_ids"}, indent=1))
