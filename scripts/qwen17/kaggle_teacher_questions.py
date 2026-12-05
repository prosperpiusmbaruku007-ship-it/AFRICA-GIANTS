# -*- coding: utf-8 -*-
"""KAGGLE SCRIPT (plain Python: no ! lines, no % magics): QWEN17 TEACHER STAGE, QUESTION GENERATION ONLY. Run it as a script in a Kaggle GPU session (T4 x2 or P100, Internet on).

WHAT IT DOES: clones the repo, builds the fact plan from the 224 served index rows, asks the BASE model (Qwen/Qwen3-14B, 4-bit) for realistic Swahili user questions per (fact, ask type, register), then keeps only the
candidates that pass the builder's checkers + the realism filter + the sealed-overlap guards (exact, 8-gram, e5 paraphrase >= 0.95 to the strict sealed set) + an ANSWERABILITY re-check by the same model. It writes NO answers.
Nothing is used by training until the founder approves the questions. No participant text, no external API, no Modal.

SMOKE TEST:  set SMOKE = True below (3 facts, 1 ask each). EXPECTED OUTPUT (shape; numbers vary):
    [step 1/6] deps ok
    [step 2/6] repo cloned at <sha>
    [step 3/6] plan: 9 items for 3 facts
    [step 4/6] model loaded in <s>s on Tesla T4 (peak VRAM <x> GiB)
    [teacher] 9/9 planned, accepted <n>, rejected <m>
    [step 6/6] DONE: accepted <n> questions for <k> facts -> /kaggle/working/teacher_questions.jsonl
  PASS if: the model loads, accepted >= 3, the file exists, and every printed rejection reason is one of
  length, not_swahili, id_or_url, section_number, realism, acronym_casing, duplicate, sealed_exact, sealed_8gram, copies_fact, sealed_paraphrase, unparseable, not_answerable_or_wrong_ask.
FULL RUN: SMOKE = False. Plan = 224 facts x 3 asks (about 650 items) x 4 candidates, batched 16. The log prints a running count; the artifact is written after every batch and the script RESUMES if you re-run it.
Secrets: optional Kaggle secret AFRICA_GIANTS (a HuggingFace token) to upload the result to the private dataset repo; without it the file stays in /kaggle/working."""
import json
import os
import subprocess
import sys
import time

SMOKE = False
MODEL_ID = "Qwen/Qwen3-14B"
REPO_URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
WORK = "/kaggle/working"
OUT = os.path.join(WORK, "teacher_questions.jsonl")
HF_REPO = "prospAprospA007/africa-giants-qwen17-data"
N_CANDIDATES = 2 if SMOKE else 4
BATCH = 9 if SMOKE else 16
MAX_NEW = 80


def step(n, msg):
    print(f"[step {n}/6] {msg}", flush=True)


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return r.stdout.strip()


def main():
    t0 = time.time()
    sh([sys.executable, "-m", "pip", "install", "-q", "transformers>=4.51", "accelerate", "bitsandbytes", "sentence-transformers", "numpy"])
    step(1, "deps ok")
    repo = os.path.join(WORK, "AFRICA-GIANTS")
    if not os.path.isdir(repo):
        sh(["git", "clone", "--depth", "1", REPO_URL, repo])
    sha = sh(["git", "-C", repo, "rev-parse", "--short", "HEAD"])
    step(2, f"repo cloned at {sha}")
    sys.path.insert(0, repo)
    sys.path.insert(0, os.path.join(repo, "scripts"))
    sys.path.insert(0, os.path.join(repo, "scripts", "qwen17"))
    import numpy as np
    import precompute_rag_embeddings as P
    import teacher_questions as TQ
    texts, keys, _ = P.build_fact_texts()
    plan = TQ.plan(keys, texts, per_fact_asks=1 if SMOKE else 3, max_facts=3 if SMOKE else None)
    step(3, f"plan: {len(plan)} items for {len({p['key'] for p in plan})} facts")

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    tok.padding_side = "left"
    t1 = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID, device_map="auto", torch_dtype=torch.float16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16))
    model.eval()
    peak = torch.cuda.max_memory_allocated() / 2 ** 30 if torch.cuda.is_available() else 0.0
    step(4, f"model loaded in {time.time() - t1:.0f}s on {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'} (peak VRAM {peak:.1f} GiB)")

    def generate(batch_msgs):
        outs = []
        for i in range(0, len(batch_msgs), BATCH):
            chunk = batch_msgs[i:i + BATCH]
            prompts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, enable_thinking=False) for m in chunk]
            enc = tok(prompts, return_tensors="pt", padding=True).to(model.device)
            with torch.no_grad():
                gen = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=True, temperature=0.9, top_p=0.95, pad_token_id=tok.eos_token_id)
            outs += tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        return outs

    from sentence_transformers import SentenceTransformer
    e5 = SentenceTransformer("intfloat/multilingual-e5-base")

    def encode(qs):
        return e5.encode([f"query: {q}" for q in qs], batch_size=64, convert_to_numpy=True, normalize_embeddings=True)

    import paraphrase_guard as PG
    strict_q = PG.strict_sealed()
    guards = TQ.Guards(encode=encode, strict_emb=encode(strict_q))
    step(5, f"guards ready: {len(guards.sealed)} sealed questions, {len(strict_q)} strict")
    stats = TQ.run(lambda msgs: generate(msgs), guards, plan, OUT, n_candidates=N_CANDIDATES, batch=BATCH)
    cov = TQ.coverage(keys, OUT)
    json.dump({"stats": stats, "coverage": cov, "model": MODEL_ID, "repo_sha": sha, "smoke": SMOKE}, open(os.path.join(WORK, "teacher_report.json"), "w"), indent=1)
    print("rejected by reason:", stats["rejected"], flush=True)
    step(6, f"DONE: accepted {stats['accepted']} questions for {cov['facts'] - len(cov['below'])} facts (below 3 per fact: {len(cov['below'])}) -> {OUT} in {time.time() - t0:.0f}s")
    token = None
    try:
        from kaggle_secrets import UserSecretsClient
        token = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        token = None
    if token and not SMOKE:
        from huggingface_hub import HfApi
        api = HfApi(token=token)
        api.create_repo(HF_REPO, repo_type="dataset", private=True, exist_ok=True)
        for f in ("teacher_questions.jsonl", "teacher_report.json"):
            api.upload_file(path_or_fileobj=os.path.join(WORK, f), path_in_repo=f, repo_id=HF_REPO, repo_type="dataset")
        print("uploaded to", HF_REPO, flush=True)


if __name__ == "__main__":
    main()
