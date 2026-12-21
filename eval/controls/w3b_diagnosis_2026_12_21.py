# -*- coding: utf-8 -*-
"""W3b FAIL DIAGNOSIS (2026-12-21), offline, DIAGNOSIS ONLY: no fix, no new row, no wording change. Input: eval/results/w3b_retrieval_measure_2026_12_21.json (the founder's uploaded run, HF commit 57b872655a).
Rules fixed BEFORE they are applied (stated here, applied below):
  b) STATUS of a key in v20: NEW (in scripts/v20_index_rows.json new_rows), REWRITTEN (in rewrites), REMOVED (in removed), else UNCHANGED.
  c) TOPIC FAMILY of a key: the topic column of docs/chike_coverage_grid.md when the key is listed there; otherwise 'prefix:' + the key's first underscore-token lower-cased. Two keys are the SAME family iff the family strings are equal.
     Keys with no grid topic are counted and reported (the rule is coarse on them).
  d) ASK-LED: a row text opens with a question when its first sentence (text up to the first '.', '?' or '!') ends in '?'. 'Lead added in v20' = the v20 text opens with a question and the v19 text of the SAME key does not (a NEW key counts as added).
  e) QUERY LANGUAGE: count hits of a fixed Swahili marker list and a fixed English marker list over the lower-cased word tokens of question_sw; Swahili if no English hit, English if no Swahili hit, else mixed (both present), 'none' if neither.
  a) cannot be computed here (needs the e5 query embedding): see w3b_selected_set_2026_12_21.py. Locally only the NECESSARY condition is reported: the lost key's v20 rank is <= 4 (the selector looks at the top 4 and shows at most 3), else it is certainly DROPPED.
No eval row text is printed: ids, keys and counts only."""
import collections
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
SW = set("je ni na ya wa kwa la cha vya za kuhusu nini gani ngapi lini wapi vipi ninaweza nawezaje nahitaji kodi mfanyakazi mwajiri mshahara biashara kampuni leseni ada faini adhabu sheria nina yangu wangu langu changu hii huu hiki hizi ile".split())
EN = set("the is are what how do does can of to for a an in on and or my which when where who must should tax rate employee employer salary business company licence license fee penalty law".split())


def toks(q):
    return re.findall(r"[a-z']+", q.lower())


def lang(q):
    t = toks(q)
    s, e = sum(1 for w in t if w in SW), sum(1 for w in t if w in EN)
    return "none" if not (s or e) else "swahili" if not e else "english" if not s else "mixed"


def asks(text):
    m = re.match(r"\s*([^.?!]*)([.?!])", text or "")
    return bool(m and m.group(2) == "?")


def grid_topics():
    t = {}
    for ln in open(os.path.join(REPO, "docs", "chike_coverage_grid.md"), encoding="utf-8"):
        m = re.match(r"^\| ([A-Za-z_0-9]+) \| ([a-z_]+) \| \d", ln)
        if m:
            t[m.group(1)] = m.group(2)
    return t


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import w3b_retrieval_measure_2026_12_21 as W
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    from precompute_rag_embeddings import build_fact_texts
    R = json.load(open(os.path.join(REPO, "eval/results/w3b_retrieval_measure_2026_12_21.json"), encoding="utf-8"))
    C = R["controls"]
    live = {r["id"]: r for r in json.load(open(os.path.join(REPO, W.LIVE_GATE), encoding="utf-8"))["rows"]}
    t20, k20, _ = build_fact_texts()
    T20 = dict(zip(k20, t20))
    old = W.v19_keys_from_archive()
    T19 = dict(zip(old["keys"], old["texts"]))
    pk = json.load(open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))
    new, rew, rem = set(pk["new_rows"]), set(pk["rewrites"]), set(pk["removed"])
    topics = grid_topics()

    def fam(k):
        return topics.get(k) or "prefix:" + k.split("_")[0].lower()

    def status(k):
        return "NEW" if k in new else "REWRITTEN" if k in rew else "REMOVED" if k in rem else "UNCHANGED"

    def rows_for(group):
        out = []
        for i in sorted(group):
            c = C[i]
            k1, k20r = c["v19_rank1_key"], c["v20_rank1_key"]
            succ = W.REMOVED_SUCCESSORS.get(k1, [])
            rk = c["v20_rank_of_that_key"]
            out.append({"id": i, "v19_key": k1, "v19_key_status": status(k1), "v20_rank_of_key": rk, "necessary_for_selected_rank_le_4": (rk is not None and rk <= 4),
                        "v20_rank1_key": k20r, "v20_rank1_status": status(k20r), "same_family": fam(k1) == fam(k20r), "fam_v19": fam(k1), "fam_v20": fam(k20r),
                        "v20_rank1_opens_with_question": asks(T20.get(k20r)), "lead_added_in_v20": asks(T20.get(k20r)) and not asks(T19.get(k20r)), "lang": lang(live[i]["question_sw"])})
        return out

    lost_ids = [i for i, c in C.items() if c["lost"]]
    kept_ids = [i for i, c in C.items() if not c["lost"]]
    assert len(lost_ids) == 77 and len(kept_ids) == 166 == R["bars"]["b_zero_controls_lose_rank1"]["controls"] - 77
    L, K = rows_for(lost_ids), rows_for(kept_ids)

    def tot(rows):
        n = len(rows)
        return {"n": n, "a_proxy_rank_le_4": sum(r["necessary_for_selected_rank_le_4"] for r in rows), "a_proxy_certainly_dropped_rank_gt_4_or_none": sum(not r["necessary_for_selected_rank_le_4"] for r in rows),
                "b_v19_key_status": dict(collections.Counter(r["v19_key_status"] for r in rows)), "c_same_family": sum(r["same_family"] for r in rows), "c_different_family": sum(not r["same_family"] for r in rows),
                "c_keys_without_grid_topic": sum(1 for r in rows for f in (r["fam_v19"], r["fam_v20"]) if f.startswith("prefix:")),
                "d_v20_rank1_opens_with_question": sum(r["v20_rank1_opens_with_question"] for r in rows), "d_lead_added_in_v20": sum(r["lead_added_in_v20"] for r in rows),
                "d_v20_rank1_status": dict(collections.Counter(r["v20_rank1_status"] for r in rows)), "e_lang": dict(collections.Counter(r["lang"] for r in rows))}
    mag = collections.defaultdict(list)
    for r in L:
        mag[r["v20_rank1_key"]].append(r)
    magnet = sorted(({"key": k, "took": len(v), "status": status(k), "opens_with_question": asks(T20.get(k)), "lead_added_in_v20": asks(T20.get(k)) and not asks(T19.get(k)),
                      "same_family_count": sum(x["same_family"] for x in v), "ids": [x["id"] for x in v]} for k, v in mag.items() if len(v) >= 2), key=lambda m: -m["took"])
    out = {"lost": tot(L), "unchanged_sanity": tot(K), "magnets_ge2": magnet, "lost_rows": L}
    json.dump(out, open(os.path.join(REPO, "eval/results/w3b_diagnosis_2026_12_21.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("lost", "unchanged_sanity")}, ensure_ascii=False, indent=1))
    print("MAGNETS (>=2 lost controls):")
    for m in magnet:
        print("  %-52s took %d  %-9s question-lead=%s added_in_v20=%s same_family=%d" % (m["key"], m["took"], m["status"], m["opens_with_question"], m["lead_added_in_v20"], m["same_family_count"]))


if __name__ == "__main__":
    main()
