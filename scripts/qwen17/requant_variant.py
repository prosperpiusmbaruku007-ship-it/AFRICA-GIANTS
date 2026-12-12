# -*- coding: utf-8 -*-
"""One quantization VARIANT of the requant check 2 (founder, 2026-12-12), run INSIDE the llmc venv on one visible GPU. Config JSON (argv[1]):
  model_dir, variant ("awq" | "gptq" | "rtn"), scheme ("W4A16_ASYM" | "W4A16"), dtype ("bf16" | "fp16"), offload ("cpu" | "cuda"), calibration_json + num_samples + max_seq_length (not for rtn), save_dir (optional: save the compressed model there, with the tokenizer files).
Prints `VARIANT_TIMING variant=.. quantize_s=.. layers=..` when oneshot returns. The recipe of the pre-registered pipeline is untouched (`requant_quantize.build_recipe`): AWQ = [AWQModifier(), QuantizationModifier(ignore lm_head, W4A16_ASYM, Linear)]; GPTQ = GPTQModifier with the same scheme/ignore/targets; RTN = QuantizationModifier alone.
Importing this module does nothing (R40); torch and llmcompressor are imported inside run."""
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TOKENIZER_FILES = ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "generation_config.json", "special_tokens_map.json")


def build_recipe(variant, scheme="W4A16_ASYM"):
    import requant_quantize as RQ
    from llmcompressor.modifiers.quantization import QuantizationModifier
    q = dict(RQ.build_recipe_spec()["quantization"], scheme=scheme)
    if variant == "awq":
        awq, qm = RQ.load_modifiers()
        recipe = [awq(), qm(**q)]
        bad = RQ.verify_recipe(recipe, awq, qm) if scheme == "W4A16_ASYM" else []
        assert not bad, bad
        return recipe
    if variant == "gptq":
        from llmcompressor.modifiers.gptq import GPTQModifier
        return [GPTQModifier(**q)]
    if variant == "rtn":
        return [QuantizationModifier(**q)]
    raise ValueError("unknown variant %r" % variant)


def run(cfg, log=print):
    import torch
    assert torch.cuda.is_available(), "No accelerator: refused (a variant timed on the CPU says nothing about the GPU pipeline)"
    from transformers import AutoModelForCausalLM
    from llmcompressor import oneshot
    dt = {"bf16": torch.bfloat16, "fp16": torch.float16}[cfg["dtype"]]
    if cfg.get("load") == "path":
        # THE FULL 14B (plan step 3): a 29.6 GB model cannot be built in a 29 GB Kaggle RAM by `from_pretrained` here. llmcompressor's own loader from a PATH is the one the first check ran to layer 0 of the real model, so the path is passed through
        # and the dtype comes from the checkpoint (the step-3 merge writes float16 weights and says so in config.json): checked, never assumed.
        c = json.load(open(os.path.join(cfg["model_dir"], "config.json"), encoding="utf-8"))
        want = {"bf16": "bfloat16", "fp16": "float16"}[cfg["dtype"]]
        assert str(c.get("torch_dtype") or c.get("dtype")) == want, "the checkpoint says %s but the variant is %s: refused (merge with cast=%r)" % (c.get("torch_dtype") or c.get("dtype"), want, want)
        model, layers = cfg["model_dir"], int(c.get("num_hidden_layers", 0))
    else:
        model = AutoModelForCausalLM.from_pretrained(cfg["model_dir"], torch_dtype=dt)
        layers = int(getattr(model.config, "num_hidden_layers", 0))
    log("[variant] %s %s %s offload=%s torch %s cuda %s layers=%d" % (cfg["variant"], cfg["scheme"], cfg["dtype"], cfg["offload"], torch.__version__, torch.version.cuda, layers))
    kw = dict(model=model, recipe=build_recipe(cfg["variant"], cfg["scheme"]))
    if cfg["variant"] != "rtn":
        from datasets import Dataset
        texts = json.load(open(cfg["calibration_json"], encoding="utf-8"))
        n = int(cfg.get("num_samples", 256))
        assert len(texts) >= n
        kw.update(dataset=Dataset.from_dict({"text": texts[:n]}), text_column="text", num_calibration_samples=n, max_seq_length=int(cfg.get("max_seq_length", 2048)), pipeline="sequential",
                  sequential_offload_device=cfg["offload"], shuffle_calibration_samples=False)
    if cfg.get("save_dir"):
        kw.update(output_dir=cfg["save_dir"], save_compressed=True)
    t0 = time.time()
    oneshot(**kw)
    log("VARIANT_TIMING variant=%s quantize_s=%.1f layers=%d" % (cfg["variant"], time.time() - t0, layers))
    if cfg.get("save_dir"):
        for f in TOKENIZER_FILES:
            src = os.path.join(cfg["model_dir"], f)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(cfg["save_dir"], f))
    return True


if __name__ == "__main__":
    run(json.load(open(sys.argv[1], encoding="utf-8")))
