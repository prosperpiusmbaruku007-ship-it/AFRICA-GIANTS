# -*- coding: utf-8 -*-
"""chike-core serves the v17 adapter on EVERY candidate stack behind ONE config value (CORE_SERVING_STACK = awq | bnb_nf4 | fp8) + a pinned adapter revision (CORE_ADAPTER_REVISION). NOT deployed.
The pure functions are extracted from the REAL file by AST and run (modal_core imports modal, so it is not imported); the wiring is checked on the source."""
import ast
import importlib.util
import os

import pytest

CORE = os.path.join(os.path.dirname(__file__), "..", "chike-core", "modal_core.py")
SRC = open(CORE, encoding="utf-8").read()
SHA = "0123456789abcdef0123456789abcdef01234567"


def _load():
    tree = ast.parse(SRC)
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in ("serving_config", "llm_kwargs", "fetch_adapter"))
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("ADAPTER_REPO", "ADAPTER_RANK", "SERVING_STACKS") for t in n.targets))]
    assert len(keep) == 6, [getattr(n, "name", None) for n in keep]
    import re
    ns = {"os": os, "re": re}
    exec(compile(ast.Module(body=keep, type_ignores=[]), CORE, "exec"), ns)
    return ns


NS = _load()
cfg_of, kw_of = NS["serving_config"], NS["llm_kwargs"]


def test_default_is_exactly_todays_behaviour_awq_marlin_no_adapter():
    c = cfg_of({})
    assert c["stack"] == "awq" and c["adapter"] is None
    kw = kw_of(c, 8192, False)
    assert kw == {"model": "Qwen/Qwen3-14B-AWQ", "max_model_len": 8192, "gpu_memory_utilization": 0.92, "enforce_eager": False, "dtype": "auto", "quantization": "awq_marlin"}


@pytest.mark.parametrize("stack,model,quant,fmt,eager", [("awq", "Qwen/Qwen3-14B-AWQ", "awq_marlin", None, False), ("bnb_nf4", "Qwen/Qwen3-14B", "bitsandbytes", "bitsandbytes", True), ("fp8", "Qwen/Qwen3-14B", "fp8", None, False)])
def test_every_stack_enables_lora_rank_32_when_an_adapter_is_pinned(stack, model, quant, fmt, eager):
    c = cfg_of({"CORE_SERVING_STACK": stack, "CORE_ADAPTER_REVISION": SHA.upper()})
    assert c["adapter"] == {"repo": "prospAprospA007/africa-giants-adapter-v17", "revision": SHA, "subfolder": "", "rank": 32}
    kw = kw_of(c, 8192, False)
    assert kw["model"] == model and kw["quantization"] == quant and kw.get("load_format") == fmt and kw["enforce_eager"] is eager
    assert kw["enable_lora"] is True and kw["max_lora_rank"] == 32 and kw["max_loras"] == 1
    assert "enable_lora" not in kw_of(cfg_of({"CORE_SERVING_STACK": stack}), 8192, False)         # no adapter pinned = no LoRA machinery at all


@pytest.mark.parametrize("env", [{"CORE_SERVING_STACK": "gptq"}, {"CORE_SERVING_STACK": "AWQ marlin"}, {"CORE_ADAPTER_REVISION": "main"}, {"CORE_ADAPTER_REVISION": SHA[:12]}, {"CORE_ADAPTER_REVISION": SHA + "0"}, {"CORE_ADAPTER_REVISION": "z" * 40}])
def test_an_unknown_stack_or_an_unpinned_revision_is_refused_at_import(env):
    with pytest.raises(ValueError):
        cfg_of(env)


def test_the_adapter_repo_is_pinned_to_v17_only():
    assert NS["ADAPTER_REPO"] == "prospAprospA007/africa-giants-adapter-v17" and NS["ADAPTER_RANK"] == 32
    assert "v17-smoke" not in SRC and "adapter-v15" not in SRC


def test_wiring_lora_on_every_generation_path_guided_json_kept_and_config_validated_at_import():
    assert SRC.count("lora_request=self.lora") == 2                                       # _gen and generate_batch (generate/generate_many go through _gen)
    assert "StructuredOutputsParams(json=json_schema)" in SRC and "GuidedDecodingParams(json=json_schema)" in SRC
    assert "SERVING = serving_config(os.environ)" in SRC.split("app = modal.App(APP_NAME)")[0]            # validated before the app object exists: a typo aborts `modal deploy`, before any stop
    assert '"CORE_SERVING_STACK": SERVING["stack"]' in SRC and '"CORE_ADAPTER_REVISION"' in SRC       # baked into the image env
    assert 'assert cfg == SERVING' in SRC and "MODEL_ID, QUANT, SLEEP, COMPILE_CACHE = QWEN_ID, \"awq_marlin\", False, True" in SRC
    for key in ('"adapter_loaded"', '"adapter_sha256"', '"stack"'):
        assert key in SRC.split("def health")[1].split("def vram")[0]                      # /health proves which stack and which adapter bytes are live
    assert "def download_adapter" in SRC and "revision=a[\"revision\"]" in SRC and SRC.count("fetch_adapter(cfg") == 3


