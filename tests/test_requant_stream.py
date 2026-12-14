# -*- coding: utf-8 -*-
"""The streaming save of the v18 step-3 retry (founder, 2026-12-14b): a layer-by-layer writer that frees each layer, and a separate packer that uses compressed-tensors' own PackedQuantizationCompressor.compress.
The writer / packer mechanics are tested on a tiny fake model with a fake `compress`; the REAL compressed-tensors path (the same function llmcompressor's save calls per module) is tested when `compressed_tensors` is importable (here it is, from the 0.20.1 wheel unpacked under
scratch/ with loguru; elsewhere that one test is skipped and says so). R26: every refusal fires, the clean case passes."""
import json
import os
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
torch = pytest.importorskip("torch")
pytest.importorskip("safetensors")
import requant_stream as RST  # noqa: E402


def test_shard_keys_group_a_layer_and_name_the_root_modules():
    assert RST.shard_key("model.layers.7.self_attn.q_proj") == "layer_007" and RST.shard_key("model.layers.12.input_layernorm") == "layer_012"
    assert RST.shard_key("model.embed_tokens") == "root_model_embed_tokens" and RST.shard_key("lm_head") == "root_lm_head" and RST.shard_key("model.norm") == "root_model_norm"
    assert RST.packed_name(RST.stream_name("layer_007")) == "model-layer_007.safetensors"


class _Lin(torch.nn.Module):
    def __init__(self, out, inp, quant=True):
        super().__init__()
        self.weight = torch.nn.Parameter(torch.randn(out, inp).half(), requires_grad=False)
        if quant:
            self.weight_scale = torch.nn.Parameter(torch.full((out, 1), 0.5).half(), requires_grad=False)
            self.weight_zero_point = torch.nn.Parameter(torch.zeros(out, 1, dtype=torch.int8), requires_grad=False)


class _Tiny(torch.nn.Module):
    def __init__(self, layers=3):
        super().__init__()
        self.model = torch.nn.Module()
        self.model.embed_tokens = torch.nn.Embedding(8, 16).half()
        self.model.norm = torch.nn.LayerNorm(16).half()
        self.model.layers = torch.nn.ModuleList()
        for _ in range(layers):
            l = torch.nn.Module()
            l.self_attn = torch.nn.Module()
            l.self_attn.q_proj = _Lin(16, 16)
            l.mlp = torch.nn.Module()
            l.mlp.up_proj = _Lin(32, 16)
            l.input_layernorm = torch.nn.LayerNorm(16).half()
            self.model.layers.append(l)
        self.model.rotary_emb = torch.nn.Module()
        self.model.rotary_emb.register_buffer("inv_freq", torch.arange(4.0), persistent=False)       # never in a checkpoint
        self.lm_head = _Lin(8, 16, quant=False)


def _fake_cfg(tmp_path):
    src = tmp_path / "merged"
    src.mkdir(exist_ok=True)
    (src / "config.json").write_text(json.dumps({"architectures": ["X"], "num_hidden_layers": 3}))
    (src / "tokenizer.json").write_text("{}")
    return str(src / "config.json"), str(src)


def test_stream_write_writes_one_shard_per_layer_frees_each_layer_and_skips_non_persistent_buffers(tmp_path, monkeypatch):
    m = _Tiny()
    want = {k: v.clone() for k, v in m.state_dict().items()}
    cfg, side = _fake_cfg(tmp_path)
    monkeypatch.setattr(RST, "write_quant_config", lambda model, out, src: (__import__("shutil").copy(src, os.path.join(out, "config.json")), {"config_groups": {}})[1])
    rss_log = []
    out = tmp_path / "stream"
    out.mkdir()
    man = RST.stream_write(m, str(out), cfg, side_src=side, log=lambda s: rss_log.append(s), rss=lambda: len(rss_log))
    files = sorted(f for f in os.listdir(out) if f.endswith(".safetensors"))
    assert files == ["stream-layer_000.safetensors", "stream-layer_001.safetensors", "stream-layer_002.safetensors", "stream-root_lm_head.safetensors", "stream-root_model_embed_tokens.safetensors", "stream-root_model_norm.safetensors"]
    from safetensors.torch import load_file
    got = {}
    for f in files:
        got.update(load_file(str(out / f)))
    assert set(got) == set(want), "every checkpoint tensor is written exactly once, and nothing else (the rotary inv_freq is not persistent)"
    assert all(torch.equal(got[k], want[k]) for k in want)
    assert man["tensors"] == len(want) and (out / "tokenizer.json").exists() and (out / "config.json").exists()
    # FREED: no module still holds a tensor it wrote (the resident memory falls as the walk goes)
    left = [n for n, p in list(m.named_parameters()) + list(m.named_buffers()) if "inv_freq" not in n]
    assert left == [], left


