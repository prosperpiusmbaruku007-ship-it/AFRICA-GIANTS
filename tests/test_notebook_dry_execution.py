# -*- coding: utf-8 -*-
"""DRY EXECUTION of the training notebooks (founder 2026-12-12, after topup_qwen17.ipynb died on Kaggle at cell 1 in 12 s: `assert MODE in ("smoke", "full")` was never transformed for MODE = "topup").

Every earlier test read the notebook as TEXT (a string was present, a pin matched) and passed while the notebook could not start. This one RUNS the cells that run before the first download / GPU step, in a sandbox:
Kaggle paths are remapped to a temp folder, the GPU probe and pip are mocked, the Hugging Face / secret calls are mocked, and `launch` is replaced by a recorder. It then asserts no exception, the mode, and
(for the top-up) exactly where the run may write. R26: a text test of a notebook certifies wiring, not behaviour. R20: the planted case below shows the test fails on the very bug it exists for."""
import io
import json
import os
import re
import shutil
import sys
import types

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V17_REPO = "prospAprospA007/africa-giants-adapter-v17"
APPROVED = io.open(os.path.join(REPO, "docs", "founder_sample_30_v18.json"), encoding="utf-8").read()


def _cells(name):
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]       # [config, packages+GPU, data, worker+launch, run, dpo]


def _bundle_topup(root):
    d = os.path.join(root, "input", "qwen17-v18-full")
    os.makedirs(d)
    src = os.path.join(REPO, "datasets", "qwen17_v18")
    for fn in ("train.jsonl", "valid.jsonl"):
        shutil.copyfile(os.path.join(src, fn), os.path.join(d, fn))
    rec = json.load(io.open(os.path.join(REPO, "docs", "founder_sample_30_v18.json"), encoding="utf-8"))
    n = lambda fn: sum(1 for l in io.open(os.path.join(d, fn), encoding="utf-8") if l.strip())
    json.dump({"dataset_sha256": rec["dataset_sha256"], "training_gate": "CLEARED", "audit_failures": 0, "sealed_eval_files_in_bundle": [], "train_rows": n("train.jsonl"), "valid_rows": n("valid.jsonl")},
              io.open(os.path.join(d, "training_receipt.json"), "w", encoding="utf-8"))
    return d


def _bundle_small(root, gate):
    import hashlib
    d = os.path.join(root, "input", "qwen17-full")
    os.makedirs(d)
    rows = [json.dumps({"id": "q17_%d" % i, "messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a"}]}) + "\n" for i in range(20)]
    h = hashlib.sha256()
    for fn, part in (("train.jsonl", rows[:16]), ("valid.jsonl", rows[16:])):
        data = "".join(part).encode("utf-8")
        open(os.path.join(d, fn), "wb").write(data)
        h.update(data)
    rec = {"dataset_sha256": h.hexdigest(), "training_gate": gate, "audit_failures": 0, "sealed_eval_files_in_bundle": [], "train_rows": 16, "valid_rows": 4}
    if gate != "CLEARED":
        rec["full_train_rows"] = 100
    json.dump(rec, io.open(os.path.join(d, "training_receipt.json"), "w", encoding="utf-8"))
    return d


