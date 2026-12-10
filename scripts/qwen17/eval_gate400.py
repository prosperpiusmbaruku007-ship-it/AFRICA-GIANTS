# -*- coding: utf-8 -*-
"""THE 400-QUESTION GATE THROUGH THE v2 SYSTEM (understand + engines + retrieval + phrase + covers + cards), generation by the model handed to it. Run by eval_worker.py inside eval_local; replies are written after EVERY row (R16)
and the file is resumable (measurements carried, scores re-derived every run: a resume carries data, never a conclusion).

It stores the full reply, the path and the verdict of chike.scoring.score_question (the REGEX scorer) beside every row. The R12b headline is the JUDGE bracket and the judge needs an API key that is NOT in this notebook:
the stored artifact is scored by the existing judge tooling afterwards, OFF Kaggle (a reply file is all it needs). So this harness reports the regex figure for CONTINUITY only, never as the result (R12b)."""
import json
import os
import sys
import time

QUESTION_FILES = [("eval/accuracy_gate/eval_questions_001.jsonl", 200, "gate_001"), ("eval/accuracy_gate/eval_questions_002_additions.jsonl", 50, "additions_002"),
                  ("eval/accuracy_gate/eval_questions_003.jsonl", 150, "additions_003")]


def load_questions(repo):
    rows = []
    for rel, n, src in QUESTION_FILES:
        part = [json.loads(l) for l in open(os.path.join(repo, rel), encoding="utf-8") if l.strip()]
        assert len(part) == n, (rel, len(part))
        for r in part:
            r["_source"] = src
        rows += part
    assert len(rows) == 400
    return rows


def run(model, repo, out_path, flags=None, limit=None, log=print, rows_slice=None):
    sys.path.insert(0, repo)
    from chike.scoring import score_question
    cfg = json.load(open(os.path.join(repo, "kaggle", "chike_config.json"), encoding="utf-8"))
    refusals = cfg["refusal_phrases"]
    flags = flags or {"phrase": True, "covers": True, "cards": True}
    rows = load_questions(repo)[: limit or 400]
    if rows_slice is not None:                                                      # a SHARD of the 400 (stage 2 runs the gate on BOTH GPUs: rows_slice=(start, stop)); the ids are the file's own, so two shards never overlap
        rows = rows[rows_slice[0]:rows_slice[1]]
        assert rows, rows_slice
    art = {"harness": "scripts/qwen17/eval_gate400.py", "flags": flags, "rows": {}}
    if os.path.exists(out_path):
        art["rows"] = json.load(open(out_path, encoding="utf-8")).get("rows", {})
    for i, q in enumerate(rows):
        if q["id"] in art["rows"] and art["rows"][q["id"]].get("reply") is not None:
            continue
        t0 = time.time()
        try:
            out = model.run_v2.remote(q["question_sw"] if "question_sw" in q else q["question"], None, **flags)
            rec = {"reply": out.get("reply"), "path": out.get("path"), "action": out.get("action"), "fallback_v1": out.get("fallback_v1", False), "v2": out.get("v2")}
        except Exception as e:                                                       # noqa: BLE001
            rec = {"reply": None, "error": "%s: %s" % (type(e).__name__, str(e)[:160])}
        rec["seconds"] = round(time.time() - t0, 1)
        rec["source"] = q["_source"]
        art["rows"][q["id"]] = rec
        json.dump(art, open(out_path + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(out_path + ".tmp", out_path)
        if i % 20 == 0:
            log("gate400 %d/%d" % (i + 1, len(rows)))
    n_pass = n = 0
    for q in rows:                                                                  # scores re-derived every run, never carried
        rec = art["rows"].get(q["id"], {})
        if rec.get("reply") is None:
            rec["regex_pass"] = None
            continue
        rec["regex_pass"] = bool(score_question(q, rec["reply"], refusals))
        n += 1
        n_pass += int(rec["regex_pass"])
    art["summary"] = {"rows": len(rows), "answered": n, "errors": len(rows) - n, "regex_pass": n_pass, "regex_rate": round(n_pass / n, 4) if n else None,
                      "note": "CONTINUITY ONLY (R12b): the headline is the judge bracket, computed off Kaggle from this file's replies; the regex scorer positively credits the wrong-direction class."}
    json.dump(art, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return art["summary"]
