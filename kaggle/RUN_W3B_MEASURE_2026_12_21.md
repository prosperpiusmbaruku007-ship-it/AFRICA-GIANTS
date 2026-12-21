# W3b RETRIEVAL MEASUREMENT ON THE REPLAY — 2026-12-21 (CPU ONLY, NO GENERATION, NO SEALED CONTENT, NOT RUN)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS` (attached; used only to upload one JSON of ids/keys/ranks to the private diagnostics repo).** R46: no GPU, so no GPU estimate; the CPU cost is e5 encoding of about 390 short questions twice (once per arm), a few minutes.
**Pure Python, ONE cell, no `!` or `%` lines.** It clones main, then runs the committed script `eval/controls/w3b_retrieval_measure_2026_12_21.py` (its module docstring is the full method, populations and decision rule).

## What it measures
The landed 381-row v20 index (text sha256 `66cd74b5`, embeddings `b4cd4611`) against the 373-row v19 index at commit `8a6f345` (`d67c47fb` / `cf4c5765`), with `eval/controls/stage2_diagnosis_2026_12_19/replay_retrieval_v19.py`'s method and the PRODUCTION `chike.core_v2.phrase.select_facts` (imported, never copied; floor 0.80, margin 0.03, max 3). The v19 arm's fact keys come from the builder AT `8a6f345`, extracted with `git archive` and run in a separate process; both arms refuse unless their pins, row counts and builder reproduction hold.

## THE BARS, FIXED NOW, BEFORE ANY RESULT (the founder's instruction of 2026-12-21; the rule is `evaluate_bars`, tested in `tests/test_w3b_measure.py`)
- **(a)** Of the **15 wrong-fact-retrieved TARGET rows** (`eval/controls/stage2_diagnosis_2026_12_19/w3b_target_rows_2026_12_21.json`: the judge400 upper-bracket rows stage 2 v19 classified `wrong_fact_retrieved`; expected fact keys fixed from stored artifacts before any v20 retrieval: the hand mapping where the row has one, otherwise the best word-overlap row of the v19 index, a weaker expectation that the output labels), **at least as many get an expected fact SELECTED under v20 as under v19.**
- **(b)** **0 CONTROL rows lose their rank-1 fact.** Controls = the 243 live-right rows that v19 also got right (`gate_production_0e11c3d.json` `pass`, not in the 86 live-right/v19-wrong rows, not in the v19 wrong or queued rows). A control's rank-1 fact is the key at rank 1 under the v19 arm; it is LOST when under v20 that key is not at rank 1 (a removed key counts through its successors: `vat_registration_threshold` -> the two split rows). Deliberately strict: a new row that legitimately outranks an old one is a loss by this bar, and the bar is not adjusted afterwards.
- **(c)** **The R15 guards already PASS.** The script checks `eval/results/regen_landing_verification_v20_2026_12_21.json` is `VERIFIED`; the Kaggle regen's own guards (every critical query incl. the three VAT/EFD threshold displacement guards, contrast, eval_380 disambiguation, rank gate, correction_sync CLEAN) passed on `8142bfa` and are recorded in `docs/decisions/2026-12-21_r15_v20_landing.md`. The script says it can verify only the first half.

**R24 precondition (the run stops by itself):** before any bar is read, the v19 arm is replayed over the 139 replay rows and must reproduce the recorded v19 run on the 96 rows that kept a phrase diagnostic (`best_score` 96/96; `n_facts` exact 52/52 and implied 44/44). If it does not: `STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN`, exit 3, nothing written or uploaded. Report the numbers it prints and read no bar.

## The cell (one cell)
```python
import os, subprocess, sys

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

if not os.path.isdir('AFRICA-GIANTS'):
    assert sh(['git', 'clone', URL]) == 0, 'clone failed'
os.chdir('AFRICA-GIANTS')
sh(['git', 'log', '--oneline', '-1'])       # check this is the commit you expect (raw/CDN staleness, R15 step 2); the history must include 8a6f345
assert sh(['git', 'cat-file', '-e', '8a6f345^{commit}']) == 0, 'the clone has no 8a6f345: it is shallow or stale'
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'sentence-transformers', 'huggingface_hub']) == 0
rc = sh([sys.executable, '-I', '-X', 'utf8', '-c',
         "import sys, os; sys.path.insert(0, os.getcwd()); sys.path.insert(0, 'eval/controls'); "
         "import w3b_retrieval_measure_2026_12_21 as W; sys.exit(W.main())"])
print('W3B EXIT CODE', rc, '(0 = all three bars pass, 1 = at least one bar fails, 3 = the baseline arm did not reproduce: read nothing)')
```

## Reading the output
1. The first lines print both index pins (`66cd74b5...` / `b4cd4611...` for v20). A mismatch is a REFUSED, not a result.
2. `R24: v19 arm vs the recorded v19 run ...` must show `checked 96, best_score_match 96, n_facts_match 96, exact 52/52`.
3. TARGETS: one line per row, expected key(s), and per arm `SEL` or `---`, the best rank of an expected key, the keys shown. CONTROLS: only the LOST ones are listed, then the unchanged count. Then three `PASS`/`FAIL` bar lines and a VERDICT.
4. The JSON `w3b_retrieval_measure.json` (ids, keys, ranks, scores; no row text) is written to `/kaggle/working` and uploaded to `prospAprospA007/africa-giants-diagnostics-private`, path `w3b/retrieval_measure_2026_12_21.json`, only when the Kaggle secret exists.
A failed bar is reported as failed. A lost control is a finding about the landed index, not something to explain away in the table.
