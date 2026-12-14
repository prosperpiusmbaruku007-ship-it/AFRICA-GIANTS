# -*- coding: utf-8 -*-
"""Plan steps 2-4 of the founder's 2026-12-12 instruction, prepared on the CPU and RUN NOWHERE: the step-3 merge + re-quantize notebook (variant b, the pre-registered fallback to c, the per-layer inf / nan check), the stage-2 `vllm_merged` mode (no adapter, no LoRA),
and the v18 top-up notebook (approved sha only, checkpoint-1400 weights, fresh optimizer, the old-valid stop rule, paths that leave v17 intact). R26: every refusal is shown to fire and the clean case to pass."""
import glob
import hashlib
import io
import json
import os
import re
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import requant_step3 as S3  # noqa: E402


def _nb(name):
    return json.load(io.open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))


def _src(name):
    return "".join("".join(c["source"]) for c in _nb(name)["cells"])


def _cells(name):
    return ["".join(c["source"]) for c in _nb(name)["cells"]]


# ------------------------------------------------------------------------------------------------------------------------------------------------ step 3
def test_the_recorded_settings_are_exactly_what_requant_check2_measured():
    rep = json.load(io.open(glob.glob(os.path.join(REPO, "eval", "results", "runs", "requant_check2_*", "smoke_out", "requant_check2_report.json"))[0], encoding="utf-8"))
    for key, q in (("b", S3.QUANT_B), ("c", S3.QUANT_C)):
        v = rep["variants"][key]
        assert (v["variant"], v["dtype"], v["offload"]) == (q["variant"], q["dtype"], q["offload"]), key
        assert abs(v["layer_seconds"] - q["measured_layer_s"]) < 0.06 and abs(v["projected_full_40_layer_h"] - q["projected_h"]) < 0.006, key
    assert rep["decision"]["choice"] == "AWQ" and S3.ORDER == ("b", "c")
    q = S3.QUANT_B
    assert (q["scheme"], q["num_samples"], q["max_seq_length"], q["pipeline"], q["ignore"], q["targets"]) == ("W4A16_ASYM", 256, 2048, "sequential", ["lm_head"], ["Linear"])
    assert S3.MAX_IDLE_S == 25 * 60 and S3.MAX_PROJECTED_H == 3.5


def test_the_fallback_rule_runs_b_then_one_rerun_with_c_then_stops():
    assert S3.next_variant([]) == "b" and S3.verdict([]) == "RERUN b"
    assert S3.next_variant([("b", "ok")]) is None and S3.verdict([("b", "ok")]) == "DONE"
    for bad in ("overflow", "killed", "failed"):
        assert S3.next_variant([("b", bad)]) == "c" and S3.verdict([("b", bad)]) == "RERUN c"
        assert S3.next_variant([("b", bad), ("c", "ok")]) is None and S3.verdict([("b", bad), ("c", "ok")]) == "DONE"
        assert S3.next_variant([("b", bad), ("c", bad)]) is None and S3.verdict([("b", bad), ("c", bad)]) == "STOP", "a second failure stops: no third try"


def test_outcome_classifies_an_overflow_a_watchdog_kill_a_clean_exit_and_a_crash():
    assert S3.outcome("exited", 0, [], []) == "ok"
    assert S3.outcome("exited", 0, ["nonfinite"], []) == "overflow" and S3.outcome("exited", 0, [], [12]) == "overflow", "live OR post-save non-finite is an overflow"
    for why in ("stalled", "too_slow", "no_progress_markers", "watchdog"):
        assert S3.outcome(why, None, [], []) == "killed"
    assert S3.outcome("exited", 1, [], []) == "failed" and S3.outcome("exited", 0, ["oom"], []) == "failed"


def test_the_per_layer_finite_check_finds_a_planted_nan_in_one_layer_and_passes_a_clean_checkpoint(tmp_path):
    torch = pytest.importorskip("torch")
    from safetensors.torch import save_file
    good = {"model.embed_tokens.weight": torch.zeros(2, 2), "lm_head.weight": torch.zeros(2, 2)}
    for i in range(3):
        good["model.layers.%d.mlp.up_proj.weight_scale" % i] = torch.ones(2, 1)
        good["model.layers.%d.mlp.up_proj.weight_packed" % i] = torch.zeros(2, 2, dtype=torch.int32)
    d1 = tmp_path / "good"
    os.makedirs(d1)
    save_file(good, str(d1 / "model.safetensors"))
    r = S3.finite_report(str(d1))
    assert r["bad_layers"] == [] and r["layers_checked"] == 3
    bad = dict(good)
    bad["model.layers.1.mlp.up_proj.weight_scale"] = torch.tensor([[float("nan")], [1.0]])
    d2 = tmp_path / "bad"
    os.makedirs(d2)
    save_file(bad, str(d2 / "model.safetensors"))
    r2 = S3.finite_report(str(d2))
    assert r2["bad_layers"] == [1] and "model.layers.1.mlp.up_proj.weight_scale" in r2["bad_tensors"]


