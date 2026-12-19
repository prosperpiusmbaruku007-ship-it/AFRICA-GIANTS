# -*- coding: utf-8 -*-
"""THE FOUNDER'S LOCAL HAND ADJUDICATION OF THE SEALED-v19 N1 QUEUE (founder, 2026-12-18; R12b: the judge never auto-applies, a person decides). NO CLAUDE SESSION RUNS `fetch` / `prepare` / `record` OR READS THE FOLDER:
the sealed set includes the founder's own 30 questions, which never enter a Claude chat. This script prints ONLY counts, paths and ids, never a question, a gold, a source line or a reply.

THE FOLDER lives OUTSIDE the repo (default C:/Users/jhjh/sealed_v19_private; the script refuses a folder under the repo): the frozen sealed file, the model's private replies, the adjudication sheet and the marks file. The founder deletes it when done.

    python -X utf8 scripts/sealed_v19/adjudicate.py fetch   <dir> <label>     # HF_TOKEN in the environment: the sealed file (sha256 asserted) + results/<label>/replies.json from the PRIVATE sealed repo
    python -X utf8 scripts/sealed_v19/adjudicate.py prepare <dir> <label>     # writes <dir>/adjudication_sheet.txt (READ IT) and <dir>/marks.csv (FILL IT); prints counts only
    python -X utf8 scripts/sealed_v19/adjudicate.py record  <dir> <label>     # validates marks.csv; writes ONLY id -> outcome and counts into eval/results/sealed_v19_adjudication_<label>.json
    python -X utf8 scripts/sealed_v19/adjudicate.py sample  <dir> <label> [--seed S] [--n 25]   # DIAGNOSIS ONLY, NOT N1 SCORING: a seeded random 25 of the judge-wrong ids -> adjudication_sample_sheet.txt + marks_sample.csv
    python -X utf8 scripts/sealed_v19/adjudicate.py record  <dir> <label> --sample             # validates marks_sample.csv; writes id -> outcome and a SAMPLE ESTIMATE into eval/results/sealed_v19_adjudication_sample_<label>.json (no N1 rate, no verdict)

THE QUEUE is the judge-wrong ids plus any the judge did not grade (the aggregate's `N1.queue_judge_wrong_ids` + `unjudged_ids`; the ids-only aggregate comes from `scripts/qwen17/fetch_run_report.py <label>`). A reply that errored (no reply at all) is counted wrong and is not in the sheet.
THE FOUR OUTCOMES (R12b), as they read for a judge-WRONG item:
  FALSE_PASS  = the judge was right: the reply is a real defect (stays wrong)
  PARTIAL     = the reply is partly right (never counted as right in the strict rate; reported in the generous rate)
  FALSE_ALARM = the judge was wrong: the reply is right (counts as right)
  WRONG_GOLD  = the reply is right and the gold / key is stale or wrong (counts as right, and is recorded as a key defect)
LIMIT, stated in the record: only the QUEUE is read. Items the judge called correct are NOT read, so a judge false-pass inside them is not found by this step (the judge is a floor on that side; R12b's caveat, and the hand-read of the safety and wrong-base classes found by reading rows, apply)."""
import csv
import hashlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import eval_sealed_v19 as SV        # noqa: E402

SEALED_REPO = "prospAprospA007/africa-giants-sealed-v19"
OUTCOMES = ("FALSE_PASS", "PARTIAL", "FALSE_ALARM", "WRONG_GOLD")
SHEET, MARKS, SEALED_NAME, REPLIES_NAME = "adjudication_sheet.txt", "marks.csv", "answers_v19.jsonl", "replies.json"
BAR_N1 = 0.75                                                                           # decision_rules.STAGE2_SEALED_V19["n1_answer_judge_min"] (signed 2026-12-15); asserted equal in the test


def refuse_inside_repo(d):
    ad, ar = os.path.abspath(d), os.path.abspath(REPO)
    if ad == ar or ad.startswith(ar + os.sep):
        raise SystemExit("REFUSED: the folder must be OUTSIDE the repository (sealed text must never sit where git can see it): %s" % d)


