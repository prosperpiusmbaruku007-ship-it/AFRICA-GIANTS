# -*- coding: utf-8 -*-
"""THE LIVE BASELINE RE-JUDGE (pre-registration v21, item 3), run by kaggle/RUN_V21_LIVE_REJUDGE.md BEFORE stage 2. It grades the live system's STORED replies to the 400 gate questions again, with the signed judge sentence, the settled answer keys and today's
scorer: the same three that will grade v21. The result replaces 0.8189 as the judge400 bar. API calls only (about $0.21), no GPU, no model of ours, nothing written anywhere: the result is one RELAY line that is committed as eval/results/live_rejudge_v21.json.
    python -X utf8 scripts/qwen17/live_rejudge_v21.py --record FILE     # check a relayed result and store it"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import gate_keys_v21 as GK  # noqa: E402

STORED = os.path.join("eval", "results", "gate_production_0e11c3d.json")
STORED_SHA256 = "914aef328bd315aa135087e2a73d3ad31d28159a749f67778d42e6eb9d1f4915"
OUT = os.path.join("eval", "results", "live_rejudge_v21.json")
LETTER = {"correct": "C", "wrong": "W"}


def live_answers(repo=REPO):
    with io.open(os.path.join(repo, STORED), "rb") as f:
        b = f.read().replace(b"\r\n", b"\n")
    if hashlib.sha256(b).hexdigest() != STORED_SHA256:
        raise SystemExit("REFUSED: the stored live replies are not the pinned file")
    return {r["id"]: {"reply": r["generated"], "action": "clarify" if r["clarified"] else None} for r in json.loads(b.decode("utf-8"))["rows"]}


def rejudge(repo, key, judge=None, verdicts=None, workers=8):
    import eval_judge as EJ
    import judge_v21
    rows = GK.judged_rows(live_answers(repo), repo, verdicts)
    if len(rows) != 400:
        raise SystemExit("REFUSED: %d stored live replies, expected 400" % len(rows))
    r = EJ.run_judge(rows, key, workers=workers, judge=judge or judge_v21.load())
    a = r["report"]["judge_augmented"]
    return {"what": "live system, stored replies of gate 0e11c3d, re-judged for v21 stage 2", "status": r["status"], "acc": round(a["acc"], 4), "pass": a["pass"], "total": a["total"], "graded": r["graded"], "api_errors": r["api_errors"], "api_calls": r["api_calls"],
            "bracket": {k: [r["report"]["bar_a_headline_bracket"][k]["pass"], r["report"]["bar_a_headline_bracket"][k]["total"]] for k in ("upper", "lower")}, "usd": r["usd"], "keys_sha256": GK.keys_sha(repo),
            "judge_sentence_sha256": hashlib.sha256(judge_v21.SENTENCE.encode()).hexdigest(), "stored_sha256": STORED_SHA256, "per_id": {i: LETTER.get(v["verdict"], "U") for i, v in sorted(r["per_id"].items())}}


def check(doc, repo=REPO):
    """what is wrong with a relayed result; [] when it may be the baseline."""
    import judge_v21
    bad = [] if doc.get("status") == "ok" else ["the judge failed: status %s" % doc.get("status")]
    bad += [] if doc.get("keys_sha256") == GK.keys_sha(repo) else ["made with other gate keys"]
    bad += [] if doc.get("stored_sha256") == STORED_SHA256 else ["made from other stored replies"]
    bad += [] if doc.get("judge_sentence_sha256") == hashlib.sha256(judge_v21.SENTENCE.encode()).hexdigest() else ["another judge sentence"]
    bad += [] if doc.get("total") and doc.get("acc") == round(doc["pass"] / doc["total"], 4) and len(doc.get("per_id") or {}) == doc.get("graded") else ["the numbers do not agree with each other"]
    return bad


def main(clone, key=None):
    sys.path[:0] = [p for p in (clone, os.path.join(clone, "scripts", "qwen17")) if p not in sys.path]
    import v21_g0
    v21_g0.require_g0()
    if key is None:
        from v21_dev_run import judge_key
        key = judge_key()
    if not key:
        raise SystemExit("REFUSED: attach the secret OPENROUTER_API_KEY")
    doc = rejudge(clone, key)
    print("RELAY | live re-judge: status %s, %d of %d = %.4f (was 0.8189), %d graded, %d API errors, $%.2f" % (doc["status"], doc["pass"], doc["total"], doc["acc"], doc["graded"], doc["api_errors"], doc["usd"]))
    print("RELAY | RESULT " + json.dumps(doc, ensure_ascii=False, sort_keys=True), flush=True)
    return doc


def record(path, repo=REPO):
    s = io.open(path, encoding="utf-8").read()
    doc = json.loads(s[s.index("{"):s.rindex("}") + 1])
    bad = check(doc, repo)
    if bad:
        print("REFUSED:", "; ".join(bad))
        return 1
    with io.open(os.path.join(repo, OUT), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print("stored", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(record(sys.argv[2]) if sys.argv[1:2] == ["--record"] else 2)
