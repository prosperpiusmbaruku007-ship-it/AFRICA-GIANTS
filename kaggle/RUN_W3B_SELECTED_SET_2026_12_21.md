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

## The three-arm cell: ALREADY RUN by the founder on `4b6d322` (uploaded `2e9ca5036a`); kept as the record, DO NOT RE-RUN. Run 2 (`v20_v19vec`) is ALREADY RUN too; the cell to run NEXT is the last one in this file, run 3 (`v20_v19vec_r`).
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

---

# RUN 2 — ALREADY RUN by the founder on `3f2bed9` (uploaded `58dd96abca`); DO NOT RE-RUN. Arm "v20 served / v19 retrieval" (`v20_v19vec`) — 2026-12-21 (CPU ONLY, NO GENERATION)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`.** Pure Python, ONE cell, no `!` or `%`. R46: no GPU. CPU: about 400 query encodings and the 111 R15 guard queries; **no passage is encoded** (the arm copies recorded vectors). Script `eval/controls/w3b_v19vec_2026_12_21.py` (docstring = full method). Nothing is saved as an index, landed or deployed (`SAFETY_IMMEDIATE` stays OFF).

## What the three-arm run showed (founder run on `4b6d322`, uploaded `2e9ca5036a`; all arms reproduced)
Out of the SELECTED set relative to v19: **v20 landed 35**, **v20 + alias 21** (the alias adds 3 new drops: `eval_137`, `eval_316`, `eval_366`; bar (a) 4 -> 3). v19 itself fails the old b' on `eval_192` (never selected under v19). **The alias candidate is REJECTED** (21 drops plus 3 new; appending dilutes); its files stay as a record.

## THE BARS, FROZEN after this (founder, 2026-12-21; changes made AFTER seeing the results, none rescues a measured index; no further change this round)
- **(a)** targets selected >= v19's 3.
- **(b'')** 0 controls that are SELECTED under v19 drop out of the arm's SELECTED set (production `phrase.select_facts`, MAX_FACTS 3, margin 0.03, floor 0.80; the same 13-key successor map). A control not selected under v19 (`eval_192`) cannot count as lost.
- **INTENDED REMOVALS, reported separately and NOT counted in b'':** `eval_079` (`brela_partnership_registration`, unsourced) and `eval_194` (`trademark_renewal_period`, unconfirmed). We never re-add an unsourced claim to pass a retrieval bar. Their gold answers are queued for re-check in `docs/regen_pending.md`; no gold is edited.
- **(c)** R15 guards pass: the binding check is a FULL REGEN before any landing. Here the 109 critical queries, the NSSF contrast guard and the eval_380 disambiguation guard run against the arm's vectors as INFORMATION; the same harness is run on the LANDED vectors as its control (the cell stops with exit 3 if the landed index fails a guard).
- Always printed beside b'': the strict rank-1 loss count (the old bar b).

## The arm
Served text = the landed 381 texts. Retrieval vectors by key: every key in BOTH v19 and v20 takes its EXACT v19 vector, EXCEPT the 5 founder-revised rows (batch 21), which keep their v20 landed vectors: `council_service_levy_non_corporate_schedule_conflict_current`, `council_service_levy_who_pays_threshold`, `penalty_fine_tanzanian_citizen`, `gn487a_msaidizi_definition`, `gn487a_penalty_noncitizen`. The 21 NEW rows keep their landed vectors; the 13 removed keys are absent (successor map as before). Offline check (this commit): 360 keys in both, **355 take a v19 vector**, 5 exceptions, 21 new.
**Reproduction (exit 3, read nothing, otherwise):** the v19 arm reproduces the recorded replay run; the v20 arm reproduces the founder's uploaded W3b run on every control; the constructed arm's rows are byte-equal to the recorded vectors they claim; the guard harness passes every guard on the landed vectors.

## Per arm it prints (v19, v20 landed, v20_v19vec)
Bar (a); bar (b'') with the failing ids; INTENDED REMOVALS separately; the controls not selected under v19; the strict rank-1 count; for EVERY b'' failure which key took its slot (the arm's rank-1 key, and the keys shown) and whether that key is **NEW**, one of the **5 EXCEPTIONS**, or **NEITHER**; and the R15 guard PASS/FAIL list for v20_v19vec as information.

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
         "import w3b_v19vec_2026_12_21 as V; sys.exit(V.main())"])
