# -*- coding: utf-8 -*-
"""Derives the v20 Kaggle TRAINING CELL (kaggle/RUN_TRAIN_V20_2026_12_22.md) from the v19 top-up notebook `qwen17_kaggle/topup_v19_qwen17.ipynb` (sha256 pinned below). DRAFT, NOT RUN.
    python scripts/qwen17/make_v20_train_cell.py            # writes the .md (default path below)
    python scripts/qwen17/make_v20_train_cell.py --check    # exit 0 only if the committed .md equals what this script would write now

WHY A DERIVATION AND NOT A HAND-WRITTEN CELL. The v19 notebook is the recipe that ran (LoRA r 32 / alpha 64, LR 5e-5, 1 epoch, 16 rows per step, fresh optimizer, the CLEAN-slice guard 0.0695, DDP on two T4s). Every
v19-specific line is replaced here by an EXACT-MATCH substitution that must occur exactly once, so a drifted notebook fails at generation time, never on Kaggle. Cells 1-5 of the notebook are kept; cell 0 (prose) and
cell 6 (the gated DPO stub, which does nothing) are dropped. A new PREAMBLE clones the repo and runs the R50 training gate with `--data datasets/qwen17_v20` BEFORE anything else.

WHAT CHANGES FROM v19 (each is a substitution below; everything else is byte-identical to the notebook's cells):
  * data: bundle name `qwen17-v20-full`, approved dataset sha256 = the v20 build's (461dd927...), the clone's train/valid bytes are re-hashed against it before anything runs.
  * write target: a NEW private repo `prospAprospA007/africa-giants-adapter-v20`; the v17 repo is READ-ONLY (the start adapter is downloaded from it at a pinned revision).
  * the unmodified worker (`scripts/qwen17/train_worker.py`, sha256 pinned, equal to the one embedded in the v19 notebook) hard-codes the v17 repo and v18/v19 write paths, so the cell applies `patch_worker` to a COPY at run time:
    three exact-match edits (the repo constant, the path guard, the info-label list). The repo file is not edited, so the v17-v19 notebooks and their byte-for-byte pin tests are untouched. The patched worker can write ONLY
    the v20 repo under checkpoints_v20/ and adapter_v20 (a test proves a v19 path and the v17 repo are refused).
  * the start adapter is `START = "v19"` (founder decision G, 2026-12-22), pinned by revision and weights sha256; any other value (including None) REFUSES before any download or GPU use.
  * the stop-rule value 0.0695 and the two id slices (121 CLEAN, 300 info) are carried unchanged: the v20 valid file is byte-identical to v19's, which the cell re-derives from the bundle.
"""
import hashlib
import inspect
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
NOTEBOOK = os.path.join(REPO, "qwen17_kaggle", "topup_v19_qwen17.ipynb")
WORKER = os.path.join(REPO, "scripts", "qwen17", "train_worker.py")
OUT = os.path.join(REPO, "kaggle", "RUN_TRAIN_V20_2026_12_22.md")

NOTEBOOK_SHA256 = "e10d14a62a8e02316c1323a9b8ebfbf94bf1fa9acdcad0c0dd779b89a3b6eb84"        # the v19 notebook this is derived from (docs/kaggle_topup_v19_steps_2026_12_17.md)
WORKER_BASE_SHA256 = "5298a3796d5e5518a257a3568bf60584b2ca4b905791b18494cc3aed6e787e29"      # scripts/qwen17/train_worker.py == the worker embedded in the v19 notebook
DATASET_SHA256 = "461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c"          # train.jsonl + valid.jsonl bytes of datasets/qwen17_v20 (the audit's hash; the R50 sample is drawn from it)
TRAIN_SHA256 = "a75af8289e904cf958a3e1e261c23d4f760e5b161508848d2176512a7d8ec93f"
VALID_SHA256 = "178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf"            # byte for byte the v19 valid file
V17_REPO = "prospAprospA007/africa-giants-adapter-v17"
NEW_REPO = "prospAprospA007/africa-giants-adapter-v20"                                         # confirmed by the founder 2026-12-22 (decision G); never the v17, v18 or v19 repos
GITHUB_URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"


