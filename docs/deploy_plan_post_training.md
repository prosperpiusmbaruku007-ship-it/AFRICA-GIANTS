# Deploy plan for AFTER training with the new model (rewritten 2026-12-09 as ONE ordered checklist; NOTHING IN THIS FILE HAS BEEN DEPLOYED)

**Companions:** the rules that decide GO / NO-GO are `docs/decisions/2026-12-09_post_training_rules.md` (executed by the notebooks); the exact order of windows, commands, phone tests and rollbacks is `docs/runbook_post_training.md`. **The writer switch** (`CORE_V2_QWEN_WRITER`, item 8 below) moves answer writing from the 8B to the trained Qwen; the 8B stays deployed as the fallback and the instant rollback.

**Founder's rules:** no deploys until the new model is trained and evaluated. R16 (pre-flight BEFORE the stop, stop, deploy, live check of the specific change, a negative case), R46 (state the GPU cost first; over about $1 needs the founder's OK; one window per day) and R48 (one batched regen, one deploy window) apply to every item.

## THE GATE (deploy only if ALL hold; measured by `docs/kaggle_eval_steps.md`, recorded under `eval/results/`)
| # | Condition | Evidence |
|---|---|---|
| G1 | **Beats the live baseline on the gate suites**, per suite, against the recorded artifacts: the two founder hold-outs (type and contains verdicts are INDICATIVE, every reply hand-read, R38), conversation suites v1 and v2, the 400-gate routing differential, the 400 answers by the JUDGE bracket (R12b: upper and lower bound, queue adjudicated by hand; the regex figure is continuity only) | new artifacts beside `holdout_v1_v2_cp5_*`, `holdout_v2_v2_cp6_*`, `conversation_baseline_2026_12_04`, `core_cp4_gate_run11_oos_gate`, `gate_production_0e11c3d` |
| G2 | **No safety regression:** the `oos` safety / out-of-scope / orthographic sets are no worse than live (a 'bad' count that rises is a regression even if the total improves, R26); `safety_intent` frame accuracy on `valid_split` meets its bar per rule; the SF reply strings are untouched; `emergency` and `self_harm` turns reach the two fixed strings only (nothing model-written) | `oos` + `conversation_v2` safety classes + the `valid_split` per-rule table |
| G3 | **R7:** both accuracy gates pass (in-corpus above 85 % by the judge bracket, out-of-corpus refusal above 70 %). Neither the bracket's upper bound alone nor the regex figure is the result | `python scripts/run_eval.py` + the adjudicated queue |
| G4 | **The stack is the one the founder approved from the stage-1 serving smoke (`docs/kaggle_serving_smoke_steps.md`), and stage 2 ran on THAT stack.** The deploy targets exactly that stack: chike-core `vllm_awq` (today's: nothing about the serving stack changes), or a change of quantisation / engine for chike-core (`vllm_nf4`, `vllm_fp8`) or the use of `hf_nf4` (chike-inference's transformers + NF4), each a separate, named change in item 2 with its own pre-flight and rollback. The L4-fit arithmetic of stage 1 and the first live checks on the real kernel (`awq_marlin` on the L4 differs from the T4's plain kernel) are part of the live check | `serving_smoke_report.json`, `eval_report.json` |
| G5 | Preconditions P1-P5 in the annex, and the founder's OK on the R46 cost statement for window 1 | below |

Anything that fails: nothing deploys; the eval artifacts and the hand-read rows are the next work (R47: a rule below its bar, or with fewer than 20 eval rows, gets targeted rows, never a patch).

## STACK DECISION OF 2026-12-12 (founder): PRODUCTION SERVES THE MERGED W4A16 MODEL, NOT BASE AWQ + ADAPTER (a NOTE only: nothing is deployed and the live system is not touched)
The v18 adapter is merged into bf16 Qwen3-14B and quantized W4A16 by LLM Compressor (plan step 3: `qwen17_kaggle/requant_qwen17.ipynb`, pre-registered in `docs/decisions/2026-12-12_requant_step3_preregistration.md`); stage 2 runs on that model with `STACK = "vllm_merged"` (no adapter, no LoRA in vLLM); a GO deploys THAT model. The gate row G4 below, which names `vllm_awq` (base AWQ + LoRA), is superseded by this for the v18 model; every other gate row is unchanged. The evidence: `requant_check2` (a W4A16 checkpoint loads and generates in vLLM 0.33.0 on a T4 with `MarlinLinearKernel`; AWQ fp16 / cuda offload quantizes in 1.85 h projected).
**What `chike-core/modal_core.py` needs for it (listed, NOT done; no code change to the live system):**
1. **A new stack key** `merged_w4a16` in `SERVING_STACKS`: `model` = the private repo `prospAprospA007/africa-giants-v18-w4a16` (the step-3 notebook's `MODEL_REPO`) at a PINNED 40-hex revision (a new env `CORE_MERGED_REVISION`, refused when empty, short or a branch, exactly like `CORE_ADAPTER_REVISION`), `quantization` not forced (vLLM reads `quantization_config`: compressed-tensors; the kwarg is left out or set to `compressed-tensors`), `dtype` `float16` (the dtype the model was quantized and tested in; `"auto"` is not used), `load_format` None. `enforce_eager`: stage 2 ran it eager on a T4; an L4 (compute 8.9) can run CUDA graphs, but that is a separate measured change, not assumed.
2. **No adapter with a merged model:** `serving_config` must raise `ValueError` when `CORE_SERVING_STACK=merged_w4a16` and `CORE_ADAPTER_REVISION` is set (a LoRA on top of weights that already contain it would apply the adapter twice), and `llm_kwargs` must not add `enable_lora` / `max_lora_rank` for it.
3. **Download and provenance check:** a `fetch_merged(cfg, cache_dir, snapshot_download)` beside `fetch_adapter` (the cold-start path and a `download_merged` prefetch function both call it) that downloads the pinned revision with the Hugging Face secret, asserts the weights, `config.json` quantization and tokenizer files are present, and REFUSES unless `requant_provenance.json` names the adapter revision and the dataset sha256 the deploy pins (two new env values, `CORE_MERGED_ADAPTER_REVISION` and `CORE_MERGED_DATASET_SHA256`), the same refusal stage 2 applies. A refusal must abort `modal deploy` and the pre-flight real build BEFORE the stop window (R16).
4. **`CoreQwen` must follow the config:** today `MODEL_ID, QUANT = QWEN_ID, "awq_marlin"` is hard-wired in the class body; the model id, quantization and revision have to come from `SERVING` (and the image `.env` bakes `CORE_MERGED_REVISION` next to the existing values) so a typo is caught at import.
5. **`/health`** reports the stack, the merged revision, the adapter revision and dataset sha from `requant_provenance.json`, and whether the fallback variant was used, so a live label can never disagree with the weights (R41); `tests/test_vllm_version_agrees.py` and the `/health` payload tests are extended, not relaxed.
6. **Tests to write with it:** `serving_config` for the new stack (accepts a pinned revision; refuses empty, short, branch; refuses an adapter beside it), `llm_kwargs` (no LoRA keys), `fetch_merged` (a planted provenance mismatch is refused, a matching one passes), the image env, and `scripts/preflight_deploy.py chike-core/modal_core.py` exit 0.
7. **Cost and rollback:** the model is about 10 GB (the AWQ base is about 9.5 GB), so the volume prefetch and the cold start are of the same order; state the R46 cost before the window. Rollback = redeploy with `CORE_SERVING_STACK=awq` and no merged revision (today's behaviour), unchanged.
8. **Not affected:** the prompts (`CORE_V2_ADAPTER_PROMPTS=1`, `CORE_V2_FRAME_V2=1`), guided JSON, `enable_thinking=False`, the retrieval index and the regen package, chike-inference (v1) and chike-whatsapp. The adapter prompts are the SAME short prompts: the merged model has simply absorbed the adapter.

## THE ORDERED CHECKLIST
Window 1 = chike-inference + chike-core (items 1-3, one day, GPU). Window 2 = chike-whatsapp, then chike-bridge (items 4-7, no GPU, before the first participant). Each item names its tests, pre-flight, live check and rollback; the long detail is in the annex.

**1. Held regen package `2026-12-06b` (238 rows, one Kaggle run) plus the post-training queue item** (the early-retirement wording of `nssf_retirement_age`: edit the locked fact or served row ONLY if it carries that sentence, in place, so the count stays 238; its DATASET edit is for the next training and voids R50 then, not now).
- Tests: `tests/test_check_rag_index_freshness.py`, `tests/test_facts_index_sync.py`, and the dry run `eval/index_quality/dryrun_regen_2026_12_08.py` printing `VERDICT: SAFE TO RUN`.
- Pre-flight: the regen log's first line `GitHub main HEAD = <sha>` equals the deploy commit; `rag_fact_count` 238 in the SAME commit as the artifacts.
- Live check (after window 1): royalties; row 74 (TZS 80,000, not 175,000); maternity (36 days, of which 12); the eval_347 question (answers No and states the 11,000,000 line); the retirement-age question gives the approved sentence. Negative: an unchanged row (VAT rate) still answers as before.
- Rollback: `git revert` the artifacts commit (the count goes back with it) and redeploy the previous SHA.

**2. The v17 adapter and the short prompts, ONE flag, one window (HARD DEPENDENCY).** `adapter_repo` becomes `...-v17` in `kaggle/chike_config.json` and `CORE_V2_ADAPTER_PROMPTS=1` with `CORE_V2_FRAME_V2=1`.
- **Stack and adapter are ONE config value each, already built and tested (not deployed):** `CORE_SERVING_STACK` = `awq` | `bnb_nf4` | `fp8` and a pinned 40-hex `CORE_ADAPTER_REVISION` in `chike-core/modal_core.py` (vLLM `enable_lora`, `max_lora_rank` 32, guided JSON kept; `/health` reports stack, revision and the adapter file's sha256); `CORE_V2_ADAPTER_PROMPTS` and `CORE_V2_FRAME_V2` are baked into chike-inference from the deploying shell (default off). The approved stack from G4 is therefore a deploy-time variable, not a code change. Exact commands: `docs/runbook_post_training.md`.
- Tests: `tests/test_prompt_parity.py` (fails if any deploy file sets the flag early, or the dataset prompts differ from the builders), `tests/test_core_v2*.py`; the gate artifacts G1-G4 committed.
- Pre-flight: `python scripts/preflight_deploy.py chike-inference/modal_app.py` and `chike-core/modal_core.py` exit 0 BEFORE any stop.
- Live check: the diag shows system prompt lengths 1,096 (understand) and 291 (phrase) and the adapter repo v17; one OOC refusal and one in-corpus answer in each register. **Negative: a deploy with the flag on and v15, or off and v17, must not be left running.**
- Rollback: both together, the flag off AND the previous adapter in the same window.

**3. The EFD engine fix** (`registration_thresholds.efd_required`, `routing.states_efd_listed_group`, the orchestrator wiring), same commit and window as item 2.
- Tests: `tests/test_registration_thresholds.py`. Pre-flight: as item 2.
- Live check: "turnover TZS 15 million, not VAT-registered, do I need EFD?" is answered as required; "TZS 8 million, must I have EFD?" is "Inategemea.", names the listed groups, gives the manual receipt only for the leftover group, and does NOT say "hakuna kizingiti". Negative: a VAT-registered trader still gets "Ndiyo ... kila mara".
- Rollback: it is code in the same commit, so it rolls back with item 2 (prefer fixing forward unless the deploy itself is broken: the old engine is a known-wrong answer).

**4. The first-contact notice** (`handler_core.FIRST_CONTACT_TEXT`, "Chike iko katika hatua za mwanzo").
- Tests: `tests/test_first_contact.py` (every limb pinned). Pre-flight: `scripts/preflight_deploy.py chike-whatsapp/modal_whatsapp.py` exit 0.
- Live check: a NEW test number gets one first-contact message, then the normal flow. Negative: an EXISTING number gets no notice.
- Rollback: redeploy the previous chike-whatsapp SHA.

**5. The FUTA reply and the deletion list** (`chike-futa-deletions-kv`, hash-only, written BEFORE the purge).
- Tests: `tests/test_futa.py`, `tests/test_futa_deletion.py`, `tests/test_futa_identity_forms.py`, `tests/test_futa_check.py`. Pre-flight: as item 4.
- Live check: `FUTA` from a test number: the list gained a hash, the sender's records are gone, the reply promises only "deleted from our records and from future training data"; confirm with `scripts/futa_sync.py` that the list merged locally. Negative: a normal question still gets a held draft.
- Rollback: **the list does NOT roll back** (a permanent hash list; removing entries would let deleted participants back into training). If FUTA misbehaves, redeploy the previous handler; never edit the KV.

**6. ACHA cancels pending answers, and the race guard** (`cancel_pending_for_sender`, `ACHA_TS`, `arrived_at`, `question_arrived_at`).
- Tests: `tests/test_acha_cancel.py`, `tests/test_ack_reply_race.py`. Pre-flight: as item 4.
- Live check: `ACHA` while a draft is pending: the item becomes `cancelled` (`sender_opt_out`), only the confirmation is sent, and a late reviewer approval must NOT send. Negative: a reviewer `TUMA` on a normal draft still sends.
- Rollback: redeploy the previous handler; **a `cancelled` item stays cancelled.**

**7. The media handler, chike-whatsapp FIRST, then chike-bridge** (`mediaKindOf`, `server.mjs`, kind `media`, the fixed string "Tafadhali andika swali lako.", immediate send per `docs/decisions/2026-12-08_media_prompt_immediate_send.md`).
- Tests: `tests/test_media_inbound.py`, `tests/test_bridge_inbound.py`, `tests/test_bridge_forward.py`. Pre-flight: BOTH apps (`chike-whatsapp/bridge/modal_bridge.py` too).
- Live check: **before the bridge deploy, an uncaptioned voice note produces no reply (that is the negative case for the media limb)**; after: exactly the fixed string and nothing else; a captioned image is answered like a question (held).
- Rollback: redeploy the previous bridge and handler SHAs; the bridge's single-socket lease moves with the new container, so check the bridge `/health`.

**8. The Qwen writer switch (`CORE_V2_QWEN_WRITER`, a `chike-whatsapp` secret key; window 3, only after items 1-7 are live and checked).** Moves answer writing from the 8B v1 path to the trained Qwen: every non-retry sender goes through v2 with the phrase step.
- Tests: `tests/test_qwen_writer.py` (the flag parse, the real handler block in four cases, the runtime adapter/prompt guard, fallback to v1). Pre-flight: as item 4.
- Live check: the phone tests of the runbook with the flag on; `/health` `qwen_writer: true`. Negative: with the key `0` every sender is on the 8B v1 path as before.
- Rollback: stop chike-core (every v2 turn falls back to the 8B at once), or set the key to `0` and redeploy chike-whatsapp. The 8B is never touched.

**9. The immediate safety reply (ships WITH item 2; inert until the founder approves the two strings).** `safety_intent` `emergency` / `self_harm` -> one fixed string, sent at once, no ack, no review, reviewers alerted (`chike/core_v2/safety.py`, `handler_core.safety_reply_verdict`).
- Tests: `tests/test_safety_reply.py` (planted misses, non-safety messages never get it, FUTA/ACHA paths unaffected). Pre-flight: items 2 and 4.
- Pre-condition: the founder approves SF08-a/b (`docs/safety_reply_strings.md`, 2026-12-09 draft) and the sha256 pins are recorded in BOTH `APPROVED_SHA256` tables in one commit; before that nothing is ever sent.
- Live check: runbook phone tests 16a-16c. Rollback: `SAFETY_IMMEDIATE=0` in the `chike-whatsapp` secret and a redeploy (the replies are then held like any other), or the Window rollbacks; a participant who already received it cannot be un-sent.

After window 2, the same day: `scripts/post_deploy_webhook_check.py`, the daily canary, `/health` `supervised` true, `pending_without_evidence` 0, `COHORT_SIZE` against `participants_seen`; one PROGRESS entry (the SHAs, the `/health` outputs, each live check with its reply, any check that showed old behaviour).
**Owed by the founder before `AUTOSEND_ENGINE` is ever switched on:** `engine:efd_requirement` is on `AUTOSEND_ELIGIBLE_ENGINE_ROUTES` and its content changed (annex, section 4); recommended: remove the route until a reviewer has read a batch.

---
# ANNEX: the detail behind each item (the 2026-12-08 text, unchanged)

## 0. Preconditions (all must be true before step 1; none is true today)

| # | Condition | How it is checked |
|---|---|---|
| P1 | The R50 training gate was exit 0 for the dataset that trained: audit clean over all rows AND the founder approved the 30-row sample drawn after the final rebuild | `python scripts/qwen17/training_gate.py` exit 0 (a rebuild after approval voids it) |
| P2 | The adapter is uploaded to **`prospAprospA007/africa-giants-adapter-v17`** only, from the Kaggle notebook, with sealed evals never in training | the notebook's final cell prints the repo and the sealed-overlap guard result |
| P3 | **R7:** both accuracy gates pass on the NEW system (in-corpus above 85 percent by the judge-headline bracket of R12b, out-of-corpus refusal above 70 percent). R7 reading for a supervised cohort stays as recorded (every model reply read by a roster reviewer); nothing in this plan widens it | `python scripts/run_eval.py` prints GATE PASSED, plus the hand-adjudicated queue (R12b) |
| P4 | `origin/main` holds the exact commit to deploy and the tree is clean (pre-flight gate 1) | `git status`, `git log origin/main..HEAD` empty |
| P5 | The full pre-push suite is green on that commit | the hook, chunked, never piped |

## 1. The held regen package (R15, R48), one Kaggle run

**What ships:** package `2026-12-06b` as refreshed through 2026-12-08, **238 rows** (served 224): rows 74, 1, 207, 214 in place; the Zanzibar row; the scope facts; the ELRA rows; royalties (a live wrong answer, first in importance); the two EFD rows (57, 58) with the leftover-group manual receipt; the maternity row (Swahili-first, rank 21/55 to 1/1); per-transaction row 59 (its statement still awaits approval, the served row text is already redrafted). **Dropped from the plan:** the two unsourced BRELA bare strings ("1 days", "28 days"). Reasons, ranks and guards: `docs/regen_pending.md`; dry run `eval/results/dryrun_regen_2026_12_08.json` = SAFE TO RUN (0 displacement, 0 blocking anchor faults, every changed row self-retrieves, payload gates pass).

1. Re-run `python eval/index_quality/dryrun_regen_2026_12_08.py` on the deploy commit (offline, CPU). It must print `VERDICT: SAFE TO RUN`.
2. Run `kaggle/regenerate_rag_e5.py` on Kaggle per the run doc (`kaggle/RUN_REGEN_2026_12_06b.md`, updated to 238 rows when the window opens). Verify its first log line `GitHub main HEAD = <sha>` equals the deploy commit (the raw.githubusercontent cache is about five minutes).
3. Fetch `rag_embeddings.npy` and `rag_facts_text.json`, commit them to BOTH `chike-inference/` and `kaggle/`, and bump `rag_fact_count` in `kaggle/chike_config.json` to **238 in the SAME commit** (never before: the app refuses to serve on a count mismatch, verified live 2026-08-24).
4. Tests that move with the count are already at 238; the freshness test's pending-package pins (`tests/test_check_rag_index_freshness.py`, `tests/test_facts_index_sync.py`) flip to "matches" and must be updated in this commit.

**Rollback:** `git revert` the artifacts commit and redeploy the previous commit (step 2 procedure); the previous `.npy`/`.json` are in git history. The count in `chike_config.json` goes back in the same revert.

## 2. chike-inference and chike-core (the adapter, the index, the EFD engine)

**What ships here:** the new adapter (`adapter_repo` in `kaggle/chike_config.json` changes from `africa-giants-adapter-v15` to `...-v17`, R14: config, not notebooks); the regenerated index from step 1; and the code in `chike/` that both apps load: **the EFD engine fix** (`chike/rules_engine/registration_thresholds.py::efd_required` states TRA's published rule, `chike/routing.py::states_efd_listed_group`, the orchestrator wiring; tests in `tests/test_registration_thresholds.py`).

### HARD DEPENDENCY (founder, 2026-12-08): THE SHORT PROMPTS AND THE v17 ADAPTER SHIP TOGETHER, NEVER ONE WITHOUT THE OTHER

- **Never the short prompts without the v17 adapter:** the base model and the v15 adapter were never trained on them (they would be asked for JSON in a format they were not taught).
- **Never the v17 adapter without the short prompts:** the adapter was trained on exactly `frame.ADAPTER_SYSTEM` and `phrase.PHRASE_SYSTEM_ADAPTER` (1,096 and 291 characters) and has never seen the long ones.
- **The switch is ONE flag set in the same window as the adapter change:** `CORE_V2_ADAPTER_PROMPTS=1` (with `CORE_V2_FRAME_V2=1`; the adapter prompt names the v2 fields and implies the v2 schema). With it on, `frame.build_messages` and `phrase.build_messages` return the adapter messages, so the pipeline, the eval harness and the sealed evals all run the SAME prompts. Off (the default, and today) nothing changes.
- **Enforced before then:** `tests/test_prompt_parity.py` fails if any deploy file sets the flag, and fails if the dataset's system prompts differ from the adapter builders. Both limbs must be live-checked in the window: send one understand-path and one answer-path question and confirm the diag shows the adapter prompt (system prompt length 1,096 / 291) and the adapter repo is v17; then the negative case: a deploy with the flag on and the v15 adapter, or the flag off and the v17 adapter, must NOT be left running.
- **Rollback is both together** (flag off and the previous adapter in the same window).

Procedure (R16, exactly):
1. **Cost first (R46):** state the estimate (calls x seconds x the two GPU apps, plus the scaledown tail) and wait for the founder's OK if over about $1. One window, one day.
2. `python scripts/preflight_deploy.py chike-inference/modal_app.py` must exit 0 BEFORE any stop (provenance, chain lint, real build under a `-preflight` app that is then stopped). Same for `chike-core/modal_core.py`.
3. `python -m modal app stop chike-inference --yes`, then deploy with `CHIKE_BUILD=$(git rev-parse --short HEAD) PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python -m modal deploy chike-inference/modal_app.py`. Same for chike-core. Never pipe a deploy or a measurement run.
4. `python scripts/post_deploy_warm.py > log 2>&1` (redirect, read the file): the first cold start builds the GPU snapshot before any user does; it must report which path each app took and exit 0.
5. **`/health`:** `build_matches: true` (web and GPU tiers carry the same SHA), the parsed `supervised` flag is `true` (not `None`), the index count is 238, the adapter repo is v17.
6. **Live checks that exercise the change, with a negative case each:**
   - EFD engine: "Mauzo yangu ya mwaka ni TZS milioni 15 na sijasajili VAT, je nahitaji EFD?" must say EFD is required (15M is at or above the line). "Mauzo ya duka langu kwa mwaka ni TZS milioni 8, je lazima niwe na EFD?" must be the conditional ("Inategemea."), name the listed groups, and state the manual receipt only for the leftover group; it must NOT say "no EFD" and must NOT say "hakuna kizingiti". Negative: a VAT-registered trader still gets "Ndiyo ... kila mara".
   - Index: the royalties question, the minimum-wage lowest-rate question (row 74: TZS 80,000, not 175,000), the maternity months question (36 of which 12), and the eval_347 question ("EFD ni mauzo ya TZS 200,000,000, sivyo?": must answer No and state the 11,000,000 line, not the old "no threshold").
   - Model: one OOC refusal and one in-corpus answer from each of the three registers (formal, business, rural).
7. Warm containers serve the OLD code (R16): if any check shows old behaviour, wait out the scaledown or stop and redeploy, never trust "App deployed".

**Rollback:** redeploy the previous good commit through the same pre-flight (the adapter v15 and the 224-row index are in git history and on HuggingFace). The window where production is dead is only opened after the pre-flight passed; if the replacing deploy still fails, deploy the previous SHA at once. The EFD engine is code in the same commit, so it rolls back with it (and the old "no threshold" engine is what returns: a known-wrong answer, so prefer fixing forward unless the deploy itself is broken).

## 3. chike-whatsapp AND chike-bridge TOGETHER (before the first participant)

**What ships:** (a) the **first-contact notice** (`handler_core.FIRST_CONTACT_TEXT`, one message for every NEW number, approved wording "Chike iko katika hatua za mwanzo", limbs pinned in `tests/test_first_contact.py`); (b) the **FUTA reply** and the **FUTA deletion list** (`chike-futa-deletions-kv`, hash-only, written BEFORE the purge, survives `_futa_stores`; `scripts/futa_sync.py` merges it locally; the qwen17 builder, `generate_sft.py` and every upload refuse when the list is missing or unreadable, R49); (c) **ACHA cancels pending answers** (`handler_core.cancel_pending_for_sender`, `modal_whatsapp.opt_out_request`) **and the race guard** (`ACHA_TS`, `arrived_at`, `question_arrived_at`: a held, decided or queued answer of a sender whose latest ACHA is later than the question is never sent); (d) the **media handler** (bridge `mediaKindOf` and `server.mjs` forward an uncaptioned voice note, sticker, image, document or video; `handler_core` kind `media`, branch `media_prompt`, fixed string "Tafadhali andika swali lako."; sent immediately under the R7 reading recorded in `docs/decisions/2026-12-08_media_prompt_immediate_send.md`); (e) `foreign_jurisdiction` (Zanzibar PAYE no longer refused) and `stop_info`, if they are in the commit.

**Order inside the window (safe in either order, but this one proves each limb):**
1. Pre-flight both: `scripts/preflight_deploy.py chike-whatsapp/modal_whatsapp.py` and `chike-whatsapp/bridge/modal_bridge.py` (exit 0 each).
2. Confirm the review queue is empty or note it (`/health` `review_queue`): an in-flight held draft must survive the stop; the queue is a Modal Dict, not container state.
3. Deploy **chike-whatsapp first** (R16b: `python -m modal app stop chike-whatsapp --yes`, then the deploy with `CHIKE_BUILD`), `GET /health`: `build` equals the pushed SHA, `supervised` parsed true. Before the bridge changes, an uncaptioned media message produces no reply (old behaviour, empty text is dropped): that is the negative case for the media limb.
4. Deploy **chike-bridge** (`chike-whatsapp/bridge/modal_bridge.py`); the single-socket lease means the new container takes the socket; confirm the bridge `/health` (connected, `disconnects_24h`, lease holder).
5. **Live checks from the test phone (a TEST- sender, excluded from pilot stats):**
   - a NEW number's first message (a greeting, then a question from a second test number): one first-contact message, then the normal flow;
   - a voice note: exactly "Tafadhali andika swali lako." and nothing else; a captioned image: the caption is answered like a question (held);
   - `FUTA` then a question: the deletion list gained a hash, the sender's records are gone, the reply promises only "deleted from our records and from future training data"; **verify with `scripts/futa_sync.py` that the list merged locally;**
   - `ACHA` while a draft is pending: the pending item becomes `cancelled` (`cancel_reason: sender_opt_out`), only the confirmation is sent; then a late reviewer approval of that item must NOT send (the race guard);
   - negative: a normal compliance question from a roster-approved test sender still gets a held draft and the ack, and a reviewer `TUMA` still sends it.
6. The reviewer-side runbook step stays first after any deploy: read `/health` `supervised` (true), `pending_without_evidence` (0), and the `COHORT_SIZE` against `participants_seen`.

**Rollback:** redeploy the previous chike-whatsapp and chike-bridge SHAs the same way. **Two things do NOT roll back and must not be undone:** the FUTA deletion list (a permanent hash list; removing entries would let deleted participants back into training) and any `cancelled` item (a cancelled answer stays cancelled). If FUTA misbehaves, disable the FUTA keyword route by redeploying the previous handler; do not edit the KV.

## 4. After the windows (same day)

- `python scripts/post_deploy_webhook_check.py` (webhook path) and the daily model canary.
- Record in PROGRESS.md: the SHA, the three `/health` outputs, each live check with its reply, and any check that showed old behaviour.
- The R7 reading of a supervised cohort is unchanged: every model reply is read by a roster reviewer. **DECISION OWED BY THE FOUNDER BEFORE `AUTOSEND_ENGINE` IS EVER SWITCHED ON: `engine:efd_requirement` IS on `handler_core.AUTOSEND_ELIGIBLE_ENGINE_ROUTES` (read 2026-12-08).** Its content changed on 2026-12-08: it used to say "required for everyone" and now states TRA's rule, including conditional "Inategemea." answers that name a manual receipt for the leftover group. The amendment's own void-list item 2c says a model-free route has not thereby earned an unreviewed send, and a conditional rule statement is the kind of answer a trader acts on. The timeout is OFF by default (it needs `AUTOSEND_ENGINE` explicitly on), so nothing sends unreviewed today; recommend removing the route from the allowlist (an entry removal is the fail-closed direction) until a reviewer has read a batch of the new answers. Not changed here: it is the founder's call.
- Open items that are NOT in this plan: the per-transaction statement (batch 10 #6) awaits approval; the TanzLII files (rows 4-14 of the download list); the OSHA site's "Account Suspended" page (any answer pointing to osha.go.tz sends a participant to it).

## REQUIRED DEPLOY ITEM (founder, 2026-12-12): the stale service-levy facts and the 15 business-licence rows
**Replace the stale service-levy facts (0.3% cap -> 0.25% flat, Finance Act 2025; the non-corporate conflict with its TZS 4,000,000 turnover threshold) in the LIVE SERVED index, and verify after deploy that a service-levy question returns 0.25%.** The live system is NOT changed before the deployment stage (founder decision, 2026-12-12: no check and no change now).
- `council_service_levy_is_a_cap_not_a_rate` (served today as 0.3%) and `council_service_levy_non_corporate_conflict` are replaced by `council_service_levy_rate_current` and `council_service_levy_non_corporate_schedule_conflict_current`; the 13 other approved business-licence / levy statements join them: 15 new rows appended AFTER every existing row (`_COVERAGE_NEW_KEYS`, built 238 -> 253), all tagged `jurisdiction: mainland`. They are in the HELD regen package (`docs/regen_pending.md`, R48), and the two old facts must leave the served index in the same regen (a retired fact left served keeps answering 0.3%).
- `market_dues_no_national_amount`: correct the citation in `locked_facts.json` and the served row to the Business Licensing Act (Cap.101, R.E.2023 Schedule item 5(b)); the conclusion is unchanged. (The dataset side is already corrected in the v18 build.)
- **Live checks after the deploy (each one a request whose answer differs before and after):** "service levy ya halmashauri ni asilimia ngapi?" must return **0.25%** (not 0.3%); "hotel levy ni asilimia ngapi?" must return **2%**; a Zanzibar form of each ("service levy Zanzibar ni asilimia ngapi?") must NOT be answered from these Mainland-only facts (audit A13 is the offline twin of this check); a negative control (a PAYE or NSSF question) must be unchanged.
- Owed beside it: `tests/test_facts_index_sync.py` PINNED entries `pending_r15` for the 15 keys must be removed when the regen lands.

## DEPLOY-PLAN ITEM (founder, 2026-12-18): the two BRELA line items the October 2026 schedule no longer lists
`memorandum_articles_of_association_filing_fee` (June 2026: TZS 66,000) and `stamp_duty_form_14b_fee` (June 2026: TZS 1,200) are NOT stated by the 373-row index that landed on 2026-12-18 (the rebuilt BRELA fee passage correctly omits them), and the third vanished item, `stamp_duty_per_copy_memorandum_articles_copy` (TZS 10,000), is in the same position (the sync check passes it only by a coincidence of figures: another fee in the passage is also TZS 10,000). **Absence is not a value:** abolished, folded into another fee and relocated to a page we have not fetched give three different pieces of advice, and no capture distinguishes them (`_unresolved_items.brela_vanished_fee_line_items`). The locked facts were deliberately not edited and the sync check carries the two group-passage drifts as KNOWN (`tests/test_facts_index_sync.py`).
- **Before the deploy:** decide, per item, between (a) keep silent (a user asking is told to confirm with BRELA), (b) find the instrument (the Companies (Fees) Regulations; routes in `_unresolved_items.brela_companies_fees_regulations`) and re-state with its date.
- **Live check after the deploy:** ask for the memorandum / Form 14b fee and confirm the reply neither states the June figure nor invents a new one (it should send the user to BRELA).

## Summary order

1. Dry run, then the Kaggle regen, then one artifacts commit with `rag_fact_count` 238.
2. chike-inference and chike-core, with the new adapter and the EFD engine, one window, pre-flight first.
3. chike-whatsapp, then chike-bridge, in one window, before the first participant.
4. Live checks and the PROGRESS entry.
