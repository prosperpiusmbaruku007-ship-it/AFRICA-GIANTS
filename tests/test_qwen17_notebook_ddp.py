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


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Smoke #6 -> #7 (founder 2026-12-08): memory-lean resume, the Hugging Face path, the two pinned repos, the phase-A report before phase B.
V17 = "prospAprospA007/africa-giants-adapter-v17"
SMOKE = "prospAprospA007/africa-giants-adapter-v17-smoke"


def test_the_two_repos_are_pinned_and_every_upload_goes_through_the_guard():
    import train_worker as W
    assert W.V17_REPO == V17 and W.SMOKE_REPO == SMOKE
    tree = ast.parse(open(WORKER, encoding="utf-8").read())
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
        uploads = [c for c in ast.walk(fn) if isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "upload_folder"]
        if uploads:
            guarded = [c for c in ast.walk(fn) if isinstance(c, ast.Call) and getattr(c.func, "id", "") in ("upload_guard", "open_repo")]
            assert guarded, fn.name + " uploads without the repo guard"
    src = open(WORKER, encoding="utf-8").read()
    for other in ("adapter-v15", "adapter-v16", "africa-giants-dataset"):
        assert other not in src
    n = _src()
    assert 'assert ADAPTER_REPO == "%s"' % V17 in n and 'assert SMOKE_REPO == "%s"' % SMOKE in n


def test_smoke_may_write_only_to_the_smoke_repo_and_full_only_to_v17_and_nothing_else_is_accepted():
    import train_worker as W
    old = dict(W.CFG)
    try:
        W.CFG["mode"] = "smoke"
        assert W.target_repo() == SMOKE and W.upload_guard(SMOKE) == SMOKE
        for bad in (V17, "prospAprospA007/africa-giants-adapter-v15", "someone/else", ""):
            with pytest.raises(AssertionError):
                W.upload_guard(bad)
        W.CFG["mode"] = "full"
        assert W.target_repo() == V17 and W.upload_guard(V17) == V17
        for bad in (SMOKE, "prospAprospA007/africa-giants-adapter-v16", "x/y"):
            with pytest.raises(AssertionError):
                W.upload_guard(bad)
    finally:
        W.CFG.clear()
        W.CFG.update(old)


def test_the_token_is_read_from_HF_TOKEN_then_AFRICA_GIANTS_and_only_the_name_is_logged(monkeypatch, capsys):
    import types
    calls = []

    class Client:
        def get_secret(self, name):
            calls.append(name)
            if name == "AFRICA_GIANTS":
                return "hf_SECRET_VALUE_123"
            raise Exception("secret not found")

    fake = types.ModuleType("kaggle_secrets")
    fake.UserSecretsClient = Client
    monkeypatch.setitem(sys.modules, "kaggle_secrets", fake)
    env = dict(os=os, HF_SECRET_NAMES=("HF_TOKEN", "AFRICA_GIANTS"))
    f = _funcs("hf_token", **env)
    assert f["hf_token"](log=True) == "hf_SECRET_VALUE_123"
    out = capsys.readouterr().out
    assert calls == ["HF_TOKEN", "AFRICA_GIANTS"] and "AFRICA_GIANTS" in out and "hf_SECRET_VALUE_123" not in out and "SECRET_VALUE" not in out
    # HF_TOKEN present: it wins and AFRICA_GIANTS is not even asked
    calls.clear()

    class Client2(Client):
        def get_secret(self, name):
            calls.append(name)
            return "hf_FIRST" if name == "HF_TOKEN" else "hf_SECOND"
    fake.UserSecretsClient = Client2
    assert f["hf_token"]() == "hf_FIRST" and calls == ["HF_TOKEN"]