def patch_worker(src, new_repo=NEW_REPO):
    """The run-time edits of the (unmodified) worker text. Each pattern must occur EXACTLY ONCE or this raises. Returns the patched text."""
    def one(s, old, new):
        n = s.count(old)
        assert n == 1, "worker patch: %r occurs %d times (expected 1): the worker changed, regenerate and re-review" % (old[:70], n)
        return s.replace(old, new)

    s = one(src, 'V17_REPO = "prospAprospA007/africa-giants-adapter-v17"\n', 'V17_REPO = "%s"      # v20 run-time patch: the ONLY repo this run may write to (never the v17 repo)\n' % new_repo)
    lines = s.split("\n")
    hit = [i for i, l in enumerate(lines) if l.startswith('    assert path_in_repo.startswith(("checkpoints_v18/"')]
    assert len(hit) == 1, "worker patch: the topup_path_guard assert line was not found exactly once"
    lines[hit[0]] = ('    assert path_in_repo.startswith("checkpoints_v20/") or path_in_repo == "adapter_v20" or path_in_repo.startswith("adapter_v20/"), '
                     '"refused: the v20 top-up may not write to " + repr(path_in_repo)      # v20 run-time patch: v18/v19 paths are NOT accepted')
    s = "\n".join(lines)
    s = one(s, '    assert lab in ("v18", "v19"), lab', '    assert lab in ("v18", "v19", "v20"), lab')
    compile(s, "train_worker_v20.py", "exec")
    return s


PREAMBLE = r'''# V20 TRAINING CELL (DRAFT; derived by scripts/qwen17/make_v20_train_cell.py from qwen17_kaggle/topup_v19_qwen17.ipynb sha256 %(nb)s). Pure Python, ONE cell, no shell escapes.
# STEP ZERO: clone main, then the R50 training gate over datasets/qwen17_v20. If it does not clear, NOTHING below runs (no pip, no GPU, no download).
import hashlib
import os
import subprocess
import sys

GITHUB_URL = "%(url)s"
CLONE = "/kaggle/working/AFRICA-GIANTS"
V20_DATASET_SHA256 = "%(dsha)s"
V20_TRAIN_SHA256 = "%(tsha)s"
V20_VALID_SHA256 = "%(vsha)s"


def _sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for _line in p.stdout:
        print(_line, end="")
    return p.wait()


if not os.path.isdir(CLONE):
    assert _sh(["git", "clone", GITHUB_URL, CLONE]) == 0, "clone failed"
_sh(["git", "log", "--oneline", "-1"], cwd=CLONE)          # the commit this run uses: write it down
_h = hashlib.sha256()
for _fn, _want in (("train.jsonl", V20_TRAIN_SHA256), ("valid.jsonl", V20_VALID_SHA256)):
    _b = open(os.path.join(CLONE, "datasets", "qwen17_v20", _fn), "rb").read()
    assert hashlib.sha256(_b).hexdigest() == _want, "the clone's datasets/qwen17_v20/" + _fn + " is not the approved file: refused"
    _h.update(_b)
assert _h.hexdigest() == V20_DATASET_SHA256, "the clone's v20 dataset hash is not the approved one: refused"
_rc = _sh([sys.executable, "-X", "utf8", "scripts/qwen17/training_gate.py", "--data", "datasets/qwen17_v20"], cwd=CLONE)
assert _rc == 0, "THE R50 TRAINING GATE DID NOT CLEAR for datasets/qwen17_v20 (exit %%d): refusing to train" %% _rc
print("R50 TRAINING GATE CLEARED for datasets/qwen17_v20, sha256", V20_DATASET_SHA256[:12], "| clone files match the approved bytes")
'''

START_BLOCK = '''# THE START ADAPTER (founder decision G, 2026-12-22): "v19". Anything not in START_OPTIONS (including None) REFUSES the run before any download or GPU use.
# Both options are READ from the v17 repo at a pinned 40-hex revision and byte-checked by sha256 after the download; nothing is ever written to the v17 repo.
START = "v19"
START_OPTIONS = {
    "v19": {"subdir": "adapter_v19", "revision": "404c012c5683e1a18e210a7a606663472d5138a6", "sha256": "d2f04b5708a0a3dcd8495914223d4e7c7ea35a7381a5f3c665fd26fd565b0149"},     # docs/decisions/2026-12-18_v19_topup_candidate.json (the founder's chosen start; stage 2 on it was NO-GO)
    "v18": {"subdir": "adapter_v18", "revision": "53a13b42458f7a7b4ecdca7faef0d64d1831a237", "sha256": "5d7b5206db0dc5cae0c3eaaf7997ca8cf11e9244e970ff3bf0e628568d866927"},     # the v19 top-up's own start (docs/decisions/2026-12-14_v18_candidate.json)
}
assert START in START_OPTIONS, "the v20 start adapter is not one of %s (founder decision G: v19). Refused before any download or GPU use." % sorted(START_OPTIONS)
INIT_SUBDIR, INIT_REVISION, INIT_SAFETENSORS_SHA256 = (START_OPTIONS[START][k] for k in ("subdir", "revision", "sha256"))'''

