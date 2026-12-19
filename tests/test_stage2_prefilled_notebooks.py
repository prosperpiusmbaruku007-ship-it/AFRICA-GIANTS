# -*- coding: utf-8 -*-
"""The two PRE-FILLED stage-2 notebooks (founder, 2026-12-14b): eval_merged_qwen17.ipynb (STACK vllm_merged) and eval_vllm_awq_qwen17.ipynb (STACK vllm_awq + the v18 adapter), and the pre-registration that stage 2 runs ONCE on one of them.
Cell 1 is dry-executed, the merged-model refusals and the stage-2-once refusal are run against stand-ins (R26: each refusal fires, the clean case passes); the rest of the cells are the unchanged eval_qwen17.ipynb cells (same pins)."""
import io
import json
import os
import re
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
CAND = json.load(io.open(os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json"), encoding="utf-8"))
NAMES = {"merged": "eval_merged_qwen17.ipynb", "vllm_awq": "eval_vllm_awq_qwen17.ipynb"}


def _cells(name):
    d = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    return ["".join(c["source"]) for c in d["cells"]]


@pytest.mark.parametrize("which,stack", [("merged", "vllm_merged"), ("vllm_awq", "vllm_awq")])
def test_cell1_is_prefilled_with_the_candidate_the_stack_and_a_new_label(which, stack):
    ns = {}
    exec(compile(_cells(NAMES[which])[0], "cell1", "exec"), ns)
    assert ns["STACK"] == stack and ns["ADAPTER_REPO"] == "prospAprospA007/africa-giants-adapter-v17" and ns["ADAPTER_SUBDIR"] == "adapter_v18" and ns["ADAPTER_REVISION"] == CAND["adapter_revision"] == "53a13b42458f7a7b4ecdca7faef0d64d1831a237"
    assert ns["LABEL"] == "qwen17_v18" and ns["VLLM_VERSION"] == "0.33.0" and ns["RUN_JUDGE"] is True and ns["JUDGE_SECRET_NAME"] == "OPENROUTER_API_KEY"
    assert ns["MERGED_REVISION"] == "", "the merged revision does not exist until the step-3 notebook uploads the model: it is filled by regenerating with --merged-revision, and the notebook refuses it empty"
    assert ns["MERGED_REPO"] == "prospAprospA007/africa-giants-v18-w4a16"


def test_the_rest_of_both_notebooks_is_the_unchanged_eval_notebook():
    base = _cells("eval_qwen17.ipynb")
    for which in NAMES:
        cells = _cells(NAMES[which])
        assert len(cells) == len(base) == 7
        for i in range(1, 7):
            if i == 2:
                assert cells[i].startswith(base[i]) and "STAGE 2 RUNS ONCE" in cells[i][len(base[i]):] and cells[i][len(base[i]):].count("# ----") == 1
            else:
                assert cells[i] == base[i], "cell %d must be byte-identical to eval_qwen17.ipynb (same pins, same rules, same suites, same judge)" % (i + 1)
    a, b = _cells(NAMES["merged"])[0], _cells(NAMES["vllm_awq"])[0]
    assert [l for l in a.split("\n") if l.split("=")[0].strip() not in ("STACK", "MERGED_REVISION")] == [l for l in b.split("\n") if l.split("=")[0].strip() not in ("STACK", "MERGED_REVISION")], "the two notebooks differ only in the stack (and the merged revision)"


def test_the_pins_of_the_new_notebooks_are_current():
    import hashlib
    for which in NAMES:
        src = "".join(_cells(NAMES[which]))
        pins = json.loads(src[src.index("PINS = {") + 7: src.index("}\n", src.index("PINS = {")) + 1])
        assert len(pins) >= 8
        for rel, want in pins.items():
            assert hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() == want, "stale pin %s: regenerate (python scripts/qwen17/make_eval_notebook.py %s)" % (rel, which)


# ------------------------------------------------------------------------------------------------------------------ the merged-model block (provenance), on the pre-filled notebook
def _merged_block(which="merged"):
    c3 = _cells(NAMES[which])[2]
    return c3[c3.index("MERGED_DIR, MERGED_PROV = None, None"): c3.index("# ---- CELL 3, last block (pre-filled")]


def test_the_merged_notebook_refuses_an_empty_revision_a_missing_or_foreign_provenance_and_passes_a_matching_one(tmp_path):
    cell = _merged_block()
    cfg = {"quantization_config": {"config_groups": {"g": {"weights": {"num_bits": 4}}}}}
    json.dump(cfg, open(tmp_path / "config.json", "w"))
    prov = {"adapter_repo": "prospAprospA007/africa-giants-adapter-v17", "adapter_subdir": "adapter_v18", "adapter_revision": CAND["adapter_revision"], "dataset_sha256": "d" * 64, "variant": {"name": "c"}, "fallback_used": True}

    def run(rev, p, extra=()):
        for f in os.listdir(tmp_path):
            if f.startswith(("requant_prov", "adapter_")):
                os.remove(tmp_path / f)
        if p is not None:
            json.dump(p, open(tmp_path / "requant_provenance.json", "w"))
        for f in extra:
            open(tmp_path / f, "w").write("x")
        env = {"STACK": "vllm_merged", "MERGED_REVISION": rev, "MERGED_REPO": "x/y", "WORK": str(tmp_path), "TOKEN": "t", "re": re, "os": os, "json": json, "ADAPTER_REPO": "prospAprospA007/africa-giants-adapter-v17", "ADAPTER_SUBDIR": "adapter_v18",
               "ADAPTER_REVISION": CAND["adapter_revision"], "rec": {"dataset_sha256": "d" * 64}, "snapshot_download": lambda *a, **k: str(tmp_path)}
        exec(compile(cell, "c3b", "exec"), env)
        return env
    assert run("b" * 40, prov)["MERGED_PROV"]["variant"]["name"] == "c"
    with pytest.raises(AssertionError, match="40-hex"):
        run("", prov)
    with pytest.raises(AssertionError, match="requant_provenance.json"):
        run("b" * 40, None)
    with pytest.raises(AssertionError, match="something else"):
        run("b" * 40, dict(prov, adapter_revision="c" * 40))
    with pytest.raises(AssertionError, match="something else"):
        run("b" * 40, dict(prov, dataset_sha256="e" * 64))
    with pytest.raises(AssertionError, match="adapter file"):
        run("b" * 40, prov, extra=("adapter_model.safetensors",))


def test_the_awq_notebook_skips_the_merged_block():
    env = {"STACK": "vllm_awq"}
    exec(compile(_merged_block("vllm_awq"), "c3b", "exec"), env)
    assert env["MERGED_DIR"] is None


# ------------------------------------------------------------------------------------------------------------------ stage 2 runs ONCE
def _once_block(which):
    c3 = _cells(NAMES[which])[2]
    return c3[c3.index("# ---- CELL 3, last block (pre-filled"):]


class _Api(object):
    def __init__(self, files=None, boom=None):
        self.files, self.boom = files or [], boom

    def list_repo_files(self, repo):
        assert repo == "prospAprospA007/africa-giants-adapter-v17-smoke"
        if self.boom:
            raise self.boom
        return self.files


def _run_once(which, monkeypatch, api):
    import types
    mod = types.ModuleType("huggingface_hub")
    mod.HfApi = lambda token=None: api
    monkeypatch.setitem(sys.modules, "huggingface_hub", mod)
    stack = "vllm_merged" if which == "merged" else "vllm_awq"
    env = {"STACK": stack, "LABEL": "qwen17_v18", "TOKEN": "t"}
    exec(compile(_once_block(which), "c3c", "exec"), env)
    return env


@pytest.mark.parametrize("which,own,other", [("merged", "vllm_merged", "vllm_awq"), ("vllm_awq", "vllm_awq", "vllm_merged")])
def test_stage_2_refuses_when_a_report_of_THIS_LABEL_exists_on_either_stack_and_passes_when_none_does(which, own, other, monkeypatch, capsys):
    # 2026-12-19: the block looked only at the OTHER stack's label, so a second run on the SAME stack was not refused and the line it printed named a label this run never writes. Both stacks, this label, are now checked.
    with pytest.raises(AssertionError, match="STAGE 2 ALREADY RAN for the label qwen17_v18") as e:
        _run_once(which, monkeypatch, _Api(files=["reports/qwen17_v18_%s/20261215T010101Z/eval_report.json" % other]))
    assert "qwen17_v18_%s" % other in str(e.value)
    with pytest.raises(AssertionError, match="STAGE 2 ALREADY RAN for the label qwen17_v18") as e:                  # the run's OWN stack: refused now (it used to pass)
        _run_once(which, monkeypatch, _Api(files=["reports/qwen17_v18_%s/20261215T010101Z/eval_report.json" % own]))
    assert "this run is qwen17_v18_%s" % own in str(e.value)
    capsys.readouterr()
    _run_once(which, monkeypatch, _Api(files=["reports/smoke1/notebooks/x", "reports/qwen17_final_%s/20261210T085357Z/eval_report.json" % other, "reports/qwen17_final_%s/20261210T085357Z/eval_report.json" % own, "reports/qwen17_v19_%s/x" % own]))   # another LABEL's reports (either stack) are not this adapter's stage 2
    out = capsys.readouterr().out
    assert "qwen17_v18_%s" % own in out and "qwen17_v18_%s" % other in out, "the printed line must name the labels it checked, including this run's own"


def test_the_v19_notebook_refuses_when_its_own_label_qwen17_v19_vllm_awq_has_a_report(monkeypatch):
    """The founding specimen: the v19 run is label qwen17_v19 on vllm_awq; its report now exists, and the old block (which looked for qwen17_v19_vllm_merged) would have let a second run start."""
    import types
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v19_qwen17.ipynb"), encoding="utf-8"))
    c3 = "".join(nb["cells"][2]["source"])
    block = c3[c3.index("# ---- CELL 3, last block (pre-filled"):]
    block = block[:block.index("# ---- CELL 3, last block (v19 stage 2)")] if "# ---- CELL 3, last block (v19 stage 2)" in block else block
    mod = types.ModuleType("huggingface_hub")
    mod.HfApi = lambda token=None: _Api(files=["reports/qwen17_v19_vllm_awq/20261219T064144Z/eval_report.json"])
    monkeypatch.setitem(sys.modules, "huggingface_hub", mod)
    env = {"STACK": "vllm_awq", "LABEL": "qwen17_v19", "TOKEN": "t"}
    with pytest.raises(AssertionError, match="qwen17_v19_vllm_awq"):
        exec(compile(block, "c3c-v19", "exec"), env)
    mod.HfApi = lambda token=None: _Api(files=["reports/qwen17_v18_vllm_awq/20261215T034546Z/eval_report.json"])
    exec(compile(block, "c3c-v19", "exec"), {"STACK": "vllm_awq", "LABEL": "qwen17_v19", "TOKEN": "t"})          # the v18 report does not block a v19 run


def test_stage_2_once_check_that_cannot_run_is_a_refusal_not_a_pass(monkeypatch):
    with pytest.raises(SystemExit, match="COULD NOT RUN"):
        _run_once("merged", monkeypatch, _Api(boom=ConnectionError("offline")))


def test_the_preregistration_is_committed_and_names_both_routes_and_the_never_both_rule():
    note = io.open(os.path.join(REPO, "docs", "decisions", "2026-12-14_stage2_route_preregistration.md"), encoding="utf-8").read()
    for must in ("vllm_merged", "vllm_awq", "NEVER BOTH", "no choosing the better result", "53a13b42458f7a7b4ecdca7faef0d64d1831a237", "T1 / P1 / P2", "ONCE"):
        assert must in note, must


def test_the_generator_can_pin_a_merged_revision_and_refuses_a_malformed_one(tmp_path):
    import make_eval_notebook as ME
    good = "0123456789abcdef0123456789abcdef01234567"
    nb, path = ME.build_variant("merged", good, out_path=str(tmp_path / "m.ipynb"))
    ns = {}
    exec(compile("".join(nb["cells"][0]["source"]), "c1", "exec"), ns)
    assert ns["MERGED_REVISION"] == good
    with pytest.raises(AssertionError):
        ME.build_variant("merged", "abc123", out_path=str(tmp_path / "x.ipynb"))
    with pytest.raises(AssertionError):
        ME.build_variant("nope", "", out_path=str(tmp_path / "y.ipynb"))
