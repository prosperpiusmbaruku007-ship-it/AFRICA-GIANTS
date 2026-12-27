# -*- coding: utf-8 -*-
"""Derives the v21 PILOT TRAINING CELLS (kaggle/RUN_PILOT_TRAIN_V21P_A_2026_12_25.md and ..._B_...) from the v20 training cell (`make_v20_train_cell.derive()`, itself derived from the v19 notebook). DRAFT, NOT RUN.
    python scripts/qwen17/make_pilot_train_cell.py            # writes both .md files
    python scripts/qwen17/make_pilot_train_cell.py --check    # exit 0 only if both committed files equal what this script would write now

THE PILOT (founder-approved 2026-12-25, docs/decisions/2026-12-24_v21_pilot_and_dev_design.md): a short top-up of the v20 adapter on 1,104 ADDED rows (arm A) or on 1,104 matched control rows (arm B); the ADAPTER IS AN INSTRUMENT, never a
stage-2 candidate. It is measured by the frames-only DEV notebook (make_pilot_eval_notebook.py), not by any stage-2 suite.
Every v20-specific line is an EXACT-MATCH substitution that must occur the stated number of times, so a drifted v20 cell fails at generation time, never on Kaggle. What changes from v20:
  * data: the arm's pinned dataset directory (datasets/qwen17_pilot_v21p_A|B), train + valid sha256 pinned; the preamble runs scripts/qwen17/pilot_gate.py (audit, founder sample of THIS arm, provenance, DEV overlap, balance, FUTA) instead of
    training_gate.py, and nothing else runs unless it exits 0. valid.jsonl is v20's byte for byte, so the 121-row CLEAN guard (STOP above 0.0695) and the 300-row information slice are unchanged.
  * start adapter: `START = "v20"` (repo africa-giants-adapter-v20, adapter_v20, revision cec71076..., weights sha256 2d3340cc...: the pins stage 2 used), READ-ONLY; any other START (including None) REFUSES before any download or GPU use.
  * write target: the NEW private repo `prospAprospA007/africa-giants-pilot-v21p`, only under checkpoints_pilot_<arm>/ and adapter_pilot_<arm>/; the patched worker refuses every other path (the v17 / v20 repos included). A
    `NOT_A_CANDIDATE.txt` marker is uploaded BEFORE training and again at the end, in both folders.
  * cadence: 69 optimizer steps (1,104 rows / 16); EVAL_EVERY = SAVE_EVERY = 23 -> the guard at steps 23, 46 and 69."""
import hashlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_v20_train_cell as M20  # noqa: E402

PILOT_REPO = "prospAprospA007/africa-giants-pilot-v21p"
V20_REPO = "prospAprospA007/africa-giants-adapter-v20"
V20_REVISION = "cec710768f95491648200a2897b69d2293aae20a"
V20_WEIGHTS_SHA256 = "2d3340cc4fef2d76aa49b37aa83e1a293b4d99bfba61492090e5435d08c7e6b7"
OUT = {"A": os.path.join(REPO, "kaggle", "RUN_PILOT_TRAIN_V21P_A_2026_12_25.md"), "B": os.path.join(REPO, "kaggle", "RUN_PILOT_TRAIN_V21P_B_2026_12_25.md")}
STEPS, EVAL_EVERY, SAVE_EVERY = 69, 23, 23


def dataset_pins(arm):
    d = os.path.join(REPO, "datasets", "qwen17_pilot_v21p_" + arm)
    tr = hashlib.sha256(open(os.path.join(d, "train.jsonl"), "rb").read()).hexdigest()
    va = hashlib.sha256(open(os.path.join(d, "valid.jsonl"), "rb").read()).hexdigest()
    h = hashlib.sha256()
    for fn in ("train.jsonl", "valid.jsonl"):
        h.update(open(os.path.join(d, fn), "rb").read())
    return {"train": tr, "valid": va, "dataset": h.hexdigest()}


def _sub(src, old, new, count=1):
    n = src.count(old)
    assert n == count, "pilot derivation: %r occurs %d times (expected %d): the v20 cell changed" % (old[:80], n, count)
    return src.replace(old, new)


def _line(src, prefix, new, count=1):
    lines = src.split("\n")
    hit = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hit) == count, "pilot derivation: %d lines start with %r (expected %d)" % (len(hit), prefix[:80], count)
    for i in hit:
        lines[i] = new
    return "\n".join(lines)


