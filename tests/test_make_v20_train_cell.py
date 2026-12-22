# -*- coding: utf-8 -*-
"""The v20 training cell (kaggle/RUN_TRAIN_V20_2026_12_22.md), derived from the v19 notebook by scripts/qwen17/make_v20_train_cell.py. DRAFT, NOT RUN. Each property that keeps a v20 run from touching v19's artifacts or
training on the wrong bytes is checked on the GENERATED source, and the two refusals that matter (the start adapter, the write guard) are planted: the check must fail when the thing it guards is wrong (R26)."""
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v20_train_cell as M  # noqa: E402

WORKER = os.path.join(REPO, "scripts", "qwen17", "train_worker.py")


def _worker_text():
    return open(WORKER, encoding="utf-8", newline="").read().replace("\r\n", "\n")


def _code():
    return M.derive()


def test_the_committed_cell_is_exactly_what_the_derivation_writes():
    assert M.main(["--check"]) == 0


def test_the_source_notebook_and_worker_are_the_pinned_ones():
    assert hashlib.sha256(open(M.NOTEBOOK, "rb").read().replace(chr(13).encode() + chr(10).encode(), chr(10).encode())).hexdigest() == M.NOTEBOOK_SHA256
    assert hashlib.sha256(_worker_text().encode("utf-8")).hexdigest() == M.WORKER_BASE_SHA256
    nb = json.load(open(M.NOTEBOOK, encoding="utf-8"))
    emb = "".join(nb["cells"][4]["source"])
    assert 'WORKER_SHA256 = "%s"' % M.WORKER_BASE_SHA256 in emb          # the worker the v19 notebook embedded IS the repo worker


def test_it_is_one_pure_python_cell_with_no_shell_or_magic_lines():
    code = _code()
    compile(code, "cell", "exec")
    for n, line in enumerate(code.split("\n"), 1):
        assert not line.lstrip().startswith(("!", "%")), (n, line[:60])
    assert "get_ipython" not in code and "os.system(" not in code and "shell=True" not in code


def test_the_gate_runs_first_with_data_and_before_anything_that_installs_or_touches_a_gpu():
    code = _code()
    gate = code.index('"scripts/qwen17/training_gate.py", "--data", "datasets/qwen17_v20"')
    call_pip, call_gpu, call_dl = code.index(chr(10) + "ensure_packages()" + chr(10)), code.index('subprocess.run(["nvidia-smi"'), code.index("snapshot_download(INIT_REPO")
    assert gate < call_pip < call_gpu < call_dl
    assert gate < code.index("assert _rc == 0") < call_pip
    assert code.index("assert START in START_OPTIONS") < call_pip                              # the OPEN decision refuses before pip, GPU, download


def test_the_pinned_dataset_hashes_are_the_real_v20_files_and_valid_is_v19s_byte_for_byte():
    d20, d19 = os.path.join(REPO, "datasets", "qwen17_v20"), os.path.join(REPO, "datasets", "qwen17_v19")
    h = hashlib.sha256()
    for fn, want in (("train.jsonl", M.TRAIN_SHA256), ("valid.jsonl", M.VALID_SHA256)):
        b = open(os.path.join(d20, fn), "rb").read()
        assert hashlib.sha256(b).hexdigest() == want
        h.update(b)
    assert h.hexdigest() == M.DATASET_SHA256
    assert open(os.path.join(d20, "valid.jsonl"), "rb").read() == open(os.path.join(d19, "valid.jsonl"), "rb").read()      # the carried CLEAN/info slices are valid rows
    assert M.DATASET_SHA256 in _code() and M.DATASET_SHA256 == json.load(open(os.path.join(REPO, "docs", "founder_sample_30.json")))["dataset_sha256"]


