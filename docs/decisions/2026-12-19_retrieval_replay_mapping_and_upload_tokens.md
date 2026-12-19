# 2026-12-19: retrieval-replay hand-mapping, hard stop, and explicit-token uploads

**Recorded by the Claude Code stage-2 v19 diagnosis session, on the founder's instructions of 2026-12-19.**

## 1. The hand-mapping (`eval/controls/stage2_diagnosis_2026_12_19/expected_fact_map.json`)
- Covers the 86 live-right/v19-wrong judge400 rows ONLY. For each: the question and gold (`eval/results/gate_production_0e11c3d.json`) read against the full pinned 373-row index (text sha256 `d67c47fb`, embeddings `cf4c5765`), written BEFORE any replay output existed. Value = the index fact keys whose text states the gold answer, `"ABSENT"` (no row states it) or `"UNCLEAR"` (counted separately). Each row has a one-line reason in `_reasons`.
- Counts: **51 mapped, 20 ABSENT, 15 UNCLEAR.** The bracket rows outside the 86 have no mapping and stay `unmapped` (proxy-only).
- Method limits, stated: a row only about the same topic is not a mapping; partial coverage is noted per row; a gold that contradicts the served index (`eval_176`, `eval_355`) is UNCLEAR, not mapped. This is NOT a verification of any gold against primary sources.
- **AUTHORSHIP CONSTRAINT.** This session has read judge400 (golds, replies, proxy categories). It must therefore **never author or word v20 facts or index rows**: the mapping records what the CURRENT index states and nothing more. Whoever writes v20 content must not be a session that read these rows. (R21's burn rule, applied to the author.)

## 2. The replay rule and its hard stop
`ABSENT` -> missing fact; mapped but none of the mapped rows in the shown facts (floor 0.80, margin 0.03, max 3) -> wrong fact retrieved; mapped and shown -> writer, unless the stored path says routing (card/clarification/refusal) or over-abstain ("Sina uhakika"). The PROXY column (best word-overlap row against the gold) is kept for all rows and never sets a category.
The Kaggle run **stops (exit 3), summarises nothing and uploads nothing** unless `checked`, `best_score_match` and `n_facts_match` are all 96 (the rows whose recorded v19 run kept a phrase diagnostic). Tested offline with a stub embedder (`tests/test_replay_retrieval_v19.py`).

## 3. Explicit-token uploads (after the stubbed dry run published through an ambient `HF_TOKEN`)
The bogus file `stage2_v19/retrieval_replay_2026_12_19.json` was deleted from the private repo `prospAprospA007/africa-giants-diagnostics-private` (repo kept, private). Uploads may use only an explicit Kaggle secret or an explicit CLI `--token`.
- **Fixed and tested** (`tests/test_hf_upload_explicit_token.py`, planted with `HF_TOKEN` set): `scripts/upload_dataset.py`, `scripts/hf_clean_upload.py` (both now require `--token`), `scripts/build_eval_notebook.py` (generated notebook cell: Kaggle secret only), `replay_retrieval_v19.py`, and the `hf-uploader` skill text.
- **Not changed, and why:** the R10-protected paths (`kaggle/*.py`, `kaggle/*.ipynb`, `notebooks/`, `run.py`) are listed in the session report for the founder; `run.py upload` now fails closed with "no token given" because `upload()` takes the token explicitly.

## Addendum 2026-12-19: why the first Kaggle run stopped (n_facts_match 52 of 96), and the fix

Cause. `phrase.run` stores `n_facts` only on the "phrased" outcome. Of the 96 recorded rows that kept a phrase diagnostic, 52 are "phrased" (count stored) and 44 are not (27 `model_says_not_covered`, 17 `checker_rejected`; best_score and `covers` stored, count never written). The old check scored a missing count as a mismatch, so 52 was the ceiling regardless of the replay. All 52 stored counts were reproduced, and best_score matched on all 96, index pins matched. No retrieval/selection step was found missing from the replay (the selector was a copy with the same constants).
Fix. The replay now IMPORTS `chike.core_v2.phrase.select_facts` (no copy). n_facts is checked EXACTLY on the 52 rows that stored it, and by an IMPLIED check on the other 44 (writer was reached, so the replay must show >=1 fact and the production `chike.locality.coverage` must pass on them). The stop is still 96/96/96 and additionally requires exact 52/52. This is weaker than an exact count on the 44, which the record cannot support; stated plainly so the founder can decide whether it suffices.
Founder decision (2026-12-19): the implied check on the 44 rows with no logged n_facts is ACCEPTED; no GPU rerun to log the count.
