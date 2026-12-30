# -*- coding: utf-8 -*-
"""v21 phase 0d: ABSTAIN-LABEL AUDIT (founder 2026-12-25). Offline, deterministic, NO model, no GPU. Non-sealed only (sealed v20 is never read).
HYPOTHESIS: abstain labels were authored as "nothing answers" when the index lacked the fact; the v20.1 index now holds an answering row, so some abstain rows (train, valid, DEV) SHOW a fact that answers the question.
FLAG RULES (a row is flagged when any fires; the reasons are recorded):
  (i)   a shown fact's embedded LEADING QUESTION (text up to the first '?', within 220 chars) is near the row's question: word-set Jaccard >= LEAD_W or char-3-gram Jaccard >= LEAD_C (both scores reported);
  (ii)  the row's question (normalised) appears elsewhere (authored question files, any v19 / v20 train / valid / DEV answer row) as an ANSWER wording whose expected key is among the shown facts' keys;
  (iii) the row's authored question declared a key (the authored item's answering_keys, or the row's own `source` key) that exists in the v20.1 index and whose text IS shown.
Shown fact -> key is exact match of the normalised fact text to the v20.1 index texts (scripts.precompute_rag_embeddings.build_fact_texts); an unmapped fact is counted (stale text).
THRESHOLDS are calibrated on the founder's spot-sample verdicts on the DEV set (5 BAD-LABEL + 1 ambiguous vs 2 OK abstain items), reported with the recall on those, never tuned further.
Run: python -I eval/controls/v21_phase0/abstain_label_audit.py   (writes abstain_label_audit_out.json and docs/review/abstain_label_audit_sample.md)"""
import collections
import glob
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

LEAD_W = 0.5                    # word-set Jaccard, leading question vs row question
LEAD_C = 0.55                   # char-3-gram Jaccard
NEAR_ANS = 0.85                 # word Jaccard for the near-duplicate form of rule (ii)
SEED = 20261226
KNOWN_BAD = ["dev21_041", "dev21_058", "dev21_011", "dev21_073", "dev21_175"]    # founder spot-sample 2026-12-25: BAD-LABEL
KNOWN_AMBIG = ["dev21_091"]
KNOWN_OK = ["dev21_075", "dev21_021"]

