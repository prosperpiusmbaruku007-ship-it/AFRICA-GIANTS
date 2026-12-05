# Qwen3-14B full retrain: STEP 0 (what we did before) and STEP 1 (design, for approval) — 2026-12-05

Status: PROPOSAL. Nothing is built, nothing is trained, nothing is deployed. Numbers are from the repo on 2026-12-05 and each names its file.
Founder's rules applied: training on Kaggle only (never Modal); adapter repo `prospAprospA007/africa-giants-adapter-v17` (private); no hold-out text, no participant text, no external API.

## STEP 0 — HOW WE TRAINED BEFORE

### 0.1 Every past run (all on AfriqueLlama-8B; `models/registry.json` only lists v1, the rest is in PROGRESS "Training History")
| ver | rank | result (in-corpus / OOC) | what it was |
|---|---|---|---|
| v1 | — | 47.2% | first QLoRA, registry candidate, failed |
| v8 | 64 | 82.1% / 70% FAIL | 2,672 pairs (train 2,395 / val 267); best r=64 ever |
| v9 | 64 | 82.1% / 40% | overfit in epoch 2 (val loss 0.1164) |
| v10 | 128 | 77.9% / 10% | OOC collapsed, GN 487A hallucination; reverted |
| v11 | 128 | 73.2% / 30% | v10 warm-start + epoch 2 overfit |
| v12 | 64 | 70.5% / 10% | v8 warm-start, "data conflict" |
| v13 | 64 | 71.6% / 100% | OOC fixed by the *classifier*, not the model |
| v14 | 128 | 83.2% / 90% | v11-lora warm-start, lr 2e-5, 3,811 pairs |
| v15 | 128 | 87.9% / 100% (first gate pass, 2026-07-07); corrected baseline ~85% | warm-start from v14, + 550 hand-coded batch_015 pairs; PRODUCTION writer today |
| v16 | — | orchestrator parity with v15 (84.7%) | an orchestrator build, not a new weight set |

**Method (all runs):** QLoRA via Unsloth (BitsAndBytes fallback) + TRL `SFTTrainer`, on Kaggle T4 (`sm_75`, no bf16). Scripts: `kaggle/train_ddp.py` (726 lines, the v15 config), `scripts/fixed_cell_{model,data,train}.py` (R10-protected, EOS fixes), notebook `kaggle/africa_giants_V2.ipynb`.
**v15 hyperparameters (`train_ddp.py`):** base `McGill-NLP/AfriqueLlama-8B`, 4-bit, r = alpha = 128, targets q/k/v/o (+ MLP), lr 2e-5 cosine, warmup 2, 1 epoch ("epoch 2 overfits"), per-device batch 1 x grad-accum 8, weight decay 0.01, max_seq 2048, packing off, validation split, loss threshold 3.0 as a sanity gate.
**Data:** HF dataset `prospAprospA007/africa-giants-dataset`, files `train_sft.jsonl` / `val_sft.jsonl`; local copy `datasets/tier1a/sft/` = **3,928 train + 437 val**, built by `scripts/generate_sft.py` from `datasets/tier1a/sft_shaped_pairs/` (batches 009-015, 019) and `cleaned_pairs/`.
**Format of every row:** `{instruction, input:"", output, system}`. **Every one of the 3,928 rows has the SAME system prompt, "Wewe ni msaidizi wa AI wa biashara za Tanzania...", which is NOT Chike's production system prompt (`kaggle/chike_config.json`).** Single turn only.
**Prompts at training vs serving:** training saw `system + question -> answer` with NO retrieved facts (`input` is empty in 3,928/3,928) and NO history (0 rows). Production gives the writer retrieved facts and a different prompt. The model was trained for closed-book recall and deployed as an open-book writer.
**Eval:** `kaggle/eval.py` (gate: 400 questions, in-corpus >= 85%, OOC >= 70%), later the orchestrator and judge variants. PROGRESS's own conclusion (2026-07-03, "Architecture Findings"): *fine-tuning is the wrong tool for fact recall; every r=64 successor scored lower despite more pairs (80.0 -> 77.9 -> 73.2 -> 70.5 -> 71.6)*. That finding is right about FACTS and says nothing about behaviour; this proposal trains behaviour only.