MARKER_FUNC = '''NOT_A_CANDIDATE_TEXT = ("THIS FOLDER IS A v21 PILOT INSTRUMENT. It is NOT a stage-2 candidate, it is never evaluated on a stage-2 suite or a sealed set, and it is never deployed or merged into anything that is.\\n"
                        "Arm %(arm)s of docs/decisions/2026-12-24_v21_pilot_and_dev_design.md; measured only by the frames-only DEV notebook.\\n")
PILOT_REPO = "%(repo)s"


def put_not_a_candidate_markers():
    """Uploads NOT_A_CANDIDATE.txt into BOTH folders this run writes (before training, and again at the end). The repo and the two paths are asserted first: this function can write nothing else."""
    from huggingface_hub import HfApi
    assert ADAPTER_REPO == PILOT_REPO == "%(repo)s", "the pilot may write to its own private repo only"
    folders = (PUSH_SUBDIR.split("/")[0], FINAL_SUBDIR)
    assert folders == ("checkpoints_pilot_%(arm)s", "adapter_pilot_%(arm)s"), folders
    api = HfApi(token=hf_token())
    api.create_repo(PILOT_REPO, private=True, exist_ok=True)
    for sub in folders:
        api.upload_file(path_or_fileobj=NOT_A_CANDIDATE_TEXT.encode("utf-8"), path_in_repo=sub + "/NOT_A_CANDIDATE.txt", repo_id=PILOT_REPO, repo_type="model", commit_message="pilot marker: NOT a stage-2 candidate")
    print("NOT_A_CANDIDATE.txt uploaded to", PILOT_REPO, "folders", folders)


def newest_checkpoint(root):'''


