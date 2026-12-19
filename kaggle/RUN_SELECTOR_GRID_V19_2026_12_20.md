# v19 W2 SELECTOR GRID — 2026-12-20 (CPU ONLY, NO GENERATION, NO SEALED CONTENT)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS` (attached to the notebook).** Cost: no GPU; a few minutes of CPU (e5 encodes about 440 short queries against the 373-row index; BM25 is plain Python). R46: no GPU estimate needed.

It clones main, REFUSES unless the index shas are `d67c47fb` / `cf4c5765`, then **stops by itself (exit 3, prints `STOP: THE BASELINE DOES NOT REPRODUCE THE RECORDED RUN`, evaluates and uploads nothing)** unless the baseline reproduces the recorded v19 run on every gate400 row that kept a phrase diagnostic (best score to 0.002; stored `n_facts` exactly; the founder-accepted implied check where none was stored) and the variant machinery at w=0 / bonus=0 equals the production selector on all 400 rows.
Then it evaluates the pre-registered grid (27 cells of `MAX_FACTS` x margin x floor, 3 hybrid weights, 2 topic bonuses, and the combination only if both single settings pass), prints one table and the winner under the pre-registered rule, writes `selector_grid_v19.json` (ids and counts only) and uploads it, in ONE commit, to the PRIVATE repo `prospAprospA007/africa-giants-diagnostics-private`, path `stage2_v19/selector_grid_2026_12_20.json`, only when the Kaggle secret exists.
The pre-registration (populations, settings, the pass bar, the winner rule, the limits) is the module docstring of `eval/controls/stage2_diagnosis_2026_12_19/selector_grid_v19.py` and section 9 of `docs/decisions/2026-12-20_round_v20_plan.md`; both are committed before this cell is first run.

## The cell (one cell)
```python
!git clone https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git
%cd AFRICA-GIANTS
!git log --oneline -1
!pip -q install sentence-transformers huggingface_hub
!python -I -X utf8 -c "import sys,os; sys.path.insert(0, os.getcwd()); sys.path.insert(0, 'eval/controls/stage2_diagnosis_2026_12_19'); import selector_grid_v19 as G; G.main()"
```
**Expected baseline line (from the stored run, before it is run): `checked 218, best_score_match 218, exact_checked 135, exact_match 135, implied_checked 83, implied_match 83 -> OK`.** (The first run, at cb731ec, stopped at implied 81 of 83; cause and fix are in section 9 of the plan.) Check the logged `git log` line is the commit the founder expects (raw/CDN staleness, R15 step 2), and that the first lines read `index text sha256 d67c47fb... | embeddings sha256 cf4c5765...`, `baseline reproduction ... -> OK` and `WRONG-FACT rows 15 (expected 15)`.

## What to relay
The whole table (one line per setting), the `WINNER per the pre-registered rule` line, the `baseline reproduction` line and the upload line. If it printed STOP, relay that line and the counts above it, and do not read anything else from the run.
