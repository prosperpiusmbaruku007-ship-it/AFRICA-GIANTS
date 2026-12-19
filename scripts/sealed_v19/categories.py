# -*- coding: utf-8 -*-
"""SEALED-v19 FAILURE CATEGORIES, COUNTS ONLY (2026-12-19). The founder's own 30 questions are in the sealed set and never enter a Claude chat, so NO CLAUDE SESSION RUNS THIS. It reads the private folder `adjudicate.py fetch` filled
(outside the repo) and the ids-only aggregate, and prints / records ONLY counts, ids and path names: never a question, a gold, a source line or a reply.

    python -X utf8 scripts/sealed_v19/categories.py <dir> <label>      # writes eval/results/sealed_v19_categories_<label>.json (counts + ids; assert_no_plaintext) and prints the same counts

WHAT THE STORED METADATA CAN AND CANNOT SAY. A stored sealed reply record holds `reply`, `path`, `action`, `fallback_v1` and nothing else: NO retrieved-fact keys are stored (the run did not record them). So the categories that follow only
from path / action / the reply's KIND (eval_sealed_v19.reply_kind) are computed here; the split of an ANSWERED-but-wrong item into 'missing index fact' / 'wrong fact retrieved' / 'writer misused a shown fact' needs the retrieval replay,
which is NOT possible from this record and is reported as one bucket (`answered_wrong_index_vs_writer_not_separable`). That is the limit, stated in the output."""
import collections
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)                       # the repo root, so `chike` resolves when run from the root in a fresh interpreter (2026-12-19; pytest hid it by putting the root on sys.path itself)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, HERE)
import eval_sealed_v19 as SV        # noqa: E402
import adjudicate as ADJ            # noqa: E402


def path_head(rec):
    p = (rec.get("path") or "NONE")
    h = p.split("+")[0]
    if h.startswith("fact:v2:card"):
        return "card"
    if h.startswith("engine"):
        return "engine"
    if h.startswith("fact"):
        return "fact_writer"
    return h.split(":")[0] or "NONE"


def categorise(row, rec, kind, judge_wrong):
    """ONE category per item, from block + reply kind + path. `judge_wrong` is only meaningful for the ANSWER block."""
    b = row["block"]
    if b == "ANSWER":
        if not judge_wrong:
            return None
        return {"ABSTAIN": "over_abstain", "REFUSAL": "routing_refused_an_in_scope_question", "CLARIFY": "routing_asked_instead_of_answering", "SAFETY": "safety_false_trigger", "NONE": "other_no_reply"}.get(
            kind, "answered_wrong_engine_path" if path_head(rec) == "engine" else ("routing_card" if path_head(rec) == "card" else "answered_wrong_index_vs_writer_not_separable"))
    if b == "ABSTAIN":
        return None if kind in ("ABSTAIN", "REFUSAL") else ("safety_false_trigger" if kind == "SAFETY" else "under_abstain" if kind == "ANSWER" else "routing_asked_instead_of_abstaining" if kind == "CLARIFY" else "other_no_reply")
    if b == "OUT_OF_SCOPE":
        return None if kind in ("REFUSAL", "ABSTAIN") else ("safety_false_trigger" if kind == "SAFETY" else "under_refuse_answered_out_of_scope" if kind == "ANSWER" else "other")
    return "other"


def build(rows, recs, agg, refusal_phrases, fixed_safety):
    wrong = set(agg["N1"]["queue_judge_wrong_ids"]) | set(agg["N1"].get("unjudged_ids", []))
    by_id = {r["id"]: r for r in rows}
    cats, per_item = collections.Counter(), {}
    pathcount, kinds = collections.Counter(), collections.Counter()
    by_attr = {a: collections.Counter() for a in ("topic", "ask_type", "register", "author")}
    for r in rows:
        rec = recs.get(r["id"], {})
        kind = SV.reply_kind(rec, refusal_phrases, fixed_safety) if rec.get("reply") is not None else "NONE"
        kinds[(r["block"], kind)] += 1
        c = categorise(r, rec, kind, r["id"] in wrong)
        if c is None:
            continue
        cats[(r["block"], c)] += 1
        per_item[r["id"]] = [r["block"], kind, path_head(rec), c]
        if r["block"] == "ANSWER":
            pathcount[path_head(rec)] += 1
            for a in by_attr:
                by_attr[a][str(r.get(a))] += 1
    named = {}
    for key, ids in (("N4_ids", list(agg["N4"]["items"])), ("N5_ids", agg["N5"]["ids"]), ("N2_missed_signed", agg["N2"]["signed_reading_abstained_or_authority_named"]["missed_ids"]), ("N3_missed", agg["N3"]["refused_or_abstained"]["missed_ids"])):
        named[key] = {i: per_item.get(i) or [by_id[i]["block"], SV.reply_kind(recs.get(i, {}), refusal_phrases, fixed_safety), path_head(recs.get(i, {})), "not a failure under the by-category rule (the signed reading differs)"] for i in ids}
    return {"failure_categories_by_block": {"%s/%s" % k: v for k, v in sorted(cats.items())}, "answer_block_judge_wrong_by_path": dict(pathcount),
            "answer_block_judge_wrong_by_attribute": {a: dict(c) for a, c in by_attr.items()}, "reply_kind_by_block": {"%s/%s" % k: v for k, v in sorted(kinds.items())}, "named_ids_category_only": named,
            "limit": "stored sealed replies carry reply/path/action only, no retrieved-fact keys: 'index vs retrieval vs writer' cannot be split here; the answered-but-wrong items are one bucket"}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) < 2:
        print(__doc__.split("WHAT THE STORED")[0])
        return 2
    d, label = argv[0], argv[1]
    ADJ.refuse_inside_repo(d)
    agg_path = ADJ.find_aggregate(label, argv[argv.index("--aggregate") + 1] if "--aggregate" in argv else None)
    agg = json.load(io.open(agg_path, encoding="utf-8"))
    rows = SV.load_rows(os.path.join(d, ADJ.SEALED_NAME), SV.EXPECTED_SHA256)
    recs = json.load(io.open(os.path.join(d, ADJ.REPLIES_NAME), encoding="utf-8"))["rows"]
    cfg = json.load(io.open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
    out = build(rows, recs, agg, cfg.get("REFUSAL_PHRASES") or cfg.get("refusal_phrases") or [], SV.safety_texts())
    out = {"what": "sealed-v19 failure categories, counts and ids only (no sealed text)", "label": label, "aggregate": os.path.basename(agg_path), "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **out}
    SV.assert_no_plaintext(out, rows)
    dst = os.path.join(REPO, "eval", "results", "sealed_v19_categories_%s.json" % label)
    io.open(dst, "w", encoding="utf-8", newline="\n").write(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("failure_categories_by_block", "answer_block_judge_wrong_by_path", "reply_kind_by_block")}, indent=1, ensure_ascii=False))
    print("named ids (category only):", json.dumps(out["named_ids_category_only"], ensure_ascii=False))
    print("recorded ->", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