def derive(arm):
    assert arm in ("A", "B")
    src = M20.derive()
    pins = dataset_pins(arm)
    ddir = "qwen17_pilot_v21p_" + arm
    sub, line = _sub, _line
    # ---- preamble (clone, bytes, gate)
    src = line(src, "# V20 TRAINING CELL (DRAFT;", "# V21 PILOT TRAINING CELL, ARM %s (DRAFT; derived by scripts/qwen17/make_pilot_train_cell.py from the v20 training cell). Pure Python, ONE cell, no shell escapes. The adapter is an INSTRUMENT, NOT a stage-2 candidate." % arm)
    src = line(src, "# STEP ZERO: clone main, then the R50 training gate", "# STEP ZERO: clone main, then the PILOT TRAINING GATE over datasets/%s. If it does not clear, NOTHING below runs (no pip, no GPU, no download)." % ddir)
    for old, new in (("V20_DATASET_SHA256", "PILOT_DATASET_SHA256"), ("V20_TRAIN_SHA256", "PILOT_TRAIN_SHA256"), ("V20_VALID_SHA256", "PILOT_VALID_SHA256")):
        src = src.replace(old, new)
    src = line(src, "PILOT_DATASET_SHA256 = ", 'PILOT_DATASET_SHA256 = "%s"' % pins["dataset"])
    src = line(src, "PILOT_TRAIN_SHA256 = ", 'PILOT_TRAIN_SHA256 = "%s"' % pins["train"])
    src = line(src, "PILOT_VALID_SHA256 = ", 'PILOT_VALID_SHA256 = "%s"' % pins["valid"])
    src = sub(src, '"datasets", "qwen17_v20", _fn', '"datasets", "%s", _fn' % ddir)
    src = sub(src, '"the clone\'s datasets/qwen17_v20/" + _fn', '"the clone\'s datasets/%s/" + _fn' % ddir)
    src = sub(src, '"the clone\'s v20 dataset hash is not the approved one: refused"', '"the clone\'s pilot dataset hash is not the approved one: refused"')
    src = sub(src, '"scripts/qwen17/training_gate.py", "--data", "datasets/qwen17_v20"', '"scripts/qwen17/pilot_gate.py", "--data", "datasets/%s"' % ddir)
    src = sub(src, '"THE R50 TRAINING GATE DID NOT CLEAR for datasets/qwen17_v20 (exit %d): refusing to train"', '"THE PILOT TRAINING GATE DID NOT CLEAR for datasets/%s (exit %%d): refusing to train"' % ddir)
    src = sub(src, 'print("R50 TRAINING GATE CLEARED for datasets/qwen17_v20, sha256"', 'print("PILOT TRAINING GATE CLEARED for datasets/%s, sha256"' % ddir)
    # ---- configuration
    src = line(src, "ADAPTER_REPO = ", 'ADAPTER_REPO = "%s"     # the NEW private PILOT repo: the ONLY repo this run writes to (the v20 adapter repo is read-only here)' % PILOT_REPO)
    src = line(src, "DATA_HINT = ", 'DATA_HINT = "qwen17-pilot-v21p-%s"             # a /kaggle/input dataset directory whose path contains this (the private dataset `qwen17-pilot-v21p-%s`)' % (arm.lower(), arm.lower()))
    src = line(src, "SAVE_EVERY = ", "SAVE_EVERY = %d                      # 1,104 rows / 16 = %d optimizer steps: a checkpoint at 23, 46 and 69" % (SAVE_EVERY, STEPS))
    src = line(src, "EVAL_EVERY = ", "EVAL_EVERY = %d                      # the CLEAN-slice guard (121 rows, STOP above 0.0695, unchanged) at steps 23, 46 and the end (%d)" % (EVAL_EVERY, STEPS))
    src = line(src, "APPROVED_DATASET_SHA256 = ", 'APPROVED_DATASET_SHA256 = "%s"      # the sha256 (train + valid) of the pilot dataset the pilot gate cleared (pilot_gate.py --data datasets/%s). Any other sha is refused.' % (pins["dataset"], ddir))
    src = line(src, "INIT_REPO = ", 'INIT_REPO = "%s"      # READ-ONLY: the start adapter is downloaded from here at a pinned revision; nothing is written to it' % V20_REPO)
    start = '''# THE START ADAPTER: the v20 adapter, pinned exactly as stage 2 pinned it (docs/decisions/2026-12-22_v20_status_before_stage2.md). Anything not in START_OPTIONS (including None) REFUSES the run before any download or GPU use.
START = "v20"
START_OPTIONS = {
    "v20": {"subdir": "adapter_v20", "revision": "%s", "sha256": "%s"},
}
assert START in START_OPTIONS, "the pilot start adapter is not one of %%s (v20 only). Refused before any download or GPU use." %% sorted(START_OPTIONS)
INIT_SUBDIR, INIT_REVISION, INIT_SAFETENSORS_SHA256 = (START_OPTIONS[START][k] for k in ("subdir", "revision", "sha256"))''' % (V20_REVISION, V20_WEIGHTS_SHA256)
    a = src.index("# THE START ADAPTER (founder decision G")
    b = src.index("INIT_SUBDIR, INIT_REVISION, INIT_SAFETENSORS_SHA256 = (START_OPTIONS")
    b = src.index("\n", b)
    src = src[:a] + start + src[b:]
    src = line(src, "PUSH_SUBDIR, FINAL_SUBDIR = ", 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_pilot_%s/latest", "adapter_pilot_%s"      # the ONLY paths this run writes, in the PILOT repo (the patched worker refuses any other)' % (arm, arm))
    src = line(src, "# THE v20 TOP-UP (round v20 plan;", "# THE PILOT TOP-UP (docs/decisions/2026-12-24_v21_pilot_and_dev_design.md): the v20 recipe unchanged (LR 5e-5, 1 epoch, FRESH optimizer, LoRA r 32 / alpha 64); the CLEAN-slice guard (121 rows) at steps 23, 46 and the end (69): STOP if eval_loss > 0.0695.")
    src = sub(src, "(evaluated every EVAL_EVERY = 100 steps and at the end)", "(evaluated every EVAL_EVERY = 23 steps and at the end)")
    src = line(src, "MARKER_PATH = ", 'MARKER_PATH = "checkpoints_pilot_%s/stop_rule.json"      # where a stop rule of THIS run leaves its marker; a later run of this cell refuses while it is there' % arm)
    src = line(src, '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v20/latest", "adapter_v20", "checkpoints_v20/stop_rule.json"), "the v20',
               '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_pilot_%s/latest", "adapter_pilot_%s", "checkpoints_pilot_%s/stop_rule.json"), "the pilot may write ONLY under checkpoints_pilot_%s/ + adapter_pilot_%s of the PILOT repo"' % ((arm,) * 5))
    src = line(src, '    assert INIT_REPO == "prospAprospA007/africa-giants-adapter-v17" and re.fullmatch',
               '    assert INIT_REPO == "%s" and re.fullmatch(r"[0-9a-f]{40}", INIT_REVISION) and INIT_SUBDIR == "adapter_v20", "the pilot starts from the pinned v20 adapter (read-only)"' % V20_REPO)
    src = line(src, 'assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v20" and ADAPTER_REPO != INIT_REPO', 'assert ADAPTER_REPO == "%s" and ADAPTER_REPO != INIT_REPO, "the pilot may write to its own private repo only, never the v17 or v20 repos"' % PILOT_REPO)
    # ---- bundle messages
    src = line(src, "# THE v20 TOP-UP TRAINS ON THE DATASET", "# THE PILOT TRAINS ON THE DATASET THE PILOT GATE CLEARED (datasets/%s) ONLY." % ddir)
    src = sub(src, '"the top-up needs the CLEARED v20 bundle"', '"the pilot needs the CLEARED pilot bundle"')
    src = sub(src, '"this bundle (%s) is not the v20 dataset the training gate cleared (%s): refused"', '"this bundle (%s) is not the pilot dataset the pilot gate cleared (%s): refused"')
    src = sub(src, 'print("v20 TOP-UP bundle OK:', 'print("PILOT bundle OK:')
    # ---- the worker patch (writes ONLY the pilot repo and pilot paths)
    src = line(src, "# guard accepts only the NEW v20 repo and v20 paths.", "# guard accepts only the PILOT repo and this arm's pilot paths. The repo file is not edited.")
    src = line(src, "NEW_REPO = ", 'NEW_REPO = "%s"      # the PILOT repo; it is created PRIVATE by the worker if absent (the token needs the create permission)' % PILOT_REPO)
    src = sub(src, "    s = one(src, 'V17_REPO = \"prospAprospA007/africa-giants-adapter-v17\"\\n', 'V17_REPO = \"%s\"      # v20 run-time patch: the ONLY repo this run may write to (never the v17 repo)\\n' % new_repo)",
              "    s = one(src, 'V17_REPO = \"prospAprospA007/africa-giants-adapter-v17\"\\n', 'V17_REPO = \"%s\"      # pilot run-time patch: the ONLY repo this run may write to (never the v17 or v20 repos)\\n' % new_repo)")
    src = sub(src, "    lines[hit[0]] = ('    assert path_in_repo.startswith(\"checkpoints_v20/\") or path_in_repo == \"adapter_v20\" or path_in_repo.startswith(\"adapter_v20/\"), '",
              "    lines[hit[0]] = ('    assert path_in_repo.startswith(\"checkpoints_pilot_%s/\") or path_in_repo == \"adapter_pilot_%s\" or path_in_repo.startswith(\"adapter_pilot_%s/\"), '" % (arm, arm, arm))
    src = sub(src, "'\"refused: the v20 top-up may not write to \" + repr(path_in_repo)      # v20 run-time patch: v18/v19 paths are NOT accepted')",
              "'\"refused: the pilot may not write to \" + repr(path_in_repo)      # pilot run-time patch: v18/v19/v20 paths are NOT accepted')")
    src = sub(src, 'WORKER_SRC = patch_worker(_raw_worker, "%s")' % V20_REPO, 'WORKER_SRC = patch_worker(_raw_worker, "%s")' % PILOT_REPO)
    src = sub(src, '"-> patched for v20, sha256"', '"-> patched for the v21 pilot, sha256"')
    src = sub(src, 'compile(s, "train_worker_v20.py", "exec")', 'compile(s, "train_worker_pilot.py", "exec")')
    # ---- the run
    src = sub(src, "def newest_checkpoint(root):", MARKER_FUNC % {"arm": arm, "repo": PILOT_REPO})
    src = line(src, '    assert not stop_marker_present(), "a previous session of this top-up was STOPPED',
               '    assert not stop_marker_present(), "a previous session of this pilot was STOPPED by the CLEAN-slice guard (checkpoints_pilot_%s/stop_rule.json): do not continue; tell the founder"' % arm)
    src = line(src, '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_v20/latest", "adapter_v20", "checkpoints_v20/stop_rule.json") and INIT_SUBDIR in',
               '    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) == ("checkpoints_pilot_%s/latest", "adapter_pilot_%s", "checkpoints_pilot_%s/stop_rule.json") and INIT_SUBDIR == "adapter_v20" and re.fullmatch(r"[0-9a-f]{40}", INIT_REVISION), "the pilot write paths or start adapter changed"' % ((arm,) * 3))
    src = sub(src, '        print("v20 TOP-UP starts from", INIT_SUBDIR,', '        print("PILOT (arm %s) starts from", INIT_SUBDIR,' % arm)
    src = sub(src, "    RESUME_PATH = find_resume()\n", "    put_not_a_candidate_markers()                                        # BEFORE any training: both folders are marked while empty\n    RESUME_PATH = find_resume()\n")
    src = sub(src, '    launch(phase="full", resume_path=RESUME_PATH)\n', '    launch(phase="full", resume_path=RESUME_PATH)\n    put_not_a_candidate_markers()                                        # and again after the worker finished (idempotent)\n')
    compile(src, "pilot_train_cell_" + arm, "exec")
    return src


def render_md(arm, src):
    pins = dataset_pins(arm)
    head = f"""# v21 PILOT TRAINING CELL, ARM {arm} (Kaggle GPU): DRAFT 2026-12-25, NOT RUN. Nothing here deploys anything. THE ADAPTER IS AN INSTRUMENT, NEVER A STAGE-2 CANDIDATE.

**Accelerator: GPU T4 x2. Internet: On. Secret: `AFRICA_GIANTS` (the Hugging Face token, read from the secret store, never printed). Input dataset: the PRIVATE dataset `qwen17-pilot-v21p-{arm.lower()}` only (built by `python scripts/qwen17/make_pilot_bundle.py --arm {arm}`).**
**Pure Python, ONE cell, no `!` or `%` lines.** Generated by `python scripts/qwen17/make_pilot_train_cell.py` (never edited by hand; `--check` fails if this file drifts) from the v20 training cell (`kaggle/RUN_TRAIN_V20_2026_12_22.md`).
Founder approval 2026-12-25: the design (both arms, about 4 GPU hours) and the pre-registered prediction, FROZEN, in `docs/decisions/2026-12-24_v21_pilot_and_dev_design.md` section 4.

## BEFORE YOU RUN IT (founder), in order
1. **The pilot gate must clear for this arm**: `python scripts/qwen17/pilot_gate.py --data datasets/qwen17_pilot_v21p_{arm}` must exit 0. It CLEARS today for this build: the founder's sample is recorded as the 29 approved picks of the original 30-row draw (the one rejected row is listed with its reason in `docs/founder_sample_pilot_{arm}.json`), pinned to this train file's sha256 (below) and to v20's valid sha256. Any rebuild voids it. The DEV spot-sample (`docs/review/dev_v21_spot_sample.md`) is a separate step and must be done before the DEV set is used for the eval.
2. Build and upload the bundle: `python scripts/qwen17/make_pilot_bundle.py --arm {arm}` writes `scratch/kaggle_bundle_pilot_{arm}/` (it REFUSES unless the pilot gate clears and the FUTA check passes); Kaggle > Datasets > New > **Private** > name `qwen17-pilot-v21p-{arm.lower()}`; attach ONLY it.
3. Push first (the cell clones `main`): the commit with the dataset directory, the gate and this cell must be on origin. The cell prints the clone's HEAD.
4. **R46 estimate (Kaggle free quota, no Modal GPU): 1,104 rows, {"460k" if arm == "A" else "558k"} tokens (measured with the Qwen3 chat template), 69 optimizer steps at the measured 184-210 tokens/s: about {"0.7-0.8" if arm == "A" else "0.8-0.9"} h of training plus about 0.5 h to load and mirror: about 1.2-1.4 h.** The cell prints its own tokens/s in the first minutes; if it differs materially, stop and tell me.

## Pins
| | value |
|---|---|
| dataset directory | `datasets/qwen17_pilot_v21p_{arm}` |
| train.jsonl sha256 | `{pins['train']}` |
| valid.jsonl sha256 (v20's valid file, byte for byte) | `{pins['valid']}` |
| train + valid sha256 (the bundle receipt) | `{pins['dataset']}` |
| start adapter (READ-ONLY) | `{V20_REPO}` / `adapter_v20`, revision `{V20_REVISION}`, weights sha256 `{V20_WEIGHTS_SHA256}` |
| write target (the ONLY one) | `{PILOT_REPO}` (private), `checkpoints_pilot_{arm}/` and `adapter_pilot_{arm}/`; `NOT_A_CANDIDATE.txt` in both, uploaded before training and again at the end |
| stop rule | CLEAN-slice (121 rows) eval_loss > 0.0695 at steps 23, 46 and 69: nothing is published as final and a marker is left |

## The cell

"""
    return head + "```python\n" + src + "```\n"


def main(argv):
    ok = True
    for arm in ("A", "B"):
        out = render_md(arm, derive(arm))
        if "--check" in argv:
            have = io.open(OUT[arm], encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10)) if os.path.exists(OUT[arm]) else None
            same = have == out
            print("arm %s: the committed cell matches the derivation: %s" % (arm, same))
            ok = ok and same
        else:
            with io.open(OUT[arm], "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
            print("wrote", OUT[arm], len(out), "chars | sha256", hashlib.sha256(out.encode("utf-8")).hexdigest()[:16])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
