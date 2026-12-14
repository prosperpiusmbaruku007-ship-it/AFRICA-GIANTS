# -*- coding: utf-8 -*-
"""A SAVE THAT CAN NEVER HOLD TWO COPIES (founder, 2026-12-14b, after the first two step-3 runs died in the save: a 20 GB-shard `save_pretrained` in 32 GB of RAM, then a save pre-flight that projected 71.7 GB).
Two steps, in two processes, with the same result as llmcompressor's own compressed save:
 1. `stream_write(model, out_dir)` (inside the quantize process, after `oneshot` returned WITHOUT saving): walks the quantized model one decoder layer at a time, writes that layer's tensors (the GPTQ fake-quantised fp16 `weight` + `weight_scale` + `weight_zero_point`,
    the norms, and for the root modules the embedding / final norm / head) to ONE small safetensors shard, and DELETES that layer's tensors from the model before it moves on, so the process's resident memory falls as it goes. The quantization config is written FIRST, by
    llmcompressor's own `ModelCompressor.update_config`, with the status set to COMPRESSED exactly as `save_pretrained(save_compressed=True)` would.
 2. `convert(stream_dir, out_dir)` (a SEPARATE process): reads one shard, packs every quantized Linear with compressed-tensors' own `PackedQuantizationCompressor.compress` (the very function `compress_model` calls per module: weight_packed int32, weight_scale,
    packed weight_zero_point, weight_shape), writes the packed shard, frees it, deletes the input shard, and writes `model.safetensors.index.json`, `config.json` (the merged model's config + the quantization_config) and the tokenizer / generation files.
Importing this module does nothing (R40); torch / safetensors / compressed_tensors are imported inside the functions."""
import gc
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SIDE_FILES = ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "generation_config.json", "special_tokens_map.json", "chat_template.jinja", "added_tokens.json")
_LAYER = re.compile(r"^model\.layers\.(\d+)(?:\.|$)")


def shard_key(module_name):
    """One shard per decoder layer ('layer_007'); every other module with tensors (embedding, final norm, head) gets its own 'root_<name>' shard."""
    m = _LAYER.match(module_name)
    return "layer_%03d" % int(m.group(1)) if m else "root_" + re.sub(r"[^A-Za-z0-9]+", "_", module_name).strip("_")


def stream_name(key):
    return "stream-%s.safetensors" % key


def packed_name(stream_file):
    return "model-" + stream_file[len("stream-"):]


def _persistent_direct(module):
    """{tensor name: tensor} the module owns directly and a checkpoint would hold (parameters and persistent buffers; not None; not a non-persistent buffer such as the rotary inv_freq). Read with onloading DISABLED where compressed-tensors offloading exists, so a CPU-offloaded
    tensor is returned where it lives and is not copied to the GPU."""
    skip = getattr(module, "_non_persistent_buffers_set", set())
    out = {}
    for store in (module._parameters, module._buffers):
        for name in list(store.keys()):
            if name in skip:
                continue
            t = store[name]
            if t is None:
                continue
            out[name] = getattr(t, "data", t)
    return out


def _onloading_disabled():
    try:
        from compressed_tensors.offload import disable_onloading
        return disable_onloading()
    except Exception:
        import contextlib
        return contextlib.nullcontext()


def write_quant_config(model, out_dir, config_src):
    """config.json = the merged model's config + the quantization_config llmcompressor itself would write (status COMPRESSED, format inferred from the modules). Returns the quantization_config dict."""
    from compressed_tensors import ModelCompressor
    from compressed_tensors.quantization import QuantizationStatus
    os.makedirs(out_dir, exist_ok=True)
    shutil.copy(config_src, os.path.join(out_dir, "config.json"))
    comp = ModelCompressor.from_pretrained_model(model, quantization_format=None)
    assert comp is not None and comp.quantization_config is not None, "the model carries no quantization: nothing to write (oneshot did not quantize it)"
    comp.quantization_config.quantization_status = QuantizationStatus.COMPRESSED
    comp.update_config(out_dir)
    return json.load(open(os.path.join(out_dir, "config.json"), encoding="utf-8"))["quantization_config"]


