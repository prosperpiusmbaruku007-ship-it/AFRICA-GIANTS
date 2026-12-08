# -*- coding: utf-8 -*-
"""Generates qwen17_kaggle/train_qwen17.ipynb (item 12, founder 2026-12-08). The notebook is the ONLY thing that trains Qwen3-14B; the cells below are its source of truth, so the notebook is re-generated, never hand-edited:

    python scripts/qwen17/make_kaggle_notebook.py

Rules it implements (each pinned in tests/test_qwen17_notebook.py):
  * PLAIN PYTHON CELLS ONLY: no line starts with '!' or '%' (installs go through subprocess).
  * QLoRA on Qwen/Qwen3-14B (NF4, fp16 compute: a T4 has no bf16), ONE writable repo: prospAprospA007/africa-giants-adapter-v17.
  * CHECKPOINT every SAVE_EVERY optimizer steps and RESUME across Kaggle sessions (12 h limit, weekly GPU quota): local dir, then a previous notebook version attached as input, then the v17 repo's checkpoints/latest.
  * SMOKE mode (about 200 rows): measures steps/sec and VRAM, exercises save + RESUME, projects full-run hours and the number of sessions, reports whether DPO would fit (DPO itself runs only with a pairs file AND memory headroom).
  * Sealed evals are never in training: the notebook reads ONLY train.jsonl / valid.jsonl from the data bundle and refuses a bundle whose receipt does not match the bytes (the receipt is written by scripts/qwen17/make_kaggle_bundle.py, which refuses unless the R50 training gate is CLEARED).
This file never runs on the GPU box; it only writes the notebook."""
import io
import json
import os

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "qwen17_kaggle", "train_qwen17.ipynb")

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md(r'''
# CHIKE qwen17: QLoRA on Qwen3-14B (Kaggle)

Plain-Python notebook. **Step 1: set `MODE = "smoke"` and run all cells** (about 200 rows: measures speed and memory, proves save + resume, projects the full run, never uploads). Read the printed `SMOKE REPORT`. **Step 2: set `MODE = "full"`** and run; if Kaggle stops the session (12 h limit or the weekly quota), attach this notebook's saved output (or rely on the v17 repo) and run again: it resumes from the newest checkpoint.

Inputs (Kaggle "Add data"): the private dataset built by `scripts/qwen17/make_kaggle_bundle.py` (train.jsonl, valid.jsonl, training_receipt.json). Kaggle secret `HF_TOKEN` (write access to the v17 repo only). Never attach any eval file.
''')

code(r'''
# CELL 1: configuration. Edit MODE only; everything else is the pinned design (docs/decisions/2026-12-05_qwen_retrain_step0_and_design.md).
import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")      # before torch is imported anywhere (less fragmentation)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")                          # the DDP workers are forked: a threaded tokenizer in the parent can deadlock a child
import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

MODE = "smoke"                       # "smoke" or "full"
BASE_MODEL = "Qwen/Qwen3-14B"
ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v17"     # the ONLY repo this notebook may write to
DATA_HINT = "qwen17"                 # a /kaggle/input dataset directory whose path contains this
MAX_SEQ = 2560                       # rows longer than this are DROPPED and counted, never truncated (a cut answer teaches a cut answer)
LORA_R, LORA_ALPHA, LORA_DROPOUT = 64, 128, 0.05
LEARNING_RATE = 1e-4
EPOCHS = 2
GLOBAL_BATCH_ROWS = 16               # rows per optimizer step whatever the GPU count (two DDP ranks accumulate 8 micro-batches each)
PARALLEL = "ddp"                     # "ddp": one full NF4 copy per T4, two processes (notebook_launcher). "split": the fallback, layers spread over both T4s in ONE process. "single": one GPU
PER_DEVICE_BATCH = 1
WARMUP_RATIO = 0.03
WEIGHT_DECAY = 0.01
SAVE_EVERY = 100                     # optimizer steps between checkpoints
EVAL_EVERY = 200
EVAL_ROWS = 150                      # a FIXED slice of valid.jsonl for in-training eval (a full valid pass costs about 20 min)
SMOKE_ROWS = 200
SMOKE_SAVE_EVERY = 4
SESSION_LIMIT_HOURS = 11.0           # Kaggle stops a session at 12 h; stop cleanly with a saved checkpoint before that
WEEKLY_QUOTA_HOURS = 30.0            # verify on your account (Settings > Accelerator quota)
CKPT_DIR = "/kaggle/working/ckpt"
PUSH_CHECKPOINTS = True              # full mode only: mirror the newest checkpoint to ADAPTER_REPO/checkpoints/latest
RUN_DPO = False                      # only used when DPO_PAIRS exists AND the smoke report says memory allows
DPO_PAIRS = "/kaggle/input/qwen17-dpo/dpo_pairs.jsonl"
SEED = 17

assert MODE in ("smoke", "full"), MODE
assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v17", "the notebook may write to the v17 adapter repo only"
SESSION_START = time.time()
print("MODE", MODE, "| base", BASE_MODEL, "| repo", ADAPTER_REPO)
''')

