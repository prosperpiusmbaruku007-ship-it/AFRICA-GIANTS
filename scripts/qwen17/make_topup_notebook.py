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
PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18/latest", "adapter_v18"      # the ONLY paths this notebook writes in the v17 repo (the worker refuses any other)
MARKER_PATH = "checkpoints_v18/stop_rule.json"      # where a stop rule of THIS run leaves its marker; a later run of this notebook refuses while it is there
EVAL_IDS = None                                     # None = the first 150 old-valid rows (the original stop rule); a list = exactly those old-valid rows (the CLEAN-slice rule)'''

MODE_ASSERT = '''assert MODE in ("smoke", "full", "topup"), MODE
if MODE == "topup":
    assert (PUSH_SUBDIR, FINAL_SUBDIR, MARKER_PATH) in (("checkpoints_v18/latest", "adapter_v18", "checkpoints_v18/stop_rule.json"), ("checkpoints_v18b/latest", "adapter_v18b", "checkpoints_v18b/stop_rule.json")), "a top-up may write ONLY under checkpoints_v18/ + adapter_v18 (the top-up) or checkpoints_v18b/ + adapter_v18b (the one pre-registered restart) of the v17 adapter repo"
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
    """True if a previous session of THIS run stopped by its stop rule (the worker uploads MARKER_PATH): the notebook then REFUSES to continue; the founder decides."""
    try:
        from huggingface_hub import hf_hub_download
        p = hf_hub_download(ADAPTER_REPO, MARKER_PATH, token=hf_token())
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


# ---------------------------------------------------------------------------------------------------------------------------------------------
# THE TWO PRE-REGISTERED FOLLOW-UP NOTEBOOKS of the stop diagnosis (docs/decisions/2026-12-12_topup_stop_diagnosis_rule.md). PREPARED, NOT RUN. Each REFUSES until the committed verdict file says it is the one the rule chose
# (and, for the resume, until the founder's clearance decision is committed): the numbers and shas below are read from files that do not exist until the diagnostic report has been applied.
VERDICT_FILE = os.path.join(REPO, "eval", "results", "topup_stop_verdict_2026_12_12.json")           # written by scripts/qwen17/topup_stop_apply_rule.py <report> --write
CLEARANCE_FILE = os.path.join(REPO, "docs", "decisions", "2026-12-12_topup_marker_clearance.json")   # the FOUNDER's recorded decision to clear the step-200 marker (only for the resume branch)
RESUME_OUT = os.path.join(REPO, "qwen17_kaggle", "topup_resume_clean_qwen17.ipynb")
RESTART_OUT = os.path.join(REPO, "qwen17_kaggle", "topup_restart_lr2e5_qwen17.ipynb")
CK200_REVISION = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"          # v18 top-up checkpoint-200 (the step the stop rule fired at)

GUARD_DOC = os.path.join(REPO, "docs", "decisions", "2026-12-13_topup_guard_correction.md")         # the founder's 2026-12-13 decision (the CLEAN-slice forgetting guard); its sha256 is pinned into the resume notebook
CLEAN_GUARD = 0.0695                       # the founder's figure: CLEAN ckpt-1400 mean 0.04954 + 0.02 (the exact sum is 0.06954, so 0.0695 is the stricter of the two)

VARIANT_RESUME = """# THE CLEAN-SLICE GUARD RESUME (founder decision 2026-12-13, docs/decisions/2026-12-13_topup_guard_correction.md): RESUME the LR 5e-5 run from its checkpoint-200 with the forgetting guard on the 121 CLEAN stop-slice rows only. It REFUSES unless the generator filled these from committed files.
RESUME_REVISION = "%(ck200)s"                       # checkpoint-200 of checkpoints_v18/latest (a 40-hex sha, never a branch)
GUARD_DOC_SHA256 = "%(dsha)s"                       # sha256 (line endings normalised) of the founder's guard-correction decision. EMPTY = refused
CLEARANCE_SHA256 = "%(csha)s"                       # sha256 of docs/decisions/2026-12-12_topup_marker_clearance.json: the founder's RECORDED decision to clear the step-200 marker, naming that decision's sha256. EMPTY = refused
CLEAN_STOP_VALUE = %(stop)s                          # stop if the eval_loss on the CLEAN slice rows exceeds this (CLEAN ckpt-1400 0.04954 + 0.02), evaluated every 200 steps
GUARD_LABEL = "CLEAN-slice (121 rows)"
EVAL_IDS = %(ids)s
EVAL_IDS_SHA256 = "%(idsha)s"
INFO_EVAL_IDS = %(iids)s                          # INFORMATION ONLY: the 300 NEW v18 valid rows (topupdiag1), logged at every eval, never a stop decision
INFO_EVAL_IDS_SHA256 = "%(iidsha)s"
STOP_EVAL_LOSS = CLEAN_STOP_VALUE if CLEAN_STOP_VALUE is not None else 0.0      # the CLEAN-slice guard replaces 0.0866 in this run; None = refused later"""

VARIANT_RESTART = """# THE FORGETTING BRANCH: ONE restart from checkpoint-1400 at LR 2e-5 (everything else unchanged; the ORIGINAL stop rule 0.0866 on the full 150 slice), into a FRESH path so the v18 files and marker are untouched. If this stops too: STOP and report.
VERDICT_FILE_SHA256 = "%(vsha)s"                     # sha256 of eval/results/topup_stop_verdict_2026_12_12.json, which must say FORGETTING. EMPTY = refused"""

HELPERS_RESUME = """

def clear_marker_with_founder_decision():
    '''The v18 stop marker (checkpoints_v18/stop_rule.json) is cleared ONLY because a founder decision is recorded (CLEARANCE_SHA256, pinned in this notebook): it is MOVED to checkpoints_v18/stop_rule_step200_cleared.json in ONE commit (never deleted without a copy).'''
    from huggingface_hub import HfApi, hf_hub_download, CommitOperationAdd, CommitOperationDelete
    try:
        p = hf_hub_download(ADAPTER_REPO, MARKER_PATH, token=hf_token())
    except Exception:
        print("the step-200 marker is already cleared")
        return
    body = json.load(open(p))
    assert body.get("step") == 200 and abs(body.get("eval_loss", 0) - 0.08805454522371292) < 1e-9, "the marker is not the step-200 stop this decision was recorded for: %s" % body
    body["cleared_by_founder_decision_sha256"] = CLEARANCE_SHA256
    body["guard_correction_sha256"] = GUARD_DOC_SHA256
    dest = "checkpoints_v18/stop_rule_step200_cleared.json"
    assert MARKER_PATH.startswith("checkpoints_v18/") and dest.startswith("checkpoints_v18/")
    HfApi(token=hf_token()).create_commit(repo_id=ADAPTER_REPO, operations=[CommitOperationAdd(path_in_repo=dest, path_or_fileobj=json.dumps(body, indent=1).encode("utf-8")), CommitOperationDelete(path_in_repo=MARKER_PATH)],
                                          commit_message="clear the v18 step-200 stop marker by the founder's recorded decision " + CLEARANCE_SHA256[:12])
    print("MARKER CLEARED by the recorded founder decision", CLEARANCE_SHA256[:12])


def check_resume_is_checkpoint_200(path):
    '''The hub's checkpoints_v18/latest must still BE checkpoint-200 (a different adapter at step 200 is refused): compared byte for byte with the pinned revision.'''
    import hashlib
    st = json.load(open(os.path.join(path, "trainer_state.json")))
    if st["global_step"] != 200:
        print("resuming from step", st["global_step"], "(a later session of this branch)")
        return
    from huggingface_hub import hf_hub_download
    pinned = hf_hub_download(ADAPTER_REPO, PUSH_SUBDIR + "/adapter_model.safetensors", revision=RESUME_REVISION, token=hf_token())
    h = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    assert h(pinned) == h(os.path.join(path, "adapter_model.safetensors")), "the step-200 checkpoint on the hub is not the pinned revision %s" % RESUME_REVISION[:12]
    print("resume checkpoint is byte-identical to the pinned revision", RESUME_REVISION[:12])"""

RUN_BRANCH_RESUME = """    import re as _re
    assert _re.fullmatch(r"[0-9a-f]{64}", GUARD_DOC_SHA256 or "") and _re.fullmatch(r"[0-9a-f]{64}", CLEARANCE_SHA256 or "") and CLEAN_STOP_VALUE == 0.0695, "NOT READY: the founder's guard-correction decision or the marker-clearance decision is not recorded (a committed file naming this decision's sha256); regenerate this notebook after both are committed"
    assert len(EVAL_IDS) == 121 and hashlib.sha256(chr(10).join(EVAL_IDS).encode("utf-8")).hexdigest() == EVAL_IDS_SHA256, "the CLEAN slice ids are not the pinned 121"
    assert len(INFO_EVAL_IDS) == 300 and hashlib.sha256(chr(10).join(INFO_EVAL_IDS).encode("utf-8")).hexdigest() == INFO_EVAL_IDS_SHA256, "the information-only ids are not the pinned 300"
    clear_marker_with_founder_decision()
    RESUME_PATH = find_resume()
    assert RESUME_PATH is not None, "no checkpoint to resume from on the hub (checkpoints_v18/latest)"
    check_resume_is_checkpoint_200(RESUME_PATH)
    launch(phase="full", resume_path=RESUME_PATH)"""

RUN_BRANCH_RESTART_CHECK = """    import re as _re
    assert _re.fullmatch(r"[0-9a-f]{64}", VERDICT_FILE_SHA256 or ""), "NOT READY: the stop diagnosis has not chosen the restart branch (verdict file FORGETTING); regenerate this notebook after the verdict is committed"