def _run(name, root, mode=None, mutate=None, through_run_cell=True):
    """Execute the notebook's cells in order in ONE namespace, in the sandbox. Returns (namespace, launches)."""
    work = os.path.join(root, "working").replace("\\", "/")
    inp = os.path.join(root, "input").replace("\\", "/")
    os.makedirs(work, exist_ok=True)
    nl = chr(10)
    remap = lambda c: nl.join(l if l.startswith("WORKER_SRC = ") else l.replace("/kaggle/working", work).replace("/kaggle/input", inp) for l in c.split(nl))     # never inside the hash-pinned worker literal
    cells = [remap(c) for c in _cells(name)]
    if mode:
        cells[0] = re.sub(r'(?m)^MODE = "[a-z]+"', 'MODE = "%s"' % mode, cells[0], count=1)
    if mutate:
        cells = mutate(cells)
    ns = {"__name__": "__main__"}
    exec(compile(cells[0], name + ":cell1", "exec"), ns)                                       # the configuration cell: this is the one that died on Kaggle
    fake = types.SimpleNamespace(PIPE=-1, STDOUT=-2, DEVNULL=-3)
    fake.run = lambda *a, **k: types.SimpleNamespace(stdout="Tesla T4, 15360, 7.5\nTesla T4, 15360, 7.5\n", stderr="", returncode=0)
    fake.Popen = lambda *a, **k: (_ for _ in ()).throw(AssertionError("a dry execution must never start a process"))
    ns["subprocess"] = fake
    exec(compile(cells[1], name + ":cell2", "exec"), ns)                                       # packages + GPU probe (mocked)
    exec(compile(cells[2], name + ":cell3", "exec"), ns)                                       # the data bundle and its receipt
    exec(compile(cells[3], name + ":cell4", "exec"), ns)                                       # the worker, its config and launch(): definitions only
    launches = []
    ns["launch"] = lambda phase=None, resume_path=None: launches.append((phase, resume_path))
    ns["hf_token"] = lambda: "hf_dummy"
    if mode in (None, "topup", "full") and through_run_cell:
        ns["stop_marker_present"] = lambda: False
        ns["find_resume"] = lambda: None
        ns["fetch_init_adapter"] = lambda: work + "/init_adapter/checkpoints/latest"
        exec(compile(cells[4], name + ":cell5", "exec"), ns)                                   # the run cell (full / top-up branch), with launch recorded
        exec(compile(cells[5], name + ":cell6", "exec"), ns)                                   # the DPO gate
    return ns, launches


def _worker_guards(ns):
    """The worker's own repo/path guards, pulled out of the EMBEDDED worker source (importing the worker would import torch: the trainer-import segfault on Windows)."""
    import ast
    src = ns["WORKER_SRC"]
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("V17_REPO", "SMOKE_REPO", "TOPUP_PUSH", "TOPUP_FINAL", "TOPUP_STOP_MARKER", "CFG") for t in n.targets))
            or (isinstance(n, ast.FunctionDef) and n.name in ("target_repo", "is_topup", "topup_path_guard"))]
    g = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "worker-guards", "exec"), g)
    return g


def test_topup_notebook_config_cell_runs_and_the_run_cell_launches_the_topup_with_the_only_two_write_paths(tmp_path):
    _bundle_topup(str(tmp_path))
    ns, launches = _run("topup_qwen17.ipynb", str(tmp_path))
    assert ns["MODE"] == "topup"
    assert ns["PUSH_SUBDIR"] == "checkpoints_v18/latest" and ns["FINAL_SUBDIR"] == "adapter_v18"
    assert ns["ADAPTER_REPO"] == V17_REPO and ns["INIT_REPO"] == V17_REPO
    assert launches == [("full", None)], launches                                              # resumes nothing (no v18 checkpoint yet), trains the top-up
    cfg = ns["worker_config"]("full", None)
    assert cfg["mode"] == "topup" and cfg["adapter_repo"] == V17_REPO and cfg["push_checkpoints"] is True and cfg["lr"] == 5e-5 and cfg["epochs"] == 1 and cfg["stop_eval_loss"] == 0.0866
    g = _worker_guards(ns)
    g["CFG"].update({"mode": "topup"})
    assert g["TOPUP_PUSH"] == ns["PUSH_SUBDIR"] and g["TOPUP_FINAL"] == ns["FINAL_SUBDIR"]     # the worker's literals ARE the notebook's: the resolved write paths
    assert g["target_repo"]() == V17_REPO
    for ok in (g["TOPUP_PUSH"], g["TOPUP_FINAL"], "adapter_v18/adapter_model.safetensors"):
        assert g["topup_path_guard"](ok) == ok
    for bad in ("checkpoints/latest", ".", "adapter_model.safetensors", "reports/x", ""):
        with pytest.raises(AssertionError):
            g["topup_path_guard"](bad)