def test_the_step3_notebook_has_the_pre_registered_shape_and_drops_the_ckpt_1400_eval_cells():
    src = _src("requant_qwen17.ipynb")
    cells = _cells("requant_qwen17.ipynb")
    for must in ('ADAPTER_REVISION = "53a13b42458f7a7b4ecdca7faef0d64d1831a237"', 'ADAPTER_SUBDIR   = "adapter_v18"', 'VARIANT_ORDER    = ["c"]', "MAX_IDLE_MIN     = 25", "MAX_PROJECTED_H  = 3.5", 'MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"', "variant b = AWQ",
                 'cast="float16"', '"load": "path"', "RMEM.project_steps(PF_N", "S.finite_report(", "requant_provenance.json", "STOP (the one streaming-save attempt failed)", "upload_folder(", "RW.monitor("):
        assert must in src, must
    for gone in ("requant_eval_worker", "score_frames_c", "requant_score", "retest_set", "FRAME BARS", "UPLOAD_MODEL = True      # push the quantized model (about 10 GB) to a PRIVATE repo in ONE commit so a PASS"):
        assert gone not in src, "the ckpt-1400 diagnostic is dropped: " + gone
    i_pin = next(i for i, c in enumerate(cells) if "ADAPTER_REVISION must be the full 40-hex" in c)
    i_dl = next(i for i, c in enumerate(cells) if "snapshot_download(BASE_MODEL" in c)
    assert i_pin <= i_dl, "an unset adapter revision must be refused before the base download"
    assert cells[i_pin].index("ADAPTER_REVISION must be the full 40-hex") < cells[i_pin].index("preflight_and_install")
    assert "GPU PRE-FLIGHT FAILED in the" in src and "RECIPE PRE-FLIGHT FAILED" in src
    for rel in ("scripts/qwen17/requant_step3.py", "scripts/qwen17/requant_variant.py", "scripts/qwen17/requant_merge.py", "scripts/qwen17/requant_timing.py", "scripts/qwen17/requant_watch.py"):
        assert hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() in src, "stale pin: " + rel


def test_the_variant_script_refuses_a_checkpoint_whose_dtype_is_not_the_variants_and_passes_a_path_to_oneshot():
    code = io.open(os.path.join(REPO, "scripts", "qwen17", "requant_variant.py"), encoding="utf-8").read()
    assert 'cfg.get("load") == "path"' in code and "refused (merge with cast=" in code and "model, layers = cfg[" in code
    mcode = io.open(os.path.join(REPO, "scripts", "qwen17", "requant_merge.py"), encoding="utf-8").read()
    assert 'cast="float16"' in mcode and "cast_overflow" in mcode


def test_the_preregistration_note_exists_with_the_fallback_and_the_stop_rule_and_was_written_before_any_run():
    note = io.open(os.path.join(REPO, "docs", "decisions", "2026-12-12_requant_step3_preregistration.md"), encoding="utf-8").read()
    for must in ("variant **b**", "ONCE", "STOPS", "No third variant", "25 minutes", "3.5 h", "per-layer", "inf / nan", "requant_provenance.json"):
        assert must in note, must
    for d in glob.glob(os.path.join(REPO, "eval", "results", "runs", "requant_v18_*")):        # the note is dated 2026-12-12: every step-3 report must be stamped after it (the first run was 2026-12-14)
        assert os.path.basename(d).split("_")[-1] >= "20261212T000000Z", "a step-3 report older than the note: the note was not written first: " + d