code(r'''
# CELL 2: packages and GPU. No shell escapes: pip runs through subprocess. Qwen3 needs transformers >= 4.51.
# THE GPUS ARE PROBED WITH nvidia-smi, NOT torch.cuda: touching CUDA in THIS process stops accelerate.notebook_launcher from forking the two DDP workers (it refuses to start once CUDA is initialised).
def ensure_packages():
    import importlib.metadata as md
    from packaging.version import Version
    need = {"transformers": "4.51.0", "peft": "0.14.0", "bitsandbytes": "0.45.0", "accelerate": "1.0.0", "huggingface_hub": "0.25.0", "sentencepiece": "0.2.0"}
    missing = []
    for pkg, minv in need.items():
        try:
            have = md.version(pkg)
        except md.PackageNotFoundError:
            have = None
        if have is None or Version(have) < Version(minv):
            missing.append(pkg + ">=" + minv)
    if missing:
        print("installing:", missing)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + missing, check=True)
        print("packages changed: if an import below fails with an old version, use Run > Restart session once, then run all again.")


def parse_gpu_probe(text):
    """nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv,noheader,nounits  ->  [(name, total_gb, compute_capability_major)]."""
    gpus = []
    for line in text.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        gpus.append((parts[0], float(parts[1]) / 1024.0, int(float(parts[2]))))
    return gpus


def use_bf16(cc_major):
    """Native bf16 needs compute capability >= 8. torch.cuda.is_bf16_supported() returns True on a T4 (emulated, slow), so it is NOT used."""
    return cc_major >= 8


ensure_packages()
import torch                                  # importing torch does not initialise CUDA; calling torch.cuda.* in this process would
GPUS = parse_gpu_probe(subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout)
assert GPUS, "no GPU: set the notebook accelerator to GPU T4 x2"
N_GPU = len(GPUS)
GPU_NAME = GPUS[0][0]
GPU_TOTAL_GB = min(g[1] for g in GPUS)
USE_BF16 = all(use_bf16(g[2]) for g in GPUS)
if PARALLEL == "ddp" and N_GPU < 2:
    print("PARALLEL = ddp needs 2 GPUs, found", N_GPU, ": running single")
    PARALLEL = "single"
N_PROC = N_GPU if PARALLEL == "ddp" else 1
print("GPU", GPU_NAME, "x", N_GPU, "| %.1f GB each" % GPU_TOTAL_GB, "| compute capability", [g[2] for g in GPUS], "| bf16:", USE_BF16, "| PARALLEL", PARALLEL, "| processes", N_PROC)
''')