def stream_write(model, out_dir, config_src, side_src=None, log=print, rss=lambda: None, free=True):
    """Write the quantized model layer by layer and free each layer. `config_src` = the merged model's config.json; `side_src` = the folder holding the tokenizer files to copy. Returns {shards, tensors, bytes, quantization_config_keys}.
    The quantization config is written BEFORE any tensor is freed (it reads the modules' schemes)."""
    import torch
    from safetensors.torch import save_file
    qc = write_quant_config(model, out_dir, config_src)
    groups, order = {}, []
    for name, mod in model.named_modules():
        with _onloading_disabled():
            names = list(_persistent_direct(mod).keys())
        if not names:
            continue
        k = shard_key(name)
        if k not in groups:
            groups[k] = []
            order.append(k)
        groups[k].append((name, mod))
    total_t, total_b, shards = 0, 0, []
    for k in order:
        tensors = {}
        with _onloading_disabled():
            for name, mod in groups[k]:
                for pn, t in _persistent_direct(mod).items():
                    key = "%s.%s" % (name, pn)
                    assert key not in tensors, "duplicate tensor name " + key
                    tensors[key] = t.detach() if (t.device.type == "cpu" and t.is_contiguous()) else t.detach().to("cpu").contiguous()
        fp = os.path.join(out_dir, stream_name(k))
        r0 = rss()
        save_file(tensors, fp, metadata={"format": "pt"})
        nb = sum(t.numel() * t.element_size() for t in tensors.values())
        n = len(tensors)
        names_by_mod = [(mod, [pn for pn in list(_persistent_direct(mod).keys())]) for _n, mod in groups[k]] if free else []
        del tensors
        if free:
            with _onloading_disabled():
                for mod, pns in names_by_mod:
                    for pn in pns:
                        try:
                            delattr(mod, pn)                       # leaves the module without this tensor: its storage is released (compressed-tensors' own replace_direct_state_dict deletes the same way)
                        except AttributeError:
                            pass
            del names_by_mod
            gc.collect()
        total_t += n
        total_b += nb
        shards.append({"file": os.path.basename(fp), "tensors": n, "bytes": nb, "rss_before_free_gb": r0, "rss_after_free_gb": rss()})
        log("[stream] %s: %d tensors, %.2f GB written | rss %s -> %s GB" % (os.path.basename(fp), n, nb / 1e9, r0, rss()))
    if free:
        try:
            torch.cuda.empty_cache()
        except Exception:
            pass
    src = side_src or os.path.dirname(config_src)
    for f in SIDE_FILES:
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(out_dir, f))
    manifest = {"shards": shards, "tensors": total_t, "bytes": total_b, "quantization_config_keys": sorted(qc.keys())}
    json.dump(manifest, open(os.path.join(out_dir, "requant_stream_manifest.json"), "w", encoding="utf-8"), indent=1)
    log("[stream] done: %d shards, %d tensors, %.2f GB" % (len(shards), total_t, total_b / 1e9))
    return manifest


# ------------------------------------------------------------------------------------------------------------------------------------------------ step 2: the packer
def scheme_from_config(qc):
    """The ONE weight scheme of the quantization_config (W4A16_ASYM Linear group). More than one config group is refused: this packer does not guess which module takes which."""
    from compressed_tensors.quantization import QuantizationScheme
    groups = qc["config_groups"]
    assert len(groups) == 1, "expected ONE quantization config group, found %s: refused" % list(groups)
    scheme = QuantizationScheme.model_validate(list(groups.values())[0])
    assert scheme.weights is not None and scheme.weights.num_bits == 4, "not a 4-bit weight scheme: refused"
    return scheme


def pack_shard(tensors, scheme, compress, to_device=None):
    """tensors = a shard's {full tensor name: tensor}; returns {name: tensor} with every module that has a `.weight_scale` replaced by its packed state (compress(local state dict, scheme)); everything else passes through unchanged."""
    by_mod = {}
    for k, t in tensors.items():
        mod, _, leaf = k.rpartition(".")
        by_mod.setdefault(mod, {})[leaf] = t
    out = {}
    for mod, sd in by_mod.items():
        if "weight_scale" in sd:
            local = {n: (t.to(to_device) if to_device else t) for n, t in sd.items()}
            res = compress(local, scheme)
            for n, t in res.items():
                out["%s.%s" % (mod, n)] = t.detach().to("cpu").contiguous()
        else:
            for n, t in sd.items():
                out["%s.%s" % (mod, n)] = t
    return out