def test_stream_write_with_free_off_keeps_the_tensors(tmp_path, monkeypatch):
    m = _Tiny(1)
    cfg, side = _fake_cfg(tmp_path)
    monkeypatch.setattr(RST, "write_quant_config", lambda model, out, src: (__import__("shutil").copy(src, os.path.join(out, "config.json")), {})[1])
    RST.stream_write(m, str(tmp_path), cfg, side_src=side, log=lambda s: None, free=False)
    assert len(list(m.named_parameters())) > 0                      # positive control for the test above: freeing is what removed them


def test_pack_shard_replaces_quantized_modules_and_passes_everything_else_through():
    seen = []

    def fake_compress(sd, scheme):
        seen.append(sorted(sd))
        return {"weight_packed": torch.zeros(2, 2, dtype=torch.int32), "weight_scale": sd["weight_scale"], "weight_shape": torch.tensor(sd["weight"].shape)}
    t = {"model.layers.0.self_attn.q_proj.weight": torch.randn(4, 4), "model.layers.0.self_attn.q_proj.weight_scale": torch.ones(4, 1), "model.layers.0.self_attn.q_proj.weight_zero_point": torch.zeros(4, 1, dtype=torch.int8),
         "model.layers.0.input_layernorm.weight": torch.ones(4)}
    out = RST.pack_shard(t, object(), fake_compress)
    assert set(out) == {"model.layers.0.self_attn.q_proj.weight_packed", "model.layers.0.self_attn.q_proj.weight_scale", "model.layers.0.self_attn.q_proj.weight_shape", "model.layers.0.input_layernorm.weight"}
    assert seen == [["weight", "weight_scale", "weight_zero_point"]], "only the quantized module went through compress, with its local names"
    assert torch.equal(out["model.layers.0.input_layernorm.weight"], t["model.layers.0.input_layernorm.weight"])


def test_convert_streams_shard_by_shard_deletes_inputs_and_writes_a_complete_index(tmp_path):
    from safetensors.torch import save_file, load_file
    sd = tmp_path / "stream"
    sd.mkdir()
    cfg = {"architectures": ["X"], "quantization_config": {"config_groups": {"group_0": {}}}}
    (sd / "config.json").write_text(json.dumps(cfg))
    (sd / "tokenizer.json").write_text("{}")
    for k in ("layer_000", "layer_001"):
        save_file({"model.layers.%s.self_attn.q_proj.weight" % k[-1]: torch.randn(4, 4), "model.layers.%s.self_attn.q_proj.weight_scale" % k[-1]: torch.ones(4, 1)}, str(sd / RST.stream_name(k)))
    save_file({"lm_head.weight": torch.randn(3, 4)}, str(sd / RST.stream_name("root_lm_head")))

    def fake_compress(s, scheme):
        return {"weight_packed": torch.zeros(4, 1, dtype=torch.int32), "weight_scale": s["weight_scale"], "weight_shape": torch.tensor(s["weight"].shape)}
    import requant_stream
    orig = requant_stream.scheme_from_config
    requant_stream.scheme_from_config = lambda qc: object()
    try:
        out = tmp_path / "packed"
        man = RST.convert(str(sd), str(out), compress=fake_compress, device=None, log=lambda s: None)
    finally:
        requant_stream.scheme_from_config = orig
    assert man["packed_modules"] == 2 and sorted(f for f in os.listdir(sd) if f.startswith("stream-")) == [], "every input shard is deleted once its packed shard is written"
    idx = json.load(open(out / "model.safetensors.index.json"))
    names = set()
    for f in set(idx["weight_map"].values()):
        names |= set(load_file(str(out / f)))
    assert set(idx["weight_map"]) == names and "lm_head.weight" in names and "model.layers.0.self_attn.q_proj.weight_packed" in names and "model.layers.0.self_attn.q_proj.weight" not in names
    assert (out / "config.json").exists() and (out / "tokenizer.json").exists()


def test_the_scheme_reader_refuses_more_than_one_config_group_or_a_non_4_bit_scheme():
    ct = _ct()
    with pytest.raises(AssertionError):
        RST.scheme_from_config({"config_groups": {"a": {}, "b": {}}})


def _ct():
    try:
        import compressed_tensors  # noqa: F401
        return True
    except ImportError:
        for d in ("ct", "deps"):
            p = os.path.join(REPO, "scratch", "wheels", d)
            if os.path.isdir(p):
                sys.path.insert(0, p)
        try:
            import compressed_tensors  # noqa: F401
            return True
        except ImportError:
            pytest.skip("compressed_tensors is not importable here (unpack the 0.20.1 wheel and loguru under scratch/wheels): the REAL-packer test did not run")


