# -*- coding: utf-8 -*-
"""Derives the v21 PILOT-2 TRAINING CELLS (kaggle/RUN_PILOT2_TRAIN_V21P2_A_2026_12_28.md and _B_) from the v21 PILOT cells (`make_pilot_train_cell.derive(arm)`), which derive from the v20 cell. DRAFT, NOT RUN, NOT APPROVED.
    python scripts/qwen17/make_pilot2_train_cell.py            # writes both .md files
    python scripts/qwen17/make_pilot2_train_cell.py --check    # exit 0 only if both committed files equal what this script would write now
Design: docs/decisions/2026-12-28_v21_pilot2_design.md. Every substitution is exact-match with a stated count, so a drifted pilot cell fails at generation time, never on Kaggle. What changes from the pilot cell (the RECIPE is not among them):
  * data: datasets/qwen17_pilot_v21p2_A|B (1,104 arm rows + the 1,463-row replay set = 2,567 rows, 161 optimizer steps at 16 rows/step); the preamble runs scripts/qwen17/pilot2_gate.py (signature, audit, arm rows, replay, replay sample, DEV overlap, FUTA).
  * write target: the SAME private repo, NEW folders checkpoints_pilot2_<arm>/ and adapter_pilot2_<arm>/ (the pilot's folders stay untouched); start adapter v20 (cec71076...), read-only.
  * cadence: the CLEAN-slice guard (121 rows, STOP above 0.0695, UNCHANGED) every 12 steps (12, 24, ..., 156 and the end 161) instead of every 23, so a drifting arm stops after about 12 steps; a checkpoint every 24.
  * the information-only slice is the FIRST 60 of its pinned 300 (never a stop decision), to keep each guard evaluation cheap.
  LR 5e-5, 1 epoch, fresh optimizer, LoRA r 32 / alpha 64, MAX_SEQ 2560, 16 rows per step, warmup ratio 0.03, seed 17: UNCHANGED (the v20 / v21p recipe)."""
import hashlib
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_pilot_train_cell as MT  # noqa: E402

OUT = {a: os.path.join(REPO, "kaggle", "RUN_PILOT2_TRAIN_V21P2_%s_2026_12_28.md" % a) for a in "AB"}
STEPS, EVAL_EVERY, SAVE_EVERY, N_INFO = 161, 12, 24, 60


def dataset_pins(arm):
    d = os.path.join(REPO, "datasets", "qwen17_pilot_v21p2_" + arm)
    tr, va = (hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() for f in ("train.jsonl", "valid.jsonl"))
    h = hashlib.sha256()
    for fn in ("train.jsonl", "valid.jsonl"):
        h.update(open(os.path.join(d, fn), "rb").read())
    return {"train": tr, "valid": va, "dataset": h.hexdigest()}