norm = lambda s: " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())  # noqa: E731
FACT_BLOCK = re.compile(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", re.S)


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def shown_facts(messages):
    m = FACT_BLOCK.search(messages[1]["content"])
    out = []
    for line in (m.group(1).split("\n") if m else []):
        line = line.strip()
        if line:
            out.append(re.sub(r"^\d+\.\s*", "", line))
    return out


def w(s):
    return frozenset(norm(s).split())


def c3(s):
    s = norm(s)
    return frozenset(s[i:i + 3] for i in range(max(len(s) - 2, 0)))


def jac(a, b):
    return len(a & b) / len(a | b) if (a or b) else 0.0


def lead_q(text):
    i = text.find("?")
    return text[:i + 1] if 0 <= i <= 220 else None


def setup(T=None):
    """T: {key: text} of another index than the served one (the v21 builders pass the frozen v21 index)."""
    if T is None:
        from scripts.precompute_rag_embeddings import build_fact_texts
        texts, keys, _ = build_fact_texts()
        T = dict(zip(keys, texts))
    BYTEXT = {norm(t): k for k, t in T.items()}

    def key_of(f):
        return BYTEXT.get(norm(f))

    # ---- answer wordings -> expected keys (rule ii) -------------------------------------------------------------------------------------------------------------------------
    ANS = collections.defaultdict(set)
    QDIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")
    DECL = {}                                                       # authored id -> declared keys (rule iii)
    for p in glob.glob(os.path.join(QDIR, "q_*.json")):
        for it in json.load(open(p, encoding="utf-8"))["items"]:
            DECL[it["id"]] = list(it.get("answering_keys") or [])
            if it["rule"] in ("A", "R", "M", "TA", "SM", "SZ", "SC"):
                for k in it.get("answering_keys") or []:
                    ANS[norm(it["q"])].add(k)
    DS = {}
    for v in ("v19", "v20"):
        for f in ("train", "valid"):
            DS[(v, f)] = jl(os.path.join(REPO, "datasets", "qwen17_" + v, f + ".jsonl"))
    for rows in DS.values():
        for r in rows:
            if r["kind"] == "answer" and json.loads(r["messages"][-1]["content"]).get("covers") is True:
                s = r.get("source") or ""
                for part in s.replace("ap:", "").split("+"):
                    if part in T:
                        ANS[norm(r["question"])].add(part)
                for ft in shown_facts(r["messages"]):                # the key of the fact the reply states (a covers=true row's answer is one of the shown facts)
                    if r.get("answer") and norm(r["answer"]) == norm(ft) and key_of(ft):
                        ANS[norm(r["question"])].add(key_of(ft))
    ANS_Q = list(ANS)

    def flag(question, facts, declared, src):
        keys_shown = [key_of(f) for f in facts]
        shown = {k for k in keys_shown if k}
        reasons, lead = [], {"w": 0.0, "c": 0.0}
        qw, qc = w(question), c3(question)
        for f in facts:
            lq = lead_q(f)
            if lq:
                sw, sc = jac(qw, w(lq)), jac(qc, c3(lq))
                lead["w"], lead["c"] = max(lead["w"], sw), max(lead["c"], sc)
        if lead["w"] >= LEAD_W or lead["c"] >= LEAD_C:
            reasons.append("i")
        nq = norm(question)
        hit = ANS.get(nq, set()) & shown
        if not hit:
            for aq in ANS_Q:                                        # the near-duplicate form
                if aq != nq and jac(qw, frozenset(aq.split())) >= NEAR_ANS and ANS[aq] & shown:
                    hit = ANS[aq] & shown
                    break
        if hit:
            reasons.append("ii")
        dk = [k for k in (declared or []) if k in T and k in shown]
        if src:
            for part in src.replace("ap:", "").split("+"):
                if part in T and part in shown:
                    dk.append(part)
        if dk:
            reasons.append("iii")
        qcw = {t for t in norm(question).split() if len(t) >= 4}
        cover = max((len(qcw & set(norm(f).split())) / len(qcw) for f in facts), default=0.0) if qcw else 0.0
        return {"reasons": reasons, "zanzibar_cue": bool(re.search(r"zanzibar|unguja|pemba|visiwani|zanzibari", norm(question))), "content_word_cover": round(cover, 3), "lead_word_jaccard": round(lead["w"], 3), "lead_char3_jaccard": round(lead["c"], 3), "unmapped_facts": sum(1 for k in keys_shown if not k),
                "keys_shown": sorted(shown), "hit_keys": sorted(hit) + sorted(set(dk))}

    return T, key_of, DECL, DS, flag, ANS


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")        # a script's main() may set up its world; the import may not (R40)
    T, key_of, DECL, DS, flag, ANS = setup()

    def tag(r):
        return {"rule": r.get("rule_id"), "item_rule": r.get("w6_item_rule"), "topic": r.get("topic") or "-"}

    # ---- the rows -----------------------------------------------------------------------------------------------------------------------------------------------------------
    rows_out = {}
    for (v, f), rows in DS.items():
        L = []
        for r in rows:
            if r["kind"] != "answer" or json.loads(r["messages"][-1]["content"]).get("covers") is not False:
                continue
            fs = shown_facts(r["messages"])
            decl = DECL.get(r.get("qid")) if r.get("qid") else None
            L.append(dict(id=r["id"], question=r["question"], facts=fs, n_facts=len(fs), **tag(r), **flag(r["question"], fs, decl, r.get("source"))))
        rows_out["%s_%s" % (v, f)] = L
    items = json.load(open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_items.json"), encoding="utf-8"))["items"]
    dev = []
    for it in items:
        if it["kind"] != "abstain":
            continue
        decl = DECL.get(it["source_id"])
        for k in ("1", "2", "3"):
            fk = it["shapes"][k]["fact_keys"]
            fs = [T[x] for x in fk]
            dev.append(dict(id=it["item_id"] + "_k" + k, item=it["item_id"], question=it["question"], facts=fs, n_facts=int(k), rule=it["authored_rule"], item_rule=it["authored_rule"], topic=it["topic"],
                            **flag(it["question"], fs, decl, None)))
    rows_out["dev_abstain"] = dev

    # ---- calibration on the founder's verdicts (the 1-fact prompt, as the founder saw it) -----------------------------------------------------------------------------------
    D1 = {d["item"]: d for d in dev if d["n_facts"] == 1}
    calib = {"known_bad": {i: D1[i]["reasons"] or "NOT FLAGGED" for i in KNOWN_BAD}, "known_ambiguous": {i: D1[i]["reasons"] or "NOT FLAGGED" for i in KNOWN_AMBIG},
             "known_ok": {i: D1[i]["reasons"] or "NOT FLAGGED" for i in KNOWN_OK},
             "scores_1fact": {i: (D1[i]["lead_word_jaccard"], D1[i]["lead_char3_jaccard"]) for i in KNOWN_BAD + KNOWN_AMBIG + KNOWN_OK}}
    calib["supplementary_content_word_cover_1fact(not a flag rule)"] = {i: D1[i]["content_word_cover"] for i in KNOWN_BAD + KNOWN_AMBIG + KNOWN_OK}
    calib["recall_on_known_bad"] = "%d of %d" % (sum(1 for i in KNOWN_BAD if D1[i]["reasons"]), len(KNOWN_BAD))
    calib["false_flags_on_known_ok"] = "%d of %d" % (sum(1 for i in KNOWN_OK if D1[i]["reasons"]), len(KNOWN_OK))

    # ---- counts ---------------------------------------------------------------------------------------------------------------------------------------------------------------
    flips = set(json.load(open(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "abstain_balance_out.json"), encoding="utf-8"))["flip_ids"])
    valid = {r["id"]: r for r in DS[("v20", "valid")]}
    flip_q = {i: valid[i]["question"] for i in flips}
    flip_src = collections.Counter()
    for i in flips:
        for part in (valid[i].get("source") or "").replace("ap:", "").split("+"):
            flip_src[part] += 1

    def counts(L):
        fl = [x for x in L if x["reasons"]]
        by = lambda f: dict(sorted(collections.Counter(f(x) for x in fl).items(), key=lambda kv: -kv[1]))  # noqa: E731
        tot = lambda f: dict(sorted(collections.Counter(f(x) for x in L).items(), key=lambda kv: -kv[1]))  # noqa: E731
        return {"abstain_rows": len(L), "flagged": len(fl), "flagged_share": round(len(fl) / max(len(L), 1), 3),
                "by_reason": {r: sum(1 for x in fl if r in x["reasons"]) for r in ("i", "ii", "iii")},
                "flagged_by_rule_id": by(lambda x: x["rule"]), "rows_by_rule_id": tot(lambda x: x["rule"]),
                "flagged_by_item_rule": by(lambda x: str(x["item_rule"])), "rows_by_item_rule": tot(lambda x: str(x["item_rule"])),
                "flagged_by_n_facts": by(lambda x: x["n_facts"]), "rows_by_n_facts": tot(lambda x: x["n_facts"]),
                "flagged_by_topic": by(lambda x: x["topic"]), "rows_by_topic": tot(lambda x: x["topic"]),
                "flagged_with_a_zanzibar_cue_in_the_question": sum(1 for x in fl if x["zanzibar_cue"]), "flagged_without_a_zanzibar_cue": sum(1 for x in fl if not x["zanzibar_cue"]),
                "flagged_by_rule_id_without_zanzibar_cue": dict(sorted(collections.Counter(x["rule"] for x in fl if not x["zanzibar_cue"]).items(), key=lambda kv: -kv[1])),
                "flagged_without_zanzibar_cue_by_reason": {r: sum(1 for x in fl if not x["zanzibar_cue"] and r in x["reasons"]) for r in ("i", "ii", "iii")},
                "supplementary_unflagged_with_content_word_cover_ge_0.8": sum(1 for x in L if not x["reasons"] and x["content_word_cover"] >= 0.8),
                "rows_with_an_unmapped_fact": sum(1 for x in L if x["unmapped_facts"])}

    out = {"thresholds": {"lead_word_jaccard": LEAD_W, "lead_char3_jaccard": LEAD_C, "near_answer_word_jaccard": NEAR_ANS}, "calibration_on_dev_spot_sample": calib,
           "counts": {k: counts(v) for k, v in rows_out.items()}}
    # DEV counted per item (the 1-fact prompt) as well
    out["counts"]["dev_abstain_items_1fact"] = counts([x for x in dev if x["n_facts"] == 1])
    out["counts"]["dev_abstain_items_any_shape"] = {"items": len({x["item"] for x in dev}), "items_flagged_in_some_shape": len({x["item"] for x in dev if x["reasons"]})}

    # ---- overlap with the 133 valid flips -------------------------------------------------------------------------------------------------------------------------------------
    ov = {}
    for name in ("v20_train", "v19_train"):
        fl = [x for x in rows_out[name] if x["reasons"]]
        fk = collections.Counter(k for x in fl for k in x["hit_keys"])
        ov[name] = {"flagged_rows": len(fl),
                    "flagged_rows_whose_answering_key_is_the_source_key_of_a_flipped_valid_row": sum(1 for x in fl if any(flip_src.get(k) for k in x["hit_keys"])),
                    "distinct_hit_keys": len(fk), "distinct_hit_keys_that_are_a_flip_source_key": sum(1 for k in fk if flip_src.get(k)),
                    "flagged_rows_with_question_near_a_flipped_valid_question(word_jaccard>=0.5)": sum(1 for x in fl if any(jac(w(x["question"]), w(q)) >= 0.5 for q in flip_q.values()))}
    out["overlap_with_the_133_valid_flips"] = ov

    # ---- (d) abstain share by fact count, excluding flagged rows -------------------------------------------------------------------------------------------------------------
    def share(ds, excl):
        c = collections.defaultdict(lambda: [0, 0])
        flagged_ids = {x["id"] for x in rows_out[ds + "_train"] if x["reasons"]} if excl else set()
        for r in DS[(ds, "train")]:
            if r["kind"] != "answer":
                continue
            n = len(shown_facts(r["messages"]))
            ab = json.loads(r["messages"][-1]["content"]).get("covers") is False
            if r["id"] in flagged_ids:
                continue
            c[n][0] += 1
            c[n][1] += 1 if ab else 0
        return {str(n): {"answer_rows": a, "abstain_rows": b, "abstain_share": round(b / a, 3)} for n, (a, b) in sorted(c.items())}
    out["abstain_share_by_fact_count"] = {"v20_all": share("v20", False), "v20_excluding_flagged": share("v20", True), "v19_all": share("v19", False), "v19_excluding_flagged": share("v19", True)}
    json.dump(out, open(os.path.join(HERE, "abstain_label_audit_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({k: [{kk: vv for kk, vv in x.items() if kk != "facts"} for x in v] for k, v in rows_out.items()},
              open(os.path.join(HERE, "abstain_label_audit_rows_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    # ---- the review sheet: 30 flagged + 10 unflagged controls, fixed seed, batches of 10, non-sealed ---------------------------------------------------------------------------------
    rng = random.Random(SEED)
    pool = [dict(x, src="v20 train") for x in rows_out["v20_train"]] + [dict(x, src="v19 train") for x in rows_out["v19_train"]] + [dict(x, src="DEV (1-fact prompt)") for x in dev if x["n_facts"] == 1]
    flagged = [x for x in pool if x["reasons"]]
    unfl = [x for x in pool if not x["reasons"]]
    # stratify the flagged sample by rule family and source so it is not all one family
    rng.shuffle(flagged)
    rng.shuffle(unfl)
    picked = []
    byk = collections.defaultdict(list)
    for x in flagged:
        byk[(x["src"], x["rule"])].append(x)
    ks = sorted(byk, key=str)
    while len(picked) < min(30, len(flagged)):
        for k in ks:
            if byk[k] and len(picked) < 30:
                picked.append(byk[k].pop())
    ctrl = unfl[:10]
    sheet = list(picked) + ctrl
    rng.shuffle(sheet)
    md = ["# Abstain-label audit sample (2026-12-26)", "",
          "**Non-sealed only** (v19 / v20 train rows and the non-sealed DEV set). Fixed seed %d. **30 flagged rows + 10 unflagged controls, shuffled together, in 4 batches of 10; the sheet does not say which are controls.** " % SEED +
          "Each row was labelled ABSTAIN (`covers = false`: the shown facts do not answer). Question for you: **does a shown fact answer the question?** Reply per row **OK-ABSTAIN** (no shown fact answers), **BAD-LABEL** (a shown fact answers) or **AMBIGUOUS**. "
          "The flag reasons are in the answer key at the end of the sheet, to be read AFTER the verdicts.", ""]
    for b in range(0, len(sheet), 10):
        md += ["## Batch %d of %d" % (b // 10 + 1, (len(sheet) + 9) // 10), ""]
        for j, x in enumerate(sheet[b:b + 10], b + 1):
            md += ["### %d. `%s`  (%s)" % (j, x["id"], x["src"]), "- **Question:** " + x["question"], "- **Label:** ABSTAIN (`covers = false`)"]
            for n, f in enumerate(x["facts"], 1):
                md.append("- **Shown fact %d:** %s" % (n, f.replace("\n", " ")))
            md += ["- **Founder verdict:** ", ""]
    md += ["## Answer key (read after the verdicts)", "", "| # | id | controls / flagged | reasons | lead word-J | lead char3-J | zanzibar cue | hit keys |", "|---|---|---|---|---|---|---|---|"]
    ctrl_ids = {x["id"] for x in ctrl}
    for j, x in enumerate(sheet, 1):
        md.append("| %d | %s | %s | %s | %s | %s | %s | %s |" % (j, x["id"], "CONTROL (unflagged)" if x["id"] in ctrl_ids else "flagged", ",".join(x["reasons"]) or "-", x["lead_word_jaccard"], x["lead_char3_jaccard"], x["zanzibar_cue"], ", ".join(x["hit_keys"]) or "-"))
    os.makedirs(os.path.join(REPO, "docs", "review"), exist_ok=True)
    open(os.path.join(REPO, "docs", "review", "abstain_label_audit_sample.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print(json.dumps({k: out[k] for k in ("thresholds", "calibration_on_dev_spot_sample", "overlap_with_the_133_valid_flips", "abstain_share_by_fact_count")}, ensure_ascii=False, indent=1))
    for k, v in out["counts"].items():
        print(k, json.dumps({kk: vv for kk, vv in v.items() if kk in ("abstain_rows", "flagged", "flagged_share", "by_reason", "items", "items_flagged_in_some_shape")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