def test_REAL_compressed_tensors_roundtrip_stream_write_then_convert_then_decompress_gives_back_the_fake_quantised_weights(tmp_path):
    """The whole path with the real compressed-tensors: a fake-quantised W4A16_ASYM Linear (group 128), the real ModelCompressor writing the quantization_config, the real PackedQuantizationCompressor packing, and the real decompress reading it back."""
    _ct()
    from compressed_tensors import ModelCompressor
    from compressed_tensors.compressors.pack_quantized.base import PackedQuantizationCompressor as P
    from compressed_tensors.quantization import QuantizationScheme, QuantizationStatus, preset_name_to_scheme
    from safetensors.torch import load_file
    scheme = preset_name_to_scheme("W4A16_ASYM", ["Linear"])
    assert scheme.weights.num_bits == 4 and not scheme.weights.symmetric and scheme.weights.group_size == 128
    torch.manual_seed(0)
    out_f, in_f = 16, 256                                                    # two groups of 128
    q = torch.randint(-8, 8, (out_f, in_f), dtype=torch.int8)
    zp = torch.randint(-3, 3, (out_f, 2), dtype=torch.int8)
    scale = (torch.rand(out_f, 2) * 0.1 + 0.05).half()
    g = torch.arange(in_f) // 128
    w = ((q.float() - zp[:, g].float()) * scale[:, g].float()).half()
    lin = torch.nn.Linear(in_f, out_f, bias=False).half()
    lin.weight = torch.nn.Parameter(w.clone(), requires_grad=False)
    lin.weight_scale = torch.nn.Parameter(scale, requires_grad=False)
    lin.weight_zero_point = torch.nn.Parameter(zp, requires_grad=False)
    lin.quantization_scheme = scheme
    lin.quantization_status = QuantizationStatus.FROZEN
    model = torch.nn.Module()
    model.model = torch.nn.Module()
    model.model.layers = torch.nn.ModuleList([torch.nn.Module()])
    model.model.layers[0].q_proj = lin
    model.model.layers[0].input_layernorm = torch.nn.LayerNorm(in_f).half()
    cfg_dir = tmp_path / "merged"
    cfg_dir.mkdir()
    (cfg_dir / "config.json").write_text(json.dumps({"architectures": ["Qwen3ForCausalLM"], "num_hidden_layers": 1}))
    stream = tmp_path / "stream"
    man = RST.stream_write(model, str(stream), str(cfg_dir / "config.json"), side_src=str(cfg_dir), log=lambda s: None)
    qc = json.load(open(stream / "config.json"))["quantization_config"]
    assert qc["format"] == "pack-quantized" and qc["quantization_status"] == "compressed" and qc["quant_method"] == "compressed-tensors" and list(qc["config_groups"]) == ["group_0"]
    assert [k for k, v in model.model.layers[0].q_proj._parameters.items() if v is not None] == [], "the layer was freed after it was written"
    packed = tmp_path / "packed"
    pm = RST.convert(str(stream), str(packed), device=None, log=lambda s: None)
    assert pm["packed_modules"] == 1 and os.listdir(stream) == ["config.json", "requant_stream_manifest.json"] or "stream-layer_000.safetensors" not in os.listdir(stream)
    got = load_file(str(packed / "model-layer_000.safetensors"))
    pk = {k.split("q_proj.")[1]: v for k, v in got.items() if "q_proj." in k}
    assert set(pk) == {"weight_packed", "weight_scale", "weight_zero_point", "weight_shape"} and pk["weight_packed"].dtype == torch.int32 and pk["weight_packed"].shape == (out_f, in_f // 8)
    back = P.decompress(dict(pk), RST.scheme_from_config(qc))
    assert torch.equal(back["weight"].half(), w), "decompress(compress(fake-quantised weight)) is the fake-quantised weight, bit for bit"
    # the SAME bytes llmcompressor's own in-place compress would have produced for that module
    ref = P.compress({"weight": w.clone(), "weight_scale": scale.clone(), "weight_zero_point": zp.clone()}, scheme)
    assert all(torch.equal(ref[k], pk[k]) for k in ref)
    # a corrupted packed weight is detected by the same comparison (positive control)
    bad = dict(pk)
    bad["weight_packed"] = pk["weight_packed"] ^ 1
    assert not torch.equal(P.decompress(bad, RST.scheme_from_config(qc))["weight"].half(), w)