def info_ids():
    ids = [json.loads(l)["id"] for l in io.open(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"), encoding="utf-8") if l.strip()]
    q19 = sorted(i for i in ids if i.startswith("q19_"))
    sub = random.Random(20261217).sample(q19, 300)[:N_INFO]
    return sub, hashlib.sha256(chr(10).join(sorted(sub)).encode("utf-8")).hexdigest()


def derive(arm):
    assert arm in ("A", "B")
    src = MT.derive(arm)
    old, new = MT.dataset_pins(arm), dataset_pins(arm)
    sub, line = MT._sub, MT._line
    for k in ("train", "dataset"):
        assert src.count(old[k]) >= 1, k
        src = src.replace(old[k], new[k])
    assert old["valid"] == new["valid"]
    for a, b in (("qwen17_pilot_v21p_" + arm, "qwen17_pilot_v21p2_" + arm), ("checkpoints_pilot_" + arm, "checkpoints_pilot2_" + arm), ("adapter_pilot_" + arm, "adapter_pilot2_" + arm),
                 ("scripts/qwen17/pilot_gate.py", "scripts/qwen17/pilot2_gate.py"), ('DATA_HINT = "qwen17-pilot-v21p-%s"' % arm.lower(), 'DATA_HINT = "qwen17-pilot-v21p2-%s"' % arm.lower())):
        assert src.count(a) >= 1, a
        src = src.replace(a, b)
    src = src.replace("`qwen17-pilot-v21p-%s`" % arm.lower(), "`qwen17-pilot-v21p2-%s`" % arm.lower())
    src = line(src, "SAVE_EVERY = ", "SAVE_EVERY = %d                      # 2,567 rows / 16 = %d optimizer steps: a checkpoint every %d" % (SAVE_EVERY, STEPS, SAVE_EVERY))
    src = line(src, "EVAL_EVERY = ", "EVAL_EVERY = %d                      # the CLEAN-slice guard (121 rows, STOP above 0.0695, UNCHANGED) at steps 12, 24, ..., 156 and the end (%d)" % (EVAL_EVERY, STEPS))
    src = sub(src, "(evaluated every EVAL_EVERY = 23 steps and at the end)", "(evaluated every EVAL_EVERY = %d steps and at the end)" % EVAL_EVERY)
    src = line(src, "# THE PILOT TOP-UP (docs/decisions/2026-12-24_v21_pilot_and_dev_design.md)",
               "# THE PILOT-2 TOP-UP (docs/decisions/2026-12-28_v21_pilot2_design.md): the v20 recipe unchanged (LR 5e-5, 1 epoch, FRESH optimizer, LoRA r 32 / alpha 64); the CLEAN-slice guard (121 rows) every 12 steps and the end (161): STOP if eval_loss > 0.0695.")
    ids, sha = info_ids()
    src = line(src, "INFO_EVAL_IDS = ", "INFO_EVAL_IDS = %r                          # INFORMATION ONLY: the first %d of the pinned 300 q19_* valid rows (random.Random(20261217).sample(sorted q19 ids, 300)[:%d]); never a stop decision" % (ids, N_INFO, N_INFO))
    src = line(src, "INFO_EVAL_IDS_SHA256 = ", 'INFO_EVAL_IDS_SHA256 = "%s"                 # sha256 of the SORTED ids joined by newlines' % sha)
    src = line(src, "assert len(INFO_EVAL_IDS) == 300 and", 'assert len(INFO_EVAL_IDS) == %d and hashlib.sha256(chr(10).join(sorted(INFO_EVAL_IDS)).encode("utf-8")).hexdigest() == INFO_EVAL_IDS_SHA256, "the information-only ids are not the pinned %d"' % (N_INFO, N_INFO))
    src = line(src, "assert INFO_EVAL_IDS == random.Random(20261217).sample(_q19, 300)", 'assert INFO_EVAL_IDS == random.Random(20261217).sample(_q19, 300)[:%d], "the information-only ids are not the first %d of random.Random(20261217).sample(300) over the sorted q19_* valid ids of this bundle"' % (N_INFO, N_INFO))
    src = sub(src, "info slice 300 pinned and re-derived", "info slice %d pinned and re-derived" % N_INFO)
    src = sub(src, "PILOT bundle OK:", "PILOT-2 bundle OK:")
    compile(src, "pilot2_train_cell_" + arm, "exec")
    return src


def render_md(arm, src):
    pins = dataset_pins(arm)
    a = arm.lower()
    head = f"""# v21 PILOT-2 TRAINING CELL, ARM {arm}2 (Kaggle GPU): DRAFT 2026-12-28, NOT RUN, NOT APPROVED. Nothing here deploys anything. THE ADAPTER IS AN INSTRUMENT, NEVER A STAGE-2 CANDIDATE.

**Accelerator: GPU T4 x2. Internet: On. Secret: `AFRICA_GIANTS` (the Hugging Face token, read from the secret store, never printed). Input dataset: the PRIVATE dataset `qwen17-pilot-v21p2-{a}` only (built by `python scripts/qwen17/make_pilot2_bundle.py --arm {arm}`).**
**Pure Python, ONE cell, no `!` or `%` lines.** Generated by `python scripts/qwen17/make_pilot2_train_cell.py` (never edited by hand; `--check` fails if this file drifts) from the pilot cell (`kaggle/RUN_PILOT_TRAIN_V21P_{arm}_2026_12_25.md`).

## BEFORE YOU RUN IT (founder)
1. **The pilot-2 gate must clear**: `python scripts/qwen17/pilot2_gate.py --data datasets/qwen17_pilot_v21p2_{arm}` exits 0. It REFUSES until you have signed the design and its addendum (`pilot2_gate.py sign`) and the advisor's read of the 20 replay rows is recorded.
2. The steps, the cost and the stop rules: `kaggle/PILOT2_RUN_STEPS_2026_12_28.md`.

## Pins
| | value |
|---|---|
| dataset directory | `datasets/qwen17_pilot_v21p2_{arm}` |
| train.jsonl sha256 | `{pins['train']}` |
| valid.jsonl sha256 (v20's valid file, byte for byte) | `{pins['valid']}` |
| train + valid sha256 (the bundle receipt) | `{pins['dataset']}` |
| start adapter (READ-ONLY) | `{MT.V20_REPO}` / `adapter_v20`, revision `{MT.V20_REVISION}`, weights sha256 `{MT.V20_WEIGHTS_SHA256}` |
| write target (the ONLY one) | `{MT.PILOT_REPO}` (private), `checkpoints_pilot2_{arm}/` and `adapter_pilot2_{arm}/`; `NOT_A_CANDIDATE.txt` in both |
| stop rule (UNCHANGED threshold) | CLEAN-slice (121 rows) eval_loss > 0.0695 at steps 12, 24, ..., 156 and 161: nothing is published as final and a marker is left |

## The cell

"""
    return head + "```python\n" + src + "```\n"


def main(argv):
    ok = True
    for arm in ("A", "B"):
        out = render_md(arm, derive(arm))
        if "--check" in argv:
            have = io.open(OUT[arm], encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10)) if os.path.exists(OUT[arm]) else None
            print("arm %s: the committed pilot-2 cell matches the derivation: %s" % (arm, have == out))
            ok = ok and have == out
        else:
            with io.open(OUT[arm], "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
            print("wrote", OUT[arm], len(out), "chars | sha256", hashlib.sha256(out.encode("utf-8")).hexdigest()[:16])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
