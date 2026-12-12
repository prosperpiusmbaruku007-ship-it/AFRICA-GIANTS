# -*- coding: utf-8 -*-
"""The second requant check (founder, 2026-12-12): the timing readers (on REAL lines of the first check's log), the pre-registered DECISION RULE planted both ways, the 2-layer slice, the variant recipes and the notebook. R26: every limb fires and stays quiet."""
import hashlib
import io
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import requant_slice as RS     # noqa: E402
import requant_timing as RT    # noqa: E402

# the last two grid-search lines of reports/requant_check/20261212T094143Z (the first check), block characters included
REAL = ("Grid search for model.layers.0.input_layernorm: 100%|██████████| 20/20 [02:48<00:00,  8.55s/it, best_error=7.139e-06]\x1b[A\n"
        "Grid search for model.layers.0.post_attention_layernorm:  55%|█████▌    | 11/20 [05:54<04:50, 32.25s/it, best_error=9.806e-06]\x1b[A\n")


def test_the_grid_search_lines_of_the_real_log_are_read():
    g = RT.parse_grid(REAL)
    assert [m["name"] for m in g] == ["model.layers.0.input_layernorm", "model.layers.0.post_attention_layernorm"]
    assert g[0]["n"] == g[0]["total"] == 20 and g[0]["elapsed_s"] == 168 and g[0]["s_per_it"] == 8.55
    assert g[1]["n"] == 11 and g[1]["s_per_it"] == 32.25
    assert RT.parse_grid("(2/41): Calibrating: 10%|x| 25/256 [00:04<00:33,  6.80it/s]") == [], "a calibration bar is not a grid search"
    fast = RT.parse_grid("Grid search for model.layers.0.input_layernorm:  10%|x| 2/20 [00:01<00:09,  1.90it/s, best_error=1e-05]")
    assert abs(fast[0]["s_per_it"] - 1 / 1.9) < 1e-6, "tqdm prints it/s once an iteration is faster than a second"


def test_the_layer_projection_prices_completed_in_progress_and_unseen_mappings_and_is_labelled_a_projection():
    p = RT.project_awq_layer(REAL)
    assert p["completed"] == 1 and p["in_progress"] == 1 and p["unseen"] == 1
    assert p["seconds"] == 168 + 32.25 * 20 + 32.25 * 20, "completed at its real time, the live one at s/it x 20, the unseen one at the dearest seen"
    assert "projection" in p["method"]
    assert abs(RT.project_h(p["seconds"]) - p["seconds"] * 40 / 3600) < 1e-9 and 15 < RT.project_h(p["seconds"]) < 17, "the first check's log projects about 16 h: not feasible"
    assert RT.project_awq_layer("no grid lines here") is None and RT.project_h(None) is None
    assert RT.project_awq_layer(REAL.replace("layers.0.", "layers.1."), layer=0) is None, "only the asked layer counts"


def test_nonfinite_and_oom_are_flagged_and_a_clean_log_is_not():
    assert RT.flags("Grid search for x: 3/20 [00:10<00:50, 3.0s/it, best_error=nan]") == ["nonfinite"]
    assert RT.flags("torch.OutOfMemoryError: CUDA out of memory") == ["oom"]
    assert RT.flags(REAL) == []


def _p(a=None, b=None, c=None, d=None, fa=(), fb=(), fc=(), fd=()):
    return {"a": {"h": a, "flags": list(fa)}, "b": {"h": b, "flags": list(fb)}, "c": {"h": c, "flags": list(fc)}, "d": {"h": d, "flags": list(fd)}}


def test_the_pre_registered_decision_rule_in_all_its_branches():
    assert RT.decide(_p(a=16.2, b=2.9, c=1.0, d=0.2))[0] == "AWQ", "an AWQ variant at 2.9 h wins even though the baseline is 16 h"
    assert RT.decide(_p(a=16.2, b=3.01, c=2.0, d=0.2))[0] == "GPTQ", "AWQ best 3.01 h is over; GPTQ at 2.0 h is chosen"
    assert RT.decide(_p(a=16.2, b=9.0, c=3.5, d=0.2))[0] == "RTN"
    assert RT.decide(_p(a=16.2, b=3.0))[0] == "AWQ", "exactly 3 h is within the rule"
    assert RT.decide(_p(a=16.2, b=2.0, fb=["nonfinite"], c=2.5))[0] == "GPTQ", "an fp16 AWQ that overflowed is not eligible"
    assert RT.decide(_p(a=None, b=None, c=2.5, fc=["oom"]))[0] == "RTN", "an out-of-memory GPTQ is not eligible"
    assert RT.decide(_p())[0] == "RTN" and "RTN" in RT.decide(_p())[1]