"""


def read_verdict():
    if not os.path.exists(VERDICT_FILE):
        return None, ""
    raw = io.open(VERDICT_FILE, "rb").read()
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()


def norm_sha(path):
    """sha256 of a text file with line endings normalised to LF (a checkout may convert them)."""
    return hashlib.sha256(io.open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def read_clearance(dsha):
    """The founder's recorded decision, valid only if it names THIS guard-correction decision."""
    if not os.path.exists(CLEARANCE_FILE):
        return ""
    d = json.loads(io.open(CLEARANCE_FILE, "rb").read().decode("utf-8"))
    ok = d.get("recorded_by") == "founder" and d.get("decision") == "clear_marker_resume_clean_slice" and d.get("guard_correction_doc_sha256") == dsha
    return norm_sha(CLEARANCE_FILE) if ok else ""


def variant_cell1(src, variant):
    """Variant edits of cell 1 (applied after the base top-up edits)."""
    v, vsha = read_verdict()
    if variant == "restart_lr2e5":
        ok = bool(v and v.get("verdict") == "FORGETTING")
        src = _sub(src, "LEARNING_RATE = 5e-5                 # the top-up's (the v17 run used 1e-4)", "LEARNING_RATE = 2e-5                 # THE ONE RESTART (the original top-up used 5e-5)")
        src = _sub(src, 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18/latest", "adapter_v18"', 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18b/latest", "adapter_v18b"')
        src = _sub(src, 'MARKER_PATH = "checkpoints_v18/stop_rule.json"', 'MARKER_PATH = "checkpoints_v18b/stop_rule.json"')
        src = _sub(src, "EVAL_IDS = None ", VARIANT_RESTART % {"vsha": vsha if ok else ""} + chr(10) + "EVAL_IDS = None ")
    elif variant == "resume_clean":
        import topup_stop_apply_rule as T
        assert v and v["conflicts_sha256"] == T.CONFLICTS_SHA256, "the verdict file does not name the pinned flag file"
        clean = list(v["clean_ids"])
        _slice, newrows = T.select_rows(REPO)
        info = [r["id"] for r in newrows]
        assert len(clean) == 121 and len(info) == 300
        dsha = norm_sha(GUARD_DOC) if os.path.exists(GUARD_DOC) else ""
        csha = read_clearance(dsha) if dsha else ""
        block = VARIANT_RESUME % {"ck200": CK200_REVISION, "dsha": dsha, "csha": csha, "stop": repr(CLEAN_GUARD) if dsha else "None", "ids": repr(clean), "idsha": hashlib.sha256(chr(10).join(clean).encode("utf-8")).hexdigest(),
                                  "iids": repr(info), "iidsha": hashlib.sha256(chr(10).join(info).encode("utf-8")).hexdigest()}
        src = _sub(src, "STOP_EVAL_LOSS = 0.0866 ", "_ORIGINAL_STOP_NOT_USED_HERE = 0.0866 ")
        src = _sub(src, "EVAL_IDS = None ", "_BASE_EVAL_IDS = None ")
        src = _sub(src, "MARKER_PATH = ", block + chr(10) + "MARKER_PATH = ")
    else:
        assert variant == "base", variant
    return src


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


def topup_transform(cells, approved_sha, variant="base"):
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
            src = variant_cell1(src, variant)
        elif kind == "code" and "# CELL 3: the data bundle" in src:
            src = _sub(src, 'assert RECEIPT.get("sealed_eval_files_in_bundle") == [], "a sealed eval file is in the bundle"', BUNDLE_CHECK)
        elif kind == "code" and "# CELL 4: the worker" in src:
            src = _sub(src, '''    repo = ADAPTER_REPO if MODE == "full" else SMOKE_REPO
    if MODE == "full":''', '''    repo = ADAPTER_REPO if MODE in ("full", "topup") else SMOKE_REPO
    if MODE in ("full", "topup"):''')
            src = _sub(src, 'allow_patterns=["checkpoints/latest/*"]', 'allow_patterns=[(PUSH_SUBDIR if MODE == "topup" else "checkpoints/latest") + "/*"]')
            src = _sub(src, 'c = os.path.join(d, "checkpoints", "latest")', 'c = os.path.join(d, *((PUSH_SUBDIR if MODE == "topup" else "checkpoints/latest").split("/")))')
            src = _sub(src, '"seed": SEED, "resume_path": resume_path,', '"seed": SEED, "resume_path": resume_path, "init_adapter_dir": INIT_ADAPTER_DIR, "stop_eval_loss": STOP_EVAL_LOSS, "push_subdir": PUSH_SUBDIR, "final_subdir": FINAL_SUBDIR, "marker_path": MARKER_PATH, "eval_ids": EVAL_IDS,')
            if variant == "resume_clean":
                src = _sub(src, '"eval_ids": EVAL_IDS,', '"eval_ids": EVAL_IDS, "info_eval_ids": INFO_EVAL_IDS, "guard_label": GUARD_LABEL,')
            src = _sub(src, "def worker_command():", HELPERS)
            if variant == "resume_clean":
                src = _sub(src, "def worker_command():", HELPERS_RESUME.lstrip(chr(10)) + chr(10) * 2 + chr(10) + "def worker_command():")
        elif kind == "code" and "# CELL 5: run." in src:
            run_branch = RUN_BRANCH
            if variant == "resume_clean":
                run_branch = RUN_BRANCH_RESUME
            elif variant == "restart_lr2e5":
                run_branch = RUN_BRANCH_RESTART_CHECK + RUN_BRANCH
            src = _sub(src, '''    RESUME_PATH = find_resume()
    launch(phase="full", resume_path=RESUME_PATH)''', run_branch)
        out.append((kind, src))
    return out


def build_topup(variant="base", out=None):
    worker = io.open(os.path.join(HERE, "train_worker.py"), encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10))
    cells = []
    for kind, src in topup_transform(K.CELLS, approved_v18_sha(), variant):
        src = src.replace("__WORKER_SRC__", repr(worker)).replace("__WORKER_SHA256__", hashlib.sha256(worker.encode("utf-8")).hexdigest())
        lines = src.split(chr(10))
        cell = {"cell_type": kind, "metadata": {}, "source": [l + chr(10) for l in lines[:-1]] + [lines[-1]]}
        if kind == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cells.append(cell)
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    with io.open(out or TOPUP_OUT, "w", encoding="utf-8", newline=chr(10)) as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write(chr(10))
    return nb


if __name__ == "__main__":
    for variant, out in (("base", TOPUP_OUT), ("resume_clean", RESUME_OUT), ("restart_lr2e5", RESTART_OUT)):
        nb = build_topup(variant, out)
        print("wrote", out, "|", len(nb["cells"]), "cells | variant", variant)
    print("approved sha in the notebooks:", approved_v18_sha() or "(EMPTY: not approved yet; the notebooks refuse to run)")
