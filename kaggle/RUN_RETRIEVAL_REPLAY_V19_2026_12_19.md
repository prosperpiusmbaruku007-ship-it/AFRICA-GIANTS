# v19 STAGE-2 RETRIEVAL REPLAY — 2026-12-19 (CPU ONLY, NO GENERATION, NO SEALED CONTENT)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS` (attached to the notebook).** Cost: no GPU; a few minutes of CPU (e5 encodes 139 + 86 short questions against a 373-row index). R46: no GPU estimate needed.

It clones main, REFUSES unless the index text sha256 starts `d67c47fb` and the embeddings sha256 starts `cf4c5765`, replays retrieval exactly as production does for the judge400 wrong rows (both brackets) and the 86 live-right/v19-wrong rows, prints
a summary table, writes `retrieval_replay_v19.json` (ids, keys, ranks, scores: no row text) and uploads it in ONE commit to the PRIVATE Hub dataset repo `prospAprospA007/africa-giants-diagnostics-private`, path `stage2_v19/retrieval_replay_2026_12_19.json`.
Upload happens only when the Kaggle secret exists. Harness: `eval/controls/stage2_diagnosis_2026_12_19/replay_retrieval_v19.py` (module docstring has the decision rule and its limits).

## The cell (one cell)
```python
!git clone https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git
%cd AFRICA-GIANTS
!git log --oneline -1
!pip -q install sentence-transformers huggingface_hub
!python -I -X utf8 -c "import sys,os; sys.path.insert(0, os.getcwd()); sys.path.insert(0, 'eval/controls/stage2_diagnosis_2026_12_19'); import replay_retrieval_v19 as R; R.main()"
```
Check the logged `git log` line is the commit you expect (raw/CDN staleness, R15 step 2), and the first output line reads `index text sha256 d67c47fb... | embeddings sha256 cf4c5765...`.

## What to look at in the output
1. `replay agreement with the recorded v19 run`: `best_score_match` and `n_facts_match` should equal `checked` (about 96). If not, the replay is not the system that ran: stop and report.
2. The summary table per row set: mechanical (mapping-based) categories, `unmapped`, the word-overlap proxy counts beside them, and the PROXY best-gold-overlap row's shown / top-10-but-not-shown counts.