code(r'''
# CELL 3: the data bundle and its receipt. The notebook reads ONLY train.jsonl and valid.jsonl, and only if the receipt (written by make_kaggle_bundle.py after the R50 training gate cleared)
# matches their bytes. No eval file is ever opened here: sealed evals cannot reach training through this notebook.
def find_data_dir():
    hits = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/training_receipt.json", recursive=True) if DATA_HINT in p.lower()]
    assert hits, "no training_receipt.json under /kaggle/input/*" + DATA_HINT + "*: add the bundle dataset"
    return sorted(hits)[0]


DATA_DIR = find_data_dir()
RECEIPT = json.load(open(os.path.join(DATA_DIR, "training_receipt.json"), encoding="utf-8"))
h = hashlib.sha256()
for fn in ("train.jsonl", "valid.jsonl"):
    with open(os.path.join(DATA_DIR, fn), "rb") as f:
        h.update(f.read())
assert h.hexdigest() == RECEIPT["dataset_sha256"], "the bundle's bytes do not match its receipt: rebuild the bundle"
SMOKE_BUNDLE = RECEIPT.get("training_gate") == "SMOKE_ONLY_NOT_CLEARED"      # a 200-row speed/memory/resume bundle (make_kaggle_bundle.py --smoke): NOT the R50-gated dataset
if SMOKE_BUNDLE:
    assert MODE == "smoke", "this bundle is a SMOKE bundle (the R50 training gate is not cleared for it): MODE must be smoke; a full run needs the gated bundle"
    assert RECEIPT.get("full_train_rows"), "a smoke receipt must carry full_train_rows (the projection needs it)"
else:
    assert RECEIPT.get("training_gate") == "CLEARED" and RECEIPT.get("audit_failures") == 0, RECEIPT
assert RECEIPT.get("sealed_eval_files_in_bundle") == [], "a sealed eval file is in the bundle"


def read_rows(name):
    rows = []
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


TRAIN_ROWS, VALID_ROWS = read_rows("train.jsonl"), read_rows("valid.jsonl")
assert len(TRAIN_ROWS) == RECEIPT["train_rows"] and len(VALID_ROWS) == RECEIPT["valid_rows"], "row counts differ from the receipt"
for r in TRAIN_ROWS[:50] + VALID_ROWS[:50]:
    assert r["messages"][-1]["role"] == "assistant" and "eval_set" not in r, "unexpected row shape"
print("bundle OK: sha256", RECEIPT["dataset_sha256"][:12], "| train", len(TRAIN_ROWS), "| valid", len(VALID_ROWS), "| gate", RECEIPT["training_gate"])
''')

code(r'''
# CELL 4: tokenizer, label masking, template self-check. The loss is on the ASSISTANT reply only. The prompt side is the production form (Qwen3 chat template with thinking OFF, as chike-core serves it).
from transformers import AutoTokenizer

TOK = AutoTokenizer.from_pretrained(BASE_MODEL)
if TOK.pad_token is None:
    TOK.pad_token = TOK.eos_token


def render(messages):
    """(prompt_text, full_text). Built from the template's own generation prompt, so training sees exactly what serving prefixes."""
    prompt = TOK.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    full = prompt + messages[-1]["content"] + "<|im_end|>\n"
    return prompt, full


def template_self_check(rows, n=5):
    """The full-conversation template must equal prompt + reply (+ the end token). If a transformers update changes Qwen3's template, STOP here, not after a session of training."""
    for r in rows[:n]:
        prompt, full = render(r["messages"])
        whole = TOK.apply_chat_template(r["messages"], tokenize=False, enable_thinking=False)
        assert whole.rstrip("\n") == full.rstrip("\n"), "chat template mismatch:\n" + whole[-300:] + "\n----\n" + full[-300:]
    print("template self-check OK on", n, "rows")


template_self_check(TRAIN_ROWS)


def encode(row):
    prompt, full = render(row["messages"])
    p_ids = TOK(prompt, add_special_tokens=False)["input_ids"]
    f_ids = TOK(full, add_special_tokens=False)["input_ids"]
    if f_ids[:len(p_ids)] != p_ids:                       # a tokenisation boundary moved: refuse the row rather than mask the wrong span
        return None
    labels = [-100] * len(p_ids) + f_ids[len(p_ids):]
    return {"input_ids": f_ids, "labels": labels, "attention_mask": [1] * len(f_ids)}


def encode_all(rows, label):
    out, too_long, boundary = [], 0, 0
    for r in rows:
        e = encode(r)
        if e is None:
            boundary += 1
        elif len(e["input_ids"]) > MAX_SEQ:
            too_long += 1
        else:
            out.append(e)
    print(label, "encoded", len(out), "of", len(rows), "| dropped too long", too_long, "| dropped tokenisation boundary", boundary)
    return out


t0 = time.time()
ALL_TRAIN = encode_all(TRAIN_ROWS, "train")
ALL_VALID = encode_all(VALID_ROWS, "valid")
LENS = sorted(len(e["input_ids"]) for e in ALL_TRAIN)
AVG_TOKENS = sum(LENS) / len(LENS)
print("tokens per row: p50 %d p95 %d max %d avg %.0f | encode %.0fs" % (LENS[len(LENS) // 2], LENS[int(len(LENS) * 0.95)], LENS[-1], AVG_TOKENS, time.time() - t0))
assert len(ALL_TRAIN) >= 0.98 * len(TRAIN_ROWS), "more than 2 percent of the rows were dropped (too long or a boundary): raise MAX_SEQ or fix the data, do not train on the rest silently"
''')

