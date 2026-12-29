# -*- coding: utf-8 -*-
"""PC8 BLAST RADIUS, offline: every stored text the worked-equation rule could touch, before and after. Ids, figures and counts only. No model, nothing sealed read.
POPULATIONS (R22): (1) V4 as stage 2 measures it: the stored v20 predictions on the valid split, with their questions and shown facts (this is where the bar is); (2) the answer targets of the v20 train split (correct by build): the rule must accuse
none; (3) the 400 stored v20 gate replies: only the 'false equation' half can be read there, because the shown facts were not stored; (4) the v21 COMPUTE drafts of session T3, when given with --compute FILE (jsonl): what the rule is for."""
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "eval", "results", "price_pc8_worked_equation_2026_12_29.json")
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z")


def _jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _answer(text):
    try:
        v = json.loads(text)
        return v.get("answer") or "" if isinstance(v, dict) else ""
    except Exception:                                                            # noqa: BLE001
        return ""


def measure(items):
    """items: [(id, question, facts, answer)] -> counts and ids. `before` is the rule without PC8."""
    from chike import worked_equation as WE
    from chike.core_v2 import checker
    before, accepted, false, still = [], [], [], []
    for i, q, facts, a in items:
        texts = list(facts) + [q]
        allowed = set().union(*[checker.numbers(t) for t in texts])
        un = sorted(checker.numbers(a) - allowed)
        worked, bad = WE.settle(a, texts)
        after = sorted({n for n in un if n not in worked} | set(bad))
        if un:
            before.append(i)
        if after:
            still.append(i)
        if bad:
            false.append([i, bad])
        if un and not after:
            accepted.append([i, un])
    return {"rows": len(items), "flagged_before": len(before), "flagged_after": len(still), "now_accepted": accepted, "false_equation": false, "newly_flagged": sorted(set(still) - set(before))}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    argv = sys.argv[1:] if argv is None else argv
    out = {"_what": __doc__.splitlines()[0]}
    valid = {r["id"]: r for r in _jsonl(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl")) if r["kind"] == "answer"}
    preds = json.load(open(os.path.join(RUN, "eval_out_gpu0", "valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
    out["1_v4_stored_v20_predictions"] = measure([(i, r["question"], r["facts"], _answer(preds[i])) for i, r in valid.items() if i in preds])
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import eval_scoring as V20
    import eval_scoring_v21 as V21
    k, rows = "answer_figures_not_in_question_or_facts", list(valid.values())
    out["1b_v4_by_the_scorers_themselves"] = {"rows": len(rows), "v20_scorer": V20.score(rows, preds)[k]["n"], "v21_scorer": V21.score(rows, preds)[k]["n"]}
    train = [r for r in _jsonl(os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl")) if r["kind"] == "answer"]
    out["2_v20_train_targets"] = measure([(r["id"], r["question"], r["facts"], _answer(r["messages"][-1]["content"])) for r in train])
    from chike import worked_equation as WE
    gate = json.load(open(os.path.join(RUN, "eval_out_gpu1", "gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
    out["3_gate400_replies_false_equations_only"] = {"rows": len(gate), "with_an_equation": sum("=" in (r["reply"] or "") for r in gate.values()), "false_equation": [[i, b] for i, r in gate.items() for b in [WE.settle(r["reply"], [])[1]] if b]}
    if "--compute" in argv:
        rows = _jsonl(argv[argv.index("--compute") + 1])
        rows = [r for r in rows if "=" in _answer(r["messages"][-1]["content"])]
        out["4_v21_t3_compute_drafts"] = measure([(r["id"], r["question"], r["facts"], _answer(r["messages"][-1]["content"])) for r in rows])
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for k, v in out.items():
        if isinstance(v, dict):
            print(k, {a: (b if isinstance(b, int) else len(b)) for a, b in v.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
