# -*- coding: utf-8 -*-
"""THE v21 READING: R50's random 30 and the G2 batches (master plan H2; founder, 2026-12-29). Writes docs/review/v21_g2/batch_01..22 (.md, empty verdict lines), docs/review/v21_g2/index.json (every id, its batch, the seed) and
docs/founder_sample_v21_30.json (the R50 record, all verdicts empty; batch 01 is its sheet).
    python scripts/qwen17/make_v21_g2_sheets.py
Every draw is reproducible: seed = the first 8 hex digits of the sha256 of train.jsonl plus the category name; ids are taken from the id-sorted list. A rebuild changes the seed; v21_g2_round.py then says which verdicts stand (founder's carry-over rule, 2026-12-30).
The R50 30 is `founder_sample.draw` over the TRAIN file only, as the advisor ruled for the pilot on 2026-12-27: valid.jsonl is v20's file byte for byte, already read, and a quarter of the 30 would fall on it.
`training_gate.py` recomputes the same train-only draw for v21 (founder, 2026-12-30).
NO VERDICT IS WRITTEN HERE. The detector verdict beside a register row is the detector's, and says so."""
import collections
import hashlib
import io
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
DATA = os.path.join(REPO, "datasets", "qwen17_v21")
OUT = os.path.join(REPO, "docs", "review", "v21_g2")
SIZE = 40
CARRIED = (("writer answers", lambda r: r["kind"] == "answer" and r.get("covers")), ("U", lambda r: r["v21_family"] == "U"), ("CV", lambda r: r["v21_family"] == "CV"), ("RT", lambda r: r["v21_family"] == "RT"),
           ("SF", lambda r: r["v21_family"].startswith("SAFETY")))
# category -> (planned rows in H2, who reads, what is asked)
CATS = {
    "r50": (30, "founder", "The R50 random 30. Per row: **approve** or **reject: reason**."),
    "register": (40, "founder", "Is the register detector right? 20 carried and 20 new rows; the detector's own verdict stands beside each. Per row: **agree** or **disagree**."),
    "same_topic": (300, "advisor first, founder signs", "Abstain rows that show a fact of the SAME topic. Does the shown fact answer the question, wholly or partly? Per row: **ok** (it does not) or **BAD: reason**."),
    "partial": (120, "founder", "A PARTIAL row and its fully covered twin. Is the missing part really missing in the first, and answered in the second? Per row: **ok** or **BAD: reason**."),
    "safety": (90, "founder", "60 new hard negatives (they must NOT be read as a safety message) and 30 positives. Is the frame's `safety_intent` right? Per row: **ok** or **BAD: reason**."),
    "topic_vs_reply": (145, "advisor", "NEW and re-rendered answer rows. The gate flagged none, so these are a random sample of the same population. Does the reply answer the question from the shown fact? Per row: **ok** or **BAD: reason**."),
    "carried": (150, "advisor", "30 random CARRIED rows of each group (writer answers, U, CV, RT, SF). Still right today? Per row: **ok** or **BAD: reason**."),
}


def draws(rows, same_topic, flagged, train_sha):
    """{category: [ids]} in reading order. `flagged` = ids the topic-vs-reply gate names; every one is read, then random rows of the same population fill the category."""
    import founder_sample as FS
    by, used, out = {r["id"]: r for r in rows}, set(), collections.OrderedDict()

    def rng(name):
        return random.Random(train_sha[:8] + "|" + name)

    def take(name, pool, n):
        ids = rng(name).sample(sorted(i for i in pool if i not in used), n)
        used.update(ids)
        return ids
    out["r50"] = [i for i, _f in FS.draw(rows, train_sha)]
    used.update(out["r50"])
    out["same_topic"] = sorted(same_topic, key=lambda i: (by[i]["topic"], by[i]["v21_family"], i))                        # every one, whatever else drew it
    used.update(same_topic)
    typed = [r for r in rows if "v21_real_user" in r and r["v21_origin"] in ("carried", "new")]
    out["register"] = take("register carried", [r["id"] for r in typed if r["v21_origin"] == "carried"], 20) + take("register new", [r["id"] for r in typed if r["v21_origin"] == "new"], 20)
    pair = {(r.get("pair_id"), r["v21_family"]): r["id"] for r in rows if r.get("pair_id")}
    part = take("partial", [r["id"] for r in rows if r["v21_family"] == "PARTIAL" and pair.get((r["pair_id"], "TWIN")) not in used], 60)
    out["partial"] = [x for i in part for x in (i, pair[by[i]["pair_id"], "TWIN"])]
    used.update(out["partial"])
    out["safety"] = take("safety hard", [r["id"] for r in rows if r["v21_family"] == "SAFETY_HARD_NEG" and r["v21_origin"] == "new"], 60) + take("safety positive", [r["id"] for r in rows if r["v21_family"] == "SAFETY_POS"], 30)
    pool = [r["id"] for r in rows if r["kind"] == "answer" and r.get("covers") and r["v21_origin"] != "carried"]
    out["topic_vs_reply"] = sorted(flagged) + take("topic_vs_reply", pool, max(0, CATS["topic_vs_reply"][0] - len(flagged)))
    out["carried"] = [i for name, f in CARRIED for i in take("carried " + name, [r["id"] for r in rows if r["v21_origin"] == "carried" and f(r)], 30)]
    return collections.OrderedDict((c, out[c]) for c in CATS)


