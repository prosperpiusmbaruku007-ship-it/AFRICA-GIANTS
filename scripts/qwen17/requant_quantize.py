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


# requant1 (2026-12-12) died in 0.01 h with "QuantizationModifier requires that quantization fields be specified": `llmcompressor.modifiers.awq.AWQModifier` is, in 0.15.0, a DEPRECATED SHIM FUNCTION that returns
# [AWQTransformModifier(**awq_kwargs), QuantizationModifier(**quant_kwargs)]; called with no arguments it adds an EMPTY QuantizationModifier (has_config() is False), and the recipe became nested. The class lives in
# `llmcompressor.modifiers.transform.awq`. The recipe and the calibration are unchanged (pre-registered); only the import was wrong.
AWQ_MODULE = "llmcompressor.modifiers.transform.awq"


def load_modifiers():
    import importlib
    awq = importlib.import_module(AWQ_MODULE).AWQModifier
    from llmcompressor.modifiers.quantization import QuantizationModifier
    return awq, QuantizationModifier


def build_recipe(AWQModifier, QuantizationModifier):
    return [AWQModifier(), QuantizationModifier(**build_recipe_spec()["quantization"])]


def verify_recipe(recipe, AWQModifier, QuantizationModifier):
    """The recipe exactly as the pre-registration states it: a FLAT list of exactly two modifiers, the first the transform AWQModifier, the second a QuantizationModifier that actually carries a configuration.
    Returns a list of problems (empty = fine). Pure: the classes are passed in, so the check is tested on CPU with stand-ins and run for real inside the llmc venv (`--preflight-recipe`)."""
    bad = []
    if type(recipe) is not list or len(recipe) != 2:
        return ["the recipe is not a flat list of exactly 2 modifiers: %r" % (type(recipe).__name__ + ":" + str(len(recipe)) if hasattr(recipe, "__len__") else type(recipe).__name__)]
    if type(recipe[0]) is not AWQModifier:
        bad.append("the first modifier is a %s, not the transform AWQModifier" % type(recipe[0]).__name__)
    if not str(getattr(AWQModifier, "__module__", "")).startswith("llmcompressor.modifiers.transform"):
        bad.append("AWQModifier comes from %s, not llmcompressor.modifiers.transform" % getattr(AWQModifier, "__module__", "?"))
    q = recipe[1]
    if not isinstance(q, QuantizationModifier):
        bad.append("the second modifier is a %s, not a QuantizationModifier" % type(q).__name__)
    elif not (hasattr(q, "has_config") and q.has_config()):
        bad.append("the QuantizationModifier carries no quantization configuration (has_config() is False): the requant1 failure")
    return bad


def preflight_recipe():
    """Run INSIDE the llmc venv on the CPU, before any model download: import the modifiers exactly as run() does, build the recipe and verify it. Returns (ok, text)."""
    AWQ, QM = load_modifiers()
    recipe = build_recipe(AWQ, QM)
    bad = verify_recipe(recipe, AWQ, QM)
    return (not bad), ("recipe ok: [%s, %s], QuantizationModifier.has_config() True" % (type(recipe[0]).__name__, type(recipe[1]).__name__)) if not bad else "; ".join(bad)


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
    AWQModifier, QuantizationModifier = load_modifiers()
    if cfg.get("require_cuda", True):
        # requant2 (2026-12-12) may have compressed on the CPU for ~6.8 h ("No accelerator available!"). A quantizer that cannot see a GPU now REFUSES instead of crawling; the recipe and calibration are untouched.
        import torch
        log("[quantize] torch %s, built for CUDA %s, cuda available: %s, devices: %s" % (torch.__version__, torch.version.cuda, torch.cuda.is_available(), [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]))
        assert torch.cuda.is_available(), "No accelerator: torch %s (CUDA build %s) cannot see a GPU, so llmcompressor would compress on the CPU (hours): refused" % (torch.__version__, torch.version.cuda)
    texts = json.load(open(cfg["calibration_json"], encoding="utf-8"))
    assert isinstance(texts, list) and len(texts) == int(cfg.get("num_samples", 256)) and all(isinstance(t, str) and t for t in texts), "the calibration file is not the pinned 256 texts"
    spec = build_recipe_spec()
    recipe = build_recipe(AWQModifier, QuantizationModifier)
    bad = verify_recipe(recipe, AWQModifier, QuantizationModifier)
    assert not bad, "the recipe is not the pre-registered one: %s" % bad
    ds = Dataset.from_dict({"text": texts})
    log("[quantize] %d calibration texts, max_seq_length %s, merged model %s" % (len(texts), cfg.get("max_seq_length", 2048), cfg["merged_dir"]))
    oneshot(model=cfg["merged_dir"], dataset=ds, recipe=recipe, text_column="text", num_calibration_samples=len(texts), max_seq_length=int(cfg.get("max_seq_length", 2048)), pipeline=spec["pipeline"],
            sequential_offload_device=spec["sequential_offload_device"], shuffle_calibration_samples=False, save_compressed=True, output_dir=cfg["out_dir"])
    ok, why = check_output(cfg["out_dir"])
    log("[quantize] finished in %.0f s: %s" % (time.time() - t0, why))
    return ok, why


if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight-recipe"]:
        _ok, _why = preflight_recipe()
        print(_why)
        sys.exit(0 if _ok else 4)
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    ok, why = run(c)
    json.dump({"ok": ok, "why": why}, open(os.path.join(os.path.dirname(c["out_dir"].rstrip("/")) or ".", "quantize_result.json"), "w"))
    sys.exit(0 if ok else 3)
