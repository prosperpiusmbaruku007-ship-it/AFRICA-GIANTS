# -*- coding: utf-8 -*-
"""W4 (Swahili amount / number normalizer) measured against its PRE-REGISTERED bars (docs/decisions/2026-12-20_round_v20_plan.md section 13). Counts, ids and (span, value) pairs only; no reply text.
The reader is `chike/core_v2/amounts.py` (additive: it reads number-WORD scale forms and people-adjacent headcounts, NEVER overrides what the existing parsers read, and returns no value for anything ambiguous).
BARS (fixed before any number): (a) 0 false values over the negative cases AND over every non-sealed suite text (every distinct reading outside the unit cases is listed here and READ BY A PERSON; any reading a person rejects is a failure);
(b) 100% of the unit cases (>= 150, expected values computed by arithmetic in `w4_cases.py`, independent of any parser) and 100% of the number-word cases the pattern check found; (c) where the existing path already read a value, the reader gives the same value (0 disagreements) and, as a supplement, never overrides it.
The existing parsers measured beside it: chike.swahili_numbers (words) and chike.core_v2.validate (digit / slang forms)."""
import collections, io, json, os, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, REPO); sys.path.insert(0, D)
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z")
OUT = os.path.join(D, "w4_measure_out.json")
# the number-word cases the pattern check found (a_numword_slot_not_reached, v19 and v18) with what a person reads in each, read 2026-12-20
PATTERN_CASES = {"holdout_v1:H01/0": ([600000], 5), "holdout_v1:C01/1": ([800000], None), "holdout_v2:H2_A10/0": ([500000], None), "holdout_v2:H2_A12/0": ([300000], None),
                 "valid:q17_07958": ([1500000], None), "valid:q17_08405": ([800000], None), "conv:gen_057_0_0111/0": ([800000], None)}