### 0.2 Production today (what the new model must reproduce)
- **chike-core:** `Qwen/Qwen3-14B-AWQ`, vLLM 0.33, one L4, guided JSON (`chike-core/modal_core.py`). It does UNDERSTAND (frame, `chike/core_v2/frame.py`: topic, task, ask_type, slots, missing, is_followup, is_correction, is_smalltalk, is_out_of_scope, multi_topics, confidence, meta_intent; 29 authored few-shot) and the optional covers/phrase JSON (`phrase.py`, `selection.py`). Session memory: last 6 turns + stated slots + the pending question, 30-minute expiry (`session.py`).
- **chike-inference:** the AfriqueLlama-8B v15 writer (T4) plus engines, 43 fixed statements, retrieval over a 224-row e5 index, guards. Two GPU apps, each with its own idle cost.

### 0.3 Full inventory of data we hold
| asset | size | note |
|---|---|---|
| SFT train/val | 3,928 / 437 | the old format above; 946 outputs contain refusal/"thibitisha na TRA" wording |
| locked facts | 293 entries | CONFIRMED 190, CORRECTED 11, UPDATED 9, LOCKED 14, HEDGE 7, **no status 53** (R29: only `verified_by` is evidence) |
| served RAG index | 224 rows | what the writer is shown |
| answer cards | 22 (21 served-ready, card_021 re-approved today) | founder-approved texts, the cleanest answers we own |
| fixed statements | 43 | founder-approved model-free statements |
| engines | sdl, paye, nssf, wcf, rent_wht, presumptive, corporate_tax, minimum_wage, wage_schedule, premise, rate_statement, base_rejection | deterministic; specs in `chike/rules_engine/` |
| clarification / topic menus | `chike/clarification.py`, `TOPIC_MENUS` | fixed strings |
| conversation suite v1 / v2 | 321 / 327 conversations | EVAL ONLY (the pinned measuring stick) |
| probe sets | accuracy_gate ~50 files, refusal_gate ~25 files (`eval/`) | authored probes, mostly eval |
| calibration probes + gold ask labels | 100 + 100 | burned for card tuning |
| live questions snapshot | 55 (`eval/conversation/live_questions_snapshot_2026_12_04.jsonl`) | real-style, from live tests |
| founder hold-out | 8 files | **never used** |
| decision docs / quarantine records / R37 logs | 30 / `eval/results/*quarantine*` + PROGRESS | defect history |