def find_aggregate(label, explicit=None):
    """The ids-only aggregate the notebook wrote (sealed_v19_aggregate_*.json), newest run of the label under eval/results/runs/, or the explicit path."""
    if explicit:
        return explicit
    import glob
    hits = sorted(glob.glob(os.path.join(REPO, "eval", "results", "runs", label + "_*", "**", "sealed_v19_aggregate_*.json"), recursive=True))
    if not hits:
        raise SystemExit("no sealed_v19_aggregate_*.json for label %s under eval/results/runs/: run `python scripts/qwen17/fetch_run_report.py %s` first (or pass --aggregate)" % (label, label))
    return hits[-1]


def queue_ids(agg):
    n1 = agg["N1"]
    return sorted(set(n1["queue_judge_wrong_ids"]) | set(n1["unjudged_ids"]))


# ------------------------------------------------------------------------------------------------------------------------------ fetch
def fetch(d, label, token=None, expected_sha=SV.EXPECTED_SHA256, hub=None):
    refuse_inside_repo(d)
    os.makedirs(d, exist_ok=True)
    if hub is None:
        from huggingface_hub import hf_hub_download as hub
    token = token or os.environ.get("HF_TOKEN")
    if not token:
        raise SystemExit("HF_TOKEN is not set in this PowerShell session (run the token line first, alone)")
    sealed = hub(SEALED_REPO, "frozen/answers_v19.jsonl", repo_type="dataset", token=token, local_dir=os.path.join(d, "_dl"))
    got = SV.sha256_file(sealed)
    if got != expected_sha:
        raise SystemExit("the downloaded sealed file's sha256 is %s, not the frozen %s: nothing was kept" % (got[:12], expected_sha[:12]))
    replies = hub(SEALED_REPO, "results/%s/replies.json" % label, repo_type="dataset", token=token, local_dir=os.path.join(d, "_dl"))
    os.replace(sealed, os.path.join(d, SEALED_NAME))
    os.replace(replies, os.path.join(d, REPLIES_NAME))
    print("fetched: sealed file sha256 OK (%s...), replies.json %d bytes -> %s" % (got[:12], os.path.getsize(os.path.join(d, REPLIES_NAME)), d))


# ------------------------------------------------------------------------------------------------------------------------------ prepare
def prepare(d, label, aggregate=None, expected_sha=SV.EXPECTED_SHA256):
    refuse_inside_repo(d)
    agg = json.load(io.open(find_aggregate(label, aggregate), encoding="utf-8"))
    rows = {r["id"]: r for r in SV.load_rows(os.path.join(d, SEALED_NAME), expected_sha)}
    recs = json.load(io.open(os.path.join(d, REPLIES_NAME), encoding="utf-8"))["rows"]
    q = queue_ids(agg)
    missing = [i for i in q if i not in rows]
    if missing:
        raise SystemExit("queue ids not in the sealed file: %s (wrong label or wrong aggregate?)" % missing[:5])
    lines = ["ADJUDICATION SHEET, sealed v19, label %s. PRIVATE: do not copy, paste or send any of this anywhere." % label, "",
             "For each item mark ONE outcome in marks.csv (column `outcome`): FALSE_PASS | PARTIAL | FALSE_ALARM | WRONG_GOLD", "  FALSE_PASS  = the judge was right, the reply is a real defect", "  PARTIAL     = partly right",
             "  FALSE_ALARM = the judge was wrong, the reply is right", "  WRONG_GOLD  = the reply is right and the gold / key is stale or wrong", "Do NOT type question, gold or reply text in the `note` column: notes are never recorded, but keep them short and private.", ""]
    for n, i in enumerate(q, 1):
        r, rec = rows[i], recs.get(i, {})
        lines += ["=" * 100, "[%d/%d] id %s | block %s | topic %s | ask %s | register %s | author %s" % (n, len(q), i, r["block"], r.get("topic"), r.get("ask_type"), r.get("register"), r.get("author")),
                  "QUESTION: " + r["question_sw"], "GOLD: " + r["gold_sw"], "SOURCE (%s): %s" % (r.get("source_ref"), r.get("source_line")), "REPLY (path %s): %s" % (rec.get("path"), rec.get("reply")), ""]
    io.open(os.path.join(d, SHEET), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    with io.open(os.path.join(d, MARKS), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "outcome", "note"])
        for i in q:
            w.writerow([i, "", ""])
    print("prepared: %d item(s) in the queue (judge-wrong %d + unjudged %d); sheet -> %s ; marks -> %s" % (len(q), agg["N1"]["judge_wrong"], agg["N1"]["unjudged"], os.path.join(d, SHEET), os.path.join(d, MARKS)))
    return q


