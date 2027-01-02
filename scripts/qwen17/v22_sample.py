# -*- coding: utf-8 -*-
"""THE FOUNDER'S 30 ROWS FOR v22 (R50), drawn from train.jsonl alone as for v21: valid.jsonl is v20's file, read long ago.
    python scripts/qwen17/v22_sample.py draw             # after the last build: docs/founder_sample_v22_30.json and .md
    python scripts/qwen17/v22_sample.py gate             # the R50 training gate for v22: exit 0 cleared, 1 refused, 2 could not evaluate
    python scripts/qwen17/v22_sample.py record V.json    # ONLY on the founder's own reply: {"row id": "approve" | "reject: reason"} for all 30
The draw and its rule are founder_sample.py's; training_gate.py computes it again. A new build voids it.
A CARRIED SAMPLE (founder with the advisor, 2027-01-02, docs/decisions/2027-01-02_v22_sample_carried.md): the approval of one build holds for one later build, and only when nothing but rows on signed sheets differs.
The record (CARRY) keeps the old line of each changed row. Put back, they must give the approved build byte for byte; each changed row must be the one on its signed sheet, with the same prompt as before.
training_gate.py itself is pinned in v21's training record and is not edited: `gate` runs it unchanged, with v22's entry in its table of datasets drawn from train.jsonl alone."""
import datetime
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import founder_sample as FS  # noqa: E402
import training_gate as TG  # noqa: E402

ONLY = {"sample": os.path.join(TG.REPO, "docs", "founder_sample_v22_30.json"), "valid_sha256": TG.TRAIN_ONLY["qwen17_v21"]["valid_sha256"]}      # the same v20 valid.jsonl, byte for byte
DATA = os.path.join(TG.REPO, "datasets", "qwen17_v22")
CARRY = os.path.join(TG.REPO, "docs", "founder_sample_v22_30_carried.json")


def write(rec, path):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")


def draw(data=DATA, out=None):
    out, only = out or ONLY["sample"], ONLY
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
    out = out or ONLY["sample"]
    with io.open(out, encoding="utf-8") as f:
        rec = json.load(f)
    if set(verdicts) != {p["id"] for p in rec["picks"]} or not all(v == "approve" or str(v).startswith("reject:") for v in verdicts.values()):
        raise SystemExit("REFUSED: one 'approve' or 'reject: reason' for each of the 30 drawn ids")
    for p in rec["picks"]:
        p["verdict"] = verdicts[p["id"]]
    write(dict(rec, recorded_by="founder", recorded_date=today or datetime.date.today().isoformat()), out)


def signed_rows():
    """{id: row}: every row of a sheet the founder signed, as it goes into the train file."""
    import build_v22_dataset as D
    import v22_extra as X
    ok, out = X.usable_ids(), {}
    for b in X.batches():
        with io.open(os.path.join(X.R.OUT, "batch_%02d.json" % b), encoding="utf-8") as f:
            out.update({r["id"]: D.final_row(r) for r in json.load(f)["rows"] if r["id"] in ok})
    return out


def carried(rec, data, signed):
    """(the train file the founder's 30 rows were drawn from, rebuilt; [problems])"""
    with io.open(os.path.join(data, "train.jsonl"), encoding="utf-8", newline="") as f:
        lines = f.read().splitlines(True)
    old, at, bad = rec["old_lines"], {}, []
    for n, ln in enumerate(lines):
        at.setdefault(json.loads(ln)["id"], []).append(n)
    if rec.get("approved_by") != "founder" or not rec.get("date"):
        bad.append("sample: the carry is not the founder's, with a date")
    if rec["to_dataset_sha256"] != TG.AD.dataset_sha256(data):
        bad.append("sample: carried to another build than this one")
    for i, ln in old.items():
        if len(at.get(i, [])) != 1:
            return "", bad + ["sample: %s is not one row of this build" % i]
        now, was = json.loads(lines[at[i][0]]), json.loads(ln)
        if now != signed.get(i):
            bad.append("sample: %s changed and is not the row of a signed sheet" % i)
        if was["id"] != i or now["messages"][:-1] != was["messages"][:-1] or now["question"] != was["question"]:
            bad.append("sample: %s changed in more than its reply" % i)
        lines[at[i][0]] = ln
    base = "".join(lines)
    if not old or hashlib.sha256(base.encode("utf-8")).hexdigest() != rec["from_train_sha256"]:
        bad.append("sample: more changed since the approved build than the rows on signed sheets")
    return base, bad


def carry_gate(rec):
    """the two limbs of training_gate.py: the audit on THIS build, the founder's sample on the build it was drawn from."""
    base, bad = carried(rec, DATA, signed_rows())
    with tempfile.TemporaryDirectory() as tmp:
        d = os.path.join(tmp, "qwen17_v22")
        os.makedirs(d)
        with io.open(os.path.join(d, "train.jsonl"), "w", encoding="utf-8", newline="") as f:
            f.write(base)
        shutil.copy(os.path.join(DATA, "valid.jsonl"), d)
        if not bad:
            bad = [p for p in TG.check(d)[1]["problems"] if p.startswith("sample:")]
        bad = [p for p in TG.check(DATA)[1]["problems"] if p.startswith("audit:")] + bad
    if bad:
        print("TRAINING GATE: REFUSED.")
        print("\n".join("  - " + p for p in bad))
        return 1
    print("TRAINING GATE: CLEARED (audit clean over this dataset; the founder's 30 approvals carried from %s, %d signed row changed; sha256 %s)." % (rec["from_dataset_sha256"][:12], len(rec["old_lines"]), rec["to_dataset_sha256"][:12]))
    return 0


def gate():
    """training_gate.py's own main on the v22 dataset, or the carried sample when the 30 rows were drawn from an earlier build. Its table gets v22's entry for the length of this call."""
    TG.TRAIN_ONLY["qwen17_v22"] = ONLY
    try:
        if os.path.exists(CARRY) and os.path.exists(ONLY["sample"]):
            with io.open(ONLY["sample"], encoding="utf-8") as f:
                drawn = json.load(f)["train_sha256"]
            if drawn != TG.file_sha256(os.path.join(DATA, "train.jsonl")):
                with io.open(CARRY, encoding="utf-8") as f:
                    return carry_gate(json.load(f))
        return TG.main(["--data", DATA])
    except Exception as e:                                               # noqa: BLE001  not evaluated is never a pass
        print("TRAINING GATE: COULD NOT EVALUATE (%s: %s). This is NOT a pass." % (type(e).__name__, e))
        return 2
    finally:
        del TG.TRAIN_ONLY["qwen17_v22"]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import v21_g0
    v21_g0.require_g0()
    if sys.argv[1:] == ["draw"]:
        print("drew %d rows" % len(draw()))
    elif sys.argv[1:] == ["gate"]:
        sys.exit(gate())
    elif sys.argv[1:2] == ["record"] and len(sys.argv) == 3:
        with io.open(sys.argv[2], encoding="utf-8") as fh:
            record(json.load(fh))
    else:
        print(__doc__)
        sys.exit(2)
