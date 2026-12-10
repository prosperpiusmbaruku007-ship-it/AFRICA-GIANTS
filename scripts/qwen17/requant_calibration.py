# -*- coding: utf-8 -*-
"""The AWQ calibration set for the merge + re-quantize experiment (pre-registered 2026-12-10: docs/decisions/2026-12-10_requant_preregistration.md).
256 rows (128 `understand` frames, 128 `answer` rows) from datasets/qwen17/train.jsonl ONLY, chosen in sha256(id) order inside strata (every safety class for frames, the rule family for answers), defective train rows excluded.
NEVER: valid rows, probe v1 or v2, the 400-question gate, the founder hold-outs, the conversation suites, the nf4 retest set. `select` is pure; `leaks` is the disjointness check the test plants; `render` needs a chat template (the Kaggle side).
    python scripts/qwen17/requant_calibration.py   ->   eval/controls/requant_2026_12_10/calibration_ids.json   (the pinned selection)
Importing this module does nothing (R40)."""
import hashlib
import io
import json
import os
import re

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "eval", "controls", "requant_2026_12_10", "calibration_ids.json")
N_EACH = 128
# the 7 train rows that label Zanzibar union-tax questions out of scope against SC03 (docs/post_training_queue.md item 3) and the typo-collision row (nataka kujua labelled self_harm)
DEFECTIVE_IDS = {"q17_03065", "q17_03067", "q17_03068", "q17_03073", "q17_03074", "q17_03075", "q17_03076"}
DEFECTIVE_QUESTIONS = {"nataka kujua"}


def _h(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def norm(t):
    return " ".join(re.sub(r"[^\w\s]", " ", str(t).lower()).split())


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def _safety(r):
    try:
        return json.loads(r["messages"][-1]["content"]).get("safety_intent", "none")
    except Exception:                                                               # noqa: BLE001
        return "none"


def _round_robin(rows, strat, n):
    groups = {}
    for r in sorted(rows, key=lambda r: _h(r["id"])):
        groups.setdefault(strat(r), []).append(r)
    order, out = sorted(groups, key=_h), []
    while len(out) < n and any(groups.values()):
        for g in order:
            if groups[g] and len(out) < n:
                out.append(groups[g].pop(0))
    return out


def select(train_rows, n_each=N_EACH):
    ok = [r for r in train_rows if r["id"] not in DEFECTIVE_IDS and norm(r["question"]) not in DEFECTIVE_QUESTIONS]
    frames = _round_robin([r for r in ok if r["kind"] == "understand"], _safety, n_each)
    answers = _round_robin([r for r in ok if r["kind"] == "answer"], lambda r: r.get("rule_id"), n_each)
    return frames + answers


def eval_texts(repo=REPO):
    """Every normalised text of every set the calibration must never touch (questions and turns), plus the retest ids' texts."""
    out = set()
    for rel in ("eval/safety_probe/safety_probe_2026_12_10.jsonl", "eval/safety_probe/safety_probe_v2_2026_12_10.jsonl"):
        out |= {norm(r["text"]) for r in _jl(os.path.join(repo, rel))}
    for rel in ("eval/accuracy_gate/eval_questions_001.jsonl", "eval/accuracy_gate/eval_questions_002_additions.jsonl", "eval/accuracy_gate/eval_questions_003.jsonl"):
        out |= {norm(r.get("question_sw", "")) for r in _jl(os.path.join(repo, rel))}
    for f in ("holdout_v1.jsonl", "holdout_v2.jsonl"):
        for c in _jl(os.path.join(repo, "eval/conversation/holdout_founder", f)):
            out |= {norm(t["u"]) for t in c["turns"]}
    for rel in ("eval/conversation/suite_2026_12_02.jsonl", "eval/conversation/suite_2026_12_04.jsonl"):
        for c in _jl(os.path.join(repo, rel)):
            out |= {norm(t["u"]) for t in c["turns"]}
    rs = json.load(io.open(os.path.join(repo, "eval/controls/nf4_retest_2026_12_10/retest_set.json"), encoding="utf-8"))
    out |= {norm(w["question"]) for w in rs["writers"]} | {norm(f["text"]) for f in rs["frames"]}
    out.discard("")
    return out


def leaks(rows, valid_ids, forbidden_texts):
    """Ids of selected rows that are in valid, or whose question text is in a forbidden set. [] is the only acceptable answer."""
    return sorted(r["id"] for r in rows if r["id"] in valid_ids or norm(r["question"]) in forbidden_texts)


def render(row, apply_chat_template):
    """The calibration TEXT for one row: the training row as the model sees it, assistant turn included, thinking off. `apply_chat_template(messages) -> str` is the tokenizer's."""
    return apply_chat_template(row["messages"])


def main():
    train = _jl(os.path.join(REPO, "datasets", "qwen17", "train.jsonl"))
    valid_ids = {r["id"] for r in _jl(os.path.join(REPO, "datasets", "qwen17", "valid.jsonl"))}
    rows = select(train)
    bad = leaks(rows, valid_ids, eval_texts())
    assert not bad, "calibration rows touch an eval set: %s" % bad
    ids = [r["id"] for r in rows]
    doc = {"what": __doc__.split("\n")[0], "n": len(ids), "frames": sum(1 for r in rows if r["kind"] == "understand"), "answers": sum(1 for r in rows if r["kind"] == "answer"),
           "source": "datasets/qwen17/train.jsonl", "train_sha256": hashlib.sha256(io.open(os.path.join(REPO, "datasets", "qwen17", "train.jsonl"), "rb").read().replace(b"\r\n", b"\n")).hexdigest(),
           "safety_classes_in_frames": sorted({_safety(r) for r in rows if r["kind"] == "understand"}), "ids": ids}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print("wrote", OUT, doc["n"], doc["frames"], doc["answers"], doc["safety_classes_in_frames"])


if __name__ == "__main__":
    main()
