# -*- coding: utf-8 -*-
"""KAGGLE SCRIPT (plain Python: no ! lines, no % magics): QWEN17 TEACHER STAGE, QUESTION GENERATION ONLY. Run it as a script in a Kaggle GPU session (T4 x2 or P100, Internet on).

WHAT IT DOES: clones the repo, builds the fact plan from the 224 served index rows, asks the BASE model (Qwen/Qwen3-14B, 4-bit) for realistic Swahili user questions per (fact, ask type, register), then keeps only the
candidates that pass the builder's checkers + the realism filter + the sealed-overlap guards (exact, 8-gram, e5 paraphrase >= 0.95 to the strict sealed set) + an ANSWERABILITY re-check by the same model. It writes NO answers.
Nothing is used by training until the founder approves the questions. No participant text, no external API, no Modal.

MODE (no hand-editing): the environment variable TEACHER_SMOKE decides. UNSET or anything except 0/false/no/off = SMOKE (the safe default: 3 facts, 1 ask each, nothing uploaded). TEACHER_SMOKE=0 = FULL RUN. The first log line says which mode ran.

SMOKE TEST EXPECTED OUTPUT (shape; numbers vary):
    [mode] SMOKE (TEACHER_SMOKE='1'): 3 facts (sdl_rate / rate, paye_p9_deadline / deadline, OSHA_penalties / penalty), 2 candidates per item, nothing uploaded
    [step 1/6] deps ok
    [step 2/6] repo at <sha> (cloned fresh, or fetched and reset to origin/main)
    [step 3/6] plan: 3 items for 3 facts
    [step 4/6] model loaded in <s>s on Tesla T4 (peak VRAM <x> GiB)
    [step 5/6] guards ready: <n> sealed questions, <m> strict
    [teacher] 3/3 planned, accepted <a>, rejected <r>
    rejected by reason: {...}
    [step 6/6] DONE (SMOKE): accepted <a> questions covering <k> facts (plan was 3 items for 3 facts) -> /kaggle/working/teacher_questions_smoke.jsonl
  A smoke run plans 3 items and sends 2 candidates each (6 candidates), and keeps at most ONE question per item, so <a> is at most 3.
  PASS if: the model loads, the plan line says 3 items for 3 facts, <a> is 2 or 3 (0 or 1 means look at the printed rejection reasons before the full run), the smoke file exists, and every rejection reason is one of
  length, not_swahili, unknown_word, copies_answer, id_or_url, section_number, realism, acronym_casing, duplicate, sealed_exact, sealed_8gram, copies_fact, sealed_paraphrase, unparseable, not_answerable_or_wrong_ask.
FULL RUN: TEACHER_SMOKE=0. Plan = 205 facts x up to 3 asks = 581 items (19 of the 224 are hand-authored: the 15 listed GN487A activities and 4 skipped keys) x 4 candidates, batched 16, written to teacher_questions.jsonl (a different file from the smoke output, so the two never mix). The log prints a running count; the artifact is written after every batch and the script RESUMES if you re-run it.
Secrets: optional Kaggle secret AFRICA_GIANTS (a HuggingFace token) to upload the result to the private dataset repo; without it the file stays in /kaggle/working."""
import json
import os
import subprocess
import sys
import time

def smoke_enabled(env):
    """SMOKE unless TEACHER_SMOKE is explicitly 0/false/no/off: forgetting the variable can only ever cost a 3-fact run, never an unintended full one."""
    return str(env.get("TEACHER_SMOKE", "1")).strip().lower() not in ("0", "false", "no", "off")


SMOKE = smoke_enabled(os.environ)
SMOKE_PICKS = (("sdl_rate", "rate_amount"), ("paye_p9_deadline", "deadline_when"), ("OSHA_penalties", "penalty"))
MODEL_ID = "Qwen/Qwen3-14B"
REPO_URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
WORK = "/kaggle/working"
OUT = os.path.join(WORK, "teacher_questions_smoke.jsonl" if SMOKE else "teacher_questions.jsonl")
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


def enter_repo(repo):
    """Make the repo the working directory and put its code on sys.path. precompute_rag_embeddings reads 'scripts/locked_facts.json' RELATIVE to the cwd, so a script started from anywhere else
    (the Kaggle cell runs from /kaggle/working) raised FileNotFoundError in build_fact_texts on the 2026-12-05 smoke run. Called from main(), never at import (R40)."""
    os.chdir(repo)
    for sub in (("scripts", "qwen17"), ("scripts",), ()):
        sys.path.insert(0, os.path.join(repo, *sub))


