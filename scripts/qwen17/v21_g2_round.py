# -*- coding: utf-8 -*-
"""AFTER A FIX ROUND: which G2 verdicts still stand, one re-read sheet, a new R50 draw (founder with the advisor, 2026-12-30).
    python scripts/qwen17/v21_g2_round.py
CARRY-OVER RULE: a verdict stands when the row's content is unchanged. The content is what the reader saw: the block the sheet shows for the row, without number, verdict line and detector line; its sha256 is recorded. READ below names every
sheet that was read and the commit whose train file it shows. Every row changed since the last of them goes on the new re-read sheet (NOW). The R50 30 is drawn again from the rebuilt train file by the fixed rule (docs/founder_sample_v21_30.json).
Writes docs/review/v21_g2/ledger.json. It READS verdicts and writes none: an empty verdict is `awaiting`, never a pass. It refuses to replace a new sheet or an R50 record that already holds a verdict."""
import collections
import hashlib
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import make_v21_g2_sheets as G  # noqa: E402

REPO, OUT = G.REPO, G.OUT
R50 = os.path.join(REPO, "docs", "founder_sample_v21_30.json")
R50_FIRST = os.path.join(REPO, "docs", "founder_sample_v21_30_round1.json")
READ = ((1, "3b4b60313b65e10851f3f45008dd95aea4745e12", None), (2, "d2dcce1ae42c17ff4f980c84f03bc8020b87d647", "reread_02.md"), (3, "5dead10fee66a108fcb626d2c9d7b2ba2e763e16", "reread_03.md"))        # (round, commit, its re-read sheet; None = the 22 batches of index.json)
NOW = len(READ) + 1
REREAD, R50_SHEET = os.path.join(OUT, "reread_%02d.md" % NOW), os.path.join(OUT, "r50_%02d.md" % NOW)
GOOD = ("ok", "agree", "approve")
_HEAD = re.compile(r"(?m)^### \d+\. `(v21_[0-9a-f]{12})`$")