code(r'''
# CELL 5: model (NF4) + LoRA, as a FUNCTION run inside each worker process (bitsandbytes must not be imported in this process before notebook_launcher forks, and each DDP rank loads its own full copy).
# Deliberately NOT peft.prepare_model_for_kbit_training: it casts every non-quantised tensor to fp32 (about 6 GB for Qwen3-14B's embeddings and head) and a T4 has 15 GB.
def reply_only_forward(self, input_ids=None, attention_mask=None, labels=None, num_items_in_batch=None, **kw):
    """REPLY-ONLY LOGITS (founder 2026-12-08). Replaces Qwen3ForCausalLM.forward when labels are given: the lm_head runs ONLY on the hidden states at positions whose next-token label is a reply token, so the full-vocab fp32 logits
    over the prompt (a 2,000-token row x 151,936 vocab = about 2.3 GB) are never built. The loss is the standard shifted cross-entropy with ignore_index=-100: summed and divided by `num_items_in_batch` when the Trainer passes it
    (exactly what transformers' own loss does, so gradient accumulation scales the same), else the mean."""
    import torch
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
    """Patch the INNER Qwen3ForCausalLM instance (not the PEFT wrapper): the Trainer, DDP and checkpoint saving all keep seeing an ordinary PeftModel, and the LoRA layers (injected in place) are untouched."""
    import types
    inner = peft_model.base_model.model
    inner._orig_forward = inner.forward
    inner.forward = types.MethodType(reply_only_forward, inner)
    return peft_model


def build_model(rank):
    import torch
    from transformers import AutoModelForCausalLM, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model
    dtype = torch.bfloat16 if USE_BF16 else torch.float16
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype)
    split = PARALLEL == "split" and N_GPU >= 2
    if PARALLEL == "ddp":
        device_map, max_memory = {"": rank}, None                    # each rank holds a full NF4 copy on its own GPU
    elif split:
        device_map, max_memory = "auto", {i: "7GiB" for i in range(N_GPU)}      # the fallback: layers spread over both GPUs, one runs at a time
    else:
        device_map, max_memory = {"": 0}, None
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, quantization_config=bnb, torch_dtype=dtype, device_map=device_map, max_memory=max_memory, attn_implementation="sdpa")
    if split:
        model.is_parallelizable = True                               # tells Trainer not to wrap the model in DataParallel
        model.model_parallel = True
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    lora = LoraConfig(r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=LORA_DROPOUT, bias="none", task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(model, lora)
    install_reply_only_forward(model)
    if rank == 0:
        model.print_trainable_parameters()
    return model
''')