print('V19VEC EXIT CODE', rc, '(0 = done, 3 = an arm, the constructed vectors or the guard harness did not reproduce: read nothing)')
```

---

# NEXT RUN 3: arm `v20_v19vec_r` = `v20_v19vec` + TWO RETRIEVAL-ONLY ENTRIES — 2026-12-21 (CPU ONLY, NO GENERATION, NOT RUN)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`.** Pure Python, ONE cell, no `!` or `%`. R46: no GPU; CPU: about 400 query encodings, 111 guard queries and 44 probe queries; no passage is encoded. Script `eval/controls/w3b_v19vec_r_2026_12_21.py` (docstring = full method). Nothing is saved as an index, landed or deployed (`SAFETY_IMMEDIATE` stays OFF).

## What run 2 showed (founder run on `3f2bed9`, uploaded `58dd96abca`; all reproduced)
111/111 R15 guards PASS on `v20_v19vec`; (a) 3 PASS; **(b'') 4 lost: `eval_064`, `eval_259`, `eval_317`, `eval_342`**. The design (served text = landed Swahili; retrieval = exact v19 vectors for every v19 key except the 5 batch-21 rows; new rows on v20 vectors) is ADOPTED in principle.

## Founder adjudication (recorded like the adjudicated-benign guard anchors; the bar b'' itself is NOT changed)
- `eval_064` (EFD machine breakdown): **NOT A LOSS.** The new approved row `efd_device_failure_steps` is the exact answer; the v19 rank-1 (`efd_receipt_per_transaction_no_minimum`) answers a different question. Passing the bar here would require hiding the correct fact.
- `eval_259` (WCF estimate on business vehicles): **NOT A LOSS.** The v19 rank-1 (`council_service_levy_non_corporate_schedule_conflict_current`) is unrelated to WCF; losing an irrelevant retrieval is not a loss.
- `eval_317` (salon, foreigner) and `eval_342` (top PAYE rate premise): **REAL LOSSES, to be fixed** by this arm.

## The arm
`v20_v19vec` (381 rows) plus two RETRIEVAL-ONLY ENTRIES, each an extra index row carrying the EXACT v19 vector of a removed key and SERVING its successor's landed text (no new wording): `gn487a_salon_exception` -> `gn487a_prohibited_activity_4`; `paye_all_bands_sequence` -> `paye_bands_monthly_2025_26`. 383 rows. **Selection dedupes by served text** (`chike/core_v2/phrase.py` `distinct_by_text`, also in `selection.candidates` and the evidence list): a fact never fills two slots; with no repeated text the output is unchanged (property-tested; the v19 and v20 replays reproduce unchanged in this cell's own reproduction checks).

## PASS FOR THIS ARM (fixed now, before any result)
(a) targets selected >= 3; **(b'') 0 after the two adjudicated items** (intended removals `eval_079`, `eval_194` listed separately as before); **111/111 R15 guards** on this arm's vectors (a repeated served text counts once in a top-3); **44/44 new-row probes at rank <= 3** (rank counts a repeated served text once). The binding (c) is still a FULL REGEN before any landing.

## Reproduction (exit 3, read nothing, otherwise)
The v19 arm reproduces the recorded replay run; the v20 arm reproduces the uploaded W3b run on every control; the constructed rows are byte-equal to the vectors they claim (entries = exact v19 vectors, texts = the successors' landed texts); the guard harness passes 111/111 on the LANDED vectors AND on `v20_v19vec`; and the `v20_v19vec` arm reproduces run 2's failing ids (`eval_064`, `eval_259`, `eval_317`, `eval_342`).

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
         "import w3b_v19vec_r_2026_12_21 as V; sys.exit(V.main())"])
print('V19VEC_R EXIT CODE', rc, '(0 = done, 3 = an arm, the constructed rows or the guard harness did not reproduce: read nothing)')
```