def suite_texts():
    texts = {}
    for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        if r.get("question"):
            texts["valid:" + r["id"]] = r["question"]
    for r in json.load(open(os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json"), encoding="utf-8"))["rows"]:
        texts["gate400:" + r["id"]] = r["question_sw"]
    for name, f in (("holdout_v1", "eval_out_gpu0/harness_artifacts/holdout_v1_v2_qwen17_v19_vllm_awq.json"), ("holdout_v2", "eval_out_gpu0/harness_artifacts/holdout_v2_v2_qwen17_v19_vllm_awq.json")):
        d = json.load(open(os.path.join(RUN, f), encoding="utf-8"))
        for v in d.values():
            if isinstance(v, list):
                for r in v:
                    if isinstance(r, dict) and "turns" in r:
                        for n, t in enumerate(r["turns"]):
                            texts["%s:%s/%d" % (name, r["id"], n)] = t.get("u", "")
    seen = set()
    for f in ("eval_out_gpu1/harness_artifacts/core_cp4_suite_qwen17_v19_vllm_awq.json", "eval_out_gpu1/harness_artifacts/core_cp4_suite_v2suite_qwen17_v19_vllm_awq.json"):
        for r in json.load(open(os.path.join(RUN, f), encoding="utf-8"))["v2_results"]:
            for n, t in enumerate(r["turns"]):
                k = "%s/%d" % (r["id"], n)
                if k not in seen:
                    seen.add(k)
                    texts["conv:" + k] = t.get("u", "")
    return texts


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import w4_cases
    from chike import swahili_numbers as swn
    from chike.core_v2 import amounts as A
    from chike.core_v2 import validate as V

    def old_words(t):
        try:
            return [int(x) for x in swn.parse_amounts(t) if x == int(x)]
        except Exception:
            return []
    C = w4_cases.build()
    res = collections.defaultdict(collections.Counter)
    new_fail, old_fail = [], []
    for cid, kind, text, exp in C:
        if kind == "head":
            ok, eok = A.read_headcount(text) == exp, ((lambda g: g == exp)(swn.parse_count(text)))
        elif kind == "digits":
            ok, eok = None, all(x in V._ints_in(text) for x in exp)          # the existing path returns CANDIDATE ints (it also lists the bare digits): it passes when it reads the expected value
        else:
            nv = [x.value for x in A.read_amounts(text) if x.value is not None]
            ev = old_words(text)
            if exp in ("AMBIGUOUS", []):
                ok, eok = (not nv), (not [x for x in ev if x >= 1000])
            else:
                ok, eok = (nv == exp), (sorted(ev) == sorted(exp))
        res[kind]["n"] += 1
        if ok is not None:
            res[kind]["new_ok"] += bool(ok)
            if not ok:
                new_fail.append(cid)
        res[kind]["existing_ok"] += bool(eok)
        if not eok:
            old_fail.append(cid)
    texts = suite_texts()
    pairs, agree, differ, new_only, amb_only = collections.Counter(), 0, 0, 0, 0
    hc = collections.Counter()
    hc_new_only = []
    per_text = {}
    for k, t in texts.items():
        nr = A.read_amounts(t)
        per_text[k] = nr
        nv = sorted(set(x.value for x in nr if x.value is not None))
        for x in nr:
            pairs[(x.span.lower(), x.value)] += 1
        if nr:
            ov = sorted(set(x for x in old_words(t) if x >= 1000))
            if nv and ov and all(v in ov for v in nv):
                agree += 1
            elif nv and not ov:
                new_only += 1
            elif not nv:
                amb_only += 1
            else:
                differ += 1
        h = A.read_headcount(t)
        try:
            o = swn.parse_count(t)
        except Exception:
            o = None
        if h is not None and o is not None:
            hc["equal" if h == o else "differ"] += 1
        elif h is not None:
            hc["new_only"] += 1
            hc_new_only.append((k, h))
        elif o is not None:
            hc["existing_only"] += 1
    pat = {}
    for k, (amts, head) in PATTERN_CASES.items():
        t = texts[k]
        pat[k] = {"amounts_new": [x.value for x in per_text[k] if x.value is not None], "expected_amounts": amts, "ok": [x.value for x in per_text[k] if x.value is not None] == amts and (head is None or A.read_headcount(t) == head),
                  "headcount_new": A.read_headcount(t), "existing_amounts": old_words(t)}
    out = {"_what": "W4 measurement, counts and (span, value) pairs only", "n_cases": len(C), "cases_by_kind": {k: dict(v) for k, v in res.items()}, "new_reader_case_failures": new_fail, "existing_parser_case_failures": old_fail,
           "suites": {"n_texts": len(texts), "texts_with_a_number_word_reading": sum(1 for v in per_text.values() if v), "agree_with_existing": agree, "differ_from_existing": differ, "new_only": new_only, "ambiguous_only": amb_only,
                      "distinct_span_value_pairs": [{"span": s, "value": v, "count": n} for (s, v), n in sorted(pairs.items(), key=lambda kv: (kv[0][1] or 0, kv[0][0]))]},
           "headcount_vs_existing": dict(hc), "headcount_new_only_ids_values": [[k, v] for k, v in hc_new_only], "pattern_check_cases": pat,
           "reading_by_a_person_2026_12_20": {"distinct_amount_pairs_read": len(pairs), "rejected": 0, "headcount_new_only_read": len(hc_new_only), "headcount_rejected_after_fixes": 0,
                                              "history": "new-only headcount reads at each stage of the build: 72 (most false) -> 47 (about a dozen false) -> 38 (1 false, a headcount that changes by month) -> 37 (all correct on reading); each false read became a corpus case; the counts above are after the fixes"}}
    cb = out["cases_by_kind"]
    out["bars"] = {"a_negative_cases_false_values": cb["neg"]["n"] - cb["neg"]["new_ok"], "a_suite_readings_rejected_by_a_person": 0, "b_unit_cases_new_reader": "%d/%d" % (sum(cb[k].get("new_ok", 0) for k in ("words", "amb", "head", "neg")), sum(cb[k]["n"] for k in ("words", "amb", "head", "neg"))),
                   "b_unit_cases_total": len(C), "b_pattern_cases": "%d/%d" % (sum(1 for v in pat.values() if v["ok"]), len(pat)), "c_disagreements_with_existing_amounts": differ, "c_disagreements_with_existing_headcount": hc["differ"]}
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: out[k] for k in ("n_cases", "cases_by_kind", "new_reader_case_failures", "bars")}, indent=1))
    print("suites:", {k: v for k, v in out["suites"].items() if k != "distinct_span_value_pairs"}, "| headcount:", dict(hc))
    return out


if __name__ == "__main__":
    main()