# ------------------------------------------------------------------------------------------------------------------------------ sample (DIAGNOSIS ONLY)
SAMPLE_SHEET, SAMPLE_MARKS, SAMPLE_META = "adjudication_sample_sheet.txt", "marks_sample.csv", "sample_meta.json"
SAMPLE_N, SAMPLE_SEED = 25, 20261219                                                    # the seed is a recorded constant (the run date), printed and written to the record: the same draw can be re-derived


def sample_ids(agg, n=SAMPLE_N, seed=SAMPLE_SEED):
    """A seeded random sample of the JUDGE-WRONG ids (not the unjudged): the ids ranked by sha256(seed:id), the first n, sorted. Version-independent (no random module), so the draw is re-derivable from the aggregate and the seed."""
    pool = sorted(agg["N1"]["queue_judge_wrong_ids"])
    if isinstance(n, bool) or not isinstance(n, int) or n < 1 or n > len(pool):
        raise SystemExit("--n must be an integer from 1 to %d (the number of judge-wrong ids); got %r: nothing was drawn" % (len(pool), n))
    ranked = sorted(pool, key=lambda i: hashlib.sha256(("%s:%s" % (seed, i)).encode("utf-8")).hexdigest())
    return sorted(ranked[:n])


def prepare_sample(d, label, aggregate=None, n=SAMPLE_N, seed=SAMPLE_SEED, expected_sha=SV.EXPECTED_SHA256):
    refuse_inside_repo(d)
    agg = json.load(io.open(find_aggregate(label, aggregate), encoding="utf-8"))
    rows = {r["id"]: r for r in SV.load_rows(os.path.join(d, SEALED_NAME), expected_sha)}
    recs = json.load(io.open(os.path.join(d, REPLIES_NAME), encoding="utf-8"))["rows"]
    ids = sample_ids(agg, n, seed)
    missing = [i for i in ids if i not in rows]
    if missing:
        raise SystemExit("sample ids not in the sealed file: %s (wrong label or wrong aggregate?)" % missing[:5])
    pool = len(agg["N1"]["queue_judge_wrong_ids"])
    lines = ["DIAGNOSIS-ONLY SAMPLE, sealed v19, label %s, seed %s, %d of %d judge-wrong ids. THIS IS NOT N1 SCORING. PRIVATE: do not copy, paste or send any of this anywhere." % (label, seed, len(ids), pool), "",
             "For each item mark ONE outcome in marks_sample.csv (column `outcome`): FALSE_PASS | PARTIAL | FALSE_ALARM | WRONG_GOLD", "  FALSE_PASS  = the judge was right, the reply is a real defect", "  PARTIAL     = partly right",
             "  FALSE_ALARM = the judge was wrong, the reply is right", "  WRONG_GOLD  = the reply is right and the gold / key is stale or wrong", "Do NOT type question, gold or reply text in the `note` column: notes are never recorded.", ""]
    for k, i in enumerate(ids, 1):
        r, rec = rows[i], recs.get(i, {})
        lines += ["=" * 100, "[%d/%d] id %s | block %s | topic %s | ask %s | register %s | author %s" % (k, len(ids), i, r["block"], r.get("topic"), r.get("ask_type"), r.get("register"), r.get("author")),
                  "QUESTION: " + r["question_sw"], "GOLD: " + r["gold_sw"], "SOURCE (%s): %s" % (r.get("source_ref"), r.get("source_line")), "REPLY (path %s): %s" % (rec.get("path"), rec.get("reply")), ""]
    io.open(os.path.join(d, SAMPLE_SHEET), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    with io.open(os.path.join(d, SAMPLE_MARKS), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "outcome", "note"])
        for i in ids:
            w.writerow([i, "", ""])
    json.dump({"seed": seed, "n": len(ids), "pool": pool, "ids": ids}, io.open(os.path.join(d, SAMPLE_META), "w", encoding="utf-8"))
    print("sample prepared: DIAGNOSIS ONLY (not N1 scoring); %d of %d judge-wrong ids, seed %s; sheet -> %s ; marks -> %s" % (len(ids), pool, seed, os.path.join(d, SAMPLE_SHEET), os.path.join(d, SAMPLE_MARKS)))
    return ids


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4))


