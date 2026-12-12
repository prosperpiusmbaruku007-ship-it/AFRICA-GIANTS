# -*- coding: utf-8 -*-
"""A 2-LAYER SLICE of the real Qwen3-14B for the requant check 2 (founder, 2026-12-12): the same hidden size and the REAL weights of layers 0-1 (embedding, final norm and lm_head too), num_hidden_layers = 2, so one decoder layer can be timed
without downloading and loading all 29.5 GB. `needed_shards` and `slim_config` are pure and tested; `make` reads only the shards that hold the needed tensors. Importing this module does nothing (R40)."""
import json
import os
import re
import shutil
import sys

KEEP_ROOT = ("model.embed_tokens.weight", "model.norm.weight", "lm_head.weight")
COPY = ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "generation_config.json")


def wanted(key, n_layers=2):
    if key in KEEP_ROOT:
        return True
    m = re.match(r"model\.layers\.(\d+)\.", key)
    return bool(m) and int(m.group(1)) < n_layers


def needed_shards(weight_map, n_layers=2):
    """Sorted shard file names that hold at least one wanted tensor."""
    return sorted({f for k, f in weight_map.items() if wanted(k, n_layers)})


def slim_config(cfg, n_layers=2):
    c = dict(cfg)
    c["num_hidden_layers"] = n_layers
    if isinstance(c.get("layer_types"), list):
        c["layer_types"] = c["layer_types"][:n_layers]
    if isinstance(c.get("max_window_layers"), int):
        c["max_window_layers"] = min(c["max_window_layers"], n_layers)
    return c


def make(base_dir, out_dir, n_layers=2, log=print):
    from safetensors import safe_open
    from safetensors.torch import save_file
    idx = json.load(open(os.path.join(base_dir, "model.safetensors.index.json"), encoding="utf-8"))
    wm = idx["weight_map"]
    os.makedirs(out_dir, exist_ok=True)
    tensors = {}
    for shard in needed_shards(wm, n_layers):
        with safe_open(os.path.join(base_dir, shard), framework="pt") as f:
            for k in f.keys():
                if wanted(k, n_layers):
                    tensors[k] = f.get_tensor(k)
        log("[slice] read %s (%d wanted tensors so far)" % (shard, len(tensors)))
    layer_keys = [k for k in tensors if k.startswith("model.layers.")]
    assert len(layer_keys) > 0 and all(("model.layers.%d." % i) in " ".join(layer_keys) for i in range(n_layers)), "the slice has no tensors for some layer"
    for k in KEEP_ROOT:
        assert k in tensors, "missing " + k
    save_file({k: v.contiguous() for k, v in tensors.items()}, os.path.join(out_dir, "model.safetensors"), metadata={"format": "pt"})
    cfg = json.load(open(os.path.join(base_dir, "config.json"), encoding="utf-8"))
    json.dump(slim_config(cfg, n_layers), open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8"), indent=1)
    for f in COPY:
        if os.path.exists(os.path.join(base_dir, f)):
            shutil.copy(os.path.join(base_dir, f), os.path.join(out_dir, f))
    return {"tensors": len(tensors), "layers": n_layers, "bytes": os.path.getsize(os.path.join(out_dir, "model.safetensors"))}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["needed"]:
        print(json.dumps(needed_shards(json.load(open(a[1], encoding="utf-8"))["weight_map"])))
    elif a[:1] == ["make"]:
        print(make(a[1], a[2]))
    else:
        print(__doc__)
        sys.exit(2)
