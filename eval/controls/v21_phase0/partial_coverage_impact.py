# -*- coding: utf-8 -*-
"""v21 phase 0e: PARTIAL COVERAGE MEASUREMENT IMPACT (founder decision A, 2026-12-26). Offline, no model, no GPU. COUNTS AND IDS ONLY; no file or bar is changed. Non-sealed sets only (sealed v20 / v21 are never read).
DEFINITIONS (stated because every count depends on them):
  * "partial coverage" = a MULTI-PART question where the shown facts answer some parts and not all. Where the shown facts are on disk (valid split, DEV set) the project's own pure detector `scripts/qwen17/v19_parts.py`
    (`items`, `second_ask_parts`, `SECTION_ASK`, `unanswered`) decides which parts a shown fact set covers; it recognises only the SECTION ask, the ITEM pair "A na B <ask>" and the ", na X ni kipi" second ask, so every count is a LOWER BOUND.
  * Where facts are retrieved at run time (gate 400, hold-outs) the writer's own frame flag `multi_part` (the v20 run artifacts) marks multi-part questions; whether a part was actually uncovered is only visible in the reply (an S1 line "Sina taarifa kuhusu ...").
Run: python -I eval/controls/v21_phase0/partial_coverage_impact.py"""
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import v19_parts as VP  # noqa: E402

RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z")
FACT_BLOCK = re.compile(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", re.S)
S1 = re.compile(r"Sina taarifa kuhusu", re.I)


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def facts_of(messages):
    m = FACT_BLOCK.search(messages[1]["content"])
    return [re.sub(r"^\d+\.\s*", "", x.strip()) for x in (m.group(1).split("\n") if m else []) if x.strip()]


def parts_of(question):
    """[(phrase, content words)] the detector recognises as separate asks of the question (section ask counted as a part)."""
    ps = [(p, cw) for p, cw in VP.items(question)] + [(p, cw) for p, cw in VP.second_ask_parts(question)]
    if VP.SECTION_ASK.search(question or ""):
        ps.append((VP.SECTION_PHRASE, []))
    return ps


_ASKS = ("ngapi", "lini", "gani", "nini", "vipi", "wapi", "nani", "kipi", "ipi", "zipi", "kiasi gani", "siku ngapi")
_CONJ = re.compile(r"\b(?:na pia|pamoja na|halafu|tena|na je)\b|,\s*na\s+\w+\s+(?:ni|ndiyo)\b", re.I)


def broad_multi_part(question):
    """BROAD HEURISTIC (a different, looser detector; unverified, reported beside the project's strict one): a conjunction cue, or two DIFFERENT ask words in one question."""
    q = (question or "").lower()
    asks = {a for a in ("ngapi", "lini", "gani", "nini", "vipi", "wapi", "nani", "kipi", "ipi", "zipi") if re.search(r"\b%s\b" % a, q)}
    return bool(_CONJ.search(q)) or len(asks) >= 2


def coverage(question, facts):
    """(n_parts, n_uncovered): parts the detector finds and how many no shown fact covers. A multi-part question has n_parts >= 2; PARTIAL = 1 <= n_uncovered < n_parts."""
    ps = parts_of(question)
    owed = VP.unanswered(question, facts, "")
    return len(ps), len(owed)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = {}

    # ---- the valid split (v20 valid = v19 valid, byte-identical) ----------------------------------------------------------------------------------------------------------------------
    valid = jl(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"))
    preds = json.load(open(os.path.join(RUN, "eval_out_gpu0", "valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
    A = collections.defaultdict(list)
    for r in valid:
        if r["kind"] != "answer":
            continue
        gold = json.loads(r["messages"][-1]["content"])
        facts = facts_of(r["messages"])
        n_parts, n_owed = coverage(r["question"], facts)
        if gold.get("covers") and S1.search(gold.get("answer", "")):
            A["gold_covers_true_with_S1_line"].append(r["id"])
        if n_parts >= 2 and 0 < n_owed < n_parts:
            A["detector_partial__gold_covers_%s" % ("true" if gold.get("covers") else "false")].append(r["id"])
        if n_parts >= 2:
            A["detector_multi_part__gold_covers_%s" % ("true" if gold.get("covers") else "false")].append(r["id"])
    A["gold_covers_true_with_any_Sina_taarifa"] = [r["id"] for r in valid if r["kind"] == "answer" and json.loads(r["messages"][-1]["content"]).get("covers") and "Sina taarifa" in json.loads(r["messages"][-1]["content"]).get("answer", "")]
    bm = collections.defaultdict(list)
    for r in valid:
        if r["kind"] == "answer" and broad_multi_part(r["question"]):
            bm["broad_heuristic_multi_part__gold_covers_%s" % ("true" if json.loads(r["messages"][-1]["content"]).get("covers") else "false")].append(r["id"])
    A.update(bm)
    out["valid"] = {k: {"n": len(v), "ids": v} for k, v in sorted(A.items())}
    # v20's prediction on the gold-true S1 rows
    pc = collections.Counter()
    for i in A["gold_covers_true_with_S1_line"]:
        try:
            pr = json.loads(preds[i]) if isinstance(preds[i], str) and preds[i].strip().startswith("{") else {}
        except ValueError:
            pr = {}
        p = None
        for key in ("covers",):
            p = pr.get(key)
        pc["v20_predicted_covers_%s" % p] += 1
    out["valid"]["v20_prediction_on_the_gold_true_S1_rows"] = dict(pc)

    # ---- the gate 400 (judge400): the writer's frame flag + the reply's S1 line ---------------------------------------------------------------------------------------------------
    g = json.load(open(os.path.join(RUN, "eval_out_gpu1", "gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
    mp = sorted(i for i, r in g.items() if ((r.get("v2") or {}).get("frame_v2") or {}).get("multi_part"))
    s1 = sorted(i for i, r in g.items() if S1.search(r.get("reply") or ""))
    gb = sorted(r["id"] for r in jl(os.path.join(REPO, "eval", "accuracy_gate", "eval_questions_001.jsonl")) + jl(os.path.join(REPO, "eval", "accuracy_gate", "eval_questions_002_additions.jsonl")) + jl(os.path.join(REPO, "eval", "accuracy_gate", "eval_questions_003.jsonl")) if broad_multi_part(r["question_sw"]))
    out["gate400"] = {"broad_heuristic_multi_part_questions": {"n": len(gb), "ids": gb}, "multi_part_by_frame": {"n": len(mp), "ids": mp}, "reply_carries_an_S1_line": {"n": len(s1), "ids": s1}, "S1_line_and_multi_part": sorted(set(s1) & set(mp)),
                      "S1_line_and_NOT_multi_part": sorted(set(s1) - set(mp)), "founder_named_spurious_tail_ids": ["eval_120", "eval_159", "eval_268", "eval_381", "eval_382"]}
    assert set(out["gate400"]["founder_named_spurious_tail_ids"]) <= set(s1)

    # ---- the hold-outs (the v20 run artifact): turns with a multi_part frame, and replies with an S1 line ---------------------------------------------------------------------------------
    h = json.load(open(os.path.join(RUN, "eval_out_gpu0", "harness_artifacts", "holdout_v1_v2_qwen17_v20_vllm_awq.json"), encoding="utf-8"))
    hv = {"multi_part_turns": [], "S1_turns": [], "turns": 0}
    for res in h["results"]:
        for n, t in enumerate(res["turns"]):
            hv["turns"] += 1
            if (t.get("frame") or {}).get("multi_part"):
                hv["multi_part_turns"].append("%s#%d" % (res["id"], n))
            if S1.search(t.get("reply") or ""):
                hv["S1_turns"].append("%s#%d" % (res["id"], n))
    out["holdouts_run_artifact"] = {"turns": hv["turns"], "multi_part_by_frame": {"n": len(hv["multi_part_turns"]), "ids": hv["multi_part_turns"]}, "reply_carries_an_S1_line": {"n": len(hv["S1_turns"]), "ids": hv["S1_turns"]}}
    for fn in ("holdout_v1.jsonl", "holdout_v2.jsonl"):
        p = os.path.join(REPO, "eval", "conversation", "holdout_founder", fn)
        if os.path.exists(p):
            n = 0
            for r in jl(p):
                for t in r["turns"]:
                    if parts_of(t["u"]) and len(parts_of(t["u"])) >= 2:
                        n += 1
            out["holdouts_run_artifact"]["detector_multi_part_turns_in_" + fn] = n

    # ---- the conversation suites -----------------------------------------------------------------------------------------------------------------------------------------------------------------
    cv = {}
    for fn in ("suite_2026_12_02.jsonl", "suite_2026_12_04.jsonl"):
        ids, n_conv = [], 0
        s1_expect = []
        for r in jl(os.path.join(REPO, "eval", "conversation", fn)):
            n_conv += 1
            for k, t in enumerate(r["turns"]):
                if len(parts_of(t["u"])) >= 2:
                    ids.append("%s#%d" % (r["id"], k))
                if any("taarifa" in x.lower() for x in (t.get("contains") or []) + (t.get("not_contains") or [])):
                    s1_expect.append("%s#%d" % (r["id"], k))
        cv[fn] = {"conversations": n_conv, "detector_multi_part_turns": {"n": len(ids), "ids": ids}, "turns_whose_expectation_names_an_S1_line": s1_expect}
    for fn in cv:
        n = 0
        ids = []
        for r in jl(os.path.join(REPO, "eval", "conversation", fn)):
            for k, t in enumerate(r["turns"]):
                if broad_multi_part(t["u"]):
                    ids.append("%s#%d" % (r["id"], k))
        cv[fn]["broad_heuristic_multi_part_turns"] = {"n": len(ids), "ids": ids}
    out["conversations"] = cv

    # ---- the DEV set (frozen) and the rebuilt abstain candidate -----------------------------------------------------------------------------------------------------------------------------
    texts_by_key = {}
    from scripts.precompute_rag_embeddings import build_fact_texts
    t, k, _ = build_fact_texts()
    texts_by_key = dict(zip(k, t))
    dev = json.load(open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_items.json"), encoding="utf-8"))["items"]
    dd = {"detector_multi_part_items": [], "partial_items_by_shape": []}
    for it in dev:
        if len(parts_of(it["question"])) >= 2:
            dd["detector_multi_part_items"].append("%s(%s)" % (it["item_id"], it["kind"]))
            for s, sh in it["shapes"].items():
                n_parts, n_owed = coverage(it["question"], [texts_by_key[x] for x in sh["fact_keys"]])
                if 0 < n_owed < n_parts:
                    dd["partial_items_by_shape"].append("%s(%s)_k%s" % (it["item_id"], it["kind"], s))
    dd["broad_heuristic_multi_part_items"] = ["%s(%s)" % (it["item_id"], it["kind"]) for it in dev if broad_multi_part(it["question"])]
    dd["founder_advisor_flagged_two_part_item"] = {"dev21_016": "labelled ABSTAIN; the shown fact answers the WCF part only (advisor: AMBIGUOUS)"}
    out["dev_v21_frozen"] = dd

    json.dump(out, open(os.path.join(HERE, "partial_coverage_impact_out.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    brief = {"valid": {k2: v["n"] for k2, v in out["valid"].items() if isinstance(v, dict) and "n" in v}, "valid_v20_prediction": out["valid"]["v20_prediction_on_the_gold_true_S1_rows"],
             "gate400": {"multi_part": len(mp), "S1_replies": len(s1), "S1_and_multi_part": len(out["gate400"]["S1_line_and_multi_part"]), "S1_not_multi_part": len(out["gate400"]["S1_line_and_NOT_multi_part"])},
             "holdouts": {k2: (v["n"] if isinstance(v, dict) else v) for k2, v in out["holdouts_run_artifact"].items()},
             "conversations": {fn: {"conversations": v["conversations"], "multi_part_turns": v["detector_multi_part_turns"]["n"], "S1_expectations": len(v["turns_whose_expectation_names_an_S1_line"])} for fn, v in cv.items()},
             "valid_broad": {k2: v["n"] for k2, v in out["valid"].items() if isinstance(v, dict) and "n" in v and k2.startswith("broad")}, "gate_broad": out["gate400"]["broad_heuristic_multi_part_questions"]["n"], "conv_broad": {fn: v["broad_heuristic_multi_part_turns"]["n"] for fn, v in cv.items()}, "dev_broad": len(dd["broad_heuristic_multi_part_items"]), "dev": {"multi_part_items": len(dd["detector_multi_part_items"]), "partial_by_shape": len(dd["partial_items_by_shape"])}}
    print(json.dumps(brief, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