# ------------------------------------------------------------------------------------------------------------------------------------------------ stage 2: vllm_merged
def test_the_stage2_notebook_has_a_merged_mode_with_no_adapter_and_no_lora_and_a_provenance_refusal():
    src = _src("eval_qwen17.ipynb")
    assert 'STACK in ("hf_nf4", "vllm_awq", "vllm_nf4", "vllm_merged")' in src and 'MERGED_REVISION  = ""' in src and "MERGED_REPO" in src
    assert "requant_provenance.json" in src and "the merged model was built from something else than the pins" in src and "NO adapter" in src
    for k in ("adapter_repo", "adapter_subdir", "adapter_revision", "dataset_sha256"):
        assert '"%s"' % k in src
    import eval_suites as SU
    import eval_worker as EW
    assert "vllm_merged" in SU.MODES and "vllm_merged" in EW.VLLM_MODES and SU.check_registry() == []
    code = io.open(os.path.join(REPO, "scripts", "qwen17", "eval_worker.py"), encoding="utf-8").read()
    block = code[code.index('if mode == "vllm_merged":'):code.index("from vllm.lora.request import LoRARequest\n        q = VLLM_MODES[mode]")]
    assert "enable_lora" not in block and "LoRARequest" not in block and "self.lora = None" in block and "dtype=\"float16\"" in block, "the merged stack must carry no LoRA"
    # the other stacks are unchanged
    assert "enable_lora=True" in code[code.index("from vllm.lora.request import LoRARequest\n        q = VLLM_MODES[mode]"):]
    # the rules, bars, suites and the 2-GPU split are untouched
    assert 'SUITES_GPU0 = ["valid_split", "safety_probe", "holdout_v1", "holdout_v2", "oos", "gate_routing_400", "gate400_a"]' in src and 'SUITES_GPU1 = ["conversation_v2", "conversation_v1", "gate400_b"]' in src
    assert "enable_thinking=False" in io.open(os.path.join(REPO, "chike", "prompting.py"), encoding="utf-8").read(), "the chat template call is unchanged (T1)"


def test_the_merged_cell_refuses_a_short_sha_a_missing_provenance_and_a_provenance_for_another_adapter():
    c3 = next(c for c in _cells("eval_qwen17.ipynb") if c.startswith("# CELL 3 "))
    cell = c3[c3.index("MERGED_DIR, MERGED_PROV = None, None"):]          # the merged-model block: the last block of cell 3
    ns = {}
    # execute ONLY the refusal logic with stand-ins: run the cell against a fake downloaded folder
    import tempfile
    tmp = tempfile.mkdtemp()
    cfgd = {"quantization_config": {"config_groups": {"g": {"weights": {"num_bits": 4}}}}}
    json.dump(cfgd, open(os.path.join(tmp, "config.json"), "w"))
    prov = {"adapter_repo": "r", "adapter_subdir": "s", "adapter_revision": "a" * 40, "dataset_sha256": "d" * 64, "variant": {"name": "b"}, "fallback_used": False}

    def run(rev, prov_obj, extra_files=()):
        for f in os.listdir(tmp):
            if f.startswith(("requant_prov", "adapter_")):
                os.remove(os.path.join(tmp, f))
        if prov_obj is not None:
            json.dump(prov_obj, open(os.path.join(tmp, "requant_provenance.json"), "w"))
        for f in extra_files:
            open(os.path.join(tmp, f), "w").write("x")
        env = {"STACK": "vllm_merged", "MERGED_REVISION": rev, "MERGED_REPO": "x/y", "WORK": tmp, "TOKEN": "t", "re": re, "os": os, "json": json, "ADAPTER_REPO": "r", "ADAPTER_SUBDIR": "s", "ADAPTER_REVISION": "a" * 40,
               "rec": {"dataset_sha256": "d" * 64}, "snapshot_download": lambda *a, **k: tmp}
        exec(compile(cell, "cell3b", "exec"), env)
        return env
    ok = run("b" * 40, prov)
    assert ok["MERGED_DIR"] == tmp and ok["MERGED_PROV"]["variant"]["name"] == "b"
    with pytest.raises(AssertionError, match="40-hex"):
        run("abc123", prov)
    with pytest.raises(AssertionError, match="requant_provenance.json"):
        run("b" * 40, None)
    with pytest.raises(AssertionError, match="something else"):
        run("b" * 40, dict(prov, adapter_revision="c" * 40))
    with pytest.raises(AssertionError, match="something else"):
        run("b" * 40, dict(prov, dataset_sha256="e" * 64))
    with pytest.raises(AssertionError, match="NO adapter|adapter file"):
        run("b" * 40, prov, extra_files=("adapter_config.json",))
    skipped = {"STACK": "vllm_awq"}
    exec(compile(cell, "cell3b", "exec"), skipped)
    assert skipped["MERGED_DIR"] is None, "the cell does nothing for the other stacks"