code(r'''
# CELL 6: trainer pieces: collator, session timer, checkpoint mirror, resume discovery, arguments. Everything here is import-safe before the DDP fork (no bitsandbytes, no CUDA).
import random

from transformers import Trainer, TrainerCallback, TrainingArguments


def collate(batch):
    import torch
    n = max(len(b["input_ids"]) for b in batch)
    pad = TOK.pad_token_id
    return {"input_ids": torch.tensor([b["input_ids"] + [pad] * (n - len(b["input_ids"])) for b in batch]),
            "attention_mask": torch.tensor([b["attention_mask"] + [0] * (n - len(b["attention_mask"])) for b in batch]),
            "labels": torch.tensor([b["labels"] + [-100] * (n - len(b["labels"])) for b in batch])}


class ListDataset(torch.utils.data.Dataset):
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def newest_checkpoint(root):
    cks = [p for p in glob.glob(os.path.join(root, "checkpoint-*")) if os.path.isdir(p) and os.path.exists(os.path.join(p, "trainer_state.json"))]
    return max(cks, key=lambda p: int(p.rsplit("-", 1)[1])) if cks else None


def find_resume():
    """Newest checkpoint among: this session's CKPT_DIR, a previous notebook version attached as input (<input>/**/ckpt/checkpoint-N), the v17 repo's checkpoints/latest. Called ONCE in the main process
    (the DDP workers receive the path), so two ranks never download the same checkpoint."""
    found = []
    local = newest_checkpoint(CKPT_DIR)
    if local:
        found.append(("local", local))
    for root in glob.glob("/kaggle/input/**/ckpt", recursive=True):
        c = newest_checkpoint(root)
        if c:
            found.append(("attached input", c))
    if MODE == "full":
        try:
            from huggingface_hub import snapshot_download
            d = snapshot_download(repo_id=ADAPTER_REPO, allow_patterns=["checkpoints/latest/*"], local_dir="/kaggle/working/hf_resume", token=hf_token())
            c = os.path.join(d, "checkpoints", "latest")
            if os.path.exists(os.path.join(c, "trainer_state.json")):
                found.append(("hub", c))
        except Exception as e:                       # first run: the folder does not exist yet
            print("no hub checkpoint:", type(e).__name__)
    if not found:
        return None
    step = lambda p: json.load(open(os.path.join(p, "trainer_state.json")))["global_step"]
    best = max(found, key=lambda x: step(x[1]))
    print("RESUME from", best[0], best[1], "at step", step(best[1]))
    return best[1]


def hf_token():
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        return os.environ.get("HF_TOKEN")


def mirror_checkpoint(path):
    """Full mode only, RANK 0 only: push the newest checkpoint to the v17 repo (the only writable repo) so a NEW Kaggle session can resume even without the notebook output."""
    if MODE != "full" or not PUSH_CHECKPOINTS:
        return
    assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v17"
    from huggingface_hub import HfApi
    api = HfApi(token=hf_token())
    api.create_repo(ADAPTER_REPO, private=True, exist_ok=True)
    api.upload_folder(folder_path=path, repo_id=ADAPTER_REPO, path_in_repo="checkpoints/latest", delete_patterns=["checkpoints/latest/*"], commit_message="checkpoint " + os.path.basename(path))
    print("mirrored", os.path.basename(path), "to", ADAPTER_REPO)


def any_rank(flag):
    """True on EVERY rank if it is True on ANY rank. Under DDP a rank that stops while the other trains deadlocks the collective, so the session-limit decision is made once, for everyone."""
    if N_PROC <= 1:
        return flag
    import torch
    import torch.distributed as dist
    if not (dist.is_available() and dist.is_initialized()):
        return flag
    t = torch.tensor([1.0 if flag else 0.0], device=torch.device("cuda", torch.cuda.current_device()))
    dist.all_reduce(t, op=dist.ReduceOp.MAX)
    return bool(t.item() > 0)


class SessionCallback(TrainerCallback):
    """Stops cleanly (saved checkpoint) before Kaggle's session limit, on every rank at the same step; mirrors every checkpoint (rank 0); records timing for the smoke projection."""
    def __init__(self):
        self.step_times, self.last = [], None

    def on_step_end(self, args, state, control, **kw):
        now = time.time()
        if self.last is not None:
            self.step_times.append(now - self.last)
        self.last = now
        if any_rank((now - SESSION_START) / 3600.0 > SESSION_LIMIT_HOURS):
            print("SESSION LIMIT reached at step", state.global_step, ": saving and stopping; run this notebook again to resume.")
            control.should_save = True
            control.should_training_stop = True

    def on_save(self, args, state, control, **kw):
        if not state.is_world_process_zero:
            return
        path = os.path.join(args.output_dir, "checkpoint-%d" % state.global_step)
        try:
            mirror_checkpoint(path)
        except Exception as e:                       # a failed mirror must not kill training; the local checkpoint is still there
            print("MIRROR FAILED (training continues):", type(e).__name__, e)


def grad_accum_for(n_proc):
    """Rows per optimizer step stay GLOBAL_BATCH_ROWS whatever the number of GPUs: two DDP ranks each accumulate half as many micro-batches, so the recipe (and the step count) match the one-process run."""
    return max(1, GLOBAL_BATCH_ROWS // (PER_DEVICE_BATCH * max(1, n_proc)))


def total_optimizer_steps(max_steps, n_train, epochs):
    if max_steps and max_steps > 0:
        return max_steps
    return int(math.ceil(n_train / float(GLOBAL_BATCH_ROWS))) * int(math.ceil(epochs))


def warmup_steps_for(ratio, total_steps):
    """warmup_steps from a ratio, for a transformers whose TrainingArguments has no warmup_ratio: an integer, at least 1, over the REAL total (the full run's total too, not only the smoke's)."""
    return max(1, int(round(ratio * total_steps)))


def make_args(max_steps=-1, epochs=EPOCHS, save_every=SAVE_EVERY, eval_every=EVAL_EVERY, n_train=0):
    import inspect
    kw = dict(output_dir=CKPT_DIR, per_device_train_batch_size=PER_DEVICE_BATCH, gradient_accumulation_steps=grad_accum_for(N_PROC), learning_rate=LEARNING_RATE,
              num_train_epochs=epochs, max_steps=max_steps, lr_scheduler_type="cosine", weight_decay=WEIGHT_DECAY,
              fp16=not USE_BF16, bf16=USE_BF16, optim="paged_adamw_8bit", logging_steps=5, save_strategy="steps", save_steps=save_every, save_total_limit=2,
              eval_steps=eval_every, per_device_eval_batch_size=1, report_to="none", prediction_loss_only=True, remove_unused_columns=False, seed=SEED, dataloader_num_workers=0,
              gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False})
    if N_PROC > 1:
        kw.update(ddp_find_unused_parameters=False, ddp_broadcast_buffers=False)      # LoRA only: every trainable parameter is used each step; the frozen NF4 base has no buffers worth syncing
    params = inspect.signature(TrainingArguments.__init__).parameters
    if "warmup_ratio" in params:
        kw["warmup_ratio"] = WARMUP_RATIO
    else:
        total = total_optimizer_steps(max_steps, n_train, epochs)
        kw["warmup_steps"] = warmup_steps_for(WARMUP_RATIO, total)
        print("warmup_ratio not in TrainingArguments: warmup_steps =", kw["warmup_steps"], "of", total, "optimizer steps")
    kw["eval_strategy" if "eval_strategy" in params else "evaluation_strategy"] = "steps"
    return TrainingArguments(**kw)


def make_trainer(model, train_items, valid_items, args):
    cb = SessionCallback()
    return Trainer(model=model, args=args, train_dataset=ListDataset(train_items), eval_dataset=ListDataset(valid_items), data_collator=collate, callbacks=[cb]), cb
''')