def test_r16_chain_lint_passes_on_the_real_file():
    spec = importlib.util.spec_from_file_location("pf", os.path.join(os.path.dirname(__file__), "..", "scripts", "preflight_deploy.py"))
    pf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pf)
    assert pf.gate_chain_lint(CORE) == []
    bad = os.path.join(os.path.dirname(__file__), "..", "scratch", "_bad_chain_probe.py")           # positive control: the lint must actually fire on the 2026-10-08 shape
    os.makedirs(os.path.dirname(bad), exist_ok=True)
    open(bad, "w").write("import modal\nimage = modal.Image.debian_slim().add_local_file('a', '/a').env({'X': '1'})\n")
    assert pf.gate_chain_lint(os.path.abspath(bad))


# ---- CORE_ADAPTER_SUBFOLDER (founder, 2026-12-09): ANY chosen checkpoint is servable, not only the repo root ----
@pytest.mark.parametrize("sub", ["checkpoints/latest", "/checkpoints/latest/"])
def test_a_subfolder_is_carried_at_the_pinned_revision(sub):
    a = cfg_of({"CORE_ADAPTER_REVISION": SHA, "CORE_ADAPTER_SUBFOLDER": sub})["adapter"]
    assert a["revision"] == SHA and a["subfolder"] == "checkpoints/latest"


def test_empty_subfolder_is_the_repo_root():
    assert cfg_of({"CORE_ADAPTER_REVISION": SHA})["adapter"]["subfolder"] == ""
    assert cfg_of({"CORE_ADAPTER_REVISION": SHA, "CORE_ADAPTER_SUBFOLDER": ""})["adapter"]["subfolder"] == ""


@pytest.mark.parametrize("sub", ["../x", "a/../b", "a b", "checkpoints\latest", "ch*", "main:x"])
def test_an_odd_subfolder_is_refused(sub):
    with pytest.raises(ValueError):
        cfg_of({"CORE_ADAPTER_REVISION": SHA, "CORE_ADAPTER_SUBFOLDER": sub})


def test_a_subfolder_without_a_revision_is_refused():
    with pytest.raises(ValueError):
        cfg_of({"CORE_ADAPTER_SUBFOLDER": "checkpoints/latest"})


def _fake_snapshot(tmp_path, files):
    calls = []

    def snap(repo, revision=None, token=None, cache_dir=None, allow_patterns=None):
        calls.append({"repo": repo, "revision": revision, "allow_patterns": allow_patterns})
        for f in files:
            full = tmp_path / f
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_bytes(b"x")
        return str(tmp_path)
    return snap, calls


def test_fetch_adapter_root_and_subfolder(tmp_path):
    fetch = NS["fetch_adapter"]
    snap, calls = _fake_snapshot(tmp_path / "r", ["adapter_config.json", "adapter_model.safetensors"])
    d, root = fetch(cfg_of({"CORE_ADAPTER_REVISION": SHA}), "/c", snap)
    assert d == root and calls[0]["allow_patterns"] is None and calls[0]["revision"] == SHA
    snap, calls = _fake_snapshot(tmp_path / "s", ["checkpoints/latest/adapter_config.json", "checkpoints/latest/adapter_model.safetensors", "adapter_model.safetensors"])
    d, root = fetch(cfg_of({"CORE_ADAPTER_REVISION": SHA, "CORE_ADAPTER_SUBFOLDER": "checkpoints/latest"}), "/c", snap)
    assert d == os.path.join(root, "checkpoints", "latest") and calls[0]["allow_patterns"] == ["checkpoints/latest/*"] and calls[0]["revision"] == SHA


def test_fetch_adapter_fails_loudly_on_a_wrong_folder(tmp_path):
    snap, _ = _fake_snapshot(tmp_path, ["adapter_config.json", "adapter_model.safetensors"])             # files only at the root
    with pytest.raises(FileNotFoundError):
        NS["fetch_adapter"](cfg_of({"CORE_ADAPTER_REVISION": SHA, "CORE_ADAPTER_SUBFOLDER": "checkpoints/latest"}), "/c", snap)


def test_subfolder_is_baked_into_the_image_and_reported_by_health():
    assert '"CORE_ADAPTER_SUBFOLDER"' in SRC.split("secrets = [")[0]
    h = SRC.split("def health")[1].split("def vram")[0]
    for key in ('"adapter_revision"', '"adapter_subfolder"', '"adapter_sha256"'):
        assert key in h
