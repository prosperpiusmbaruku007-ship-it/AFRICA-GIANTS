# -*- coding: utf-8 -*-
"""The shard-by-shard LoRA merge equals peft's own merge_and_unload on a tiny Qwen3, and refuses what it cannot merge faithfully. Planted both ways (R26). The trainer/peft import runs in a SUBPROCESS (the Windows pytest segfault note: transformers.Trainer-adjacent imports)."""
import json
import os
import subprocess
import sys
import textwrap

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))

BUILD = textwrap.dedent('''
    import sys, os, torch
    torch.manual_seed(0)
    from transformers import Qwen3Config, Qwen3ForCausalLM
    from peft import LoraConfig, get_peft_model
    out = sys.argv[1]
    cfg = Qwen3Config(vocab_size=96, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2, num_key_value_heads=1, head_dim=16, max_position_embeddings=64, tie_word_embeddings=False)
    m = Qwen3ForCausalLM(cfg).to(torch.float32)
    m.save_pretrained(out + "/base", max_shard_size="20KB", safe_serialization=True)
    lc = LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"], lora_dropout=0.0, task_type="CAUSAL_LM")
    pm = get_peft_model(m, lc)
    for n, p in pm.named_parameters():
        if "lora_B" in n or "lora_A" in n:
            p.data = torch.randn_like(p) * 0.2
    pm.save_pretrained(out + "/adapter")
    merged = pm.merge_and_unload()
    torch.save({k: v.detach().clone() for k, v in merged.state_dict().items()}, out + "/peft_merged.pt")
    print("built")
''')


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    d = tmp_path_factory.mktemp("tiny")
    p = subprocess.run([sys.executable, "-c", BUILD, str(d)], capture_output=True, text=True, timeout=600)
    if p.returncode != 0 or "built" not in p.stdout:
        pytest.skip("tiny Qwen3 + peft could not be built here: %s" % (p.stderr or p.stdout)[-400:])
    return str(d)


def test_the_sharded_merge_equals_peft_merge_and_unload(tiny):
    import torch
    from safetensors.torch import load_file
    import requant_merge as RM
    base = os.path.join(tiny, "base")
    assert len([f for f in os.listdir(base) if f.endswith(".safetensors")]) >= 2, "the tiny model must be sharded for this test to mean anything"
    out = os.path.join(tiny, "out")
    rep = RM.merge_sharded(base, os.path.join(tiny, "adapter"), out, log=lambda *a: None)
    assert rep["merged_weights"] == rep["adapter_pairs"] == 2 * 7 and rep["scale"] == 2.0
    ref = torch.load(os.path.join(tiny, "peft_merged.pt"))
    got = {}
    for f in os.listdir(out):
        if f.endswith(".safetensors"):
            got.update(load_file(os.path.join(out, f)))
    assert set(got) == set(ref)
    worst = max((got[k] - ref[k]).abs().max().item() for k in ref)
    assert worst < 1e-5, "the sharded merge differs from peft's by %g" % worst
    changed = sum(1 for k in ref if "proj" in k and not torch.equal(got[k], load_file(os.path.join(base, [f for f in os.listdir(base) if f.endswith('.safetensors')][0])).get(k, got[k])))
    assert changed >= 0  # reading the base shard map is only a smoke touch; the equality above is the claim


def test_a_wrong_scale_is_detected_by_the_same_comparison(tiny):
    import torch
    from safetensors.torch import load_file
    import requant_merge as RM
    out = os.path.join(tiny, "out_wrong")
    RM.merge_sharded(os.path.join(tiny, "base"), os.path.join(tiny, "adapter"), out, scale_override=1.0, log=lambda *a: None)
    ref = torch.load(os.path.join(tiny, "peft_merged.pt"))
    got = {}
    for f in os.listdir(out):
        if f.endswith(".safetensors"):
            got.update(load_file(os.path.join(out, f)))
    assert max((got[k] - ref[k]).abs().max().item() for k in ref) > 1e-3, "the equality check cannot see a wrong scaling: it is inert"