def test_the_token_never_reaches_a_file_or_the_config():
    n = _src()
    assert "worker_config" in n and "HF_TOKEN" in n
    cfg = _funcs("worker_config", MODE="smoke", PARALLEL="ddp", N_GPU=2, USE_BF16=False, BASE_MODEL="b", ADAPTER_REPO=V17, SMOKE_REPO=SMOKE, RESUME_OPTIMIZER=True, DATA_DIR="/d", OUT_DIR="/o", CKPT_DIR="/c",
                 MAX_SEQ=1, LORA_R=1, LORA_ALPHA=1, LORA_DROPOUT=0.0, LEARNING_RATE=1.0, EPOCHS=1, GLOBAL_BATCH_ROWS=16, PER_DEVICE_BATCH=1, WARMUP_RATIO=0.0, WEIGHT_DECAY=0.0, SAVE_EVERY=1, EVAL_EVERY=1,
                 EVAL_ROWS=1, SMOKE_ROWS=1, SMOKE_SAVE_EVERY=1, SESSION_LIMIT_HOURS=1.0, SESSION_START=0.0, PUSH_CHECKPOINTS=True, SEED=1, RECEIPT={"dataset_sha256": "x"})["worker_config"]("train", None)
    assert "token" not in json.dumps(cfg).lower() and cfg["smoke_repo"] == SMOKE and cfg["adapter_repo"] == V17 and cfg["resume_optimizer"] is True


def test_the_workers_allocator_setting_is_in_the_launch_environment_and_the_worker_itself():
    n = _src()
    assert 'env["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"' in n
    w = open(WORKER, encoding="utf-8").read()
    assert w.index("expandable_segments:True") < w.index("import torch") and "PYTORCH_CUDA_ALLOC_CONF=%s" in w


def test_the_smoke_flow_prints_the_phase_a_report_before_phase_b_and_resumes_only_from_the_downloaded_copy():
    n = _src()
    i_train, i_rep, i_json = n.index('launch(phase="train")'), n.index('print("PHASE A REPORT")'), n.index("smoke_phase_a_report.json")
    i_rm, i_find, i_res = n.index("shutil.rmtree(CKPT_DIR, ignore_errors=True)\n    shutil.rmtree(\"/kaggle/working/hf_resume\""), n.index("ck = find_resume()\n    assert ck and \"hf_resume\" in ck"), n.index('launch(phase="resume", resume_path=ck)')
    assert i_train < i_rep < i_json < i_rm < i_find < i_res
    assert 'repo = ADAPTER_REPO if MODE == "full" else SMOKE_REPO' in n and "LORA_R 64 -> 32" in n and "a_peak > 13.0" in n
    assert 'r0["mirror_repo"] == SMOKE_REPO' in n


def test_place_optimizer_state_puts_state1_state2_back_into_paged_memory_and_everything_else_on_the_device():
    import types
    import train_worker as W
    torch = pytest.importorskip("torch")
    big, small = torch.nn.Parameter(torch.zeros(300, 400)), torch.nn.Parameter(torch.zeros(10))
    opt = types.SimpleNamespace(is_paged=True, page_mng=types.SimpleNamespace(paged_tensors=[]), state={})
    s1 = torch.arange(big.numel(), dtype=torch.uint8).view(300, 400)
    opt.state[big] = {"step": 5, "state1": s1.clone(), "state2": s1.clone() + 1, "qmap1": torch.ones(256), "absmax1": torch.ones(469)}
    opt.state[small] = {"step": 5, "state1": torch.ones(10), "state2": torch.ones(10)}
    made = []

    def fake_get_paged(*shape, dtype=None, device=None):
        t = torch.empty(*shape, dtype=dtype)
        t.is_paged = True
        made.append(shape)
        return t
    W.place_optimizer_state(opt, get_paged=fake_get_paged)
    assert made == [(300, 400), (300, 400)]                                         # only the two big tensors are re-paged (>= 1e5 elements)
    assert len(opt.page_mng.paged_tensors) == 2 and getattr(opt.state[big]["state1"], "is_paged", False)
    assert torch.equal(opt.state[big]["state1"], s1) and torch.equal(opt.state[big]["state2"], s1 + 1)      # the VALUES survive the move
    assert not getattr(opt.state[small]["state1"], "is_paged", False) and not getattr(opt.state[big]["qmap1"], "is_paged", False)
    opt2 = types.SimpleNamespace(is_paged=False, page_mng=types.SimpleNamespace(paged_tensors=[]), state={big: {"state1": s1.clone()}})
    W.place_optimizer_state(opt2, get_paged=fake_get_paged)
    assert not opt2.page_mng.paged_tensors                                             # a non-paged optimizer is never re-paged


