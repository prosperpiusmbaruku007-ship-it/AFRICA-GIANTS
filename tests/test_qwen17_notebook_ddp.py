# -*- coding: utf-8 -*-
"""Part 2 items 7-8 (founder 2026-12-08), re-done after smoke #4 failed at the launcher: the notebook (a PARENT that imports nothing CUDA-related) embeds scripts/qwen17/train_worker.py and launches it with
`python -m torch.distributed.run`. Tested on CPU. R26: the reply-only loss is compared with transformers' own loss on a tiny Qwen3 + LoRA (values AND gradients)."""
import ast
import copy
import hashlib
import json
import math
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
NB = os.path.join(REPO, "qwen17_kaggle", "train_qwen17.ipynb")
WORKER = os.path.join(REPO, "scripts", "qwen17", "train_worker.py")
CUDA_LIBS = ("torch", "transformers", "peft", "bitsandbytes", "accelerate", "trl", "deepspeed", "xformers", "flash_attn", "triton")


def _cells():
    return json.load(open(NB, encoding="utf-8"))["cells"]


def _src():
    return "\n\n".join("".join(c["source"]) for c in _cells() if c["cell_type"] == "code")


def _funcs(*names, **env):
    """Exec the named top-level functions of the PARENT notebook in a namespace with `env`."""
    tree = ast.parse(_src())
    ns = dict(env)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module([node], []), "nb", "exec"), ns)
    missing = [n for n in names if n not in ns]
    assert not missing, missing
    return ns


def test_the_notebook_file_is_what_the_generator_writes():
    import make_kaggle_notebook as G
    assert json.load(open(NB, encoding="utf-8")) == G.build()