# ------------------------------------------------------------------------------------------------------------------------------------------------ step 2: the top-up
def test_the_topup_notebook_refuses_until_the_founder_approves_and_pins_the_settings():
    src = _src("topup_qwen17.ipynb")
    for must in ('MODE = "topup"', 'DATA_HINT = "qwen17-v18"', "LEARNING_RATE = 5e-5", "EPOCHS = 1", "STOP_EVAL_LOSS = 0.0866", 'INIT_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"', 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18/latest", "adapter_v18"',
                 "NOT APPROVED YET", "is not the founder-approved v18 dataset", "OLD_VALID_FIRST150_SHA256", "stop_marker_present()", "fetch_init_adapter()", '"init_adapter_dir": INIT_ADAPTER_DIR'):
        assert must in src, must
    m = re.search(r'APPROVED_DATASET_SHA256 = "([0-9a-f]*)"', src)
    assert m, "the approved sha line is missing"
    sample = json.load(io.open(os.path.join(REPO, "docs", "founder_sample_30_v18.json"), encoding="utf-8"))
    verdicts = [p.get("verdict") for p in sample.get("picks", [])]
    if not (verdicts and all(v == "approve" for v in verdicts)):
        assert m.group(1) == "", "no approval is recorded for the current v18 sample, so the notebook must carry NO approved sha (it refuses to run)"
    else:
        import make_topup_notebook as MT
        assert m.group(1) == MT.approved_v18_sha() != ""
    assert hashlib.sha256(io.open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8", newline="").read().replace("\r\n", "\n").encode("utf-8")).hexdigest() in src, "the embedded worker is stale"


def test_the_old_valid_slice_the_stop_rule_uses_is_the_v17_in_training_eval_slice_and_survives_in_v18():
    import make_topup_notebook as MT
    v17 = [json.loads(line)["id"] for line in io.open(os.path.join(REPO, "datasets", "qwen17", "valid.jsonl"), encoding="utf-8") if line.strip()]
    v18p = os.path.join(REPO, "datasets", "qwen17_v18", "valid.jsonl")
    v18 = [json.loads(line)["id"] for line in io.open(v18p, encoding="utf-8") if line.strip()]
    old18 = [i for i in v18 if i.startswith("q17_")]
    assert old18[:150] == v17[:150], "the first 150 old-valid rows of v18 are not the v17 valid split's first 150: the stop number 0.0866 would not be comparable"
    assert hashlib.sha256("\n".join(old18[:150]).encode("utf-8")).hexdigest() == MT.first150_old_valid_sha()
    assert re.search(r'OLD_VALID_FIRST150_SHA256 = "%s"' % MT.first150_old_valid_sha(), _src("topup_qwen17.ipynb"))


def test_the_worker_writes_a_topup_only_under_checkpoints_v18_and_adapter_v18_and_stops_on_the_rule():
    code = io.open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8").read()
    p = subprocess.run([sys.executable, "-I", "-c", ("import sys; sys.path.insert(0, %r); sys.argv=['x']; import importlib.util as u; s=u.spec_from_file_location('tw', %r); m=u.module_from_spec(s); s.loader.exec_module(m); "
                                                    "m.CFG.update({'mode': 'topup'}); "
                                                    "ok=[m.topup_path_guard(x) for x in ('checkpoints_v18/latest', 'adapter_v18')]; "
                                                    "bad=[]\n"
                                                    "for x in ('.', 'checkpoints/latest', 'adapter', 'checkpoints_v1/latest', ''):\n"
                                                    "    try:\n        m.topup_path_guard(x); bad.append(x)\n    except AssertionError:\n        pass\n"
                                                    "print('OK' if not bad and m.target_repo() == m.V17_REPO and m.is_topup() else 'BAD %%s' %% bad)") % (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts", "qwen17", "train_worker.py"))],
                       capture_output=True, text=True, timeout=300)
    if "ModuleNotFoundError" in p.stderr:
        pytest.skip("torch is not importable here: " + p.stderr[-200:])
    assert "OK" in p.stdout, p.stdout + p.stderr[-400:]
    for must in ('"stop_eval_loss"', "STOP RULE:", "def on_evaluate(", "stop_rule.json", "elif stopped:", "set_peft_model_state_dict", "assert not missing and not unexpected", 'startswith("q17_")'):
        assert must in code or must.strip('"') in code, must
    assert 'path_in_repo=".", commit_message=("qwen17 v18 top-up adapter"' not in code, "the top-up's final upload must never target the repo root"


def test_the_v17_training_notebook_is_unchanged_in_behaviour():
    code = io.open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8").read()
    assert 'dest = topup_path_guard(CFG.get("final_subdir") or TOPUP_FINAL) if is_topup() else "."' in code and 'path_in_repo="checkpoints/latest", delete_patterns=["checkpoints/latest/*"]' in code and 'dest = topup_path_guard(CFG.get("push_subdir") or TOPUP_PUSH)' in code
    src = _src("train_qwen17.ipynb")
    assert 'MODE = "smoke"' in src and "LEARNING_RATE = 1e-4" in src and "EPOCHS = 2" in src and "APPROVED_DATASET_SHA256" not in src


def test_the_topup_steps_doc_states_the_real_row_counts_of_the_dataset_the_notebook_trains_on():
    n_train = sum(1 for line in io.open(os.path.join(REPO, "datasets", "qwen17_v18", "train.jsonl"), encoding="utf-8") if line.strip())
    n_valid = sum(1 for line in io.open(os.path.join(REPO, "datasets", "qwen17_v18", "valid.jsonl"), encoding="utf-8") if line.strip())
    doc = io.open(os.path.join(REPO, "docs", "kaggle_topup_v18_steps_2026_12_12.md"), encoding="utf-8").read()
    assert "{:,} train / {:,} valid".format(n_train, n_valid) in doc, "the steps doc must state this dataset's row counts (a stale count is how 11,275 and 11,567 got confused)"
    assert "tokens per epoch" in doc and "7.2-8.2 h" in doc


def test_the_step3_notebook_is_pinned_to_the_recorded_candidate_and_its_dry_execution_passes_the_pin_and_refuses_an_unpinned_one():
    cand = json.load(io.open(os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json"), encoding="utf-8"))
    rec = {k: cand[k] for k in ("adapter_revision", "adapter_subdir")}
    assert re.fullmatch(r"[0-9a-f]{40}", rec["adapter_revision"]) and rec["adapter_subdir"] == "adapter_v18"
    g = cand["clean_slice_guard"]
    assert g["all_pass"] and all(v <= g["limit"] == 0.0695 for v in g["eval_loss"].values()) and sorted(g["eval_loss"]) == ["400", "600", "723"]       # the rule's premise: finished with no stop
    assert cand["dataset_sha256"].startswith("2928ea8c55b5") and cand["step_723_mirror_revision"] != rec["adapter_revision"]
    cells = _cells("requant_qwen17.ipynb")
    ns = {}
    exec(compile(cells[0], "cell1", "exec"), ns)                                           # cell 1 is plain settings: runs as is
    assert ns["ADAPTER_REVISION"] == rec["adapter_revision"] and ns["ADAPTER_SUBDIR"] == rec["adapter_subdir"] and ns["ADAPTER_REPO"] == cand["adapter_repo"]
    assert ns["STACK"] != "vllm_merged" and ns["MERGED_REVISION"] == ""                  # cell 3's shared stage-2 block is skipped here (it was undefined before 2026-12-14: a NameError on Kaggle)
    assert ns["MODEL_REPO"] == "prospAprospA007/africa-giants-v18-w4a16" and ns["VARIANT_ORDER"] == ["c"] and ns["MAX_IDLE_MIN"] == 25 and ns["MAX_PROJECTED_H"] == 3.5
    line = next(l for l in cells[1].splitlines() if l.startswith("assert re.fullmatch") and "ADAPTER_REVISION" in l)
    exec(line, {"re": re, "ADAPTER_REVISION": ns["ADAPTER_REVISION"]})                    # the notebook's own pin check passes on the pinned value
    for bad in ("", "main", ns["ADAPTER_REVISION"][:12], cand["step_723_mirror_revision"].upper()):
        with pytest.raises(AssertionError):
            exec(line, {"re": re, "ADAPTER_REVISION": bad})                                  # and fires on the unpinned forms (positive control)
    src = "".join(cells)
    assert "adapter_v18" in src and 'MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"' in src and 'dataset_sha' in src
    import make_requant_notebook as MR
    assert MR.candidate()["adapter_revision"] == rec["adapter_revision"]