def test_the_slice_takes_only_the_shards_with_layers_0_and_1_and_trims_the_config():
    wm = {"model.embed_tokens.weight": "s1", "model.layers.0.self_attn.q_proj.weight": "s1", "model.layers.1.mlp.up_proj.weight": "s2", "model.layers.2.mlp.up_proj.weight": "s3", "model.layers.39.mlp.up_proj.weight": "s8", "model.norm.weight": "s8", "lm_head.weight": "s8"}
    assert RS.needed_shards(wm) == ["s1", "s2", "s8"]
    assert RS.wanted("model.layers.1.input_layernorm.weight") and not RS.wanted("model.layers.2.input_layernorm.weight") and not RS.wanted("model.layers.10.x"), "layer 10 is not layer 1"
    c = RS.slim_config({"num_hidden_layers": 40, "layer_types": ["full_attention"] * 40, "max_window_layers": 40, "hidden_size": 5120})
    assert c["num_hidden_layers"] == 2 and len(c["layer_types"]) == 2 and c["max_window_layers"] == 2 and c["hidden_size"] == 5120


def test_the_slice_really_writes_a_two_layer_checkpoint(tmp_path):
    import torch
    from safetensors.torch import save_file
    base = tmp_path / "base"
    os.makedirs(base)
    t = {"model.embed_tokens.weight": torch.zeros(4, 4), "model.norm.weight": torch.zeros(4), "lm_head.weight": torch.zeros(4, 4)}
    for i in range(3):
        t["model.layers.%d.mlp.up_proj.weight" % i] = torch.full((2, 2), float(i))
    save_file(t, str(base / "model-00001-of-00001.safetensors"))
    json.dump({"weight_map": {k: "model-00001-of-00001.safetensors" for k in t}}, open(base / "model.safetensors.index.json", "w"))
    json.dump({"num_hidden_layers": 3, "layer_types": ["a", "b", "c"]}, open(base / "config.json", "w"))
    r = RS.make(str(base), str(tmp_path / "out"), 2, log=lambda *a: None)
    from safetensors import safe_open
    with safe_open(str(tmp_path / "out" / "model.safetensors"), framework="pt") as f:
        keys = set(f.keys())
    assert "model.layers.1.mlp.up_proj.weight" in keys and "model.layers.2.mlp.up_proj.weight" not in keys and r["layers"] == 2
    assert json.load(open(tmp_path / "out" / "config.json"))["num_hidden_layers"] == 2


def test_the_kernel_line_reader_finds_the_chosen_kernel_and_a_missing_one():
    assert RT.kernel_lines("INFO 12-12 Using MarlinLinearKernel for CompressedTensorsWNA16\nINFO other\n") == ["INFO 12-12 Using MarlinLinearKernel for CompressedTensorsWNA16"]
    assert RT.kernel_lines("ValueError: Failed to find a kernel that can implement the WNA16 linear layer") != []
    assert RT.kernel_lines("INFO loading weights\n") == []


def test_the_variant_recipes_are_the_pre_registered_ones_and_the_script_refuses_to_run_without_a_gpu():
    src = io.open(os.path.join(REPO, "scripts", "qwen17", "requant_variant.py"), encoding="utf-8").read()
    assert "GPTQModifier" in src and "QuantizationModifier" in src and "RQ.verify_recipe" in src and "No accelerator" in src and 'cfg["variant"] != "rtn"' in src
    code = "import os, sys; sys.path.insert(0, %r); b = dict(os.environ); import requant_variant, requant_slice, requant_timing; assert dict(os.environ) == b" % os.path.join(REPO, "scripts", "qwen17")
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_the_notebook_has_the_pre_registered_shape_and_its_pins_are_current():
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "requant_check2_qwen17.ipynb"), encoding="utf-8"))
    src = "".join("".join(c["source"]) for c in nb["cells"])
    # requant_variant.py and requant_merge.py gained backwards-compatible options AFTER this check ran (load=path, cast=); the notebook is a frozen record of the run
    for rel in ("scripts/qwen17/requant_timing.py", "scripts/qwen17/requant_slice.py", "scripts/qwen17/requant_watch.py", "scripts/qwen17/requant_quantize.py"):
        assert hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() in src, "stale pin: " + rel
    for must in ("BUDGET_MIN       = 30", 'TINY_MODEL       = "Qwen/Qwen3-0.6B"', "pip\", \"uninstall\", \"-y\", \"torchao\"", "RT.decide(proj)", "RW.Watchdog(BUDGET_MIN * 60", "RU.upload_run(WORK, LABEL, TOKEN)",
                 "KERNEL LINES", "2-layer slice of Qwen3-14B", "requant_slice.py\", \"make\"", "CAPS_MIN"):
        assert must in src or must.replace('\\"', '"') in src, must
    for k in ("2a_awq_bf16_cpu", "2b_awq_fp16_cuda", "2c_gptq_fp16_cuda", "2d_rtn", "1_tiny_vllm_t4"):
        assert k in src
    pre = io.open(os.path.join(REPO, "docs", "decisions", "2026-12-12_requant_check2_preregistration.md"), encoding="utf-8").read().replace("*", "")
    assert "AWQ if its best" in pre and "<= 3 h" in pre and "GPTQ" in pre and "RTN" in pre and "final" in pre.lower()