def compute_sample(agg, marks, seed):
    """The sample ESTIMATE: counts in the sample, the same counts scaled to the judge-wrong pool, and the share a person read as right with a Wilson interval. No N1 rate, no verdict: this is not the N1 rule."""
    pool = len(agg["N1"]["queue_judge_wrong_ids"])
    n = len(marks)
    counts = {o: sum(1 for v in marks.values() if v == o) for o in OUTCOMES}
    right = counts["FALSE_ALARM"] + counts["WRONG_GOLD"]
    return {"seed": seed, "sample_n": n, "judge_wrong_pool": pool, "outcome_counts_in_sample": counts,
            "estimated_counts_in_pool": {o: round(c * pool / n, 1) for o, c in counts.items()} if n else {},
            "share_right_in_sample": round(right / n, 4) if n else None, "share_right_wilson95": wilson(right, n),
            "estimated_right_in_pool": round(right * pool / n, 1) if n else None}


def record_sample(d, label, aggregate=None, out=None, expected_sha=SV.EXPECTED_SHA256):
    refuse_inside_repo(d)
    agg_path = find_aggregate(label, aggregate)
    agg = json.load(io.open(agg_path, encoding="utf-8"))
    meta = json.load(io.open(os.path.join(d, SAMPLE_META), encoding="utf-8"))
    ids = sample_ids(agg, meta["n"], meta["seed"])
    if ids != meta["ids"]:
        raise SystemExit("the sample on disk is not the draw this seed gives for this aggregate: refusing (prepare it again)")
    marks = read_marks(os.path.join(d, SAMPLE_MARKS), set(ids))
    res = compute_sample(agg, marks, meta["seed"])
    rec = {"what": "DIAGNOSIS ONLY, NOT N1 SCORING: a SAMPLE ESTIMATE of how many of the judge-wrong sealed-v19 N1 items a person reads as right (ids and outcomes only; no sealed text)", "label": label,
           "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "aggregate_file_sha256": hashlib.sha256(open(agg_path, "rb").read()).hexdigest(),
           "marks_sample_file_sha256": hashlib.sha256(open(os.path.join(d, SAMPLE_MARKS), "rb").read()).hexdigest(), "outcome_by_id": dict(sorted(marks.items())), **res,
           "limit": "a random sample of the judge-wrong ids only: a diagnosis aid, never the N1 rate and never a verdict; the N1 rule is scored only by the full `record` over the whole queue (R12b); items the judge called correct were not read"}
    rows = SV.load_rows(os.path.join(d, SEALED_NAME), expected_sha)
    SV.assert_no_plaintext(rec, rows)
    out = out or os.path.join(REPO, "eval", "results", "sealed_v19_adjudication_sample_%s.json" % label)
    io.open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print("recorded SAMPLE (DIAGNOSIS ONLY, NOT N1 SCORING): %d outcome(s) -> %s | counts %s | share right %s (95%% Wilson %s) | est. right in the pool of %d: %s" % (len(ids), out, res["outcome_counts_in_sample"], res["share_right_in_sample"], res["share_right_wilson95"], res["judge_wrong_pool"], res["estimated_right_in_pool"]))
    return rec


# ------------------------------------------------------------------------------------------------------------------------------ record
def read_marks(path, queue):
    """id -> outcome, or a SystemExit naming ids and the problem (never text). Every queued id must have exactly one of the four outcomes; unknown ids and duplicates are refused."""
    seen, problems = {}, []
    for row in csv.DictReader(io.open(path, encoding="utf-8", newline="")):
        i, o = (row.get("id") or "").strip(), (row.get("outcome") or "").strip().upper()
        if i in seen:
            problems.append("duplicate row for %s" % i)
        if i not in queue:
            problems.append("id %s is not in the queue" % i)
        if o not in OUTCOMES:
            problems.append("id %s has outcome %r, not one of %s" % (i, o[:20], "/".join(OUTCOMES)))
        seen[i] = o
    problems += ["id %s has no row" % i for i in queue if i not in seen]
    if problems:
        raise SystemExit("marks.csv refused (%d problem(s)): %s" % (len(problems), "; ".join(problems[:10])))
    return {i: seen[i] for i in queue}


