# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/topup_qwen17.ipynb: the v18 TOP-UP (plan step 2, founder 2026-12-12). It is the training notebook (make_kaggle_notebook.py) with MODE "topup", produced by TRANSFORMING its cells (every replacement must match exactly once, so a changed anchor fails
the build instead of silently skipping). What differs from the v17 run:
  * it resumes the checkpoint-1400 WEIGHTS (the pinned sha a0923094...) with a FRESH optimizer, a new cosine schedule and step 0, and trains ONE epoch at 5e-5 on the founder-approved v18 dataset ONLY (the notebook carries the approved sha256 and refuses any other; EMPTY until the
    founder's verdicts on the v18 sample are recorded, and then the notebook REFUSES to run: regenerate it after the approval);
  * it writes to the v17 repo ONLY under checkpoints_v18/latest (Trainer checkpoints, for resume) and adapter_v18 (the final adapter), never the root or checkpoints/ (the worker's path guard refuses anything else), so every v17 checkpoint stays intact;
  * THE STOP RULE: the in-training eval is the first 150 rows of the frozen v17 valid split (the OLD valid rows, pinned by an id hash); if their eval_loss rises above 0.0866 (checkpoint-1400 was 0.06662) or is not finite, the worker saves, stops, uploads checkpoints_v18/stop_rule.json and publishes nothing as final;
    a later run of the notebook refuses to continue past that marker.
    python scripts/qwen17/make_topup_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_kaggle_notebook as K  # noqa: E402

REPO = K.REPO
TOPUP_OUT = os.path.join(REPO, "qwen17_kaggle", "topup_qwen17.ipynb")
INIT_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"           # checkpoint-1400 of the v17 repo (the same sha as stage 2 and the NF4 retest)
N_OLD_VALID = 150

SETTINGS = '''SEED = 17
# THE TOP-UP SETTINGS (pre-registered: docs/decisions/2026-12-10_next_week_kaggle_plan.md step 2; the founder's steps: docs/kaggle_topup_v18_steps_2026_12_12.md)
APPROVED_DATASET_SHA256 = "%(approved)s"      # the sha256 (train + valid) of the founder-approved v18 dataset. EMPTY = not approved yet: the notebook REFUSES to run; regenerate it after the founder's verdicts are recorded and pushed. Any other sha is refused.
INIT_REPO = ADAPTER_REPO
INIT_SUBDIR = "checkpoints/latest"
INIT_REVISION = "%(init)s"   # checkpoint-1400 of the v17 repo: the weights the top-up starts from (a 40-hex sha, never a branch)
STOP_EVAL_LOSS = 0.0866              # stop if the loss on the OLD valid rows (the first %(n)d rows of the frozen v17 valid split) rises above this (the checkpoint-1400 value was 0.06662; +0.02)
OLD_VALID_FIRST150_SHA256 = "%(oldsha)s"     # pins which %(n)d rows the stop rule is measured on
PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18/latest", "adapter_v18"      # the ONLY paths this notebook writes in the v17 repo (the worker refuses any other)'''

MODE_ASSERT = '''assert MODE in ("smoke", "full", "topup"), MODE
if MODE == "topup":
    assert PUSH_SUBDIR == "checkpoints_v18/latest" and FINAL_SUBDIR == "adapter_v18", "a top-up may write ONLY under checkpoints_v18/latest and adapter_v18 of the v17 adapter repo"
    assert INIT_REPO == ADAPTER_REPO and len(INIT_REVISION) == 40 and INIT_SUBDIR == "checkpoints/latest", "the top-up starts from the pinned checkpoint-1400 of the v17 repo"'''

BUNDLE_CHECK = '''assert RECEIPT.get("sealed_eval_files_in_bundle") == [], "a sealed eval file is in the bundle"
# THE TOP-UP TRAINS ON THE FOUNDER-APPROVED v18 DATASET ONLY.
import re
assert not SMOKE_BUNDLE and RECEIPT.get("training_gate") == "CLEARED", "the top-up needs the CLEARED v18 bundle"
assert re.fullmatch(r"[0-9a-f]{64}", APPROVED_DATASET_SHA256 or ""), "NOT APPROVED YET: APPROVED_DATASET_SHA256 is empty in this notebook. Regenerate it (python scripts/qwen17/make_topup_notebook.py) AFTER the founder's verdicts on the v18 sample are recorded and pushed. Refused."
assert RECEIPT["dataset_sha256"] == APPROVED_DATASET_SHA256, "this bundle (%s) is not the founder-approved v18 dataset (%s): refused" % (RECEIPT["dataset_sha256"][:12], APPROVED_DATASET_SHA256[:12])
_old = [json.loads(l)["id"] for l in open(os.path.join(DATA_DIR, "valid.jsonl"), encoding="utf-8") if l.strip() and json.loads(l)["id"].startswith("q17_")]
assert len(_old) >= 150 and hashlib.sha256(chr(10).join(_old[:150]).encode("utf-8")).hexdigest() == OLD_VALID_FIRST150_SHA256, "the old-valid slice of this bundle is not the v17 valid split's first 150 rows: the stop rule's yardstick would differ"
print("TOP-UP bundle OK: the approved sha", APPROVED_DATASET_SHA256[:12], "| old-valid slice pinned")'''

HELPERS = '''INIT_ADAPTER_DIR = None


def stop_marker_present():
    """True if a previous session of THIS top-up stopped by the old-valid rule (the worker uploads checkpoints_v18/stop_rule.json): the notebook then REFUSES to continue; the founder decides."""
    try:
        from huggingface_hub import hf_hub_download
        p = hf_hub_download(ADAPTER_REPO, "checkpoints_v18/stop_rule.json", token=hf_token())
        print("STOP MARKER FOUND:", open(p).read())
        return True
    except Exception:
        return False


def fetch_init_adapter():
    """checkpoint-1400's adapter at the pinned revision: the top-up's starting weights (adapter_config.json and adapter_model.safetensors; r 32 / alpha 64 checked)."""
    from huggingface_hub import snapshot_download
    d = snapshot_download(INIT_REPO, revision=INIT_REVISION, allow_patterns=[INIT_SUBDIR + "/*"], local_dir="/kaggle/working/init_adapter", token=hf_token())
    d = os.path.join(d, *INIT_SUBDIR.split("/"))
    need = {"adapter_config.json", "adapter_model.safetensors"}
    assert need <= set(os.listdir(d)), "the start adapter folder lacks %s: %s" % (need - set(os.listdir(d)), sorted(os.listdir(d))[:10])
    c = json.load(open(os.path.join(d, "adapter_config.json")))
    assert c.get("r") == 32 and c.get("lora_alpha") == 64, "the start adapter is not the approved rank 32 / alpha 64"
    return d


def worker_command():'''

RUN_BRANCH = '''    assert not stop_marker_present(), "a previous session of this top-up was STOPPED by the old-valid rule (checkpoints_v18/stop_rule.json): do not continue; tell the founder"
    RESUME_PATH = find_resume()
    if RESUME_PATH is None:
        INIT_ADAPTER_DIR = fetch_init_adapter()
        print("TOP-UP starts from checkpoint-1400:", INIT_ADAPTER_DIR)
    launch(phase="full", resume_path=RESUME_PATH)'''


def approved_v18_sha():
    """The dataset sha256 of the v18 dataset IF the founder's verdicts on its random 30 are recorded and the training gate is cleared; else '' (the generated notebook then refuses to run until it is regenerated after the approval)."""
    import training_gate as TG
    try:
        ok, rep = TG.check(os.path.join(REPO, "datasets", "qwen17_v18"), os.path.join(REPO, "docs", "founder_sample_30_v18.json"))
    except FileNotFoundError:
        return ""
    return rep["dataset_sha256"] if ok else ""


def first150_old_valid_sha():
    """sha256 of the ids of the first 150 rows of datasets/qwen17/valid.jsonl: the in-training eval slice of the v17 run, hence the stop rule's yardstick (0.06662 at checkpoint-1400)."""
    ids = [json.loads(line)["id"] for line in io.open(os.path.join(REPO, "datasets", "qwen17", "valid.jsonl"), encoding="utf-8") if line.strip()][:N_OLD_VALID]
    return hashlib.sha256(chr(10).join(ids).encode("utf-8")).hexdigest()


def _sub(src, a, b):
    assert src.count(a) == 1, ("topup anchor not found exactly once", a[:80])
    return src.replace(a, b)


def topup_transform(cells, approved_sha):
    """cells: [(kind, source)] of the training notebook -> the top-up cells."""
    out = []
    for kind, src in cells:
        if kind == "code" and "# CELL 1: configuration." in src:
            src = _sub(src, 'MODE = "smoke"                       # "smoke" or "full"', 'MODE = "topup"                       # THE v18 TOP-UP: do not change (smoke and full are the other notebook)')
            src = _sub(src, 'DATA_HINT = "qwen17"                 #', 'DATA_HINT = "qwen17-v18"             #')
            src = _sub(src, "LEARNING_RATE = 1e-4", "LEARNING_RATE = 5e-5                 # the top-up's (the v17 run used 1e-4)")
            src = _sub(src, "EPOCHS = 2", "EPOCHS = 1")
            src = _sub(src, "SEED = 17", SETTINGS % {"approved": approved_sha, "init": INIT_REVISION, "n": N_OLD_VALID, "oldsha": first150_old_valid_sha()})
            # the notebook's own mode assert only knew smoke / full: a top-up died on it in 12 s on Kaggle (2026-12-12). It now knows topup AND re-asserts the only places a top-up may write.
            src = _sub(src, 'assert MODE in ("smoke", "full"), MODE', MODE_ASSERT)
        elif kind == "code" and "# CELL 3: the data bundle" in src:
            src = _sub(src, 'assert RECEIPT.get("sealed_eval_files_in_bundle") == [], "a sealed eval file is in the bundle"', BUNDLE_CHECK)
        elif kind == "code" and "# CELL 4: the worker" in src:
            src = _sub(src, '''    repo = ADAPTER_REPO if MODE == "full" else SMOKE_REPO
    if MODE == "full":''', '''    repo = ADAPTER_REPO if MODE in ("full", "topup") else SMOKE_REPO
    if MODE in ("full", "topup"):''')
            src = _sub(src, 'allow_patterns=["checkpoints/latest/*"]', 'allow_patterns=[(PUSH_SUBDIR if MODE == "topup" else "checkpoints/latest") + "/*"]')
            src = _sub(src, 'c = os.path.join(d, "checkpoints", "latest")', 'c = os.path.join(d, *((PUSH_SUBDIR if MODE == "topup" else "checkpoints/latest").split("/")))')
            src = _sub(src, '"seed": SEED, "resume_path": resume_path,', '"seed": SEED, "resume_path": resume_path, "init_adapter_dir": INIT_ADAPTER_DIR, "stop_eval_loss": STOP_EVAL_LOSS,')
            src = _sub(src, "def worker_command():", HELPERS)
        elif kind == "code" and "# CELL 5: run." in src:
            src = _sub(src, '''    RESUME_PATH = find_resume()
    launch(phase="full", resume_path=RESUME_PATH)''', RUN_BRANCH)
        out.append((kind, src))
    return out


def build_topup():
    worker = io.open(os.path.join(HERE, "train_worker.py"), encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10))
    cells = []
    for kind, src in topup_transform(K.CELLS, approved_v18_sha()):
        src = src.replace("__WORKER_SRC__", repr(worker)).replace("__WORKER_SHA256__", hashlib.sha256(worker.encode("utf-8")).hexdigest())
        lines = src.split(chr(10))
        cell = {"cell_type": kind, "metadata": {}, "source": [l + chr(10) for l in lines[:-1]] + [lines[-1]]}
        if kind == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cells.append(cell)
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    with io.open(TOPUP_OUT, "w", encoding="utf-8", newline=chr(10)) as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write(chr(10))
    return nb


if __name__ == "__main__":
    nb = build_topup()
    print("wrote", TOPUP_OUT, "|", len(nb["cells"]), "cells | approved sha in the notebook:", approved_v18_sha() or "(EMPTY: not approved yet; the notebook refuses to run)")