def batches(drawn):
    """[(number, category, ids)] : each category in parts of at most SIZE, a pair never split."""
    out = []
    for c, ids in drawn.items():
        k = -(-len(ids) // SIZE)
        step = 2 if c == "partial" else 1
        units = [ids[i:i + step] for i in range(0, len(ids), step)]
        q, extra = divmod(len(units), k)
        at = 0
        for j in range(k):
            n = q + (j < extra)
            out.append((len(out) + 1, c, [x for u in units[at:at + n] for x in u]))
            at += n
    return out


def detector_line(d):
    """the detector's verdict and the signals it fired on."""
    s = d["strong"] + d["weak"]
    return "%s; signals: %s" % (d["verdict"].replace("_", "-"), ", ".join(s) or "none")


def show(n, r, cat, detector=None):
    L = ["### %d. `%s`" % (n, r["id"]), "", "%s, rule %s, topic %s, %s" % (r["v21_family"], r["rule_id"], r["topic"], r["v21_origin"].replace("_", " ")), ""]
    for role, t in r.get("history") or []:
        L.append("- before, %s: %s" % (role, t))
    L.append("- **message:** " + r["question"])
    if r["kind"] == "answer":
        L += ["- shown fact %d: %s" % (i, f) for i, f in enumerate(r["facts"], 1)]
        L.append("- **reply:** " + (r["answer"] if r.get("covers") else "(abstains: covers false, no reply text)"))
    else:
        L.append("- **frame:** `%s`" % r["messages"][-1]["content"])
    if cat == "register":
        L.append("- detector: **%s**" % detector)
    return L + ["", "VERDICT: ", ""]


def write(name, text):
    with io.open(name, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    import founder_sample as FS
    import register_detector as RD
    import v21_register_floors as F
    b = open(os.path.join(DATA, "train.jsonl"), "rb").read()
    sha = hashlib.sha256(b).hexdigest()
    rep = json.load(io.open(os.path.join(DATA, "build_report.json"), encoding="utf-8"))
    if rep["train_sha256"] != sha or any(g["result"] == "REFUSED" for g in rep["gates"]):
        raise SystemExit("REFUSED: the build report is not of this train file, or a gate refuses")
    rows = [json.loads(x) for x in b.decode("utf-8").splitlines()]
    F.require_register_floors(rows)
    by, lex = {r["id"]: r for r in rows}, F.load_lexicon()
    drawn = draws(rows, rep["same_topic_rows"], [], sha)                                      # the topic-vs-reply gate is at 0 or the report above would say REFUSED
    os.makedirs(OUT, exist_ok=True)
    held = [n for n in sorted(os.listdir(OUT)) if n.endswith(".md") and re.search(r"(?m)^VERDICT:[ \t]*\S", io.open(os.path.join(OUT, n), encoding="utf-8").read())]
    if held:
        raise SystemExit("REFUSED: verdicts are written on %s; after a fix round run v21_g2_round.py" % ", ".join(held))
    B, seen = batches(drawn), []
    for n, c, ids in B:
        planned, who, ask = CATS[c]
        L = ["# v21 G2 batch %02d of %d: %s (%d rows)" % (n, len(B), c.replace("_", " "), len(ids)), "", "Reader: **%s**. %s" % (who, ask), "",
             "Drawn from the CANDIDATE train file `%s` (not frozen); a rebuild voids this sheet. The category holds %d rows (planned %d)." % (sha[:12], len(drawn[c]), planned), ""]
        for k, i in enumerate(ids, 1):
            L += show(k, by[i], c, detector_line(RD.detect(by[i]["question"], lex)) if c == "register" else None)
        write(os.path.join(OUT, "batch_%02d_%s.md" % (n, c)), "\n".join(L))
        seen.append({"batch": n, "category": c, "reader": who, "rows": len(ids), "ids": ids})
    write(os.path.join(OUT, "index.json"), json.dumps({"what": "the v21 G2 draw (scripts/qwen17/make_v21_g2_sheets.py); no verdict is recorded here", "train_sha256": sha, "rows": sum(len(x["ids"]) for x in seen),
          "planned": {c: v[0] for c, v in CATS.items()}, "drawn": {c: len(v) for c, v in drawn.items()}, "batches": seen}, ensure_ascii=False, indent=1) + "\n")
    picks = FS.draw(rows, sha)
    write(os.path.join(REPO, "docs", "founder_sample_v21_30.json"), json.dumps({"train_sha256": sha, "valid_sha256": rep["valid_sha256"], "drawn_from": "train.jsonl only", "seed": FS.seed_of(sha), "n": FS.N,
          "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}, ensure_ascii=False, indent=1) + "\n")
    print("%d batches, %d rows: %s" % (len(B), sum(len(x["ids"]) for x in seen), {c: len(v) for c, v in drawn.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
