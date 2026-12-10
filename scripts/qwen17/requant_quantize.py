# -*- coding: utf-8 -*-
"""AWQ W4A16 quantization of the MERGED bf16 checkpoint with LLM Compressor 0.15.0 (pre-registered: docs/decisions/2026-12-10_requant_preregistration.md). Runs INSIDE the llmc venv, one GPU.
Config JSON (argv[1]): merged_dir, out_dir, calibration_json (a JSON list of 256 pre-rendered training-distribution texts), num_samples, max_seq_length.
Recipe (the documented 0.15.0 form: AWQModifier is a transform and needs a QuantizationMixin modifier beside it): [AWQModifier(), QuantizationModifier(ignore=["lm_head"], scheme="W4A16_ASYM", targets=["Linear"])], pipeline "sequential", activations offloaded to CPU.
ONE calibration is run; there is no second try at a better-looking result. `build_recipe_spec` and `check_output` are pure and tested on CPU; the llmcompressor import lives inside `run` (R40)."""
import json
import os
import sys
import time

RECIPE_SPEC = {"awq": {}, "quantization": {"ignore": ["lm_head"], "scheme": "W4A16_ASYM", "targets": ["Linear"]}, "pipeline": "sequential", "sequential_offload_device": "cpu"}


def build_recipe_spec():
    return json.loads(json.dumps(RECIPE_SPEC))


def check_output(out_dir, max_gb=14.0):
    """The checkpoint a vLLM load can start from: weights present, a quantization_config naming 4-bit weights, a plausible size. Returns (ok, why)."""
    if not os.path.isdir(out_dir):
        return False, "no output directory"
    files = os.listdir(out_dir)
    sts = [f for f in files if f.endswith(".safetensors")]
    if not sts or "config.json" not in files:
        return False, "no safetensors or no config.json in %s" % out_dir
    cfg = json.load(open(os.path.join(out_dir, "config.json"), encoding="utf-8"))
    q = cfg.get("quantization_config") or {}
    if not q:
        return False, "config.json has no quantization_config: the model was saved unquantized"
    if "4" not in json.dumps(q.get("config_groups", q)):
        return False, "quantization_config does not mention 4-bit weights: %s" % json.dumps(q)[:200]
    gb = sum(os.path.getsize(os.path.join(out_dir, f)) for f in sts) / 1e9
    if gb > max_gb:
        return False, "the quantized weights are %.1f GB (> %.1f): they were not compressed" % (gb, max_gb)
    return True, "ok: %d shards, %.1f GB" % (len(sts), gb)


def run(cfg, log=print):
    t0 = time.time()
    from datasets import Dataset
    from llmcompressor import oneshot
    from llmcompressor.modifiers.awq import AWQModifier
    from llmcompressor.modifiers.quantization import QuantizationModifier
    texts = json.load(open(cfg["calibration_json"], encoding="utf-8"))
    assert isinstance(texts, list) and len(texts) == int(cfg.get("num_samples", 256)) and all(isinstance(t, str) and t for t in texts), "the calibration file is not the pinned 256 texts"
    spec = build_recipe_spec()
    recipe = [AWQModifier(), QuantizationModifier(**spec["quantization"])]
    ds = Dataset.from_dict({"text": texts})
    log("[quantize] %d calibration texts, max_seq_length %s, merged model %s" % (len(texts), cfg.get("max_seq_length", 2048), cfg["merged_dir"]))
    oneshot(model=cfg["merged_dir"], dataset=ds, recipe=recipe, text_column="text", num_calibration_samples=len(texts), max_seq_length=int(cfg.get("max_seq_length", 2048)), pipeline=spec["pipeline"],
            sequential_offload_device=spec["sequential_offload_device"], shuffle_calibration_samples=False, save_compressed=True, output_dir=cfg["out_dir"])
    ok, why = check_output(cfg["out_dir"])
    log("[quantize] finished in %.0f s: %s" % (time.time() - t0, why))
    return ok, why


if __name__ == "__main__":
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    ok, why = run(c)
    json.dump({"ok": ok, "why": why}, open(os.path.join(os.path.dirname(c["out_dir"].rstrip("/")) or ".", "quantize_result.json"), "w"))
    sys.exit(0 if ok else 3)