code(r'''
# CELL 7: the WORKER (runs once per process: two DDP ranks, or one process for the split / single fallbacks) and SMOKE mode. About 200 rows: speed, per-GPU VRAM, a real save, a real RESUME in a FRESH model,
# the projection of the full run, and whether DPO would fit. Never uploads.
import gc


def barrier():
    import torch.distributed as dist
    if dist.is_available() and dist.is_initialized():
        dist.barrier()


def devices_used(rank):
    return [rank] if PARALLEL == "ddp" else (list(range(N_GPU)) if PARALLEL == "split" else [0])


def worker():
    import torch
    rank = int(os.environ.get("LOCAL_RANK", "0"))
    if PARALLEL == "ddp":
        torch.cuda.set_device(rank)
    torch.manual_seed(SEED)
    if MODE == "smoke":
        run_smoke(rank)
    else:
        run_full(rank)


def run_smoke(rank):
    import torch
    sm_train, sm_valid = ALL_TRAIN[:SMOKE_ROWS], ALL_VALID[:20]
    if rank == 0:
        shutil.rmtree(CKPT_DIR, ignore_errors=True)
    barrier()
    steps_a = max(4, (SMOKE_ROWS // GLOBAL_BATCH_ROWS) - 2)         # about 10 optimizer steps
    for g in devices_used(rank):
        torch.cuda.reset_peak_memory_stats(g)
    model = build_model(rank)
    t0 = time.time()
    trainer, cb = make_trainer(model, sm_train, sm_valid, make_args(max_steps=steps_a, n_train=len(sm_train), save_every=SMOKE_SAVE_EVERY, eval_every=10 ** 6))
    trainer.train()
    wall = time.time() - t0
    losses = [h["loss"] for h in trainer.state.log_history if "loss" in h]
    peak_per_gpu = {str(g): torch.cuda.max_memory_allocated(g) / 1024 ** 3 for g in devices_used(rank)}
    sec_per_step = sum(cb.step_times) / max(1, len(cb.step_times))
    barrier()
    ck = newest_checkpoint(CKPT_DIR)
    assert ck, "no checkpoint was written"
    saved_step = json.load(open(os.path.join(ck, "trainer_state.json")))["global_step"]
    # the resume test: a FRESH model and a FRESH trainer (as in a new Kaggle session) must continue from the saved step, not from zero
    del trainer, cb, model
    gc.collect()
    torch.cuda.empty_cache()
    model2 = build_model(rank)
    trainer2, cb2 = make_trainer(model2, sm_train, sm_valid, make_args(max_steps=saved_step + 2, n_train=len(sm_train), save_every=SMOKE_SAVE_EVERY, eval_every=10 ** 6))
    trainer2.train(resume_from_checkpoint=ck)
    resumed_ok = trainer2.state.global_step == saved_step + 2 and len(cb2.step_times) <= 3
    json.dump({"rank": rank, "wall": wall, "losses": losses, "peak_per_gpu": peak_per_gpu, "sec_per_step": sec_per_step, "saved_step": saved_step, "resumed_ok": bool(resumed_ok)},
              open("/kaggle/working/smoke_rank%d.json" % rank, "w"))
    barrier()


def run_full(rank):
    model = build_model(rank)
    ev_items = ALL_VALID[:EVAL_ROWS]
    trainer, cb = make_trainer(model, ALL_TRAIN, ev_items, make_args(n_train=len(ALL_TRAIN)))
    trainer.train(resume_from_checkpoint=RESUME_PATH)
    finished = trainer.state.global_step >= trainer.state.max_steps
    print("rank", rank, "global_step", trainer.state.global_step, "of", trainer.state.max_steps, "| finished:", finished)
    if trainer.is_world_process_zero():
        if finished:
            final_dir = "/kaggle/working/adapter_final"
            trainer.model.save_pretrained(final_dir)
            TOK.save_pretrained(final_dir)
            json.dump({"base_model": BASE_MODEL, "dataset_sha256": RECEIPT["dataset_sha256"], "train_rows": len(ALL_TRAIN), "epochs": EPOCHS, "lora_r": LORA_R, "lr": LEARNING_RATE,
                       "max_seq": MAX_SEQ, "global_steps": trainer.state.global_step, "parallel": PARALLEL, "processes": N_PROC}, open(os.path.join(final_dir, "training_manifest.json"), "w"), indent=1)
            from huggingface_hub import HfApi
            assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v17"
            api = HfApi(token=hf_token())
            api.create_repo(ADAPTER_REPO, private=True, exist_ok=True)
            api.upload_folder(folder_path=final_dir, repo_id=ADAPTER_REPO, path_in_repo=".", commit_message="qwen17 adapter, dataset sha256 " + RECEIPT["dataset_sha256"][:12])
            print("UPLOADED the final adapter to", ADAPTER_REPO, "(private)")
        else:
            print("NOT FINISHED: run the notebook again (it resumes). Nothing was published as final.")
    barrier()


def launch():
    """DDP: accelerate.notebook_launcher forks N_PROC workers (this process must not have touched CUDA or imported bitsandbytes). Fallbacks run the worker in this process."""
    if PARALLEL == "ddp" and N_PROC > 1:
        from accelerate import notebook_launcher
        notebook_launcher(worker, args=(), num_processes=N_PROC, mixed_precision="no")      # fp16/bf16 is set by the Trainer arguments
    else:
        worker()


SMOKE_REPORT = {}
if MODE == "smoke":
    random.Random(SEED).shuffle(ALL_TRAIN)
    for _p in glob.glob("/kaggle/working/smoke_rank*.json"):
        os.remove(_p)
    launch()
    parts = [json.load(open(p)) for p in sorted(glob.glob("/kaggle/working/smoke_rank*.json"))]
    assert len(parts) == N_PROC, "expected %d rank reports, found %d: a worker died" % (N_PROC, len(parts))
    peak_per_gpu = {}
    for p in parts:
        peak_per_gpu.update(p["peak_per_gpu"])
    peak_max_gb, peak_sum_gb = max(peak_per_gpu.values()), sum(peak_per_gpu.values())
    print("VRAM peak per GPU (GB):", {k: round(v, 2) for k, v in sorted(peak_per_gpu.items())}, "| max %.2f | summed %.2f" % (peak_max_gb, peak_sum_gb))
    r0 = [p for p in parts if p["rank"] == 0][0]
    sec_per_step, losses = r0["sec_per_step"], r0["losses"]
    tok_s = GLOBAL_BATCH_ROWS * AVG_TOKENS / sec_per_step
    n_full = int(RECEIPT["full_train_rows"]) if SMOKE_BUNDLE else len(ALL_TRAIN)        # a smoke bundle holds 200 rows; the projection uses the real dataset size from its receipt
    steps_1 = math.ceil(n_full / GLOBAL_BATCH_ROWS)
    hours_1, hours_full = steps_1 * sec_per_step / 3600.0, steps_1 * EPOCHS * sec_per_step / 3600.0
    sessions = math.ceil(hours_full / (SESSION_LIMIT_HOURS - 0.5))
    weeks = math.ceil(hours_full / WEEKLY_QUOTA_HOURS)
    dpo_headroom_ok = (peak_max_gb * 1.6) < GPU_TOTAL_GB
    SMOKE_REPORT = {
        "gpu": GPU_NAME, "n_gpu": N_GPU, "parallel": PARALLEL, "processes": N_PROC, "bf16": USE_BF16, "vram_total_gb_each": round(GPU_TOTAL_GB, 1),
        "vram_peak_gb_per_gpu": {k: round(v, 2) for k, v in sorted(peak_per_gpu.items())}, "vram_peak_gb_max": round(peak_max_gb, 2), "vram_peak_gb_summed": round(peak_sum_gb, 2),
        "sec_per_optimizer_step": round(sec_per_step, 1), "tokens_per_sec": round(tok_s), "avg_tokens_per_row": round(AVG_TOKENS),
        "loss_first": round(losses[0], 3) if losses else None, "loss_last": round(losses[-1], 3) if losses else None,
        "loss_finite": bool(losses) and all(math.isfinite(x) for x in losses), "checkpoint_saved_at_step": r0["saved_step"], "resume_ok": all(p["resumed_ok"] for p in parts),
        "full_run_rows": n_full, "full_run_steps_per_epoch": steps_1, "hours_1_epoch": round(hours_1, 1), "full_run_hours": round(hours_full, 1), "epochs": EPOCHS, "sessions_needed": sessions,
        "weekly_quota_hours": WEEKLY_QUOTA_HOURS, "weeks_of_quota_needed": weeks, "fits_one_week": hours_full <= WEEKLY_QUOTA_HOURS,
        "dpo_memory_allows": bool(dpo_headroom_ok), "dpo_pairs_file_exists": os.path.exists(DPO_PAIRS), "smoke_wall_seconds": round(r0["wall"])}
    PASS = SMOKE_REPORT["loss_finite"] and SMOKE_REPORT["resume_ok"] and peak_max_gb < GPU_TOTAL_GB * 0.95
    print("SMOKE REPORT")
    for k, v in SMOKE_REPORT.items():
        print("  %-28s %s" % (k, v))
    if not SMOKE_REPORT["fits_one_week"]:
        print("  NOTE: the full run (%.1f h, %d epoch(s)) exceeds the weekly quota (%.0f h): it needs about %d week(s) of quota; lower EPOCHS (1 epoch = %.1f h) or shorten the rows, then decide before starting." % (hours_full, EPOCHS, WEEKLY_QUOTA_HOURS, weeks, hours_1))
    if not SMOKE_REPORT["dpo_pairs_file_exists"]:
        print("  DPO: no preference-pairs file exists (none has been authored); memory allows it: %s. Not run." % dpo_headroom_ok)
    print("SMOKE", "PASS" if PASS else "FAIL")
    json.dump(SMOKE_REPORT, open("/kaggle/working/smoke_report.json", "w"), indent=1)
else:
    print("MODE is full: the smoke cell is skipped.")
''')

