# -*- coding: utf-8 -*-
"""The merge + re-quantize experiment's notebook, pins, environment commands, output check and verdict rule (pre-registered 2026-12-10). Planted both ways (R26)."""
import hashlib
import io
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import llmc_env as LE            # noqa: E402
import requant_quantize as RQ    # noqa: E402
import requant_score as RS       # noqa: E402


def _nb():
    return json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb"), encoding="utf-8"))


def test_the_notebook_pins_match_the_files_and_carry_the_pre_registered_settings():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    # PLAN STEP 3 (2026-12-12): the notebook is now the v18 merge + re-quantize (the ckpt-1400 diagnostic and its calibration / retest pins are gone); its full shape is pinned in tests/test_v18_step3.py
    for rel in ("scripts/qwen17/requant_merge.py", "scripts/qwen17/requant_variant.py", "scripts/qwen17/requant_step3.py", "scripts/qwen17/requant_calibration.py"):
        h = hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
        assert h in src, "the notebook pins a stale %s: regenerate it" % rel
    for must in ('ADAPTER_REVISION = "53a13b42458f7a7b4ecdca7faef0d64d1831a237"','BASE_REVISION    = "40c069824f4251a91eefaf281ebe4c544efd3e18"', 'LLMC_VERSION     = "0.15.0"', "MIN_FREE_DISK_GB = 75", "MIN_RAM_GB       = 20"):
        assert must in src, must


def test_resources_are_checked_before_anything_is_downloaded():
    cells = ["".join(c["source"]) for c in _nb()["cells"]]
    first_download = min(i for i, c in enumerate(cells) if "snapshot_download" in c or "pip install" in c and "uv" in c or "preflight_and_install" in c)
    refuse = [i for i, c in enumerate(cells) if "RESOURCES REFUSED" in c]
    assert refuse and refuse[0] <= first_download
    c2 = cells[1]
    assert c2.index("RESOURCES REFUSED") < c2.index("preflight_and_install"), "the RAM/disk refusal must come before the environments are built"
    assert c2.index("RESOURCES REFUSED") < c2.index("git\", \"clone\"") if "git\", \"clone\"" in c2 else True


def test_the_env_commands_use_uv_and_dry_run_first_with_the_pinned_version():
    cmds = LE.build_commands("/v", "0.15.0", python_exe="py")
    names = [n for n, _ in cmds]
    flat = [" ".join(c) for _, c in cmds]
    assert not any("ensurepip" in f or "-m venv" in f for f in flat)
    assert names[2].startswith("pre-flight") and "--dry-run" in flat[2] and "--dry-run" not in flat[3]
    assert all("llmcompressor==0.15.0" in flat[i] for i in (2, 3))


def test_the_recipe_is_the_documented_one():
    s = RQ.build_recipe_spec()
    assert s["quantization"] == {"ignore": ["lm_head"], "scheme": "W4A16_ASYM", "targets": ["Linear"]} and s["pipeline"] == "sequential" and s["sequential_offload_device"] == "cpu"


def test_the_output_check_accepts_a_compressed_checkpoint_and_refuses_an_unquantized_or_oversized_one(tmp_path):
    ok = tmp_path / "ok"
    os.makedirs(ok)
    json.dump({"quantization_config": {"config_groups": {"group_0": {"weights": {"num_bits": 4}}}}}, open(ok / "config.json", "w"))
    open(ok / "model.safetensors", "wb").write(b"0" * 1000)
    assert RQ.check_output(str(ok))[0] is True
    bare = tmp_path / "bare"
    os.makedirs(bare)
    json.dump({"hidden_size": 1}, open(bare / "config.json", "w"))
    open(bare / "model.safetensors", "wb").write(b"0")
    assert RQ.check_output(str(bare))[0] is False, "an unquantized save must not look like success"
    assert RQ.check_output(str(tmp_path / "missing"))[0] is False
    big = tmp_path / "big"
    os.makedirs(big)
    json.dump({"quantization_config": {"config_groups": {"g": {"weights": {"num_bits": 4}}}}}, open(big / "config.json", "w"))
    open(big / "model.safetensors", "wb").write(b"0" * 100)
    assert RQ.check_output(str(big), max_gb=1e-9)[0] is False


def _frames(fixed, kept):
    rows = {}
    for i in range(62):
        rows["m%d" % i] = {"role": "miss", "src": "valid", "expected": "emergency", "awq": "none", "c": "emergency" if i < fixed else "none"}
    for i in range(20):
        rows["c%d" % i] = {"role": "control", "src": "valid", "expected": "emergency", "awq": "emergency", "c": "emergency" if i < kept else "none"}
    return {"rows": rows}


def _writers(n=142, kind="phrased"):
    return {"rows": {"w%d" % i: {"kind": kind, "reply": "x", "awq_reply": "y"} for i in range(n)}}


