# -*- coding: utf-8 -*-
# THE QWEN17 TRAINING WORKER. The Kaggle notebook (scripts/qwen17/make_kaggle_notebook.py) embeds THIS FILE, writes it to /kaggle/working/train_worker.py and launches it as a SEPARATE PROCESS:
#
#     python -m torch.distributed.run --nproc_per_node=2 /kaggle/working/train_worker.py --config /kaggle/working/worker_config.json      (PARALLEL = "ddp")
#     python /kaggle/working/train_worker.py --config /kaggle/working/worker_config.json                                                  (PARALLEL = "split" or "single")
#
# WHY A SEPARATE PROCESS (smoke #4, 2026-12-08): accelerate.notebook_launcher forks workers from the notebook kernel and refuses once ANY library known to initialise the device (bitsandbytes) has been imported there,
# and the parent notebook had also touched CUDA. A fresh `torch.distributed.run` launch has no such constraint, so the parent notebook never imports torch / transformers / peft / bitsandbytes at all.
#
# Everything model-related lives HERE: tokenizer, encoding, model, LoRA, the reply-only loss, the Trainer, smoke and full modes, checkpoint mirroring (rank 0 only), the synchronised session-limit stop, resume.
# All configuration comes from the JSON file (no module-level constants to drift from the notebook). Importing this module touches no GPU (tests/test_qwen17_notebook_ddp.py imports it on CPU).
import argparse
import gc
import glob
import json
import math
import os
import random
import shutil
import sys
import time

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")      # before torch is imported (less fragmentation)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import torch  # noqa: E402