### 0.4 Failure -> data cause (measured on `datasets/tier1a/sft/train_sft.jsonl` today unless noted)
| failure we hit | data cause, with evidence |
|---|---|
| **Ignoring retrieved facts** (annual leave A05, the NSSF/PAYE party inversions) | **Zero training rows contain a retrieved fact** (`input` empty 3,928/3,928). The model was never trained to read context, only to recall. Production's whole design (RAG-first) is un-trained behaviour. |
| **Invented figures** (Class C fee TZS 250,000, interest/software WHT, AMT, "TZS 50,000" permit fee) | Rows teach figure *recall*: 19 rows with USD/dollar, 4 Class A/B/C permit rows carrying a TZS/USD fee in the answer, 65 WHT interest/software/royalty rows, 4 AMT rows. No row teaches "if the figure is not in the facts, do not state it". No abstention-with-facts-given rows exist. |
| **OOS answered instead of refused** | 158 rows whose question names an OOS topic (capital gains, customs, transfer pricing, stamp duty, royalty, Zanzibar, property tax); **only 101 refuse, 57 answer** (this is the "72 rows" class: same defect, the count moves with the keyword list). Only 30 rows in total say "Sina uhakika". |
| **Wrong authority** (model named the Labour Ministry on 42 of 264 phrased replies, PROGRESS 2026-12-03) | 23 SFT outputs name Wizara ya Kazi / Labour; 1,894 outputs end with a model-written "Thibitisha na ..." line, so the model learned to choose the authority itself. Production now appends it deterministically. |
| **Section numbers in answers (R44)** | 6 outputs carry Kifungu/Section/s.N numbers. Small, but also fixed statements/index rows (29 index rows, all fixed since 2026-11-16). |
| **NSSF "10th"** | 2 outputs pair NSSF with a 10th/15th date (the 2026-09-02 correction left stale rows). |
| **Stale law in training** | 12 rows quote the revoked 2022 minimum wage (275,060; R5); **2 rows mention TANePS (R1)**. These must be audited as assertions vs mentions before the new set (R37). |
| **Fragments / follow-ups / corrections misunderstood** (bare "6" to GN 487A; "mmoja zaidi je"; PAYE on a total) | 0 multi-turn rows, 0 fragment rows, no session memory in training. Frame understanding came from a 29-example prompt, not from training. |
| **Menu replies, small talk, privacy, repair** | none in SFT. Handled by deterministic policy + prompt examples. |
| **Over-abstention / "Sina uhakika" on answerable** (covers gate 5.6%, judge says covers=true to nearly everything) | The writer never saw a covers/no-covers decision. Qwen's judgement is zero-shot, so it over-accepts (cards) or over-rejects (covers gate). |
| **Qualifier blindness** (tourism / exports answered with the 18% card; Class C vs generic permit) | No hard negatives: no row pairs a question carrying a qualifier with a fact that lacks it. Measured live 2026-12-05 (2 wrong cards of 100 probes). |
| **Interference when data grew** (v8 -> v13) | Conflicting rows (stale + corrected) in one pool; `generate_sft.py` re-shuffles, quarantines did not always reach `datasets/tier1a/sft/` (R36). |

## STEP 1 — DESIGN

### 1.1 What the one LoRA does (all in production formats)
One Qwen3-14B LoRA on the SAME base family production serves, three behaviours selected by the prompt (no new serving app):
- **(a) UNDERSTAND:** the frame JSON. Fields kept: topic, task, ask_type, slots, missing, is_followup, is_correction, is_smalltalk, is_out_of_scope, multi_topics, confidence, meta_intent. **New fields (a schema change to `frame.py` and `pipeline` BEFORE data is built, because rows are built with the real schema): `qualifier` (the scope-narrowing word(s) in the question or "none"), `multi_part` (bool), `card_id` (the card that answers it fully, or "none"), `numbers` (figures the user gave, verbatim).** Follow-up resolution uses the real session memory block.
- **(b) ANSWER:** `{covers, answer}` written from the facts/cards in the prompt, in the production phrase prompt; the authority line stays deterministic.
- **(c) ABSTAIN / REFUSE / SMALL TALK / PRIVACY / REPAIR** exactly as production phrases them (`covers=false`, the existing fixed copy).
Honest caveat: a LoRA is trained on one prompt per task; the three prompts must remain byte-stable with production, so prompt changes after training need a retrain. That is the price of "trained in the exact production formats".