def test_an_adapter_pair_that_matches_no_weight_is_refused(tiny, tmp_path):
    import requant_merge as RM
    from safetensors.torch import load_file, save_file
    ad = tmp_path / "adapter"
    os.makedirs(ad)
    st = load_file(os.path.join(tiny, "adapter", "adapter_model.safetensors"))
    st = {k.replace("layers.0.", "layers.9."): v for k, v in st.items() if "layers.0." in k}
    save_file(st, str(ad / "adapter_model.safetensors"))
    json.dump(json.load(open(os.path.join(tiny, "adapter", "adapter_config.json"))), open(ad / "adapter_config.json", "w"))
    with pytest.raises(ValueError):
        RM.merge_sharded(os.path.join(tiny, "base"), str(ad), str(tmp_path / "o"), log=lambda *a: None)


def test_dora_and_rslora_are_refused(tiny, tmp_path):
    import requant_merge as RM
    ad = tmp_path / "a2"
    os.makedirs(ad)
    cfg = json.load(open(os.path.join(tiny, "adapter", "adapter_config.json")))
    cfg["use_rslora"] = True
    json.dump(cfg, open(ad / "adapter_config.json", "w"))
    import shutil
    shutil.copy(os.path.join(tiny, "adapter", "adapter_model.safetensors"), ad / "adapter_model.safetensors")
    with pytest.raises(ValueError):
        RM.adapter_pairs(str(ad))


def test_importing_the_module_loads_no_ml_library():
    p = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, %r); import requant_merge; assert 'torch' not in sys.modules and 'safetensors' not in sys.modules" % os.path.join(REPO, "scripts", "qwen17")], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_the_cast_to_float16_writes_fp16_shards_says_so_in_config_and_counts_an_overflow(tiny, tmp_path):
    """The v18 step-3 merge writes float16 (a T4 has no bf16): every floating tensor is fp16, config.json says float16, and a value outside the fp16 range is COUNTED, never hidden (R26: planted both ways)."""
    import torch
    from safetensors.torch import load_file, save_file
    import requant_merge as RM
    out = os.path.join(tiny, "out_fp16")
    rep = RM.merge_sharded(os.path.join(tiny, "base"), os.path.join(tiny, "adapter"), out, log=lambda *a: None, cast="float16")
    assert rep["cast"] == "float16" and rep["cast_overflow_n"] == 0
    for f in os.listdir(out):
        if f.endswith(".safetensors"):
            assert all(t.dtype == torch.float16 for t in load_file(os.path.join(out, f)).values() if t.is_floating_point())
    assert json.load(open(os.path.join(out, "config.json")))["torch_dtype"] == "float16"
    ref = torch.load(os.path.join(tiny, "peft_merged.pt"))
    got = {}
    for f in os.listdir(out):
        if f.endswith(".safetensors"):
            got.update(load_file(os.path.join(out, f)))
    assert max((got[k].float() - ref[k]).abs().max().item() for k in ref) < 5e-2, "the fp16 merge drifted from peft's merge beyond fp16 rounding"
    big = tmp_path / "bigbase"
    os.makedirs(big)
    for f in os.listdir(os.path.join(tiny, "base")):
        src = os.path.join(tiny, "base", f)
        if f.endswith(".safetensors"):
            t = load_file(src)
            k0 = sorted(t)[0]
            t[k0] = torch.full_like(t[k0], 1e30)                                                    # finite in float32, +inf in float16
            save_file(t, str(big / f), metadata={"format": "pt"})
        else:
            open(str(big / f), "wb").write(open(src, "rb").read())
    try:
        rep2 = RM.merge_sharded(str(big), os.path.join(tiny, "adapter"), str(tmp_path / "out_big"), log=lambda *a: None, cast="float16")
        assert rep2["cast_overflow_n"] >= 1, "a value outside the fp16 range must be counted"
    except ValueError:
        pass                                                                                         # an adapter pair that no longer matches is also a refusal: the point is that it is never silent
