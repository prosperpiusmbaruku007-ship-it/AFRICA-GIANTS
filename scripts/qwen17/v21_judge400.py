# -*- coding: utf-8 -*-
"""THE judge400 QUEUE AND BRACKET, ONE WAY FOR BOTH SIDES (founder, 2026-12-30): stored replies + the settled answer keys + today's scorer (gate_keys_v21.judged_rows) + the judge's verdicts. Never the pass/reliable flags stored on the day of an old gate.
    python scripts/qwen17/v21_judge400.py live              # derive the live system's queue from the stored bar file; writes live_rejudge_v21_queue.json (REPORT ONLY)
    python scripts/qwen17/v21_judge400.py live --check
    python scripts/qwen17/v21_judge400.py rerun ANSWERS.json DECISION.json OUT.json     # ONLY after a judge API failure in the v21 stage 2: the 400 answers judged again and the decision read again
The v20 fallback (eval_judge.py, stage2_decide.py) must not be used for v21: it has the old keys, the unsigned judge sentence and the old bar."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
QUEUE = os.path.join("eval", "results", "live_rejudge_v21_queue.json")
VERDICT = {"C": "correct", "W": "wrong", "U": "undetermined"}


def _paths(repo):
    sys.path[:0] = [p for p in (HERE, repo) if p not in sys.path]


def report(rows, letters):
    """chike.judge's own report over judged rows, with the verdicts given as letters."""
    from chike.judge import build_confirmation_report
    return build_confirmation_report([dict(r, judge=VERDICT.get(letters.get(r["id"]))) for r in rows])


def day_of_queue(stored_rows, letters):
    """the WRONG method, kept to show the difference: the flags stored with the old gate (old keys, the scorer of that day)."""
    return sorted(r["id"] for r in stored_rows if letters.get(r["id"]) == "W" and r["pass"] and r["reliable"])


def live_queue(repo=REPO):
    _paths(repo)
    import gate_keys_v21 as GK
    import live_rejudge_v21 as LR
    with io.open(os.path.join(repo, LR.OUT), encoding="utf-8") as f:
        doc = json.load(f)
    bad = LR.check(doc, repo)
    if bad:
        raise SystemExit("REFUSED: " + "; ".join(bad))
    rows = GK.judged_rows(LR.live_answers(repo), repo)
    r = report(rows, doc["per_id"])
    b = r["bar_a_headline_bracket"]
    got = {k: [b[k]["pass"], b[k]["total"]] for k in ("upper", "lower")}
    if got != doc["bracket"]:
        raise SystemExit("REFUSED: the derivation gives %s, the run reported %s" % (got, doc["bracket"]))
    q = sorted(r["disagreement_queue"]["false_pass_candidates"])
    with io.open(os.path.join(repo, LR.STORED), encoding="utf-8") as f:
        stored = json.load(f)["rows"]
    old, day, now = day_of_queue(stored, doc["per_id"]), {x["id"]: x for x in stored}, {x["id"]: x for x in rows}
    with io.open(os.path.join(repo, GK.VERDICTS), encoding="utf-8") as f:
        fixed = set(json.load(f)["conflicts"])
    incorpus_unjudgeable = sorted(x["id"] for x in rows if x["clarified"] and not x["reliable"] and x["subdomain"] != "out_of_corpus")
    out = r["gap_fill"]["undetermined_ids"]
    return {"what": "REPORT ONLY (founder with the advisor, 2026-12-30): the queued false passes behind the lower bound of the judge400 bar. No rule reads this file.",
            "derivation": "the stored live replies + the settled keys + today's scorer + the relayed per-id letters, through chike.judge.build_confirmation_report; it reproduces 315/376, 290/376 and 25",
            "keys_sha256": doc["keys_sha256"], "bracket": got, "queued_false_pass_ids": q,
            "judge_undetermined": {"ids": sorted(i for i, v in doc["per_id"].items() if v == "U"), "excluded_from_the_376": out, "note": "the others are counted: the regex scorer graded them reliably"},
            "outside_the_376": {"judge_undetermined": out, "clarifying_question": [i for i in incorpus_unjudgeable], "out_of_corpus": len(rows) - doc["total"] - len(out) - len(incorpus_unjudgeable)},
            "why_the_old_gate_file_gives_%d" % len(old): {
                "note": "its pass / reliable flags were made on the day of that gate, with the old keys and the scorer of that day",
                "differences": [{"id": i, "old_file": "queued" if i in old else "not queued", "re_judge": "queued" if i in q else "not queued", "key_fixed_since": i in fixed,
                                 "old_pass_reliable": [day[i]["pass"], day[i]["reliable"]], "now_pass_reliable": [now[i]["pass"], now[i]["reliable"]]} for i in sorted(set(old) ^ set(q))]}}


def rerun(answers, decision_file, key, repo=REPO, judge=None):
    """(judge result, new decision file) after a judge API failure. `answers`: the stored gate400 rows {id: {"reply", "action"}}. Same keys, scorer, sentence and stored bar as the run itself; refuses when the judge had already answered."""
    _paths(repo)
    import eval_judge as EJ
    import gate_keys_v21 as GK
    import judge_v21
    import stage2_v21_report as R
    x = decision_file["inputs"]
    if (x["new"].get("judge") or {}).get("status") == "ok":
        raise SystemExit("REFUSED: the judge answered in that run. It is judged again only after an API failure.")
    jr = EJ.run_judge(GK.judged_rows(answers, repo), key, judge=judge or judge_v21.load())
    if jr["status"] != "ok":
        raise SystemExit("REFUSED: the judge API failed again (%d errors). Nothing was decided." % jr["api_errors"])
    new = dict(x["new"], judge={"status": jr["status"], "upper": jr["report"]["judge_augmented"]["acc"], "graded": jr["graded"], "api_errors": jr["api_errors"], "usd": jr["usd"], "bracket": jr["report"]["bar_a_headline_bracket"]})
    x = dict(x, new=new, base=R.baseline(repo))
    return jr, dict(decision_file, inputs=x, result=R.evaluate(new, x["base"], sealed_v21=x["sealed"], limbs=x["limbs"], tier2_in_measured_system=x["tier2"], coverage=x["coverage"]))      # still a decision file: `settle` and the sealed rerun accept it


def main(argv):
    _paths(REPO)
    import v21_g0
    v21_g0.require_g0()
    if argv[:1] == ["rerun"] and len(argv) == 4:
        from v21_dev_run import judge_key
        import stage2_v21_report as R
        ans, dec = (json.load(io.open(p, encoding="utf-8")) for p in argv[1:3])
        jr, res = rerun(ans["rows"], dec, judge_key())
        with io.open(argv[3], "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(dict(res, judge=jr), ensure_ascii=False, indent=1) + "\n")
        print(R.format_decision(res["result"]))
        return 0
    if argv[:1] != ["live"]:
        print(__doc__)
        return 2
    text = json.dumps(live_queue(), ensure_ascii=False, indent=1) + "\n"
    p = os.path.join(REPO, QUEUE)
    if "--check" in argv:
        ok = io.open(p, encoding="utf-8").read() == text
        print("OK: the stored queue is what the stored files give" if ok else "STALE: %s" % QUEUE)
        return 0 if ok else 1
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", QUEUE)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
