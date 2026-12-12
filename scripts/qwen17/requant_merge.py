# -*- coding: utf-8 -*-
"""Merge a LoRA adapter into a bf16 base SHARD BY SHARD, on disk, without ever holding the whole 14B model in memory (the merge + re-quantize experiment, docs/decisions/2026-12-10_requant_preregistration.md).
Why not `peft.merge_and_unload`: it needs the whole bf16 model in RAM (about 29.6 GB) and Kaggle's RAM is about that; one 4 GB shard at a time does not. Equivalence with `peft.merge_and_unload` is a committed test on a tiny Qwen3 (tests/test_requant_merge.py).
The arithmetic is peft's: W' = W + (lora_alpha / r) * (B @ A), done in float32 and cast back to the shard's dtype. DoRA, rsLoRA and any non-linear-LoRA key are REFUSED, not guessed. EVERY adapter pair must be consumed (a merge that merged nothing is an inert control, R20).
Importing this module does nothing (R40); torch / safetensors are imported inside the functions."""
import json
import os
import shutil

PREFIX = "base_model.model."


def adapter_pairs(adapter_dir):
    """{base_weight_key: (A, B)} from adapter_model.safetensors, and the scale alpha / r. Refuses DoRA / rsLoRA / bias / modules_to_save."""
    from safetensors.torch import load_file
    cfg = json.load(open(os.path.join(adapter_dir, "adapter_config.json"), encoding="utf-8"))
    if cfg.get("use_dora") or cfg.get("use_rslora"):
        raise ValueError("DoRA / rsLoRA adapters are not merged by this tool (the scaling differs): refused")
    if cfg.get("modules_to_save") or cfg.get("bias", "none") not in ("none", None):
        raise ValueError("adapter carries modules_to_save or bias: refused (a merge that drops them would change the model silently)")
    r, alpha = cfg["r"], cfg["lora_alpha"]
    state = load_file(os.path.join(adapter_dir, "adapter_model.safetensors"))
    pairs, other = {}, []
    for k, v in state.items():
        if ".lora_A." in k or ".lora_B." in k:
            side = "A" if ".lora_A." in k else "B"
            base = k.replace(PREFIX, "", 1) if k.startswith(PREFIX) else k
            base = base.replace(".lora_A.weight", ".weight").replace(".lora_B.weight", ".weight")
            if ".lora_A." in base or ".lora_B." in base:
                raise ValueError("an adapter key with a named adapter slot (%s) is not handled: refused" % k)
            pairs.setdefault(base, {})[side] = v
        else:
            other.append(k)
    if other:
        raise ValueError("adapter keys that are not LoRA A/B (%s ...): refused" % other[:3])
    bad = [k for k, p in pairs.items() if set(p) != {"A", "B"}]
    if bad:
        raise ValueError("incomplete A/B pairs: %s" % bad[:3])
    return {k: (p["A"], p["B"]) for k, p in pairs.items()}, float(alpha) / float(r), cfg


def merge_tensor(w, a, b, scale):
    """W + scale * (B @ A), in float32, cast back to W's dtype. Shapes are checked: a transposed pair must fail loudly."""
    import torch
    if b.shape[0] != w.shape[0] or a.shape[1] != w.shape[1] or b.shape[1] != a.shape[0]:
        raise ValueError("LoRA shapes A %s B %s do not fit the weight %s" % (tuple(a.shape), tuple(b.shape), tuple(w.shape)))
    return (w.to(torch.float32) + scale * (b.to(torch.float32) @ a.to(torch.float32))).to(w.dtype)


def merge_sharded(base_dir, adapter_dir, out_dir, scale_override=None, delete_source=False, log=print, cast=None):
    """Reads every *.safetensors of base_dir, merges the adapter into the matching weights and writes the same shard names to out_dir (plus every non-weight file). Returns a report.
    delete_source=True removes each base shard after it is written (a Kaggle disk with room for one copy and a bit).
    cast="float16" (the v18 step-3 notebook, variant b / c of requant_check2: a T4 has no bf16): every floating tensor is written as float16 and the copied config.json says so, so the quantizer's own loader (the one the first check proved fits Kaggle's RAM)
    reads fp16 weights without an in-memory conversion. A value outside the fp16 range would become inf: it is COUNTED and returned (`cast_overflow`), never hidden."""
    from safetensors.torch import load_file, save_file
    pairs, scale, cfg = adapter_pairs(adapter_dir)
    if scale_override is not None:
        scale = scale_override
    os.makedirs(out_dir, exist_ok=True)
    used, merged, untouched = set(), 0, 0
    cast_dt, cast_overflow = None, []
    if cast:
        import torch
        cast_dt = {"float16": torch.float16, "bfloat16": torch.bfloat16}[cast]
    shards = sorted(f for f in os.listdir(base_dir) if f.endswith(".safetensors"))
    if not shards:
        raise ValueError("no *.safetensors in %s" % base_dir)
    for f in shards:
        tensors = load_file(os.path.join(base_dir, f))
        for k in list(tensors):
            if k in pairs:
                a, b = pairs[k]
                tensors[k] = merge_tensor(tensors[k], a, b, scale)
                used.add(k)
                merged += 1
            else:
                untouched += 1
        if cast_dt is not None:
            import torch
            for k in list(tensors):
                t = tensors[k]
                if t.is_floating_point() and t.dtype != cast_dt:
                    c = t.to(cast_dt)
                    if bool(torch.isfinite(t).all()) and not bool(torch.isfinite(c).all()):
                        cast_overflow.append(k)
                    tensors[k] = c
        save_file({k: v.contiguous() for k, v in tensors.items()}, os.path.join(out_dir, f), metadata={"format": "pt"})
        log("[merge] %s: %d tensors written" % (f, len(tensors)))
        del tensors
        if delete_source:
            os.remove(os.path.join(base_dir, f))
    unused = sorted(set(pairs) - used)
    if unused:
        raise ValueError("%d adapter pair(s) matched no base weight (first: %s): the merge would be silently partial" % (len(unused), unused[:3]))
    if merged == 0:
        raise ValueError("nothing was merged")
    for f in os.listdir(base_dir):                                                  # config, tokenizer, index json, generation config
        src = os.path.join(base_dir, f)
        if os.path.isfile(src) and not f.endswith(".safetensors"):
            shutil.copy(src, os.path.join(out_dir, f))
    if cast:
        cfgp = os.path.join(out_dir, "config.json")
        if os.path.exists(cfgp):
            c = json.load(open(cfgp, encoding="utf-8"))
            for key in ("torch_dtype", "dtype"):
                if key in c or key == "torch_dtype":
                    c[key] = cast
            json.dump(c, open(cfgp, "w", encoding="utf-8"), indent=2)
    return {"cast": cast, "cast_overflow": cast_overflow[:10], "cast_overflow_n": len(cast_overflow), "shards": len(shards), "merged_weights": merged, "untouched_weights": untouched, "adapter_pairs": len(pairs), "scale": scale, "r": cfg["r"], "lora_alpha": cfg["lora_alpha"]}