LOCK = os.path.join(WORK, "teacher.lock")


def take_lock_or_exit():
    """A second copy of this script exits at once with a clear message (it ran 2-3 times concurrently on 2026-12-05, each loading the model and writing the same file). The lock holds the PID."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import sw_quality as SQ
    ok, pid = SQ.acquire_lock(LOCK)
    if not ok:
        print(f"[lock] ANOTHER teacher run is already active (PID {pid}, lock {LOCK}). This copy exits; stop the other first or delete the lock if that PID is gone.", flush=True)
        sys.exit(3)
    import atexit
    atexit.register(SQ.release_lock, LOCK)
    return pid


def main():
    t0 = time.time()
    me = take_lock_or_exit()
    if SMOKE:
        print(f"[mode] SMOKE pid={me} (TEACHER_SMOKE={os.environ.get('TEACHER_SMOKE', '1')!r}): 3 facts, 1 ask each, {N_CANDIDATES} candidates per item, nothing uploaded", flush=True)
        if os.path.exists(OUT):
            os.remove(OUT)                                  # a smoke run never resumes: it must measure THIS run
    else:
        print(f"[mode] FULL pid={me} (TEACHER_SMOKE={os.environ.get('TEACHER_SMOKE')!r}): 205 facts x up to 3 asks (581 items), {N_CANDIDATES} candidates per item", flush=True)
    sh([sys.executable, "-m", "pip", "install", "-q", "transformers>=4.51", "accelerate", "bitsandbytes", "sentence-transformers", "numpy"])
    step(1, "deps ok")
    repo = os.path.join(WORK, "AFRICA-GIANTS")
    if not os.path.isdir(repo):
        sh(["git", "clone", "--depth", "1", REPO_URL, repo])
        how = "cloned fresh"
    else:                                                   # a re-run in the same session must not test a stale checkout
        sh(["git", "-C", repo, "fetch", "--depth", "1", "origin", "main"])
        sh(["git", "-C", repo, "reset", "--hard", "origin/main"])
        how = "fetched and reset to origin/main"
    sha = sh(["git", "-C", repo, "rev-parse", "--short", "HEAD"])
    step(2, f"repo at {sha} ({how})")
    enter_repo(repo)
    import numpy as np
    import precompute_rag_embeddings as P
    import teacher_questions as TQ
    texts, keys, _ = P.build_fact_texts()
    plan = TQ.plan(keys, texts, per_fact_asks=3)
    if SMOKE:
        # Three facts whose ask type FITS the fact (a rate, a deadline, a penalty). The plan's own first three items were three PAYE rate facts all asked for a DEADLINE: the answerability re-check would
        # reject every one, and a healthy pipeline would look like a failed smoke test. Looked up by key; a missing key aborts rather than shrinking the smoke.
        picked = []
        for key, ask in SMOKE_PICKS:
            base = next((p for p in plan if p["key"] == key), None)
            assert base is not None, f"smoke fact {key} is not in the plan"
            picked.append(dict(base, ask=ask))
        plan = picked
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
    json.dump({"stats": stats, "coverage": cov, "model": MODEL_ID, "repo_sha": sha, "smoke": SMOKE}, open(os.path.join(WORK, "teacher_report_smoke.json" if SMOKE else "teacher_report.json"), "w"), indent=1)
    print("rejected by reason:", stats["rejected"], flush=True)
    covered = len({json.loads(l)["key"] for l in open(OUT, encoding="utf-8") if l.strip()}) if os.path.exists(OUT) else 0
    if SMOKE:
        step(6, f"DONE (SMOKE): accepted {stats['accepted']} questions covering {covered} facts (plan was {len(plan)} items for {len({p['key'] for p in plan})} facts) -> {OUT} in {time.time() - t0:.0f}s")
    else:
        step(6, f"DONE (FULL): accepted {stats['accepted']} questions covering {covered} of {cov['facts']} facts; {cov['facts'] - len(cov['below'])} facts have 3 or more, {len(cov['below'])} are below 3 -> {OUT} in {time.time() - t0:.0f}s")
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
