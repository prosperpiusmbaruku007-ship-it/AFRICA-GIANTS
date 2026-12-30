# -*- coding: utf-8 -*-
"""AFTER A FIX ROUND: which G2 verdicts still stand, one re-read sheet, a new R50 draw (founder with the advisor, 2026-12-30).
    python scripts/qwen17/v21_g2_round.py REF          # REF = the commit whose datasets/qwen17_v21/train.jsonl the first sheets were drawn from
CARRY-OVER RULE: a verdict stands when the row's content is unchanged. The content is what the reader saw: the block the sheet shows for the row, without number, verdict line and detector line; its sha256 is recorded. Every row whose
content changed, on a sheet or not, goes on docs/review/v21_g2/reread_02.md. The R50 30 is drawn again from the rebuilt train file by the fixed rule (docs/founder_sample_v21_30.json, sheet r50_02.md); the first record is kept beside it.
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
REREAD, R50_SHEET = os.path.join(OUT, "reread_02.md"), os.path.join(OUT, "r50_02.md")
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


def main(argv):
    if len(argv) != 1:
        raise SystemExit(__doc__)
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    old = {r["id"]: r for r in map(json.loads, subprocess.run(["git", "show", argv[0] + ":datasets/qwen17_v21/train.jsonl"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8").splitlines())}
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
    first = json.loads(read(R50_FIRST if os.path.exists(R50_FIRST) else R50))
    if has_verdict(REREAD) or has_verdict(R50_SHEET) or (os.path.exists(R50_FIRST) and record_problems(json.loads(read(R50)))):
        raise SystemExit("REFUSED: a verdict is already on the new sheets or on the new R50 record")
    if first["train_sha256"] != ix["train_sha256"]:
        raise SystemExit("REFUSED: the first R50 record and the sheets are not of the same draw")
    led, tally = {}, {}
    for x in ix["batches"]:
        name, c = "batch_%02d_%s.md" % (x["batch"], x["category"]), collections.Counter()
        got = parse(read(os.path.join(OUT, name)))
        if list(got) != x["ids"]:
            raise SystemExit("REFUSED: %s does not hold the drawn rows" % name)
        for i, (v, s, was) in got.items():
            if content_sha(old[i]) != s:
                raise SystemExit("REFUSED: %s: the sheet does not show the row of %s" % (i, argv[0]))
            st = status(v, s, by.get(i), was, G.detector_line(RD.detect(by[i]["question"], lex)) if was and i in by else "")
            c[st] += 1
            led.setdefault(i, []).append({"batch": x["batch"], "verdict": v or None, "content_sha256": s, "status": st})
        tally["%02d_%s" % (x["batch"], x["category"])] = dict(c)
    changed = [r["id"] for r in rows if r["id"] not in old or content_sha(old[r["id"]]) != content_sha(r)]
    if os.path.exists(R50_FIRST) is False:
        seen = parse(read(os.path.join(OUT, "batch_01_r50.md")))
        first["picks"] = [dict(p, verdict=seen[p["id"]][0] or None) for p in first["picks"]]
        if all(p["verdict"] for p in first["picks"]):
            first.update(recorded_by="founder", recorded_date="2026-12-30")
        G.write(R50_FIRST, json.dumps(first, ensure_ascii=False, indent=1) + "\n")
    G.write(os.path.join(OUT, "ledger.json"), json.dumps({"what": "which verdict of the first sheets still stands after the fix round (scripts/qwen17/v21_g2_round.py)", "first_train_sha256": ix["train_sha256"], "train_sha256": sha, "by_batch": tally,
            "changed_rows": changed, "gone_rows": sorted(set(old) - set(by)), "rows": led}, ensure_ascii=False, indent=1) + "\n")
    head = "Drawn from the CANDIDATE train file `%s` (not frozen)." % sha[:12]
    L = ["# v21 G2, second round: every row changed by the fix round of 2026-12-30 (%d rows)" % len(changed), "", "Per row: **ok** or **BAD: reason**. The verdicts of all other rows stand, because their content is unchanged.", "", head, ""]
    for k, i in enumerate(sorted(changed, key=lambda i: (by[i]["topic"], by[i]["v21_family"], i)), 1):
        L += G.show(k, by[i], "reread")
    G.write(REREAD, "\n".join(L))
    picks = FS.draw(rows, sha)
    L = ["# v21 R50, second draw: the random 30 (30 rows)", "", "Reader: **founder**. " + G.CATS["r50"][2], "", head + " Drawn from train.jsonl only; the seed %d is the first 8 hex digits of that file's sha256." % FS.seed_of(sha), ""]
    for k, (i, _f) in enumerate(picks, 1):
        L += G.show(k, by[i], "r50")
    G.write(R50_SHEET, "\n".join(L))
    G.write(R50, json.dumps({"train_sha256": sha, "valid_sha256": rep["valid_sha256"], "drawn_from": "train.jsonl only", "seed": FS.seed_of(sha), "n": FS.N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks],
            "recorded_by": None, "recorded_date": None}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({"changed": len(changed), "gone": len(set(old) - set(by)), "by_batch": tally}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
