# W3b THREE-ARM SELECTED-SET MEASUREMENT — 2026-12-21 (CPU ONLY, NO GENERATION, NOT RUN)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`** (used only to upload one JSON of ids/keys/ranks to the private diagnostics repo). **Pure Python, ONE cell, no `!` or `%`.** R46: no GPU. CPU: about 500 e5 passage encodings (381 rebuild check + 115 candidate rows) and about 400 query encodings.
Runs `eval/controls/w3b_selected_set_2026_12_21.py` (its docstring is the full method). **Diagnosis and ONE candidate only: nothing is saved as an index, nothing is landed or deployed (`SAFETY_IMMEDIATE` stays OFF).**

## The three arms (each must reproduce its recorded run first; exit 3 otherwise: read nothing)
1. **v19**: the frozen 373 rows (text sha256 `d67c47fb`), against the recorded replay run (96/96 best score, 52/52 exact, 96/96 n_facts).
2. **v20 LANDED**: 381 rows (text sha256 `66cd74b5`), every one of the 243 controls reproduces the founder's uploaded 2026-12-21 W3b run.
3. **v20 + ALIAS CANDIDATE**, in memory only: served texts exactly as landed; the passage strings come from `precompute_rag_embeddings.embed_passages` (same E5 prefix, alias header and normalisation as the Kaggle regen) with the v19 served text of each of the 115 REWRITTEN rows appended as a retrieval-only alias (the committed map `eval/controls/w3b_alias_candidate_2026_12_21.json`, NOT applied to the index build). Its reproduction check: the same build WITHOUT the candidate aliases must reproduce the landed embeddings (every row cosine >= 0.99).

## THE BARS, as decided by the founder on 2026-12-21 AFTER seeing the 2026-12-21 result (recorded in `docs/decisions/2026-12-21_w3b_measure_FAIL.md`)
**Reason:** the rank-1 bar was written for rewording existing rows; the package also added 21 new rows that can legitimately outrank old ones; the new bar measures what reaches the writer. **It does NOT apply to or rescue the 381-row index already measured (FAIL stands).**
- **(a)** targets selected >= v19's 3.
- **(b')** 0 of the 243 controls lose their v19 rank-1 key (or its mapped successor: the same 13-key map, no other exceptions) from the arm's SELECTED set (production `phrase.select_facts`, MAX_FACTS 3, margin 0.03, floor 0.80).
- **(c)** R15 guards pass; for an unlanded candidate that means a full regen before any landing (the cell cannot check it and says so).
- **Always printed beside b':** the strict rank-1 loss count (the old bar b), the number of controls not selected in the v19 arm itself (b' baseline), and the controls out of the selected set RELATIVE to v19.

## What it prints, per arm
bar (a), bar (b'), the strict rank-1 loss count; the ids that fail b'; for each of the 77 lost controls SELECTED or DROPPED in all three arms; for the four cross-topic magnets (`sdl_calculation_example`, `vat_withholding_agent_who`, `sdl_no_return_if_not_required`, `nssf_deducted_but_not_remitted_benefits`) the controls out of the selected set while that magnet IS selected. **Information only, NOT a bar:** for each DROPPED control, whether any selected row's text contains the lost key's main figure or term; the 50 terms are in `eval/controls/w3b_key_terms_2026_12_21.json`, chosen from the keys' approved text BEFORE the run and printed first (two removed English keys' terms are weak, see its `_limit`).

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
         "import w3b_selected_set_2026_12_21 as W; sys.exit(W.main())"])
print('SELECTED-SET EXIT CODE', rc, '(0 = done, 3 = an arm did not reproduce its recorded run: read nothing)')
```