def read(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def content(block):
    """the block as read, without its verdict and detector lines and without outer blank lines."""
    return "\n".join(x.rstrip() for x in block.split("\n") if not x.startswith(("VERDICT:", "- detector:"))).strip()


def content_sha(row):
    return hashlib.sha256(content("\n".join(G.show(1, row, "carry")[1:])).encode("utf-8")).hexdigest()


def parse(text):
    """{id: (verdict text, content sha256, detector line)} of one sheet. Refuses a block without exactly one verdict line, and an id twice."""
    p, out = _HEAD.split(text), {}
    for i, b in zip(p[1::2], p[2::2]):
        v = re.findall(r"(?m)^VERDICT:[ \t]*(.*?)[ \t]*$", b)
        if len(v) != 1 or i in out:
            raise ValueError("%s: %d verdict lines, or listed twice" % (i, len(v)))
        out[i] = (v[0], hashlib.sha256(content(b).encode("utf-8")).hexdigest(), "".join(re.findall(r"(?m)^- detector: \*\*(.*)\*\*$", b)))
    return out


def status(verdict, sha, row, was="", now=""):
    """stands | re-read | gone | awaiting | register changed, for one row of a sheet."""
    if row is None:
        return "gone"
    if content_sha(row) != sha:
        return "re-read"
    if not verdict:
        return "awaiting"
    return "register changed" if was != now else "stands"


def has_verdict(path):
    return os.path.exists(path) and bool(re.search(r"(?m)^VERDICT:[ \t]*\S", read(path)))


def record_problems(rec):
    """an R50 record that holds a verdict may not be replaced."""
    return bool(rec.get("recorded_by") or any(p.get("verdict") for p in rec["picks"]))


def train_at(ref):
    """{id: row} of the train file of a commit."""
    raw = subprocess.run(["git", "show", ref + ":datasets/qwen17_v21/train.jsonl"], cwd=REPO, capture_output=True, check=True).stdout
    return {r["id"]: r for r in map(json.loads, raw.decode("utf-8").splitlines())}


def main():
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    olds = {n: train_at(ref) for n, ref, _s in READ}
    old = olds[READ[-1][0]]
    forbid_dev()
    import founder_sample as FS
    import register_detector as RD
    import v21_register_floors as F
    with open(os.path.join(G.DATA, "train.jsonl"), "rb") as f:
        b = f.read()
    sha, rep = hashlib.sha256(b).hexdigest(), json.loads(read(os.path.join(G.DATA, "build_report.json")))
    if rep["train_sha256"] != sha or any(g["result"] == "REFUSED" for g in rep["gates"]):
        raise SystemExit("REFUSED: the build report is not of this train file, or a gate refuses")
    rows = [json.loads(x) for x in b.decode("utf-8").splitlines()]
    F.require_register_floors(rows)
    by, lex, ix = {r["id"]: r for r in rows}, F.load_lexicon(), json.loads(read(os.path.join(OUT, "index.json")))
    first = json.loads(read(R50_FIRST))
    if has_verdict(REREAD) or has_verdict(R50_SHEET) or record_problems(json.loads(read(R50))):
        raise SystemExit("REFUSED: a verdict is already on the new sheets or on the new R50 record")
    if first["train_sha256"] != ix["train_sha256"]:
        raise SystemExit("REFUSED: the first R50 record and the sheets are not of the same draw")
    led, tally = {}, {}
    sheets = [(n, "batch_%02d_%s" % (x["batch"], x["category"]), x["ids"]) for n, _r, s in READ if s is None for x in ix["batches"]] + [(n, s[:-3], None) for n, _r, s in READ if s]
    for n, name, ids in sheets:
        c = collections.Counter()
        got = parse(read(os.path.join(OUT, name + ".md")))
        if ids is not None and list(got) != ids:
            raise SystemExit("REFUSED: %s does not hold the drawn rows" % name)
        for i, (v, s, was) in got.items():
            if content_sha(olds[n][i]) != s:
                raise SystemExit("REFUSED: %s: %s does not show the row of its round" % (i, name))
            st = status(v, s, by.get(i), was, G.detector_line(RD.detect(by[i]["question"], lex)) if was and i in by else "")
            c[st] += 1
            led.setdefault(i, []).append({"sheet": name, "verdict": v or None, "content_sha256": s, "status": st})
        tally[name] = dict(c)
    changed = [r["id"] for r in rows if r["id"] not in old or content_sha(old[r["id"]]) != content_sha(r)]
    G.write(os.path.join(OUT, "ledger.json"), json.dumps({"what": "which verdict of every read sheet still stands after fix round %d (scripts/qwen17/v21_g2_round.py)" % (NOW - 1), "first_train_sha256": ix["train_sha256"], "train_sha256": sha, "by_sheet": tally,
            "changed_rows": changed, "gone_rows": sorted(set(old) - set(by)), "rows": led}, ensure_ascii=False, indent=1) + "\n")
    head = "Drawn from the CANDIDATE train file `%s` (not frozen)." % sha[:12]
    L = ["# v21 G2, round %d: every row changed after the R50 verdicts of 2026-12-30 (%d rows)" % (NOW, len(changed)), "", "Per row: **ok** or **BAD: reason**. The verdicts of all other rows stand, because their content is unchanged.", "", head, ""]
    for k, i in enumerate(sorted(changed, key=lambda i: (by[i]["topic"], by[i]["v21_family"], i)), 1):
        L += G.show(k, by[i], "reread")
    G.write(REREAD, "\n".join(L))
    picks = FS.draw(rows, sha)
    L = ["# v21 R50, draw %d: the random 30 (30 rows)" % NOW, "", "Reader: **founder**. " + G.CATS["r50"][2], "", head + " Drawn from train.jsonl only; the seed %d is the first 8 hex digits of that file's sha256." % FS.seed_of(sha), ""]
    for k, (i, _f) in enumerate(picks, 1):
        L += G.show(k, by[i], "r50")
    G.write(R50_SHEET, "\n".join(L))
    G.write(R50, json.dumps({"train_sha256": sha, "valid_sha256": rep["valid_sha256"], "drawn_from": "train.jsonl only", "seed": FS.seed_of(sha), "n": FS.N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks],
            "recorded_by": None, "recorded_date": None}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({"changed": len(changed), "gone": len(set(old) - set(by)), "by_sheet": tally}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