def test_the_original_v17_train_notebook_still_dry_runs_in_smoke_and_in_full(tmp_path):
    a = tmp_path / "smoke"
    a.mkdir()
    _bundle_small(str(a), "SMOKE_ONLY_NOT_CLEARED")
    ns, _ = _run("train_qwen17.ipynb", str(a), mode="smoke", through_run_cell=False)
    assert ns["MODE"] == "smoke" and ns["worker_config"]("train", None)["mode"] == "smoke"
    b = tmp_path / "full"
    b.mkdir()
    _bundle_small(str(b), "CLEARED")
    ns, launches = _run("train_qwen17.ipynb", str(b), mode="full")
    assert ns["MODE"] == "full" and ns["worker_config"]("full", None)["mode"] == "full" and ns["ADAPTER_REPO"] == V17_REPO
    assert launches == [("full", None)], launches
    g = _worker_guards(ns)
    g["CFG"].update({"mode": "full"})
    assert g["target_repo"]() == V17_REPO and not g["is_topup"]()


def test_planted_the_old_mode_assert_fails_the_dry_execution_exactly_as_it_failed_on_kaggle(tmp_path):
    """R26: the test must be shown to fire on the real failure. Put the untransformed assert back and the config cell must raise AssertionError('topup')."""
    _bundle_topup(str(tmp_path))

    def plant(cells):
        assert 'assert MODE in ("smoke", "full", "topup"), MODE' in cells[0]
        cells[0] = cells[0].replace('assert MODE in ("smoke", "full", "topup"), MODE', 'assert MODE in ("smoke", "full"), MODE', 1)
        return cells
    with pytest.raises(AssertionError) as e:
        _run("topup_qwen17.ipynb", str(tmp_path), mutate=plant)
    assert str(e.value) == "topup"


def test_every_mode_comparison_in_the_generated_topup_notebook_knows_topup():
    """The census the founder asked for: every line in the notebook (and its embedded worker, which is a string inside cell 4) that tests MODE / CFG["mode"] against smoke / full."""
    cells = _cells("topup_qwen17.ipynb")
    hits = []
    for ci, c in enumerate(cells):
        for n, line in enumerate(c.split("\n"), 1):
            if len(line) > 4000:                    # the embedded worker source is one long string literal: scanned separately below
                continue
            if re.search(r'\bMODE\b\s*(==|!=|in\b|not in\b)', line) or re.search(r'mode"\]\s*(==|!=|in\b|not in\b)', line):
                hits.append((ci + 1, n, line.strip()))
    allowed_smoke_only = {"if MODE == \"smoke\":", 'if SMOKE_BUNDLE:', 'assert MODE == "smoke", "this bundle is a SMOKE bundle'}
    for ci, n, line in hits:
        smoke_only = any(line.startswith(a) for a in allowed_smoke_only)
        knows_topup = "topup" in line
        deliberate_not_full = line == 'if MODE != "full":'                                      # the DPO gate: a top-up must NOT run DPO ("not in full mode"), correct as written
        assert smoke_only or knows_topup or deliberate_not_full, "a mode check that does not know topup: cell %d line %d: %s" % (ci, n, line)
    worker = None
    for c in cells:
        m = re.search(r"WORKER_SRC = (.*)", c)
        if m:
            worker = eval(m.group(1))
    assert worker, "the embedded worker was not found"
    for n, line in enumerate(worker.split("\n"), 1):
        if re.search(r'CFG(?:\.get\(|\[)"mode"[\])]+\s*(==|!=|in |not in )', line):
            assert "topup" in line or '"smoke"' in line or "is_topup" in line, "worker line %d does not know topup: %s" % (n, line.strip())
