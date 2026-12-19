# -*- coding: utf-8 -*-
"""W1b (writer language quality), part (b): the founder's BLIND fluency read. 40 gate400 questions, fixed seed; for each, the v19 reply and the live reply, order randomised per pair, system labels never shown.
Built like the sealed adjudication tool: a sheet + a marks CSV in a folder OUTSIDE the repo (the questions and replies are gate400, not sealed, but the sheet is still not for git); unblinding happens ONLY in `record`.

    python -X utf8 scripts/w1b/blind_read.py prepare <dir>     # writes <dir>/blind_sheet.txt and <dir>/blind_marks.csv
    (the founder fills blind_marks.csv: for each id, `reply_1` and `reply_2` = fluent | minor | garbled)
    python -X utf8 scripts/w1b/blind_read.py record  <dir>     # validates, unblinds, writes eval/results/w1b_blind_read_record.json (ids -> ratings, counts and the pre-registered decision rule; no text)

RATINGS: fluent = reads as natural Swahili; minor = understandable with a small slip (a wrong word or ending); garbled = words or sentences that are not Swahili or do not make sense.
THE ORDER of each pair is derived from sha256(seed:order:id), so no key file exists; the draw is re-derivable from the seed (a recorded constant). The sample is the 40 smallest sha256(seed:id) of the 400 gate ids.
DECISION RULE (fixed 2026-12-20, founder): the writer model choice becomes a v20 decision item if the v19 garbled share is >= 2 x the live garbled share (literally: with live share 0, any garbled v19 reply satisfies it; the counts are printed beside) OR the founder rates >= 25% of the v19 replies garbled. Otherwise writer language is not the binding problem."""
import csv, hashlib, io, json, os, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
V19 = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z", "eval_out_gpu1", "gate400_vllm_awq.json")
LIVE = os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json")
RECORD = os.path.join(REPO, "eval", "results", "w1b_blind_read_record.json")
SEED, N = 20261220, 40
RATINGS = {"fluent": "fluent", "f": "fluent", "minor": "minor", "m": "minor", "garbled": "garbled", "g": "garbled"}
SHEET, MARKS = "blind_sheet.txt", "blind_marks.csv"


def refuse_inside_repo(d):
    p = os.path.abspath(d)
    if p == REPO or p.startswith(REPO + os.sep):
        raise SystemExit("REFUSED: %s is inside the repo; use a folder outside it" % p)


def load():
    v19 = json.load(open(V19, encoding="utf-8"))["rows"]
    live = {r["id"]: r for r in json.load(open(LIVE, encoding="utf-8"))["rows"]}
    return v19, live


def sample_ids(ids, n=N, seed=SEED):
    return sorted(sorted(ids, key=lambda i: hashlib.sha256(("%s:%s" % (seed, i)).encode("utf-8")).hexdigest())[:n])


def v19_first(i, seed=SEED):
    """True when reply_1 is v19 (and reply_2 is live) for this id. Derived, never stored."""
    return hashlib.sha256(("%s:order:%s" % (seed, i)).encode("utf-8")).digest()[0] % 2 == 0


def prepare(d):
    refuse_inside_repo(d)
    v19, live = load()
    ids = sample_ids(set(v19) & set(live))
    os.makedirs(d, exist_ok=True)
    lines = ["BLIND FLUENCY READ, %d questions. PRIVATE: do not paste or send any of this anywhere." % len(ids),
             "For each id rate BOTH replies in blind_marks.csv (columns reply_1, reply_2) with one word:",
             "  fluent  = reads as natural Swahili",
             "  minor   = understandable, a small slip (a wrong word or ending)",
             "  garbled = words or sentences that are not Swahili or do not make sense",
             "Rate the LANGUAGE only, not whether the answer is right. Which system wrote which reply is hidden; do not try to guess.", ""]
    for i in ids:
        a, b = (v19[i].get("reply", ""), live[i].get("generated", "")) if v19_first(i) else (live[i].get("generated", ""), v19[i].get("reply", ""))
        lines += ["=" * 70, "ID %s" % i, "QUESTION: %s" % live[i].get("question_sw", ""), "", "REPLY 1:", a, "", "REPLY 2:", b, ""]
    io.open(os.path.join(d, SHEET), "w", encoding="utf-8").write("\n".join(lines))
    with io.open(os.path.join(d, MARKS), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "reply_1", "reply_2", "note"])
        for i in ids: w.writerow([i, "", "", ""])
    print("prepared %d ids (seed %s). Read %s, fill %s, then run record." % (len(ids), SEED, os.path.join(d, SHEET), os.path.join(d, MARKS)))


def read_marks(path, ids):
    rows = {}
    for r in csv.DictReader(io.open(path, encoding="utf-8", newline="")):
        rows[r["id"].strip()] = r
    missing = [i for i in ids if i not in rows]
    if missing or set(rows) != set(ids):
        raise SystemExit("the marks file does not hold exactly the %d sampled ids (missing %s)" % (len(ids), missing[:5]))
    out, bad = {}, []
    for i in ids:
        pair = []
        for col in ("reply_1", "reply_2"):
            v = RATINGS.get((rows[i].get(col) or "").strip().lower())
            if v is None:
                bad.append((i, col))
            pair.append(v)
        out[i] = pair
    if bad:
        raise SystemExit("unrated or invalid cells (use fluent / minor / garbled): %s%s" % (bad[:8], " ..." if len(bad) > 8 else ""))
    return out


def compute(marks):
    per, cnt = {}, {"v19": {"fluent": 0, "minor": 0, "garbled": 0}, "live": {"fluent": 0, "minor": 0, "garbled": 0}}
    for i, (r1, r2) in marks.items():
        a, b = (r1, r2) if v19_first(i) else (r2, r1)       # a = v19's rating, b = live's
        per[i] = {"v19": a, "live": b}
        cnt["v19"][a] += 1; cnt["live"][b] += 1
    n = len(marks)
    g19, gl = cnt["v19"]["garbled"] / n, cnt["live"]["garbled"] / n
    limb1, limb2 = g19 >= 2 * gl and cnt["v19"]["garbled"] > 0, g19 >= 0.25
    return {"seed": SEED, "n": n, "counts": cnt, "garbled_share": {"v19": round(g19, 4), "live": round(gl, 4)}, "per_id": per,
            "rule": {"v19_garbled_share_ge_2x_live": limb1, "v19_garbled_share_ge_25pct": limb2,
                     "writer_model_choice_becomes_a_v20_decision_item": bool(limb1 or limb2),
                     "note": "limb 1 is literal: with a live garbled share of 0 any garbled v19 reply satisfies it; read the counts. Small n: 40 pairs."}}


def record(d, out=RECORD):
    refuse_inside_repo(d)
    v19, live = load()
    ids = sample_ids(set(v19) & set(live))
    res = compute(read_marks(os.path.join(d, MARKS), ids))
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
    print("v19 :", res["counts"]["v19"]); print("live:", res["counts"]["live"]); print("garbled share:", res["garbled_share"]); print("rule:", res["rule"])
    print("recorded ->", out)
    return res


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) != 3 or argv[1] not in ("prepare", "record"):
        raise SystemExit(__doc__)
    {"prepare": prepare, "record": record}[argv[1]](argv[2])


if __name__ == "__main__":
    main(sys.argv)