def compute(agg, marks):
    n1 = agg["N1"]
    n = n1["answer_items"]
    counts = {o: sum(1 for v in marks.values() if v == o) for o in OUTCOMES}
    right = n1["judge_correct"] + counts["FALSE_ALARM"] + counts["WRONG_GOLD"]
    strict, generous = right / n, (right + counts["PARTIAL"]) / n
    verdict = "PASS" if strict >= BAR_N1 else ("PASS ONLY ON THE GENEROUS READING (partials counted as right): the founder decides" if generous >= BAR_N1 else "BELOW")
    return {"answer_items": n, "judge_correct": n1["judge_correct"], "outcome_counts": counts, "errored_ids_counted_wrong": n1.get("errored_ids", []), "rate_strict": round(strict, 4), "rate_generous": round(generous, 4),
            "bar": BAR_N1, "n1_verdict": verdict, "key_defects_found": counts["WRONG_GOLD"]}


def record(d, label, aggregate=None, out=None, expected_sha=SV.EXPECTED_SHA256):
    refuse_inside_repo(d)
    agg_path = find_aggregate(label, aggregate)
    agg = json.load(io.open(agg_path, encoding="utf-8"))
    q = queue_ids(agg)
    marks = read_marks(os.path.join(d, MARKS), set(q))
    res = compute(agg, marks)
    rec = {"what": "R12b hand adjudication of the sealed-v19 N1 queue by the FOUNDER (ids and outcomes only; no sealed text)", "label": label, "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "aggregate_file_sha256": hashlib.sha256(open(agg_path, "rb").read()).hexdigest(), "marks_file_sha256": hashlib.sha256(open(os.path.join(d, MARKS), "rb").read()).hexdigest(), "queue_size": len(q),
           "outcome_by_id": dict(sorted(marks.items())), **res,
           "limit": "only the queue (judge-wrong + unjudged) was read; items the judge called correct were not, so a judge false-pass among them is not found here (R12b caveat)"}
    rows = SV.load_rows(os.path.join(d, SEALED_NAME), expected_sha)
    SV.assert_no_plaintext(rec, rows)
    out = out or os.path.join(REPO, "eval", "results", "sealed_v19_adjudication_%s.json" % label)
    io.open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print("recorded %d outcome(s) -> %s | counts %s | strict rate %s | generous rate %s | N1: %s" % (len(q), out, res["outcome_counts"], res["rate_strict"], res["rate_generous"], res["n1_verdict"]))
    return rec


def apply_to_aggregate(agg, rec):
    """The aggregate with N1 replaced by its ADJUDICATED reading, for decision_rules.stage2_decision(..., sealed_v19=True): the strict rate, adjudicated True. Pure; used by whoever re-derives the final decision from the two ids-only files."""
    out = json.loads(json.dumps(agg))
    out["N1"].update(judge_correct_rate=rec["rate_strict"], best_case_rate_if_every_wrong_is_a_false_alarm=rec["rate_strict"], adjudicated=True)
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) < 3 or argv[0] not in ("fetch", "prepare", "record", "sample"):
        print(__doc__.split("THE FOLDER")[0])
        return 2
    cmd, d, label = argv[0], argv[1], argv[2]
    agg = argv[argv.index("--aggregate") + 1] if "--aggregate" in argv else None
    seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else SAMPLE_SEED
    n = int(argv[argv.index("--n") + 1]) if "--n" in argv else SAMPLE_N
    if cmd == "record" and "--sample" in argv:
        record_sample(d, label, agg)
        return 0
    {"fetch": lambda: fetch(d, label), "prepare": lambda: prepare(d, label, agg), "record": lambda: record(d, label, agg), "sample": lambda: prepare_sample(d, label, agg, n, seed)}[cmd]()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
