# -*- coding: utf-8 -*-
"""Part 2 items 7-8 (founder 2026-12-08): the notebook fixes and the DDP switch, tested on CPU. R26: the reply-only loss is compared with transformers' own loss on a tiny Qwen3 + LoRA (values AND gradients)."""
import ast
import copy
import json
import math
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(REPO, "qwen17_kaggle", "train_qwen17.ipynb")


def _src():
    nb = json.load(open(NB, encoding="utf-8"))
    return "\n\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")


def _funcs(*names, **env):
    """Exec the named top-level functions of the notebook in a namespace with `env`."""
    tree = ast.parse(_src())
    ns = dict(env)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module([node], []), "nb", "exec"), ns)
    missing = [n for n in names if n not in ns]
    assert not missing, missing
    return ns


def test_the_notebook_file_is_what_the_generator_writes():
    import sys
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import make_kaggle_notebook as G
    assert json.load(open(NB, encoding="utf-8")) == G.build()


def test_the_main_process_never_touches_cuda_or_bitsandbytes_before_the_fork():
    """accelerate.notebook_launcher refuses once CUDA is initialised or bitsandbytes is imported in the parent. Module-level code may not call torch.cuda.* nor import bitsandbytes; function bodies (run in the workers) may."""
    tree = ast.parse(_src())
    bad = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            continue
        for sub in ast.walk(node):
            if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Attribute) and getattr(sub.value.value, "id", "") == "torch" and sub.value.attr == "cuda":
                bad.append("torch.cuda." + sub.attr)
            if isinstance(sub, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in sub.names] + [getattr(sub, "module", "") or ""]
                if any("bitsandbytes" in n or n == "BitsAndBytesConfig" for n in names):
                    bad.append("import bitsandbytes")
    assert not bad, bad
    assert "notebook_launcher" in _src() and "num_processes=N_PROC" in _src()


def test_bf16_only_with_compute_capability_8_or_more():
    f = _funcs("use_bf16", "parse_gpu_probe")
    assert f["use_bf16"](7) is False and f["use_bf16"](8) is True
    gpus = f["parse_gpu_probe"]("Tesla T4, 15360, 7.5\nTesla T4, 15360, 7.5\n")
    assert [g[2] for g in gpus] == [7, 7] and abs(gpus[0][1] - 15.0) < 1e-6 and not any(f["use_bf16"](g[2]) for g in gpus)


def test_warmup_steps_is_computed_from_the_real_total_when_warmup_ratio_is_absent():
    f = _funcs("total_optimizer_steps", "warmup_steps_for", GLOBAL_BATCH_ROWS=16, math=math)
    assert f["total_optimizer_steps"](-1, 13454, 2) == math.ceil(13454 / 16) * 2 == 1682
    assert f["total_optimizer_steps"](10, 13454, 2) == 10
    assert f["warmup_steps_for"](0.03, 1682) == 50 and f["warmup_steps_for"](0.03, 10) == 1            # never 0
    assert "warmup_steps_for(WARMUP_RATIO, total)" in _src() and "n_train=len(ALL_TRAIN)" in _src()      # the full run passes its real size too


def test_two_ddp_ranks_keep_the_same_rows_per_optimizer_step():
    f = _funcs("grad_accum_for", GLOBAL_BATCH_ROWS=16, PER_DEVICE_BATCH=1)
    assert f["grad_accum_for"](1) == 16 and f["grad_accum_for"](2) == 8 and 8 * 2 * 1 == 16


def test_env_and_reports():
    s = _src()
    assert s.index("expandable_segments:True") < s.index("import torch")                         # set before torch is imported
    for needle in ("vram_peak_gb_per_gpu", "hours_1_epoch", "weeks_of_quota_needed", 'PARALLEL = "ddp"', '"split"', "ddp_find_unused_parameters=False", "any_rank(", "is_world_process_zero"):
        assert needle in s, needle
    assert "spans two weeks" not in s                                                              # the report states the real number of weeks


@pytest.fixture(scope="module")
def tiny():
    torch = pytest.importorskip("torch")
    peft = pytest.importorskip("peft")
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
    ns = _funcs("reply_only_forward", "install_reply_only_forward")
    ns["install_reply_only_forward"](new)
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