WORKER_BLOCK = '''# THE WORKER IS READ FROM THE CLONE, byte-checked against the sha256 the v19 notebook embedded (so it is the worker that ran v19), then PATCHED IN MEMORY (three exact-match edits, see patch_worker) so that its upload
# guard accepts only the NEW v20 repo and v20 paths. The repo file is not edited.
NEW_REPO = "%(new)s"      # confirmed by the founder 2026-12-22; it is created PRIVATE by the worker if absent (the token needs the create permission)


%(patch_src)s


WORKER_BASE_SHA256 = "%(wsha)s"
_raw_worker = open(os.path.join(CLONE, "scripts", "qwen17", "train_worker.py"), encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10))
assert hashlib.sha256(_raw_worker.encode("utf-8")).hexdigest() == WORKER_BASE_SHA256, "scripts/qwen17/train_worker.py is not the worker that ran v19: regenerate this cell and re-review"
WORKER_SRC = patch_worker(_raw_worker, "%(new)s")
WORKER_SHA256 = hashlib.sha256(WORKER_SRC.encode("utf-8")).hexdigest()
print("worker: base sha256", WORKER_BASE_SHA256[:12], "-> patched for v20, sha256", WORKER_SHA256[:12])
compile(WORKER_SRC, "train_worker.py", "exec")'''


def _read_cells():
    raw = open(NOTEBOOK, "rb").read()
    raw = raw.replace(chr(13).encode() + chr(10).encode(), chr(10).encode())          # core.autocrlf=true checkouts: the pin is on the committed (LF) bytes
    assert hashlib.sha256(raw).hexdigest() == NOTEBOOK_SHA256, "qwen17_kaggle/topup_v19_qwen17.ipynb is not the pinned v19 notebook: this derivation is only valid for it"
    nb = json.loads(raw.decode("utf-8"))
    cells = [("".join(c["source"])) for c in nb["cells"]]
    assert len(cells) == 7, len(cells)
    return cells


def _line(src, prefix, new, count=1):
    """Replace the single line that starts with `prefix` (EXACTLY `count` lines must match)."""
    lines = src.split("\n")
    hit = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hit) == count, "derivation: %d lines start with %r (expected %d): the v19 notebook changed" % (len(hit), prefix[:70], count)
    for i in hit:
        lines[i] = new
    return "\n".join(lines)


def _sub(src, old, new):
    n = src.count(old)
    assert n == 1, "derivation: %r occurs %d times (expected 1)" % (old[:70], n)
    return src.replace(old, new)