def test_the_carried_guard_slices_are_in_the_v20_valid_file_and_the_threshold_is_unchanged():
    code = _code()
    ns = {}
    for name in ("EVAL_IDS", "INFO_EVAL_IDS"):
        m = re.search(r"^%s = (\[[^\]]*\])" % name, code, re.M)
        ns[name] = eval(m.group(1))      # a literal list written by the generator from the notebook
    ids = {json.loads(l)["id"] for l in open(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"), encoding="utf-8") if l.strip()}
    assert len(ns["EVAL_IDS"]) == 121 and set(ns["EVAL_IDS"]) <= ids
    assert len(ns["INFO_EVAL_IDS"]) == 300 and set(ns["INFO_EVAL_IDS"]) <= ids
    assert "CLEAN_STOP_VALUE = 0.0695" in code and "STOP_EVAL_LOSS = CLEAN_STOP_VALUE" in code                       # not loosened
    assert "EVAL_EVERY = 200" not in code
    for line in ("LEARNING_RATE = 5e-5", "EPOCHS = 1", "LORA_R, LORA_ALPHA, LORA_DROPOUT = 32, 64, 0.05", "GLOBAL_BATCH_ROWS = 16", "MAX_SEQ = 2560", "EVAL_EVERY = 100", "SEED = 17", "RESUME_OPTIMIZER = True"):
        assert line in code, line


def test_no_write_path_or_repo_of_v17_through_v19_survives_in_the_run_configuration():
    code = _code()
    assert 'ADAPTER_REPO = "%s"' % M.NEW_REPO in code and M.NEW_REPO != M.V17_REPO
    assert 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v20/latest", "adapter_v20"' in code and 'MARKER_PATH = "checkpoints_v20/stop_rule.json"' in code
    assert "checkpoints_v19" not in code and 'FINAL_SUBDIR = "adapter_v19"' not in code and "checkpoints_v18/latest" not in code.replace("checkpoints_v18/\"", "")
    assert 'INIT_REPO = "%s"' % M.V17_REPO in code                                          # read-only start
    assert '"info_label": "v20"' in code and '"info_label": "v19"' not in code


def test_the_start_adapter_is_v19_pinned_and_anything_else_refuses():
    code = _code()
    m = re.search(r"^# THE START ADAPTER.*?^INIT_SUBDIR, INIT_REVISION, INIT_SAFETENSORS_SHA256 = [^\n]*", code, re.S | re.M)
    block = m.group(0)
    assert 'START = "v19"' in block and "START = None" not in block      # founder decision G
    with pytest.raises(AssertionError, match="start adapter is not one of"):
        exec(block.replace('START = "v19"', "START = None"), {})      # None REFUSES
    for choice, rev in (("v19", "404c012c5683e1a18e210a7a606663472d5138a6"), ("v18", "53a13b42458f7a7b4ecdca7faef0d64d1831a237")):
        g = {}
        exec(block.replace('START = "v19"', 'START = "%s"' % choice), g)
        assert g["INIT_REVISION"] == rev and re.fullmatch(r"[0-9a-f]{64}", g["INIT_SAFETENSORS_SHA256"])
    with pytest.raises(AssertionError):
        exec(block.replace('START = "v19"', 'START = "v17"'), {})                             # anything else is refused
    cand = json.load(open(os.path.join(REPO, "docs", "decisions", "2026-12-18_v19_topup_candidate.json"), encoding="utf-8"))          # the v19 option is the recorded candidate, not a retyped value
    assert cand["adapter_revision"] == "404c012c5683e1a18e210a7a606663472d5138a6" and cand["files_at_revision"]["adapter_model.safetensors"]["sha256_hf_lfs_oid"] == "d2f04b5708a0a3dcd8495914223d4e7c7ea35a7381a5f3c665fd26fd565b0149"


def test_patch_worker_refuses_a_worker_that_changed_under_it():
    src = _worker_text()
    M.patch_worker(src)                                                                     # the real worker patches
    for needle in ('V17_REPO = "prospAprospA007/africa-giants-adapter-v17"\n', '    assert lab in ("v18", "v19"), lab'):
        with pytest.raises(AssertionError, match="worker patch"):
            M.patch_worker(src.replace(needle, "# removed\n" if needle.startswith("V17") else "    pass"))
    with pytest.raises(AssertionError, match="worker patch"):
        M.patch_worker(src + '\nV17_REPO = "prospAprospA007/africa-giants-adapter-v17"\n')       # an extra occurrence is also refused (exactly once)


def _run_patched(snippet):
    patched = M.patch_worker(_worker_text())
    p = subprocess.run([sys.executable, "-I", "-c", "import sys, types\nsrc = sys.stdin.read()\nm = types.ModuleType('w')\nexec(compile(src, 'w', 'exec'), m.__dict__)\n" + snippet],
                       input=patched, capture_output=True, text=True, timeout=300)
    return p


def test_the_patched_worker_writes_only_the_new_repo_under_v20_paths_and_refuses_v19_and_v17():
    snippet = """
import json
ok = lambda f: (f(), True)[1]
def refused(f):
    try:
        f()
    except AssertionError:
        return True
    return False
NEW = %r
m.CFG.update({"mode": "topup"})
out = {
 "v20_final_ok": ok(lambda: m.topup_path_guard("adapter_v20")),
 "v20_ckpt_ok": ok(lambda: m.topup_path_guard("checkpoints_v20/latest")),
 "v20_marker_ok": ok(lambda: m.topup_path_guard("checkpoints_v20/stop_rule.json")),
 "v19_final_refused": refused(lambda: m.topup_path_guard("adapter_v19")),
 "v19_ckpt_refused": refused(lambda: m.topup_path_guard("checkpoints_v19/latest")),
 "v18_refused": refused(lambda: m.topup_path_guard("adapter_v18")) and refused(lambda: m.topup_path_guard("checkpoints_v18/latest")),
 "root_refused": refused(lambda: m.topup_path_guard(".")),
 "new_repo_ok": ok(lambda: m.upload_guard(NEW, "topup")),
 "v17_repo_refused": refused(lambda: m.upload_guard("prospAprospA007/africa-giants-adapter-v17", "topup")),
 "smoke_in_topup_refused": refused(lambda: m.upload_guard(m.SMOKE_REPO, "topup")),
 "info_prefix_v20": (m.CFG.update({"info_label": "v20"}), m.info_prefix())[1],
}
print("RESULT " + json.dumps(out))
""" % M.NEW_REPO
    p = _run_patched(snippet)
    if p.returncode != 0 and ("No module named 'torch'" in p.stderr or "No module named" in p.stderr):
        pytest.skip("torch is not importable here: " + p.stderr.strip().splitlines()[-1])
    assert p.returncode == 0, p.stderr[-800:]
    out = json.loads([l for l in p.stdout.splitlines() if l.startswith("RESULT ")][0][7:])
    assert out == {"v20_final_ok": True, "v20_ckpt_ok": True, "v20_marker_ok": True, "v19_final_refused": True, "v19_ckpt_refused": True, "v18_refused": True, "root_refused": True,
                   "new_repo_ok": True, "v17_repo_refused": True, "smoke_in_topup_refused": True, "info_prefix_v20": "info_new_v20"}, out


def test_the_UNPATCHED_worker_would_have_written_over_v19_which_is_why_the_patch_exists():
    """Positive control for the test above: the committed worker accepts adapter_v19 and refuses adapter_v20 and the new repo. If this stops being true the patch is no longer needed and the cell must be re-derived."""
    snippet = """
import json
def refused(f):
    try:
        f()
    except AssertionError:
        return True
    return False
m.CFG.update({"mode": "topup"})
print("RESULT " + json.dumps({"v19_ok": not refused(lambda: m.topup_path_guard("adapter_v19")), "v20_refused": refused(lambda: m.topup_path_guard("adapter_v20")),
                              "new_repo_refused": refused(lambda: m.upload_guard(%r, "topup"))}))
""" % M.NEW_REPO
    p = subprocess.run([sys.executable, "-I", "-c", "import sys, types\nsrc = sys.stdin.read()\nm = types.ModuleType('w')\nexec(compile(src, 'w', 'exec'), m.__dict__)\n" + snippet],
                       input=_worker_text(), capture_output=True, text=True, timeout=300)
    if p.returncode != 0 and "No module named" in p.stderr:
        pytest.skip("torch is not importable here")
    assert p.returncode == 0, p.stderr[-800:]
    assert json.loads([l for l in p.stdout.splitlines() if l.startswith("RESULT ")][0][7:]) == {"v19_ok": True, "v20_refused": True, "new_repo_refused": True}


def test_the_bundle_script_has_a_v20_flag_that_uses_the_current_founder_sample():
    src = open(os.path.join(REPO, "scripts", "qwen17", "make_kaggle_bundle.py"), encoding="utf-8").read()
    assert '"--v20" in sys.argv' in src and 'os.path.join(REPO, "datasets", "qwen17_v20"), os.path.join(REPO, "docs", "founder_sample_30.json")' in src