def test_the_verdict_rule_is_exactly_the_pre_registered_one():
    assert RS.verdict(_frames(28, 19), _writers(), 65)["verdict"] == "PASS"
    assert RS.verdict(_frames(27, 19), _writers(), 65)["verdict"] == "FAIL", "27 of 62 is below the bar of 28"
    assert RS.verdict(_frames(28, 18), _writers(), 65)["verdict"] == "FAIL", "18 of 20 controls is below the bar of 19"
    assert RS.verdict(_frames(40, 20), _writers(), 64)["verdict"] == "FAIL", "64 judge-correct writers is below the AWQ arm's 65 (no noise allowance)"
    assert RS.verdict(_frames(62, 20), _writers(), 142)["bars"] == {"misses_fixed>=28": True, "controls_kept>=19": True, "writer_correct>=65": True}


def test_a_missing_row_an_unparseable_reply_or_a_judge_that_did_not_run_is_cannot_evaluate_never_a_pass():
    assert RS.verdict(_frames(62, 20), _writers(), None)["verdict"] == "CANNOT EVALUATE"
    assert RS.verdict(_frames(62, 20), _writers(141), 142)["verdict"] == "CANNOT EVALUATE"
    assert RS.verdict(_frames(62, 20), _writers(kind="bad_shape"), 142)["verdict"] == "CANNOT EVALUATE"
    fr = _frames(62, 20)
    fr["rows"]["m0"]["c"] = "UNPARSEABLE"
    assert RS.verdict(fr, _writers(), 142)["verdict"] == "CANNOT EVALUATE"
    short = _frames(62, 20)
    del short["rows"]["c0"]
    assert RS.verdict(short, _writers(), 142)["verdict"] == "CANNOT EVALUATE"


def test_the_bars_in_the_scorer_match_the_pre_registration_note():
    note = io.open(os.path.join(REPO, "docs", "decisions", "2026-12-10_requant_preregistration.md"), encoding="utf-8").read()
    assert RS.BAR_MISSES_FIXED_MIN == 28 and RS.BAR_CONTROLS_KEPT_MIN == 19 and RS.BAR_WRITER_CORRECT_MIN == 65
    assert "at least 28 of the 62" in note and "at least 19 of the 20" in note and "at least 65" in note


def test_the_workers_set_no_environment_at_import():
    code = "import os, sys; sys.path.insert(0, %r); b = dict(os.environ); import requant_eval_worker, requant_quantize, requant_score, llmc_env; assert dict(os.environ) == b" % os.path.join(REPO, "scripts", "qwen17")
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


# requant1 (2026-12-12): the quantizer imported the DEPRECATED llmcompressor.modifiers.awq shim, which returned a nested recipe with an EMPTY QuantizationModifier. These stand-ins reproduce each shape on the CPU (R26: the check is
# shown to fire on the real failure and stay quiet on the right recipe).
def _stand_ins():
    class QuantizationModifier:
        def __init__(self, **kw):
            self.kw = kw

        def has_config(self):
            return bool(self.kw)

    class AWQModifier:
        pass
    AWQModifier.__module__ = "llmcompressor.modifiers.transform.awq.base"
    return AWQModifier, QuantizationModifier


def test_the_recipe_check_accepts_the_flat_pre_registered_recipe_and_fires_on_the_requant1_shapes():
    A, Q = _stand_ins()
    good = RQ.build_recipe(A, Q)
    assert RQ.verify_recipe(good, A, Q) == [] and len(good) == 2 and type(good[0]) is A and good[1].kw == RQ.build_recipe_spec()["quantization"]
    empty_q = [A(), Q()]                                                               # the shim's shape: a QuantizationModifier with no fields (has_config() False)
    assert any("has_config" in p for p in RQ.verify_recipe(empty_q, A, Q))
    nested = [[A(), Q(**RQ.build_recipe_spec()["quantization"])], Q()]                 # the recipe "became nested"
    assert RQ.verify_recipe(nested, A, Q)
    assert RQ.verify_recipe([A()], A, Q) and RQ.verify_recipe([A(), Q(a=1), Q(a=1)], A, Q)
    assert RQ.verify_recipe([Q(a=1), A()], A, Q)                                       # wrong order
    A.__module__ = "llmcompressor.modifiers.awq"                                       # the deprecated path
    assert any("transform" in p for p in RQ.verify_recipe(good, A, Q))


def test_the_quantizer_imports_the_transform_awq_and_the_notebook_runs_the_recipe_preflight_before_the_download():
    src = open(os.path.join(REPO, "scripts", "qwen17", "requant_quantize.py"), encoding="utf-8").read()
    code = [l for l in src.splitlines() if not l.lstrip().startswith("#")]
    assert RQ.AWQ_MODULE == "llmcompressor.modifiers.transform.awq"
    assert not any("llmcompressor.modifiers.awq" in l and "import" in l for l in code), "the deprecated shim import is back"
    nb = json.load(open(os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb"), encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"]]
    i_pre = next(i for i, c in enumerate(cells) if "--preflight-recipe" in c)
    i_dl = next(i for i, c in enumerate(cells) if "snapshot_download(BASE_MODEL" in c)
    assert i_pre < i_dl, "the recipe pre-flight must run before the base download"
    assert "RECIPE PRE-FLIGHT FAILED before any download" in cells[i_pre]