def convert(stream_dir, out_dir, merged_dir=None, delete_input=True, log=print, rss=lambda: None, compress=None, device=None):
    """Pack every stream shard, one at a time (load, pack, write, free, delete the input). Returns the manifest."""
    from safetensors.torch import load_file, save_file
    if compress is None:
        from compressed_tensors.compressors.pack_quantized.base import PackedQuantizationCompressor
        compress = PackedQuantizationCompressor.compress
    if device is None:
        try:
            import torch
            device = "cuda" if torch.cuda.is_available() else None
        except Exception:
            device = None
    cfg = json.load(open(os.path.join(stream_dir, "config.json"), encoding="utf-8"))
    scheme = scheme_from_config(cfg["quantization_config"])
    os.makedirs(out_dir, exist_ok=True)
    files = sorted(f for f in os.listdir(stream_dir) if f.startswith("stream-") and f.endswith(".safetensors"))
    assert files, "no stream shards in " + stream_dir
    weight_map, total, packed_mods, shards = {}, 0, 0, []
    for f in files:
        t0 = time.time()
        tensors = load_file(os.path.join(stream_dir, f))
        packed_mods += len({k.rpartition(".")[0] for k in tensors if k.endswith(".weight_scale")})
        out = pack_shard(tensors, scheme, compress, device)
        del tensors
        name = packed_name(f)
        save_file(out, os.path.join(out_dir, name), metadata={"format": "pt"})
        for k, v in out.items():
            weight_map[k] = name
            total += v.numel() * v.element_size()
        n = len(out)
        v = k = None                                   # drop the loop's last reference: the shard file is memory-mapped, and a live view keeps it open (Windows cannot delete it)
        del out
        gc.collect()
        if delete_input:
            os.remove(os.path.join(stream_dir, f))
        shards.append({"file": name, "tensors": n, "seconds": round(time.time() - t0, 1), "rss_gb": rss()})
        log("[pack] %s -> %s (%d tensors, %.1f s) | rss %s GB" % (f, name, n, time.time() - t0, rss()))
    json.dump({"metadata": {"total_size": total}, "weight_map": weight_map}, open(os.path.join(out_dir, "model.safetensors.index.json"), "w", encoding="utf-8"), indent=1)
    shutil.copy(os.path.join(stream_dir, "config.json"), os.path.join(out_dir, "config.json"))
    for f in SIDE_FILES:
        for d in (stream_dir, merged_dir):
            if d and os.path.exists(os.path.join(d, f)):
                shutil.copy(os.path.join(d, f), os.path.join(out_dir, f))
                break
    man = {"shards": shards, "packed_modules": packed_mods, "tensors": len(weight_map), "bytes": total}
    json.dump(man, open(os.path.join(out_dir, "requant_pack_manifest.json"), "w", encoding="utf-8"), indent=1)
    log("[pack] done: %d shards, %d packed Linear modules, %.2f GB" % (len(shards), packed_mods, total / 1e9))
    return man


def main(argv):
    """python requant_stream.py convert <cfg.json>    cfg: stream_dir, out_dir, merged_dir, delete_input"""
    if argv[:1] != ["convert"] or len(argv) < 2:
        print(__doc__)
        return 2
    import requant_mem as RM
    cfg = json.load(open(argv[1], encoding="utf-8"))
    ph = RM.Phases(printer=lambda m: print(m, flush=True)).start()
    ph.begin("pack")
    man = convert(cfg["stream_dir"], cfg["out_dir"], cfg.get("merged_dir"), cfg.get("delete_input", True), log=lambda m: print(m, flush=True), rss=lambda: RM.tree_rss_gb(os.getpid()))
    ph.end()
    ph.stop()
    print("PACK_OK packed_modules=%d" % man["packed_modules"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
