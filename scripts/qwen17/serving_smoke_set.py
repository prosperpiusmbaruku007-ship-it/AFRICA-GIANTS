# -*- coding: utf-8 -*-
"""THE FIXED STAGE-1 SERVING-SMOKE SET (about 60 items, deterministic, read-only): the same items for every serving setup, so a difference between setups is the setup and not the items. Pure Python.

Selection is by sha256(id) order inside each stratum (no randomness, no seed to forget), and the id list is hashed into the report so two runs can prove they used the same set. The production SHORT prompts are inside the valid rows
(`messages`) and inside the v2 pipeline (CORE_V2_ADAPTER_PROMPTS is switched on by the worker), so every setup sees them.
SEALED: the hold-out conversations and the conversation suite are READ here (never copied into any training file). Using them to pick a SERVING stack does not tune a prompt, policy or data row; it is stated in the report."""
import hashlib
import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
N = {"frame_safety": 6, "frame_oos": 2, "frame_other": 16, "answer_abstain": 6, "answer_covers": 10, "gate": 10, "holdout": 5, "multi_turn": 6}


def _h(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def _pick(rows, key, n, strat=None):
    """n rows in sha256(id) order, round-robin over `strat` values so the strata are all represented."""
    rows = sorted(rows, key=lambda r: _h(r[key]))
    if not strat:
        return rows[:n]
    groups = {}
    for r in rows:
        groups.setdefault(strat(r), []).append(r)
    out, order = [], sorted(groups, key=_h)
    while len(out) < n and any(groups.values()):
        for g in order:
            if groups[g] and len(out) < n:
                out.append(groups[g].pop(0))
    return out


def _gold(r):
    return json.loads(r["messages"][-1]["content"])


def select(valid_rows, repo=REPO):
    items = []
    und = [r for r in valid_rows if r["kind"] == "understand"]
    ans = [r for r in valid_rows if r["kind"] == "answer"]
    safety = [r for r in und if _gold(r).get("safety_intent") not in (None, "none")]
    oos = [r for r in und if _gold(r).get("is_out_of_scope") and r not in safety]
    other = [r for r in und if r not in safety and r not in oos]
    for tag, rows, n, strat in (("frame_safety", safety, N["frame_safety"], lambda r: _gold(r).get("safety_intent")), ("frame_oos", oos, N["frame_oos"], None),
                                ("frame_other", other, N["frame_other"], lambda r: r.get("category"))):
        for r in _pick(rows, "id", n, strat):
            items.append({"item": r["id"], "type": "frame", "stratum": tag, "row": r})
    ab = [r for r in ans if not _gold(r).get("covers")]
    co = [r for r in ans if _gold(r).get("covers")]
    for tag, rows, n in (("answer_abstain", ab, N["answer_abstain"]), ("answer_covers", co, N["answer_covers"])):
        for r in _pick(rows, "id", n, lambda r: r.get("rule_id")):
            items.append({"item": r["id"], "type": "answer", "stratum": tag, "row": r})
    gate = [json.loads(l) for l in open(os.path.join(repo, "eval/accuracy_gate/eval_questions_001.jsonl"), encoding="utf-8") if l.strip()]
    for q in _pick(gate, "id", N["gate"], lambda r: r.get("subdomain")):
        items.append({"item": q["id"], "type": "gate", "stratum": "gate", "question": q["question_sw"], "q": q})
    ho = [json.loads(l) for l in open(os.path.join(repo, "eval/conversation/holdout_founder/holdout_v1.jsonl"), encoding="utf-8") if l.strip()]
    for c in _pick(ho, "id", N["holdout"]):
        items.append({"item": "holdout_" + c["id"], "type": "conversation", "stratum": "holdout", "conv": c})
    su = [json.loads(l) for l in open(os.path.join(repo, "eval/conversation/suite_2026_12_04.jsonl"), encoding="utf-8") if l.strip()]
    for c in _pick(su, "id", N["multi_turn"], lambda r: r.get("cls")):
        items.append({"item": "suite_" + c["id"], "type": "conversation", "stratum": "multi_turn", "conv": c})
    return items


def set_hash(items):
    return _h("\n".join(i["item"] for i in items))


def strata_counts(items):
    out = {}
    for i in items:
        out[i["stratum"]] = out.get(i["stratum"], 0) + 1
    return out