CFG = {}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# pure helpers (tested on CPU)
def grad_accum_for(global_rows, per_device_batch, n_proc):
    # Rows per optimizer step stay `global_rows` whatever the number of processes: two DDP ranks each accumulate half as many micro-batches.
    return max(1, global_rows // (per_device_batch * max(1, n_proc)))


def total_optimizer_steps(max_steps, n_train, epochs, global_rows):
    if max_steps and max_steps > 0:
        return max_steps
    return int(math.ceil(n_train / float(global_rows))) * int(math.ceil(epochs))


def warmup_steps_for(ratio, total_steps):
    # warmup_steps from a ratio, for a transformers whose TrainingArguments has no warmup_ratio: an integer, at least 1, over the REAL total (the full run's total too, not only the smoke's).
    return max(1, int(round(ratio * total_steps)))


def newest_checkpoint(root):
    cks = [p for p in glob.glob(os.path.join(root, "checkpoint-*")) if os.path.isdir(p) and os.path.exists(os.path.join(p, "trainer_state.json"))]
    return max(cks, key=lambda p: int(p.rsplit("-", 1)[1])) if cks else None


def reply_only_forward(self, input_ids=None, attention_mask=None, labels=None, num_items_in_batch=None, **kw):
    # REPLY-ONLY LOGITS (founder 2026-12-08). Replaces Qwen3ForCausalLM.forward when labels are given: the lm_head runs ONLY on the hidden states at positions whose next-token label is a reply token, so the full-vocab
    # fp32 logits over the prompt (a 2,000-token row x 151,936 vocab = about 2.3 GB) are never built. The loss is the standard shifted cross-entropy with ignore_index=-100: summed and divided by `num_items_in_batch`
    # when the Trainer passes it (exactly what transformers' own loss does, so gradient accumulation scales the same), else the mean.
    from transformers.modeling_outputs import CausalLMOutputWithPast
    if labels is None:
        return self._orig_forward(input_ids=input_ids, attention_mask=attention_mask, num_items_in_batch=num_items_in_batch, **kw)
    hidden = self.model(input_ids=input_ids, attention_mask=attention_mask, use_cache=False).last_hidden_state
    shift = labels[:, 1:].to(hidden.device)
    keep = shift != -100
    h = hidden[:, :-1][keep]                                           # (n_reply_tokens, hidden)
    logits = self.lm_head(h).float()
    target = shift[keep].to(logits.device)
    if num_items_in_batch is None:
        loss = torch.nn.functional.cross_entropy(logits, target)
    else:
        loss = torch.nn.functional.cross_entropy(logits, target, reduction="sum") / num_items_in_batch
    return CausalLMOutputWithPast(loss=loss)


def install_reply_only_forward(peft_model):
    # Patch the INNER Qwen3ForCausalLM instance (not the PEFT wrapper): the Trainer, DDP and checkpoint saving all keep seeing an ordinary PeftModel; the LoRA layers (injected in place) are untouched.
    import types
    inner = peft_model.base_model.model
    inner._orig_forward = inner.forward
    inner.forward = types.MethodType(reply_only_forward, inner)
    return peft_model


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# environment
def rank_info():
    return int(os.environ.get("RANK", "0")), int(os.environ.get("LOCAL_RANK", "0")), int(os.environ.get("WORLD_SIZE", "1"))


def barrier():
    import torch.distributed as dist
    if dist.is_available() and dist.is_initialized():
        dist.barrier()


def any_rank(flag, world):
    # True on EVERY rank if it is True on ANY rank. Under DDP a rank that stops while the other trains deadlocks the collective, so the session-limit decision is made once, for everyone.
    if world <= 1:
        return flag
    import torch.distributed as dist
    if not (dist.is_available() and dist.is_initialized()):
        return flag
    t = torch.tensor([1.0 if flag else 0.0], device=torch.device("cuda", torch.cuda.current_device()))
    dist.all_reduce(t, op=dist.ReduceOp.MAX)
    return bool(t.item() > 0)


def devices_used(local):
    if CFG["parallel"] == "ddp":
        return [local]
    return list(range(CFG["n_gpu"])) if CFG["parallel"] == "split" else [0]


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# data
def read_rows(name):
    rows = []
    with open(os.path.join(CFG["data_dir"], name), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


class Encoder:
    def __init__(self, tok):
        self.tok = tok

    def render(self, messages):
        # (prompt_text, full_text). Built from the template's own generation prompt, so training sees exactly what serving prefixes (Qwen3 chat template, thinking OFF).
        prompt = self.tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return prompt, prompt + messages[-1]["content"] + "<|im_end|>\n"

    def self_check(self, rows, n=5):
        for r in rows[:n]:
            prompt, full = self.render(r["messages"])
            whole = self.tok.apply_chat_template(r["messages"], tokenize=False, enable_thinking=False)
            assert whole.rstrip("\n") == full.rstrip("\n"), "chat template mismatch:\n" + whole[-300:] + "\n----\n" + full[-300:]

    def encode(self, row):
        prompt, full = self.render(row["messages"])
        p_ids = self.tok(prompt, add_special_tokens=False)["input_ids"]
        f_ids = self.tok(full, add_special_tokens=False)["input_ids"]
        if f_ids[:len(p_ids)] != p_ids:                       # a tokenisation boundary moved: refuse the row rather than mask the wrong span
            return None
        return {"input_ids": f_ids, "labels": [-100] * len(p_ids) + f_ids[len(p_ids):], "attention_mask": [1] * len(f_ids)}

    def encode_all(self, rows, label):
        out, too_long, boundary = [], 0, 0
        for r in rows:
            e = self.encode(r)
            if e is None:
                boundary += 1
            elif len(e["input_ids"]) > CFG["max_seq"]:
                too_long += 1
            else:
                out.append(e)
        print(label, "encoded", len(out), "of", len(rows), "| dropped too long", too_long, "| dropped tokenisation boundary", boundary, flush=True)
        return out, {"too_long": too_long, "boundary": boundary}


class ListDataset(torch.utils.data.Dataset):
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def make_collate(pad_id):
    def collate(batch):
        n = max(len(b["input_ids"]) for b in batch)
        return {"input_ids": torch.tensor([b["input_ids"] + [pad_id] * (n - len(b["input_ids"])) for b in batch]),
                "attention_mask": torch.tensor([b["attention_mask"] + [0] * (n - len(b["attention_mask"])) for b in batch]),
                "labels": torch.tensor([b["labels"] + [-100] * (n - len(b["labels"])) for b in batch])}
    return collate


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# model
def build_model(local):
    # Deliberately NOT peft.prepare_model_for_kbit_training: it casts every non-quantised tensor to fp32 (about 6 GB for Qwen3-14B's embeddings and head) and a T4 has 15 GB.
    from transformers import AutoModelForCausalLM, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model
    dtype = torch.bfloat16 if CFG["use_bf16"] else torch.float16
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype)
    split = CFG["parallel"] == "split" and CFG["n_gpu"] >= 2
    if CFG["parallel"] == "ddp":
        device_map, max_memory = {"": local}, None                    # each rank holds a full NF4 copy on its own GPU
    elif split:
        device_map, max_memory = "auto", {i: "7GiB" for i in range(CFG["n_gpu"])}      # the fallback: layers spread over both GPUs, one runs at a time
    else:
        device_map, max_memory = {"": 0}, None
    model = AutoModelForCausalLM.from_pretrained(CFG["base_model"], quantization_config=bnb, torch_dtype=dtype, device_map=device_map, max_memory=max_memory, attn_implementation="sdpa")
    if split:
        model.is_parallelizable = True                               # tells Trainer not to wrap the model in DataParallel
        model.model_parallel = True
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    lora = LoraConfig(r=CFG["lora_r"], lora_alpha=CFG["lora_alpha"], lora_dropout=CFG["lora_dropout"], bias="none", task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(model, lora)
    install_reply_only_forward(model)
    if local == 0:
        model.print_trainable_parameters()
    return model


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# trainer
def hf_token():
    return os.environ.get("HF_TOKEN")                                # the notebook puts the Kaggle secret in this process's environment; it is never written to disk


def mirror_checkpoint(path):
    # Full mode only, RANK 0 only: push the newest checkpoint to the v17 repo (the only writable repo) so a NEW Kaggle session can resume even without the notebook output.
    if CFG["mode"] != "full" or not CFG["push_checkpoints"]:
        return
    assert CFG["adapter_repo"] == "prospAprospA007/africa-giants-adapter-v17"
    from huggingface_hub import HfApi
    api = HfApi(token=hf_token())
    api.create_repo(CFG["adapter_repo"], private=True, exist_ok=True)
    api.upload_folder(folder_path=path, repo_id=CFG["adapter_repo"], path_in_repo="checkpoints/latest", delete_patterns=["checkpoints/latest/*"], commit_message="checkpoint " + os.path.basename(path))
    print("mirrored", os.path.basename(path), "to", CFG["adapter_repo"], flush=True)


def make_callback_class():
    from transformers import TrainerCallback

    class SessionCallback(TrainerCallback):
        # Stops cleanly (saved checkpoint) before Kaggle's session limit, on every rank at the same step; mirrors every checkpoint (rank 0); records timing for the smoke projection.
        def __init__(self, world):
            self.step_times, self.last, self.world = [], None, world

        def on_step_end(self, args, state, control, **kw):
            now = time.time()
            if self.last is not None:
                self.step_times.append(now - self.last)
            self.last = now
            if any_rank((now - CFG["session_start"]) / 3600.0 > CFG["session_limit_hours"], self.world):
                print("SESSION LIMIT reached at step", state.global_step, ": saving and stopping; run this notebook again to resume.", flush=True)
                control.should_save = True
                control.should_training_stop = True

        def on_save(self, args, state, control, **kw):
            if not state.is_world_process_zero:
                return
            path = os.path.join(args.output_dir, "checkpoint-%d" % state.global_step)
            try:
                mirror_checkpoint(path)
            except Exception as e:                       # a failed mirror must not kill training; the local checkpoint is still there
                print("MIRROR FAILED (training continues):", type(e).__name__, e, flush=True)
    return SessionCallback


def make_args(world, max_steps=-1, epochs=None, save_every=None, eval_every=None, n_train=0):
    import inspect
    from transformers import TrainingArguments
    epochs = CFG["epochs"] if epochs is None else epochs
    save_every = CFG["save_every"] if save_every is None else save_every
    eval_every = CFG["eval_every"] if eval_every is None else eval_every
    use_bf16 = CFG["use_bf16"]
    kw = dict(output_dir=CFG["ckpt_dir"], per_device_train_batch_size=CFG["per_device_batch"], gradient_accumulation_steps=grad_accum_for(CFG["global_batch_rows"], CFG["per_device_batch"], world),
              learning_rate=CFG["lr"], num_train_epochs=epochs, max_steps=max_steps, lr_scheduler_type="cosine", weight_decay=CFG["weight_decay"],
              fp16=not use_bf16, bf16=use_bf16, optim="paged_adamw_8bit", logging_steps=5, save_strategy="steps", save_steps=save_every, save_total_limit=2,
              eval_steps=eval_every, per_device_eval_batch_size=1, report_to="none", prediction_loss_only=True, remove_unused_columns=False, seed=CFG["seed"], dataloader_num_workers=0,
              gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False})
    if world > 1:
        kw.update(ddp_find_unused_parameters=False, ddp_broadcast_buffers=False)      # LoRA only: every trainable parameter is used each step; the frozen NF4 base has no buffers worth syncing
    params = inspect.signature(TrainingArguments.__init__).parameters
    if "warmup_ratio" in params:
        kw["warmup_ratio"] = CFG["warmup_ratio"]
    else:
        total = total_optimizer_steps(max_steps, n_train, epochs, CFG["global_batch_rows"])
        kw["warmup_steps"] = warmup_steps_for(CFG["warmup_ratio"], total)
        print("warmup_ratio not in TrainingArguments: warmup_steps =", kw["warmup_steps"], "of", total, "optimizer steps", flush=True)
    kw["eval_strategy" if "eval_strategy" in params else "evaluation_strategy"] = "steps"
    return TrainingArguments(**kw)


def make_trainer(model, train_items, valid_items, args, collate, world):
    from transformers import Trainer
    cb = make_callback_class()(world)
    return Trainer(model=model, args=args, train_dataset=ListDataset(train_items), eval_dataset=ListDataset(valid_items), data_collator=collate, callbacks=[cb]), cb


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# modes
def free_gpu(*objs):
    # Safety net (smoke #5 OOM): drop every reference, collect, empty the cache. The real protection is that a process never holds two models: the resume test is a SECOND LAUNCH.
    del objs
    gc.collect()
    torch.cuda.empty_cache()


def smoke_subset(enc_train, enc_valid):
    # The smoke bundle holds exactly SMOKE_ROWS train rows (the 20 LONGEST rows of the full dataset that survive MAX_SEQ plus random ones); one epoch of them is SMOKE_ROWS // GLOBAL_BATCH_ROWS optimizer steps, so the
    # sampler visits EVERY row once, the longest included, and the phase-A peak is the peak of the real worst case.
    n = CFG["smoke_rows"]
    return enc_train[:n], enc_valid[:20], max(4, n // CFG["global_batch_rows"])


def run_smoke_train(local, rank, world, enc_train, enc_valid, collate, stats):
    # PHASE A of the smoke test: train, save checkpoints, report speed and per-GPU peaks. Only ONE model is ever loaded in this process.
    sm_train, sm_valid, steps_a = smoke_subset(enc_train, enc_valid)
    for g in devices_used(local):
        torch.cuda.reset_peak_memory_stats(g)
    model = build_model(local)
    t0 = time.time()
    trainer, cb = make_trainer(model, sm_train, sm_valid, make_args(world, max_steps=steps_a, n_train=len(sm_train), save_every=CFG["smoke_save_every"], eval_every=10 ** 6), collate, world)
    trainer.train()
    wall = time.time() - t0
    losses = [h["loss"] for h in trainer.state.log_history if "loss" in h]
    peak_alloc = {str(g): torch.cuda.max_memory_allocated(g) / 1024 ** 3 for g in devices_used(local)}
    peak_reserved = {str(g): torch.cuda.max_memory_reserved(g) / 1024 ** 3 for g in devices_used(local)}
    sec_per_step = sum(cb.step_times) / max(1, len(cb.step_times))
    ck = newest_checkpoint(CFG["ckpt_dir"])
    assert ck, "no checkpoint was written"
    saved_step = json.load(open(os.path.join(ck, "trainer_state.json")))["global_step"]
    rep = {"phase": "train", "rank": rank, "wall": wall, "losses": losses, "peak_allocated_gb": peak_alloc, "peak_reserved_gb": peak_reserved, "sec_per_step": sec_per_step, "steps": steps_a,
           "saved_step": saved_step, "world": world}
    rep.update(stats)
    json.dump(rep, open(os.path.join(CFG["out_dir"], "smoke_rank%d.json" % rank), "w"))
    barrier()
    free_gpu(trainer, cb, model)


def run_smoke_resume(local, rank, world, enc_train, enc_valid, collate, stats):
    # PHASE B: a FRESH launch (new processes, empty GPUs, exactly like a new Kaggle session) loads the checkpoint phase A wrote and trains two more steps from it.
    sm_train, sm_valid, _steps_a = smoke_subset(enc_train, enc_valid)
    ck = CFG["resume_path"]
    assert ck and os.path.isdir(ck), "the resume phase needs the checkpoint path from phase A"
    saved_step = json.load(open(os.path.join(ck, "trainer_state.json")))["global_step"]
    for g in devices_used(local):
        torch.cuda.reset_peak_memory_stats(g)
    model = build_model(local)
    trainer, cb = make_trainer(model, sm_train, sm_valid, make_args(world, max_steps=saved_step + 2, n_train=len(sm_train), save_every=10 ** 6, eval_every=10 ** 6), collate, world)
    trainer.train(resume_from_checkpoint=ck)
    resumed_ok = trainer.state.global_step == saved_step + 2 and len(cb.step_times) <= 3
    peak_alloc = {str(g): torch.cuda.max_memory_allocated(g) / 1024 ** 3 for g in devices_used(local)}
    json.dump({"phase": "resume", "rank": rank, "resumed_ok": bool(resumed_ok), "resumed_from_step": saved_step, "global_step_after": trainer.state.global_step, "peak_allocated_gb": peak_alloc},
              open(os.path.join(CFG["out_dir"], "smoke_resume_rank%d.json" % rank), "w"))
    barrier()
    free_gpu(trainer, cb, model)


def run_full(local, rank, world, enc_train, enc_valid, collate, stats):
    model = build_model(local)
    trainer, cb = make_trainer(model, enc_train, enc_valid[:CFG["eval_rows"]], make_args(world, n_train=len(enc_train)), collate, world)
    trainer.train(resume_from_checkpoint=CFG.get("resume_path"))
    finished = trainer.state.global_step >= trainer.state.max_steps
    print("rank", rank, "global_step", trainer.state.global_step, "of", trainer.state.max_steps, "| finished:", finished, flush=True)
    if trainer.is_world_process_zero():
        if finished:
            final_dir = os.path.join(CFG["out_dir"], "adapter_final")
            trainer.model.save_pretrained(final_dir)
            enc_tok = CFG["_tok"]
            enc_tok.save_pretrained(final_dir)
            json.dump({"base_model": CFG["base_model"], "dataset_sha256": CFG["receipt_sha256"], "train_rows": len(enc_train), "epochs": CFG["epochs"], "lora_r": CFG["lora_r"], "lr": CFG["lr"],
                       "max_seq": CFG["max_seq"], "global_steps": trainer.state.global_step, "parallel": CFG["parallel"], "processes": world}, open(os.path.join(final_dir, "training_manifest.json"), "w"), indent=1)
            from huggingface_hub import HfApi
            assert CFG["adapter_repo"] == "prospAprospA007/africa-giants-adapter-v17"
            api = HfApi(token=hf_token())
            api.create_repo(CFG["adapter_repo"], private=True, exist_ok=True)
            api.upload_folder(folder_path=final_dir, repo_id=CFG["adapter_repo"], path_in_repo=".", commit_message="qwen17 adapter, dataset sha256 " + CFG["receipt_sha256"][:12])
            print("UPLOADED the final adapter to", CFG["adapter_repo"], "(private)", flush=True)
        else:
            print("NOT FINISHED: run the notebook again (it resumes). Nothing was published as final.", flush=True)
    barrier()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    a = ap.parse_args(argv)
    CFG.update(json.load(open(a.config, encoding="utf-8")))
    rank, local, world = rank_info()
    if CFG["parallel"] == "ddp":
        torch.cuda.set_device(local)
    torch.manual_seed(CFG["seed"])
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(CFG["base_model"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    CFG["_tok"] = tok
    enc = Encoder(tok)
    train_rows, valid_rows = read_rows("train.jsonl"), read_rows("valid.jsonl")
    enc.self_check(train_rows)
    enc_train, tstat = enc.encode_all(train_rows, "train")
    enc_valid, _vstat = enc.encode_all(valid_rows, "valid")
    lens = sorted(len(e["input_ids"]) for e in enc_train)
    avg = sum(lens) / len(lens)
    print("tokens per row: p50 %d p95 %d max %d avg %.0f" % (lens[len(lens) // 2], lens[int(len(lens) * 0.95)], lens[-1], avg), flush=True)
    assert len(enc_train) >= 0.98 * len(train_rows), "more than 2 percent of the rows were dropped (too long or a boundary): raise MAX_SEQ or fix the data, do not train on the rest silently"
    random.Random(CFG["seed"]).shuffle(enc_train)
    stats = {"avg_tokens": avg, "p50_tokens": lens[len(lens) // 2], "p95_tokens": lens[int(len(lens) * 0.95)], "max_tokens": lens[-1], "train_encoded": len(enc_train), "train_rows": len(train_rows), "dropped": tstat}
    collate = make_collate(tok.pad_token_id)
    phase = CFG.get("phase") or ("full" if CFG["mode"] == "full" else "train")
    if phase == "train":
        run_smoke_train(local, rank, world, enc_train, enc_valid, collate, stats)
    elif phase == "resume":
        run_smoke_resume(local, rank, world, enc_train, enc_valid, collate, stats)
    else:
        run_full(local, rank, world, enc_train, enc_valid, collate, stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