def test_the_embedded_worker_is_the_repo_file_byte_for_byte_and_pinned_by_sha256():
    worker = open(WORKER, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    tree = ast.parse(_src())
    emb = [n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "WORKER_SRC"]
    sha = [n.value.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "WORKER_SHA256"]
    assert len(emb) == 1 and ast.literal_eval(emb[0]) == worker
    assert sha == [hashlib.sha256(worker.encode("utf-8")).hexdigest()]
    assert "hashlib.sha256(WORKER_SRC" in _src() and "compile(WORKER_SRC" in _src()


def test_the_parent_notebook_imports_no_cuda_initialising_library_and_never_touches_cuda():
    """Smoke #4 died because the PARENT imported bitsandbytes (and printed CUDA info). The parent cells (everything except the worker source, which is a string literal) may not import any of these anywhere,
    not even inside a function, and may not mention torch.cuda; the worker is launched as a separate process."""
    bad = []
    for c in _cells():
        if c["cell_type"] != "code":
            continue
        tree = ast.parse("".join(c["source"]))
        for sub in ast.walk(tree):
            if isinstance(sub, ast.Import):
                bad += [a.name for a in sub.names if a.name.split(".")[0] in CUDA_LIBS]
            elif isinstance(sub, ast.ImportFrom) and (sub.module or "").split(".")[0] in CUDA_LIBS:
                bad.append(sub.module)
            elif isinstance(sub, ast.Attribute) and sub.attr == "cuda" and getattr(sub.value, "id", "") == "torch":
                bad.append("torch.cuda")
            elif isinstance(sub, ast.Name) and sub.id in ("notebook_launcher", "torch"):
                bad.append(sub.id)
    assert not bad, bad
    assert "torch.distributed.run" in _src() and "subprocess.Popen" in _src()


def test_the_planted_parent_import_is_caught():
    """R26: the scan above must fire on the exact smoke-#4 defect."""
    tree = ast.parse("from transformers import BitsAndBytesConfig\nimport torch\nx = torch.cuda.get_device_name(0)")
    found = [s for s in ast.walk(tree) if (isinstance(s, ast.ImportFrom) and s.module.split(".")[0] in CUDA_LIBS) or (isinstance(s, ast.Import) and s.names[0].name in CUDA_LIBS)]
    assert len(found) == 2


def test_the_parent_launches_ddp_with_torch_distributed_run_and_the_fallbacks_without_it():
    f = _funcs("worker_command", PARALLEL="ddp", N_PROC=2, sys=sys, WORKER_PATH="/w/train_worker.py", CONFIG_PATH="/w/cfg.json")
    cmd = f["worker_command"]()
    assert cmd[:3] == [sys.executable, "-m", "torch.distributed.run"] and "--nproc_per_node=2" in cmd and cmd[-3:] == ["/w/train_worker.py", "--config", "/w/cfg.json"]
    for par in ("split", "single"):
        f = _funcs("worker_command", PARALLEL=par, N_PROC=1, sys=sys, WORKER_PATH="/w/train_worker.py", CONFIG_PATH="/w/cfg.json")
        assert f["worker_command"]() == [sys.executable, "/w/train_worker.py", "--config", "/w/cfg.json"]


def test_importing_the_worker_touches_no_gpu_and_bitsandbytes_stays_out():
    code = ("import sys, importlib.util\nspec = importlib.util.spec_from_file_location('tw', r'%s'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "import torch; print('init', torch.cuda.is_initialized(), 'bnb', 'bitsandbytes' in sys.modules)") % WORKER
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    assert "init False" in out.stdout and "bnb False" in out.stdout, out.stdout          # import-safe: bitsandbytes is imported only inside build_model


def test_bf16_only_with_compute_capability_8_or_more():
    f = _funcs("use_bf16", "parse_gpu_probe")
    assert f["use_bf16"](7) is False and f["use_bf16"](8) is True
    gpus = f["parse_gpu_probe"]("Tesla T4, 15360, 7.5\nTesla T4, 15360, 7.5\n")
    assert [g[2] for g in gpus] == [7, 7] and abs(gpus[0][1] - 15.0) < 1e-6 and not any(f["use_bf16"](g[2]) for g in gpus)


def test_warmup_steps_and_ddp_micro_batches():
    import train_worker as W
    assert W.total_optimizer_steps(-1, 13454, 2, 16) == math.ceil(13454 / 16) * 2 == 1682
    assert W.total_optimizer_steps(10, 13454, 2, 16) == 10
    assert W.warmup_steps_for(0.03, 1682) == 50 and W.warmup_steps_for(0.03, 10) == 1            # never 0
    assert W.grad_accum_for(16, 1, 1) == 16 and W.grad_accum_for(16, 1, 2) == 8 and 8 * 2 * 1 == 16   # two ranks, 8 micro-batches each, 16 rows per step
    src = open(WORKER, encoding="utf-8").read()
    assert "warmup_steps_for(CFG" in src and "n_train=len(enc_train)" in src                      # the full run passes its real size too


def test_worker_and_parent_pieces_are_present():
    w = open(WORKER, encoding="utf-8").read()
    for needle in ("expandable_segments:True", "ddp_find_unused_parameters=False", "any_rank(", "is_world_process_zero", "peak_allocated_gb", "peak_reserved_gb", "resume_from_checkpoint",
                   "save_steps=save_every", "nf4", "SessionCallback", "mirror_checkpoint", "africa-giants-adapter-v17"):
        assert needle in w, needle
    assert w.index("expandable_segments:True") < w.index("import torch")                         # set before torch is imported
    n = _src()
    for needle in ("vram_peak_gb_per_gpu", "hours_1_epoch", "weeks_of_quota_needed", 'PARALLEL = "ddp"', '"split"'):
        assert needle in n, needle
    assert "spans two weeks" not in n


@pytest.fixture(scope="module")
def tiny():
    torch = pytest.importorskip("torch")
    peft = pytest.importorskip("peft")
    import train_worker as W
    from transformers import Qwen3Config, Qwen3ForCausalLM
    torch.manual_seed(0)
    cfg = Qwen3Config(vocab_size=120, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=64)
    base = Qwen3ForCausalLM(cfg)
    lora = peft.LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
    ref = peft.get_peft_model(base, lora)
    for n, p in ref.named_parameters():                    # lora_B starts at zero: give it values so the gradients are not trivially zero
        if "lora_B" in n:
            torch.nn.init.normal_(p, std=0.05)
    new = copy.deepcopy(ref)
    W.install_reply_only_forward(new)
    return torch, ref, new


def _batch(torch):
    torch.manual_seed(1)
    ids = torch.randint(0, 120, (2, 14))
    labels = torch.full_like(ids, -100)
    labels[0, 8:] = ids[0, 8:]
    labels[1, 10:] = ids[1, 10:]                           # prompt positions are -100, reply positions are labels (as in the notebook's encode)
    return {"input_ids": ids, "attention_mask": torch.ones_like(ids), "labels": labels}


def test_reply_only_loss_equals_the_standard_loss_values_and_gradients(tiny):
    torch, ref, new = tiny
    b = _batch(torch)
    ref.zero_grad(); new.zero_grad()
    lr = ref(**b).loss
    ln = new(**b).loss
    assert torch.allclose(lr, ln, atol=1e-5), (lr.item(), ln.item())
    lr.backward(); ln.backward()
    g_ref = {n: p.grad for n, p in ref.named_parameters() if p.grad is not None}
    g_new = {n: p.grad for n, p in new.named_parameters() if p.grad is not None}
    assert g_ref and set(g_ref) == set(g_new)
    assert all(torch.allclose(g_ref[k], g_new[k], atol=1e-5) for k in g_ref)
    assert any(g.abs().sum() > 0 for g in g_ref.values())


def test_reply_only_loss_with_num_items_in_batch_matches_transformers(tiny):
    torch, ref, new = tiny
    b = _batch(torch)
    n_items = int((b["labels"] != -100).sum()) * 4         # as the Trainer passes it: reply tokens over the whole accumulated batch
    lr = ref(**b, num_items_in_batch=n_items).loss
    ln = new(**b, num_items_in_batch=n_items).loss
    assert torch.allclose(lr, ln, atol=1e-5), (lr.item(), ln.item())


def test_no_labels_falls_back_to_the_original_forward_and_never_builds_prompt_logits(tiny):
    torch, ref, new = tiny
    b = _batch(torch)
    out = new(input_ids=b["input_ids"], attention_mask=b["attention_mask"])
    assert out.logits.shape == (2, 14, 120)               # generation / eval without labels is untouched
    withlab = new(**b)
    assert getattr(withlab, "logits", None) is None       # with labels: no full-vocab logits over the prompt exist at all


def test_the_smoke_resume_test_is_a_second_launch_and_no_process_ever_holds_two_models():
    """Smoke #5 died of CUDA OOM: the resume test loaded a SECOND model in the same processes while the first model and its optimizer were still resident (14.3 GB on a 15 GB T4)."""
    tree = ast.parse(open(WORKER, encoding="utf-8").read())
    calls = {}
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
        calls[fn.name] = sum(1 for c in ast.walk(fn) if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "build_model")
    assert calls["run_smoke_train"] == 1 and calls["run_smoke_resume"] == 1 and calls["run_full"] == 1, calls
    assert sum(calls.values()) == 3, calls                                                        # build_model itself is not a caller; each run_* loads exactly one model
    n = _src()
    assert 'launch(phase="train")' in n and 'launch(phase="resume", resume_path=ck)' in n and n.index('launch(phase="train")') < n.index('launch(phase="resume"')
    assert "free_gpu(" in open(WORKER, encoding="utf-8").read()


def test_a_planted_second_model_in_one_function_is_caught_by_the_counter():
    tree = ast.parse("def run_bad():\n    a = build_model(0)\n    del a\n    b = build_model(0)\n")
    fn = tree.body[0]
    assert sum(1 for c in ast.walk(fn) if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "build_model") == 2


def test_the_report_projects_from_the_measured_tokens_per_second_and_the_full_datasets_real_tokens():
    n = _src()
    for needle in ("full_train_tokens", "full_train_avg_tokens", "full_rows_over_max_seq", "longest_rows_tokens", "phase_a_vram_peak_gb_per_gpu", "phase_a_vram_reserved_gb_per_gpu",
                   "full_run_hours_step_based", "resume_peak_gb_max", "WARNING: the phase-A peak"):
        assert needle in n, needle


def test_the_smoke_bundle_holds_the_longest_rows_and_the_full_datasets_token_totals(tmp_path):
    import make_kaggle_bundle as MB
    import audit_dataset as AD
    ln = lambda r: len(r["messages"][-1]["content"]) + len(r["messages"][0]["content"])                      # a cheap stand-in for the token count
    rec = MB.build_smoke(str(tmp_path), token_len=ln, max_seq=10 ** 9)
    rows = [json.loads(x) for x in open(os.path.join(AD.OUTDIR, "train.jsonl"), encoding="utf-8") if x.strip()]
    lens = sorted((ln(r) for r in rows), reverse=True)
    assert rec["longest_rows_tokens"] == lens[:20] and rec["train_rows"] == 192 and rec["valid_rows"] == 20
    assert rec["full_train_tokens"] == sum(lens) and rec["full_rows_over_max_seq"] == 0
    bundle = [json.loads(x) for x in open(os.path.join(tmp_path, "train.jsonl"), encoding="utf-8") if x.strip()]
    assert sorted((ln(r) for r in bundle), reverse=True)[:20] == lens[:20]                                    # the 20 longest rows are IN the bundle
    capped = MB.build_smoke(str(tmp_path), token_len=ln, max_seq=lens[5])                                    # rows longer than MAX_SEQ are excluded from the choice and counted
    assert capped["full_rows_over_max_seq"] == sum(1 for x in lens if x > lens[5]) and max(capped["longest_rows_tokens"]) <= lens[5]