def derive():
    c = _read_cells()
    c1, c2, c3, c4, c5 = c[1], c[2], c[3], c[4], c[5]
    # ---- cell 1: configuration
    c1 = _line(c1, "ADAPTER_REPO = ", 'ADAPTER_REPO = "%s"     # v20: a NEW private repo; the ONLY repo this run writes to (the v17 repo is read-only here)' % NEW_REPO)
    c1 = _line(c1, "DATA_HINT = ", 'DATA_HINT = "qwen17-v20"             # a /kaggle/input dataset directory whose path contains this (the private dataset `qwen17-v20-full`)')
    c1 = _line(c1, "APPROVED_DATASET_SHA256 = ", 'APPROVED_DATASET_SHA256 = "%s"      # the sha256 (train + valid) of the v20 dataset the R50 training gate cleared (training_gate.py --data datasets/qwen17_v20). Any other sha is refused.' % DATASET_SHA256)
    c1 = _line(c1, "INIT_REPO = ", 'INIT_REPO = "%s"      # READ-ONLY: the start adapter is downloaded from here at a pinned revision; nothing is written to it' % V17_REPO)
    c1 = _line(c1, "INIT_SUBDIR = ", START_BLOCK)
    c1 = _line(c1, "INIT_REVISION = ", "# (INIT_REVISION and INIT_SAFETENSORS_SHA256 are set by the START block above)")
    c1 = _line(c1, "INIT_SAFETENSORS_SHA256 = ", "# (the start adapter's weights are byte-checked against the sha256 in START_OPTIONS after the download)")
    c1 = _line(c1, "PUSH_SUBDIR, FINAL_SUBDIR = ", 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v20/latest", "adapter_v20"      # the ONLY paths this run writes, in the NEW v20 repo (the patched worker refuses any other)')
    c1 = _line(c1, "# THE v19 TOP-UP (pre-registration", "# THE v20 TOP-UP (round v20 plan; recipe of the v19 top-up unchanged): LR 5e-5, 1 epoch, FRESH optimizer, LoRA r 32 / alpha 64; the CLEAN-slice guard (121 rows) at every EVAL_EVERY = 100 steps and at the end (311): STOP if eval_loss > 0.0695.")
    c1 = _sub(c1, "(evaluated every EVAL_EVERY = 200 steps and at the end)", "(evaluated every EVAL_EVERY = 100 steps and at the end)")
    c1 = _line(c1, "EVAL_EVERY = ", "EVAL_EVERY = 100                     # founder decision H (2026-12-22): the CLEAN-slice guard is evaluated at steps 100, 200, 300 and the end (311); the threshold 0.0695 is unchanged")
    c1 = _line(c1, "MARKER_PATH = ", 'MARKER_PATH = "checkpoints_v20/stop_rule.json"      # where a stop rule of THIS run leaves its marker; a later run of this cell refuses while it is there')
    c1 = _line(c1, '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v19/latest"',
               '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v20/latest", "adapter_v20", "checkpoints_v20/stop_rule.json"), "the v20 top-up may write ONLY under checkpoints_v20/ + adapter_v20 of the NEW v20 repo"')
    c1 = _line(c1, "    assert INIT_REPO == ADAPTER_REPO and INIT_REVISION ==",
               '    assert INIT_REPO == "%s" and re.fullmatch(r"[0-9a-f]{40}", INIT_REVISION) and INIT_SUBDIR in ("adapter_v18", "adapter_v19"), "the v20 top-up starts from a pinned adapter of the v17 repo (read-only)"' % V17_REPO)
    c1 = _line(c1, "assert ADAPTER_REPO == ", 'assert ADAPTER_REPO == "%s" and ADAPTER_REPO != INIT_REPO, "full mode may write to the NEW v20 adapter repo only, never the v17 repo"' % NEW_REPO)
    c1 = _sub(c1, "import glob\n", "import glob\nimport re\n")
    # ---- cell 3: messages only (the logic is the notebook's)
    c3 = _line(c3, "# THE v19 TOP-UP TRAINS ON", "# THE v20 TOP-UP TRAINS ON THE DATASET THE R50 TRAINING GATE CLEARED (datasets/qwen17_v20) ONLY.")
    c3 = _line(c3, 'assert not SMOKE_BUNDLE and RECEIPT.get("training_gate") == "CLEARED"', 'assert not SMOKE_BUNDLE and RECEIPT.get("training_gate") == "CLEARED", "the top-up needs the CLEARED v20 bundle"')
    c3 = _line(c3, "assert re.fullmatch(", 'assert re.fullmatch(r"[0-9a-f]{64}", APPROVED_DATASET_SHA256 or ""), "NOT APPROVED YET: APPROVED_DATASET_SHA256 is empty in this cell. Refused."')
    c3 = _line(c3, 'assert RECEIPT["dataset_sha256"] == APPROVED_DATASET_SHA256', 'assert RECEIPT["dataset_sha256"] == APPROVED_DATASET_SHA256, "this bundle (%s) is not the v20 dataset the training gate cleared (%s): refused" % (RECEIPT["dataset_sha256"][:12], APPROVED_DATASET_SHA256[:12])')
    c3 = _line(c3, 'print("v19 TOP-UP bundle OK', 'print("v20 TOP-UP bundle OK: the approved sha", APPROVED_DATASET_SHA256[:12], "| CLEAN slice 121 pinned | info slice 300 pinned and re-derived")')
    # ---- cell 4: the worker
    wl = [i for i, l in enumerate(c4.split("\n")) if l.startswith("WORKER_SRC = ")]
    assert len(wl) == 1
    patch_src = inspect.getsource(patch_worker).rstrip("\n")
    c4 = _line(c4, "WORKER_SHA256 = ", "# (WORKER_SHA256 is the sha256 of the PATCHED worker, computed above)")
    c4 = _line(c4, "assert hashlib.sha256(WORKER_SRC.encode", "# (the base worker was byte-checked above; the patched worker is compiled below and written to WORKER_PATH by launch())")
    c4 = _line(c4, 'compile(WORKER_SRC, "train_worker.py", "exec")', "# (compiled above)")
    c4 = _line(c4, "WORKER_SRC = ", WORKER_BLOCK % {"patch_src": patch_src, "wsha": WORKER_BASE_SHA256, "new": NEW_REPO})
    c4 = _sub(c4, '"info_label": "v19"', '"info_label": "v20"')
    c4 = _sub(c4, "are not the pinned adapter_v18 candidate", "are not the pinned start adapter")
    # ---- cell 5: run
    c5 = _sub(c5, "(checkpoints_v19/stop_rule.json)", "(checkpoints_v20/stop_rule.json)")
    c5 = _line(c5, '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v19/latest"',
               '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v20/latest", "adapter_v20", "checkpoints_v20/stop_rule.json") and INIT_SUBDIR in ("adapter_v18", "adapter_v19") and re.fullmatch(r"[0-9a-f]{40}", INIT_REVISION), "the v20 write paths or start adapter changed"')
    c5 = _line(c5, '        print("v19 TOP-UP starts from adapter_v18 @"', '        print("v20 TOP-UP starts from", INIT_SUBDIR, "@", INIT_REVISION[:12], ":", INIT_ADAPTER_DIR)')
    pre = PREAMBLE % {"nb": NOTEBOOK_SHA256[:12], "url": GITHUB_URL, "dsha": DATASET_SHA256, "tsha": TRAIN_SHA256, "vsha": VALID_SHA256}
    parts = [pre, "# ===== (notebook cell 1) configuration =====\n" + c1, "# ===== (notebook cell 2) packages and GPU =====\n" + c2, "# ===== (notebook cell 3) the data bundle and its receipt =====\n" + c3,
             "# ===== (notebook cell 4) the worker and its configuration =====\n" + c4, "# ===== (notebook cell 5) run =====\n" + c5]
    src = "\n\n".join(parts).rstrip("\n") + "\n"
    compile(src, "v20_train_cell", "exec")
    return src


def render_md(src):
    return MD_HEAD + "\n```python\n" + src + "```\n"


MD_HEAD = """# v20 TRAINING CELL (Kaggle GPU): DRAFT 2026-12-22, NOT RUN. Nothing here deploys anything.

**Accelerator: GPU T4 x2. Internet: On. Secret: `AFRICA_GIANTS` (the Hugging Face token; attached to the notebook, read from the secret store, never printed). Input dataset: the PRIVATE dataset `qwen17-v20-full` only.**
**Pure Python, ONE cell, no `!` or `%` lines.** Generated by `python scripts/qwen17/make_v20_train_cell.py` (never edited by hand; `--check` fails if this file drifts) from the v19 top-up notebook `qwen17_kaggle/topup_v19_qwen17.ipynb`
(sha256 `e10d14a62a8e...`, the notebook that ran v19: `docs/kaggle_topup_v19_steps_2026_12_17.md`). Every v19-specific line is an exact-match substitution; the rest of the notebook's cells 1-5 is byte-identical.

## BEFORE YOU RUN IT (founder), in order
1. **Start adapter: DECIDED (founder, 2026-12-22): `START = "v19"`**, pinned by revision `404c012c...` and weights sha256 `d2f04b57...`. Any other value refuses before any download or GPU use. Nothing is ever written to the v17, v18 or v19 locations.
2. **New repo name: CONFIRMED (founder, 2026-12-22)** `prospAprospA007/africa-giants-adapter-v20` (created PRIVATE by the worker if absent: the token needs the create permission; the v17 repo is only READ).
3. **Run the founder's sealed-overlap command** (`docs/sealed_v20_overlap_command_2026_12_22.md`) against this exact build once, and record the result. A flagged row means a rebuild and a new R50 sample; this cell then refuses (the gate is pinned to the sha).
4. Build the bundle on the PC and upload it: `python scripts/qwen17/make_kaggle_bundle.py --v20` writes `scratch/kaggle_bundle_v20/` (`train.jsonl`, `valid.jsonl`, `training_receipt.json`; it REFUSES unless the gate clears and the FUTA deletion check passes). Kaggle > Datasets > New > those three files > **Private** > name it exactly `qwen17-v20-full`; attach ONLY it.
5. Push first: the cell clones `main` from GitHub, so the commit that holds `datasets/qwen17_v20` and the gate change must be on origin. The cell prints the clone's HEAD.

## What the cell does, in order (each step refuses, it never warns)
1. Clones main; re-hashes `datasets/qwen17_v20/train.jsonl` (`a75af828...`) and `valid.jsonl` (`178dd4d7...`) and their combined sha (`461dd927...`); **runs `training_gate.py --data datasets/qwen17_v20` and stops unless it exits 0.**
2. `START` check, then packages, GPU probe, the bundle receipt (sha must equal `461dd927...`; the 121 CLEAN ids and the 300 info ids are re-derived from the bundle's valid file).
3. Reads the worker from the clone, checks it is the worker that ran v19 (sha256 `5298a379...`), patches a COPY in memory (three exact-match edits) so it can write ONLY `prospAprospA007/africa-giants-adapter-v20` under `checkpoints_v20/` and `adapter_v20`. `tests/test_make_v20_train_cell.py` proves a v19 path and the v17 repo are refused by the patched worker.
4. Fetches the start adapter at its pinned revision (weights sha256 checked), trains one epoch at LR 5e-5 with a fresh optimizer, LoRA r 32 / alpha 64, 16 rows per step on two T4s, mirroring a checkpoint every 100 steps to the v20 repo, and uploads the final adapter to `adapter_v20` only if the run finished and no stop rule fired.

## Settings carried from v19 unchanged, and the one that moves with the data
| | v19 (ran) | v20 (this cell) |
|---|---|---|
| recipe | LR 5e-5, 1 epoch, fresh optimizer, r 32 / alpha 64, 16 rows/step, seed 17, MAX_SEQ 2560 | **same** |
| stop rule | CLEAN-slice (121 rows) eval_loss > **0.0695**, checked at steps 200, 400 and the end | **same threshold, same 121 rows.** `EVAL_EVERY = 100` (founder decision H): checked at steps **100, 200, 300 and the end (311)** |
| information only | loss on 300 `q19_*` valid rows | same ids (the valid file is byte-identical) |
| train rows / steps | 6,413 / 401 | **4,965 / 311** (measured with the cached Qwen3 tokenizer: 0 rows over 2,560 tokens) |
| tokens per epoch | 3,292,641 (avg 513.4) | **2,476,323 (avg 498.8, max 1,059)** |

## Estimate (R46). Kaggle GPU is free quota, not Modal: no Modal GPU is used
Token counts above are MEASURED (the same function reproduced v19's published 3,292,641 tokens and 401 steps). Time is an ESTIMATE from the v17/v19 throughput of 184-210 tokens/s on two T4s: 2,476,323 / 184-210 = **3.3-3.7 h of training**, plus about 0.5 h to load and mirror, plus four small evals: **about 3.8-4.3 h**, one session, about 4 of the ~30 weekly GPU hours. The cell prints its own tokens/s in the first minutes; if it differs materially, stop and tell me.

## What the log must show
`R50 TRAINING GATE CLEARED for datasets/qwen17_v20` first; `v20 TOP-UP bundle OK`; `worker: base sha256 5298a3796d5e -> patched for v20`; `v20 TOP-UP starts from adapter_v1x @ <rev>`; a line every 5 steps; `mirrored checkpoint-N to prospAprospA007/africa-giants-adapter-v20`;
an `eval_loss` on the 121 CLEAN rows at steps 100, 200, 300 and 311; `UPLOADED the final adapter to prospAprospA007/africa-giants-adapter-v20 path adapter_v20 (private)`. If an eval_loss is above 0.0695 the worker prints `STOP RULE: ...`, uploads the marker and publishes nothing as final: send me the line, do not rerun.

## The cell
"""


def main(argv):
    out = render_md(derive())
    if "--check" in argv:
        have = io.open(OUT, encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10)) if os.path.exists(OUT) else None      # a CRLF checkout (core.autocrlf) is the same file
        same = have == out
        print("the committed cell matches the derivation:", same)
        return 0 if same else 1
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("wrote", OUT, len(out), "chars | sha256", hashlib.sha256(out.encode("utf-8")).hexdigest()[:16])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
