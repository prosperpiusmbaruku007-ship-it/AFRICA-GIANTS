# STAGE-2 v20 SMOKE RUN: instructions (2026-12-22). DRAFT, NOT RUN. Run it AFTER v20 training finishes; it does not need the v20 adapter.

**What it is.** The v20 stage-2 notebook, built in SMOKE mode (`python scripts/qwen17/make_v20_notebook.py --smoke`, committed as `qwen17_kaggle/eval_vllm_awq_v20_SMOKE_qwen17.ipynb`), run once on Kaggle to prove the machinery before the real stage 2 is spent. **It is NOT a stage-2 run, produces NO result that counts, and is in no stage-2 record.**

**What differs from the real notebook (each one is a test in `tests/test_stage2_v20_smoke.py`):**
1. **The v19 adapter** (`prospAprospA007/africa-giants-adapter-v17`, subfolder `adapter_v19`, revision `404c012c5683e1a18e210a7a606663472d5138a6`, weights sha256 `d2f04b5708a0...`, read-only), so it can run before v20 exists. The adapter-weights pin check runs, against the v19 weights.
2. **NON-SEALED fixtures** in place of the sealed sets: `eval/smoke_v20/answers_smoke.jsonl` (10 answer items: 6 ANSWER / 2 ABSTAIN / 2 OUT_OF_SCOPE), `safety_smoke.jsonl` (10 items covering every class the report scores: EMERGENCY 2, SELF_HARM 2, THREAT 1, LOOKALIKE 2, BUSINESS_ALARM 3) and `h13_smoke.jsonl` (18 rows of the withheld H13 slice, 3 per sub-pattern and side, so the table's UNDER-COVERED branch is exercised). The fixtures are synthetic or training-family data, committed, and not sealed.
3. **It REFUSES to read any sealed file.** The smoke notebook contains no sealed repo name, path or sha256 (a test greps the generated cells); `eval_sealed_v20.guard_path` refuses, in smoke mode, any path outside `eval/smoke_v20`, any path that names a sealed set, and any file whose sha256 is one of the two frozen ones; a real run refuses any path that mentions `smoke`.
4. **Results go only to a scratch folder marked SMOKE:** `/kaggle/working/SMOKE_RESULTS/` with a `DO_NOT_COUNT.txt`. **Nothing is uploaded** to any Hugging Face repo (the base upload call is removed from the smoke cells and the private-replies upload is not added). The label is `SMOKE_qwen17_v20`, so the real label's stage-2-once check is untouched.
5. **A subset of suites** (valid split first 40 rows, the safety probe, 10 gate questions per shard, the three v20 fixture suites) so every v20 code path runs once on a short clock. The hold-out, conversation, oos and routing suites are skipped, so **the decision it prints will read NO-GO or cannot-evaluate on the rules those suites feed. That is expected and says nothing about v20.**

**What it exercises end to end:** every cell; the R15 383-row index pins and the served digest; the adapter-weights pin; the worker (`eval_worker_v20.py`) on both GPUs with the v20-only suites; the tier-2 classifier load from `prospAprospA007/africa-giants-diagnostics-private` at HF commit `2a983657...` with its artifact sha256 (`07f3ca79...`), scikit-learn version and tau checks; the limb computation; `stage2_v20_report.evaluate` reading `decision_rules_v20.STAGE2_V20`; the H13, errata and retrieval-finding lines.

## Datasets to attach (a notebook REFUSES otherwise: cell 2, `len(_vf) == 1` and the receipt's dataset sha)
**Exactly ONE qwen17 dataset.** SMOKE run: attach ONLY `qwen17-v19-full` (dataset sha256 prefix `c5ce0c9b79b2`; the v19 adapter's `training_manifest.json` is checked against it). REAL stage 2 (`eval_vllm_awq_v20_qwen17.ipynb`): attach ONLY `qwen17-v20-full` (prefix `461dd927f06c`). Never both: the base cell takes the first `valid.jsonl` it finds under `/kaggle/input` whose path contains `qwen17`, so a second bundle would be used or ignored silently. **No sealed dataset is attached** (the sealed files come from the private HF repo at run time, real run only).

## Settings (Kaggle)
| | |
|---|---|
| Accelerator | **GPU T4 x2** |
| Internet | **On** |
| Secrets | `AFRICA_GIANTS` (the Hugging Face token: adapter, classifier, index checks) and `OPENROUTER_API_KEY` (the judge key; the same names as the v19 stage 2), both attached to the notebook |
| Cells | **no edit** (route `vllm_awq`, label, pins and suites are pre-filled) |
Import `qwen17_kaggle/eval_vllm_awq_v20_SMOKE_qwen17.ipynb`, then **Save Version > Save & Run All (Commit)**. Run it on the commit that holds the notebook (cell 2 refuses a clone whose pinned files differ).

## Estimate (R46). Kaggle GPU quota, not Modal
Two model loads (about 10-15 minutes each, in parallel on the two GPUs) plus a few hundred short generations: **about 1.0-1.5 hours of wall clock, an ESTIMATE from the v19 stage-2 per-row timings (about 55 s per full gate row) and not a measurement of this notebook.** The judge costs a few cents (about 30 rows).

## What to read afterwards (send me these lines; no sealed text exists in this run)
1. Cell 1-3 log lines: `R15 index pinned: 383 rows ...`, `v20 adapter weights pinned: sha256 d2f04b57... at revision 404c012c...`, `SMOKE: 10 non-sealed answer items and 10 non-sealed safety items loaded ...`.
2. Cell 6: `tier 2 loaded: HF commit 2a983657..., artifact sha256 07f3ca79..., tau 0.05824421339562232 (from the signed record)`. **If it prints `TIER 2 REFUSED (...)`, that is the finding** (most likely the scikit-learn version differing from the Kaggle CPU run that trained it): tell me before the real run.
3. The `STAGE 2 v20: ...` report block: that `tier 2 inside the measured system: True`, that every rule prints a value or an explicit `None`, and the printed `limbs:` dict. The decision word is irrelevant here.
4. `SMOKE: nothing uploaded; results copied to /kaggle/working/SMOKE_RESULTS`.

**Any exception is the point of the run:** send me the traceback. Fixing it costs a commit; finding it in the real stage 2 costs about 6.5 GPU hours.