code(r'''
# CELL 8: FULL mode. Resumes from the newest checkpoint (local, attached input, or the v17 repo; found ONCE here and handed to the workers); stops cleanly before the session limit on every rank;
# rank 0 uploads the final adapter to the v17 repo only.
RESUME_PATH = None
if MODE == "full":
    random.Random(SEED).shuffle(ALL_TRAIN)
    RESUME_PATH = find_resume()
    launch()
else:
    print("MODE is smoke: the full-run cell is skipped.")
''')

code(r'''
# CELL 9: DPO, gated. It runs only when ALL hold: RUN_DPO is True, a preference-pairs file exists (none has been authored yet), the smoke report said memory allows it, and the SFT run finished.
# No preference data exists today, so this cell prints the reason and does nothing.
def dpo_gate():
    reasons = []
    if not RUN_DPO:
        reasons.append("RUN_DPO is False")
    if not os.path.exists(DPO_PAIRS):
        reasons.append("no preference-pairs file at " + DPO_PAIRS)
    if MODE != "full":
        reasons.append("not in full mode")
    return reasons


_why = dpo_gate()
if _why:
    print("DPO not run:", "; ".join(_why))
else:
    print("DPO gate open, but the DPO trainer is deliberately not written until preference pairs exist and are approved; stopping here.")
''')


def build():
    cells = []
    for kind, src in CELLS:
        lines = src.split("\n")
        body = [l + "\n" for l in lines[:-1]] + [lines[-1]]
        cell = {"cell_type": kind, "metadata": {}, "source": body}
        if kind == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cells.append(cell)
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    nb = build()
    print("wrote", OUT, "|", len(nb["cells"]), "cells")