### 1.2 Dataset rules, and how each is enforced
1. **Real builders only:** a single `build_dataset.py` imports `chike.core_v2.frame` (messages builder + FEWSHOT policy), `phrase.build_messages`, `session`, `cards`, `retrieval`. A test fails if a training prompt differs from `production_prompt(...)` for the same inputs. No hand-typed prompts.
2. **Figure traceability checker:** every number, percentage, date, TZS amount in a target `answer` must occur in the row's facts block or the user's own words (reuse `phrase.check_phrased`, extended to digits-in-words). Failing rows are dropped and counted.
3. **Distractors and missing facts:** each answer row also gets 1-2 distractor facts (top-k retrieval neighbours, siblings); a matched set of rows has the *answering* fact removed so the target is `covers=false`. Target ratio 3:1 covered:abstain.
4. **Hard negatives:** qualifier pairs (VAT 18% vs exports/tourism/medical; Class C vs generic permit; NSSF total vs employer share; SDL rate vs SDL deadline vs SDL threshold) mined from the locked facts and cards, answer or abstain per what the facts actually say.
5. **Multi-turn:** 2-6 turn rows built from `session.py` states: pending slot answers, corrections, "na X je?", bare numbers, menu replies, repair, FUTA/ACHA; targets are the production frames.
6. **Surface variation:** typos (edit-distance 1-2 on content words), fragments, Swahili/English mix, three registers (formal, business_market, rural), dotted acronyms (W.C.F), code-mix. Variants are generated by deterministic rules plus Kaggle-side paraphrase (below), then filtered by the same checkers.
7. **Banned/required:** no section numbers (R44 regex), authority-free answer text, no rebuttal/history phrasing (the card checker's `_REBUTTAL`), the right deterministic authority per topic is NOT written by the model.
8. **Old defects fixed or dropped, logged (R37):** every one of the 3,928 old rows is re-read by class (0.4). Rows are dropped when they restate a figure not in any current fact; surviving questions are *re-answered from the current facts* instead of reusing the old answer. Drop log lists id, reason, and whether it was an assertion or a mention.
9. **Exclusions:** no hold-out file, no participant/live transcript text, no external API. **Suite v2 and the calibration/gold probes are eval and are excluded by hash**; K_live and live2 specimens enter only as *behaviour templates re-worded from scratch*, never verbatim, with an n-gram overlap check against every eval file.
10. **Generation on Kaggle:** paraphrases, typo variants and teacher answers come from `Qwen3-14B` base (4-bit) with the production prompts and rejection sampling through checkers (2, 7, plus a sentence-level "claim must be supported by a fact" NLI-style check using the base model as a second pass). Everything free-GPU, nothing leaves Kaggle.
11. **Balance and size (target, adjustable):** ~11,000 rows. UNDERSTAND single-turn 3,000; UNDERSTAND multi-turn/memory 1,500; ANSWER covered 3,000; ANSWER with distractors/hard negatives 1,500; ABSTAIN (facts do not cover) 1,200; OOS/small talk/privacy/repair/menu 800. Per-category counts, a dedupe report (exact + near-duplicate on normalised text), and a 10% validation split stratified by category and by *fact family* (so validation facts are not memorised from training rows).
12. **Sample for the founder:** 60 random rows, stratified, rendered as they will be fed to the model, before any training.

### 1.3 Kaggle feasibility (estimates; each is checked by the step-1 smoke test, nothing here is measured yet)
- **Hardware:** Kaggle gives 2 x T4 (16 GB each, sm_75: no bf16, no FlashAttention-2) or one P100. 14B in NF4 is ~8-9 GB of weights; LoRA r=64, gradient checkpointing, sequence 1,536-2,048, batch 1 should fit on ONE T4 in ~13-15 GB (tight). Unsloth supports Qwen3-14B; fallback BitsAndBytes + PEFT. If it OOMs, shorten prompts (facts block capped at 4 facts) or r=32.
- **Time:** order of 0.7-1.2k tokens/s on a T4 for 14B QLoRA, prompts ~600-900 tokens: ~11k rows x ~750 tokens = ~8M tokens per epoch, i.e. roughly 2-3 h/epoch on one T4. Plan 2 epochs, with validation each 200 steps. Session limits (commonly ~9-12 h per session, ~30 GPU-h/week; verify on your account) fit one run per session with margin; data generation uses a separate session.
- **Train base vs serving base:** training uses `Qwen/Qwen3-14B` loaded NF4 (bitsandbytes); serving uses `Qwen/Qwen3-14B-AWQ`. Same weights, different quantisation, so the LoRA delta transfers approximately, not exactly. Two routes, the smoke test decides: **(A)** serve the LoRA on the AWQ base with vLLM `enable_lora` (supported for AWQ, small accuracy drift, no re-quantisation); **(B)** merge the LoRA into the bf16 weights on Kaggle and re-quantise to AWQ (needs ~28 GB RAM for the merge and a calibration pass: tight on Kaggle's ~29 GB, so (A) first). The smoke test = train 50 steps, then run the same 40 frame prompts through (1) HF bf16+LoRA and (2) vLLM AWQ+LoRA with guided JSON, and require frame-field agreement >= 95% between them.
- **Smoke test output:** a printed table: GPU, VRAM peak, tokens/s, step time, loss curve start/end, adapter size, and the AWQ-vs-bf16 agreement figure; and a PASS/FAIL line.

### 1.4 Evaluation and bars
Run in this order, with each bar its own line in the output: (1) suite v2 (understanding >= 90%, 0 unrelated answers); (2) frame/answer/abstain checks on a held-back validation slice; (3) figure traceability 100% on every generated answer (automated, over all runs); (4) OOS >= 90% on the OOS probe sets; (5) wrong-card 0 on the qualifier/sibling probes with the card path ON in a measurement arm; (6) correct >= 95% on in-scope answered rows (judge + my hand read of every changed row); (7) **your fresh real-style messages, written after training** (the final judge; never seen by me before the run).
**Modal cost of the final evaluation (R46, stated first):** one L4 for chike-core with the LoRA loaded, suite v2 + probes in-process (the harness this session used): ~40-50 min including cold start and the 150 s tail at ~$0.8/h = **~$0.6-0.9**; adding a live pass through the handler (~60 messages) adds ~10 min on both apps: **~$0.3**. Total **under $1.5**, within your ~$2 window. No Modal GPU is used for training.

### 1.5 Can Qwen + LoRA retire the AfriqueLlama-8B writer?
Why it matters: today there are two GPU apps. The writer is the second. Retiring it removes a GPU app and its idle tail, the largest cost item, and one dual-file sync surface (R14). Decision measures, all on the same 400 gate rows and the same orchestrator: (a) in-corpus A2 correct >= the v15 writer's, with judge bracket (R12b) and my hand read of every disagreement; (b) 0 untraceable figures vs the writer's measured rate; (c) OOS and abstention at or above bar; (d) blind Swahili-quality read of 60 paired answers (writer vs Qwen); (e) latency and cost per answer. Retire only if all five hold; otherwise the LoRA keeps UNDERSTAND/ABSTAIN and the writer stays.

### 1.6 Risks I want you to see before approving
1. **The prompt freeze** (above): changing a production prompt after training invalidates the adapter.
2. **Teacher = student:** targets are generated by the base model and filtered. The filters bound figures and sections, not nuance; hence my hand read of 60 rows and the blind Swahili read.
3. **Frame schema change touches production code** (new fields, `cards` using `qualifier`/`card_id`); it needs its own tests and a deploy before the data is built, and old few-shot frames must be re-labelled.
4. **Eval contamination:** suite v2 is the yardstick; the overlap check is mandatory and a failure blocks training.
5. **The earlier lesson stands:** more data once made things worse (v8 -> v13). The new set differs in kind (open-book, conflict-free, derived from current facts), but the first full run is still an experiment with a rollback (v15 + Qwen zero-shot is production).

### 1.7 What I will build on approval (in this order, no further questions)
`scripts/qwen17/` (build_dataset.py, checkers, prompt-identity test, drop logs) -> the 60-row sample for you -> `kaggle_qwen17_step1_smoke.py` and `kaggle_qwen17_step2_train_eval_upload.py`, plain Python, no `!` or `%` lines, Kaggle secrets only (`AFRICA_GIANTS`), each with its exact expected output block and a hard stop on any failed check.
