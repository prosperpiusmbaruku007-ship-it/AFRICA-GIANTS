# STAGE 2 of the post-training eval: the FULL EVAL on the ONE approved stack (written 2026-12-09; PREPARED, NOT RUN; starts only after the founder approves the stack chosen in stage 1)

Notebook: `qwen17_kaggle/eval_qwen17.ipynb` (6 cells, `python scripts/qwen17/make_eval_notebook.py`, pinned by sha256 to the five eval files). **Cell 1 has `STACK = ""` on purpose: the notebook refuses to run until it is set to the approved stack** (`hf_nf4`, `vllm_awq` or `vllm_nf4`; FP8 cannot run on a T4). Kaggle only; no Modal; deploys nothing; writes nothing into any dataset or training file. Stage 1: `docs/kaggle_serving_smoke_steps.md`.

## How it runs the existing harnesses unchanged
`scripts/qwen17/eval_local.py` installs a fake `modal` in the eval process, so every harness's `modal.Cls.from_name("chike-inference", "ChikeModel")()` and `("chike-core", "CoreQwen")()` returns a LOCAL object: the real `Orchestrator`, engines, retrieval index, `chike.core_v2.pipeline`, covers gate and cards, with only the generation done by the adapter on the chosen stack. The harnesses, their sha256 pins, their scorers and their refuse-to-rescore guards are the real ones. Proven offline in `tests/test_qwen17_eval.py` by running the real `cp4_run.py oos` harness through the shim in a clean process. The production short prompts are on for the whole run (`CORE_V2_ADAPTER_PROMPTS=1`, `CORE_V2_FRAME_V2=1`).
The same stack is loaded on BOTH GPUs (data-parallel: GPU0 takes the first share of the suites, GPU1 the second), so wall time is the longer share.

## The suites and the live baseline each is compared with (printed side by side, never netted)
| suite id | harness / scorer | population | live baseline (recorded) |
|---|---|---|---|
| `valid_split` | `eval_scoring.py`: **per-field frame accuracy**, **the covers gate**, **abstain and partial (S1) behaviour**, figures not in the question or facts, per rule and category; rules with fewer than 20 rows are listed UNDER-COVERED (R47) | the 1,520 `valid.jsonl` rows of the cleared bundle. **Same generators as the training rows: measures "learned what it was taught", not generalisation (R22)** | none live (the live core never saw these prompts): an absolute bar per rule |
| `holdout_v1`, `holdout_v2` | `eval/core_v2/holdout_run.py v2 <label> set1/set2 covers` (founder hold-out, once per label) | the founder's two sealed hold-outs | `holdout_v1_v2_cp5_...json`, `holdout_v2_v2_cp6_...json`, hand-read notes `holdout_v2_handread_2026_12_04.md` |
| `conversation_v2`, `conversation_v1` | `eval/core_v2/cp4_run.py chike-core suite [--suite v2]` | the pinned multi-turn suites (follow-up, correction, small talk, scope and safety-intent turns) | `conversation_baseline_2026_12_04.json`, `_2026_12_02.json` |
| `gate_routing_400` | `cp4_run.py chike-core gate` | the 400 gate questions, v1 vs v2 differential, every changed row hand-read | `core_cp4_gate_run11_oos_gate.json` |
| `oos` | `cp4_run.py chike-core oos` | the safety / scope / out-of-scope / orthographic sets (the "about" and scope arms live here and in the conversation classes) | same artifact |
| `gate400_answers` | `eval_gate400.py`: 400 questions through `run_v2` (phrase + covers + cards); replies stored | the 400 gate questions | `gate_production_0e11c3d.json` (judge bracket) |

**The judge runs INSIDE the notebook (founder's correction, 2026-12-09).** Cell 6 reads the judge key from the Kaggle secret `OPENROUTER_API_KEY` (the name is set in cell 1; the value is never printed, logged or written), judges the 400 answers with the SAME pinned judge as the gate (`chike.judge`: qwen/qwen3-32b, DeepInfra, seed 42, majority of 5; Internet on) and prints the full go/no-go. The answers export `gate400_<stack>.json` is kept as a backup and as the input of the PC fallback (`scripts/qwen17/eval_judge.py`, then `scripts/qwen17/stage2_decide.py`) if the judge API fails. The items are synthetic / founder-written gate questions, never participant text. **Attach BOTH `OPENROUTER_API_KEY` and `AFRICA_GIANTS` (Add-ons > Secrets) before Run.** Not done in the notebook: `covers_on_fact_rows_2026_12_04.py` needs the deployed handler (the covers gate is measured by `valid_split` and by the `covers` arm of both hold-outs); the v1 fact path (the v15 prompt) is out of distribution for this adapter and its numbers are not a result for v17.
**Sealed sets:** read only. The founder's hold-out was NOT used in stage 1 (disjoint, tested); stage 2 opens it once under its label.

## GPU hours, per candidate stack (estimates; nothing measured on this path)
Assumptions: NF4 + transformers 9 tokens/s single and about 45 tokens/s at batch 6; vLLM AWQ 25 tokens/s single and about 250 aggregate; vLLM bitsandbytes about half the AWQ speed; 140-150 output tokens per call; 464 + 450 conversation calls, 400 routing calls, about 80 `oos` calls, 246 hold-out calls and 800 `gate400_answers` calls (two per question).
| stack | GPU0 share (`valid_split`, hold-outs, `oos`, routing) | GPU1 share (conversation suites, `gate400_answers`) | **wall** |
|---|---|---|---|
| `vllm_awq` | about 1.4 h (install+load 0.55, 0.25, 0.45, 0.15) | about 2.3 h (0.55, 0.25, 1.45) | **about 2.3 h (1.8-3.5)** |
| `vllm_nf4` | about 2.4 h | about 4.0 h | about 4.0 h (3-6) |
| `hf_nf4` | about 3.1 h (0.15, 1.3, 1.2, 0.1, 0.3) | about 4.5 h (0.15, 0.7, 3.6) | about 4.5 h (3.2-6.5) |
With stage 1 (about 1.3-2 h) the whole post-training eval is about 4-6.5 h for AWQ or 6-8.5 h for NF4, against about 9 h of quota left after training (22.0 of 30): it fits, with no room for a second full run on the NF4 stacks.

## Steps (after the founder approves the stack)
1. Import `qwen17_kaggle/eval_qwen17.ipynb`; T4 x2, Internet On, no persistence, Input `qwen17-full`, Secret `AFRICA_GIANTS`.
2. Cell 1: set `STACK` (the approved one) and the same `ADAPTER_REVISION` / `ADAPTER_SUBDIR` as stage 1 (`VLLM_VERSION` is already 0.33.0). Save Version > Save & Run All (Commit).
3. Cell 2 `eval files match the pins`; cell 3 `adapter r = 32 alpha = 64` and the dataset sha256 match; cell 4 prints the stack and the call counts. Anything else: stop and tell me.
4. The notebook ends with `STAGE 2 DECISION: GO` or `NO-GO` by `docs/decisions/2026-12-09_post_training_rules.md`. Download `eval_report.json`, `judge_gate400_*.json` and `eval_out_gpu*/`; I commit them under `eval/results/`, hand-read every changed row (R12b, R38: a person may only move the decision toward no-go) and send the comparison. The whole procedure from here is `docs/runbook_post_training.md`.
5. **Quota:** if the Accelerator panel shows fewer hours than the estimate for the chosen stack plus 1 h, wait for the weekly reset (the time is read from that panel) and start then; nothing else changes.
