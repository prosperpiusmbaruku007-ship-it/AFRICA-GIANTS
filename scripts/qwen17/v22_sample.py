# -*- coding: utf-8 -*-
"""THE FOUNDER'S 30 ROWS FOR v22 (R50), drawn from train.jsonl alone as for v21: valid.jsonl is v20's file, read long ago.
    python scripts/qwen17/v22_sample.py draw             # after the last build: docs/founder_sample_v22_30.json and .md
    python scripts/qwen17/v22_sample.py record V.json    # ONLY on the founder's own reply: {"row id": "approve" | "reject: reason"} for all 30
The draw and its rule are founder_sample.py's; training_gate.py computes it again. A new build voids it."""
import datetime
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import founder_sample as FS  # noqa: E402
import training_gate as TG  # noqa: E402

DATA = os.path.join(TG.REPO, "datasets", "qwen17_v22")


def write(rec, path):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")


def draw(data=DATA, out=None):
    out, only = out or TG.TRAIN_ONLY["qwen17_v22"]["sample"], TG.TRAIN_ONLY["qwen17_v22"]
    with io.open(os.path.join(data, "audit_report.json"), encoding="utf-8") as f:
        rep = json.load(f)
    if rep.get("dataset_sha256") != TG.AD.dataset_sha256(data) or rep.get("failures") != 0:
        raise SystemExit("REFUSED: draw only after a clean audit of this build")
    if TG.file_sha256(os.path.join(data, "valid.jsonl")) != only["valid_sha256"]:
        raise SystemExit("REFUSED: valid.jsonl is not v20's")
    sha = TG.file_sha256(os.path.join(data, "train.jsonl"))
    rows = [r for r in TG.AD.load_rows(data) if r["_file"] == "train.jsonl"]
    picks = FS.draw(rows, sha)
    write({"train_sha256": sha, "valid_sha256": only["valid_sha256"], "drawn_from": "train.jsonl only", "seed": FS.seed_of(sha), "n": FS.N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}, out)
    md = FS.render_md({r["id"]: r for r in rows}, picks, sha, FS.seed_of(sha)).replace("(train+valid)", "(train.jsonl)")
    with io.open(os.path.splitext(out)[0] + ".md", "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    return picks


def record(verdicts, out=None, today=None):
    out = out or TG.TRAIN_ONLY["qwen17_v22"]["sample"]
    with io.open(out, encoding="utf-8") as f:
        rec = json.load(f)
    if set(verdicts) != {p["id"] for p in rec["picks"]} or not all(v == "approve" or str(v).startswith("reject:") for v in verdicts.values()):
        raise SystemExit("REFUSED: one 'approve' or 'reject: reason' for each of the 30 drawn ids")
    for p in rec["picks"]:
        p["verdict"] = verdicts[p["id"]]
    write(dict(rec, recorded_by="founder", recorded_date=today or datetime.date.today().isoformat()), out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import v21_g0
    v21_g0.require_g0()
    if sys.argv[1:] == ["draw"]:
        print("drew %d rows" % len(draw()))
    elif sys.argv[1:2] == ["record"] and len(sys.argv) == 3:
        with io.open(sys.argv[2], encoding="utf-8") as fh:
            record(json.load(fh))
    else:
        print(__doc__)
        sys.exit(2)