def _tiny_trainer(tmp, W, optimizer_cls, max_steps, resume_flag=True):
    import torch

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.l = torch.nn.Linear(4, 4)

        def forward(self, x=None, labels=None):
            return {"loss": ((self.l(x) - labels) ** 2).mean()}

    from transformers import TrainingArguments

    class DS(torch.utils.data.Dataset):
        def __len__(self):
            return 16

        def __getitem__(self, i):
            g = torch.Generator().manual_seed(i)
            return {"x": torch.randn(4, generator=g), "labels": torch.randn(4, generator=g)}
    torch.manual_seed(0)
    model = Tiny()
    opt = optimizer_cls(model.parameters(), lr=1e-2)
    args = TrainingArguments(output_dir=str(tmp), per_device_train_batch_size=2, max_steps=max_steps, save_steps=2, use_cpu=True, report_to="none", logging_steps=1, save_strategy="steps",
                             remove_unused_columns=False, lr_scheduler_type="cosine", learning_rate=1e-2, save_total_limit=3)
    W.CFG["resume_optimizer"] = resume_flag
    return W.make_trainer_class()(model=model, args=args, train_dataset=DS(), optimizers=(opt, None)), model, opt


def test_resume_trainer_stock_path_for_a_non_bitsandbytes_optimizer(tmp_path):
    import torch
    import train_worker as W
    tr, _m, _o = _tiny_trainer(tmp_path, W, torch.optim.AdamW, 2)
    tr.train()
    ck = str(tmp_path / "checkpoint-2")
    assert os.path.isfile(os.path.join(ck, "optimizer.pt"))
    tr2, _m2, _o2 = _tiny_trainer(tmp_path, W, torch.optim.AdamW, 4)
    tr2.train(resume_from_checkpoint=ck)
    assert tr2.state.global_step == 4 and any(len(v) for v in tr2.optimizer.state.values())          # resumed from step 2 with the optimizer state restored


def test_resume_trainer_lean_path_reads_on_cpu_loads_without_moving_and_replaces_the_state(tmp_path, monkeypatch):
    import torch
    import train_worker as W

    class FakeBnb(torch.optim.AdamW):                                   # the bitsandbytes signature: load_state_dict(sd, move_to_device=True)
        is_paged = True
        page_mng = type("M", (), {"paged_tensors": []})()
        seen = {}

        def load_state_dict(self, state_dict, move_to_device=True):
            FakeBnb.seen["move_to_device"] = move_to_device
            return super().load_state_dict(state_dict)
    tr, _m, _o = _tiny_trainer(tmp_path, W, FakeBnb, 2)
    tr.train()
    ck = str(tmp_path / "checkpoint-2")
    maps, placed = [], []
    real_load = torch.load
    monkeypatch.setattr(torch, "load", lambda *a, **k: (maps.append(k.get("map_location")), real_load(*a, **k))[1])
    monkeypatch.setattr(W, "place_optimizer_state", lambda opt, **k: placed.append(opt) or opt)
    tr2, _m2, _o2 = _tiny_trainer(tmp_path, W, FakeBnb, 4)
    tr2.train(resume_from_checkpoint=ck)
    assert FakeBnb.seen["move_to_device"] is False and "cpu" in maps and placed, (FakeBnb.seen, maps)
    assert tr2.state.global_step == 4


def test_resume_optimizer_false_restores_step_and_schedule_but_starts_a_fresh_optimizer(tmp_path, capsys):
    import torch
    import train_worker as W
    tr, _m, _o = _tiny_trainer(tmp_path, W, torch.optim.AdamW, 2)
    tr.train()
    ck = str(tmp_path / "checkpoint-2")
    saved_lr = tr.lr_scheduler.state_dict()["last_epoch"]
    tr2, _m2, o2 = _tiny_trainer(tmp_path, W, torch.optim.AdamW, 3, resume_flag=False)
    state_before = len(o2.state)
    tr2.train(resume_from_checkpoint=ck)
    out = capsys.readouterr().out
    assert tr2.state.global_step == 3 and "RESUME_OPTIMIZER=False" in out and "starts FRESH" in out
    assert saved_lr >= 2 and tr2.lr_scheduler.state_dict()["last_epoch"] >= 3                    # the LR schedule continued from the checkpoint's position, not from zero
    assert state_before == 0
    W.CFG["resume_optimizer"] = True
