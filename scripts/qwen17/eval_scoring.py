# -*- coding: utf-8 -*-
"""SCORE THE ADAPTER DIRECTLY on the dataset's validation rows (`valid.jsonl` of the bundle that trained it): per-field frame accuracy for the UNDERSTAND rows, the covers gate and the abstain / partial behaviour
for the ANSWER rows, per rule and per category. Pure Python, no torch: `generate(messages, json_schema, max_tokens) -> {text}` is injected.

WHAT THIS IS AND IS NOT (R22: the population is part of the number). valid.jsonl is the 10 % split of the SAME generators as the training rows, so it measures "did the adapter learn what it was taught", NOT generalisation. The
sealed sets (suite v1/v2, hold-outs, live snapshot, held-out probe files) are what measures generalisation and are run by the existing harnesses through eval_local. Both are reported, never netted.
Reads valid.jsonl only; writes nothing into any training file."""
import collections
import json
import re

FRAME_FIELDS = ["topic", "task", "ask_type", "is_followup", "is_correction", "is_smalltalk", "is_out_of_scope", "jurisdiction", "meta_intent", "qualifier", "multi_part", "safety_intent", "card_id", "missing",
                "multi_topics", "confidence"]
SLOT_FIELDS = ["employee_count", "salary_one_employee", "payroll_total", "amount"]
_NUM = re.compile(r"\d[\d,\.]*")


def load_rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _parse(text):
    try:
        v = json.loads(text)
        return v if isinstance(v, dict) else None
    except Exception:                                                              # noqa: BLE001
        return None


def _norm_nums(s):
    return {n.strip(".,").replace(",", "") for n in _NUM.findall(s or "") if n.strip(".,")}


def score_understand(row, pred_text):
    gold, got = _parse(row["messages"][-1]["content"]), _parse(pred_text)
    res = {"valid_json": got is not None, "fields": {}}
    if got is None or gold is None:
        return res
    for f in FRAME_FIELDS:
        if f in gold:
            res["fields"][f] = got.get(f) == gold.get(f)
    gs, ps = gold.get("slots") or {}, got.get("slots") or {}
    for f in SLOT_FIELDS:
        if f in gs:
            res["fields"]["slots." + f] = ps.get(f) == gs.get(f)
    res["exact"] = all(res["fields"].values()) if res["fields"] else False
    return res


def score_answer(row, pred_text):
    gold, got = _parse(row["messages"][-1]["content"]), _parse(pred_text)
    res = {"valid_json": got is not None}
    if got is None or gold is None:
        return res
    res["covers_gold"], res["covers_got"] = bool(gold.get("covers")), bool(got.get("covers"))
    res["covers_ok"] = res["covers_gold"] == res["covers_got"]
    ans = got.get("answer") or ""
    allowed = _norm_nums(row.get("question")) | _norm_nums(" ".join(row.get("facts") or []) if isinstance(row.get("facts"), list) else str(row.get("facts") or ""))
    extra = sorted(_norm_nums(ans) - allowed)
    res["figures_not_in_question_or_facts"] = extra                                # R19: a figure the facts and the question do not hold is a fabrication candidate (read by a person)
    res["abstain_ok"] = (not res["covers_gold"]) and (not res["covers_got"]) if not res["covers_gold"] else None
    res["answer_empty_when_covers"] = bool(res["covers_got"] and not ans.strip())
    return res


def predict(rows, generate, schemas=None, max_tokens=None, on_row=None):
    """generate every row's reply from its system+user messages (the assistant turn removed). Returns {id: text}."""
    out = {}
    for r in rows:
        schema = (schemas or {}).get(r["kind"])
        mt = (max_tokens or {}).get(r["kind"], 400 if r["kind"] == "understand" else 450)
        o = generate(r["messages"][:-1], schema, mt)
        out[r["id"]] = o["text"] if isinstance(o, dict) else o
        if on_row:
            on_row(r["id"], out[r["id"]])
    return out


def score(rows, preds):
    per_field = collections.defaultdict(lambda: [0, 0])
    per_rule = collections.defaultdict(lambda: [0, 0])
    per_cat = collections.defaultdict(lambda: [0, 0])
    n_json = {"understand": [0, 0], "answer": [0, 0]}
    cov = collections.Counter()
    abst, fab, empty = [0, 0], [], 0
    for r in rows:
        txt = preds.get(r["id"])
        if txt is None:
            continue
        if r["kind"] == "understand":
            s = score_understand(r, txt)
            n_json["understand"][1] += 1
            n_json["understand"][0] += int(s["valid_json"])
            for f, ok in s["fields"].items():
                per_field[f][1] += 1
                per_field[f][0] += int(ok)
            ok_row = bool(s.get("exact"))
        else:
            s = score_answer(r, txt)
            n_json["answer"][1] += 1
            n_json["answer"][0] += int(s["valid_json"])
            ok_row = bool(s.get("covers_ok")) and not s.get("figures_not_in_question_or_facts")
            if "covers_gold" in s:
                cov[(s["covers_gold"], s["covers_got"])] += 1
                if s["abstain_ok"] is not None:
                    abst[1] += 1
                    abst[0] += int(s["abstain_ok"])
                if s["figures_not_in_question_or_facts"]:
                    fab.append({"id": r["id"], "figures": s["figures_not_in_question_or_facts"]})
                empty += int(s["answer_empty_when_covers"])
        per_rule[r.get("rule_id")][1] += 1
        per_rule[r.get("rule_id")][0] += int(ok_row)
        per_cat[r.get("category")][1] += 1
        per_cat[r.get("category")][0] += int(ok_row)

    def pct(v):
        return {"ok": v[0], "n": v[1], "rate": round(v[0] / v[1], 4) if v[1] else None}
    return {
        "rows_scored": sum(v[1] for v in n_json.values()),
        "valid_json": {k: pct(v) for k, v in n_json.items()},
        "frame_field_accuracy": {k: pct(v) for k, v in sorted(per_field.items())},
        "per_rule": {k: pct(v) for k, v in sorted(per_rule.items(), key=lambda x: str(x[0]))},
        "per_category": {k: pct(v) for k, v in sorted(per_cat.items(), key=lambda x: str(x[0]))},
        "covers_confusion": {"gold_%s_got_%s" % k: v for k, v in sorted(cov.items())},
        "covers_accuracy": pct([sum(v for k, v in cov.items() if k[0] == k[1]), sum(cov.values())]),
        "abstain": pct(abst),
        "answer_figures_not_in_question_or_facts": {"n": len(fab), "rows": fab[:40]},
        "answer_empty_when_covers_true": empty,
        "under_covered_rules_n_lt_20": sorted(str(k) for k, v in per_rule.items() if v[1] < 20),
    }
