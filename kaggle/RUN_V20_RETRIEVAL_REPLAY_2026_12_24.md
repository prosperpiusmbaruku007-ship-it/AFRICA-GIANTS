# v20 stage-2 diagnosis: RETRIEVAL REPLAY for the 400 gate questions (2026-12-24) -- NOT RUN (the founder runs it on Kaggle CPU)

**Accelerator: None (CPU). Internet: On. Secret: `AFRICA_GIANTS` (attached; same as the W5 cell). ONE cell, pure Python, no `!` or `%` lines.** R46: no GPU; CPU cost is 383 + about 800 e5 encodings, a few minutes.
Nothing is deployed and nothing in the repo is changed by this run. It only uploads ONE JSON (ids, keys, ranks, scores, judge labels; no question, gold or reply text) to the PRIVATE `prospAprospA007/africa-giants-diagnostics-private` dataset repo, path `stage2_v20/retrieval_replay_2026_12_24.json`.

## What it answers
For each of the 400 gate questions: the top-4 retrieved rows (a repeated served text counted once), which of them production's `select_facts` shows the writer, and where the expected fact ranks. This is the number the stored v20 artifacts cannot give (they do not keep the retrieved top-4 or any expected-fact key per gate row).

- **Pins:** it REFUSES unless `kaggle/rag_facts_text.json` starts sha256 `41d99e93` and `kaggle/rag_embeddings.npy` starts `4578f20f` (the R15 v20.1 landed index, 383 rows).
- **Production code is imported, not copied:** `chike.core_v2.phrase.select_facts` with `DEFAULT_MIN_SCORE`, `chike.served_dedupe.top_rows_distinct`.
- **R24 hard stop:** for every row whose recorded v20 run stored a `phrase` diagnostic (220 rows, 159 with `n_facts`), the replayed best score must match to 0.002 and the shown-fact count must match exactly. Otherwise it prints `STOP`, uploads NOTHING, writes only the counts and exits 3. **If it stops, read nothing from it; paste the printed counts back.**
- **Expected fact:** only the 86 hand-mapped rows (`eval/controls/stage2_diagnosis_2026_12_19/expected_fact_map.json`, v19 keys, applied where the key still exists in v20.1) get a category: `in_top4_selected` / `in_top4_not_selected` / `not_in_top4` / `ABSENT_from_index` / `UNCLEAR` / `key_not_in_v20_1_index`. The other 314 rows are `unmapped`, and for ALL 400 a word-overlap proxy (best index row against the gold answer) is recorded but never used for a category. Mapping the remaining rows is a separate, hand step after the output is read.
- **Judge split:** the summary is printed for all 400, for the 96 rows the v20 judge called wrong and for the judge-correct rows.

## Before running
`git pull` is not needed on Kaggle: the cell clones `main`. The commit that adds this file and `replay_retrieval_v20.py` must be pushed (it is). The cell needs `eval/results/runs/qwen17_v20_vllm_awq_20261224T152557Z/` (committed in `9c9460b`).

## The cell (one cell)
```python
import os, sys, subprocess

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'
if not os.path.isdir('AFRICA-GIANTS'):
    assert sh(['git', 'clone', URL]) == 0, 'clone failed'
os.chdir('AFRICA-GIANTS')
sh(['git', 'log', '--oneline', '-1'])
assert os.path.isfile('eval/controls/stage2_v20_diagnosis_2026_12_24/replay_retrieval_v20.py'), 'the clone is stale: it lacks the replay script'
assert os.path.isdir('eval/results/runs/qwen17_v20_vllm_awq_20261224T152557Z'), 'the clone lacks the v20 run report'
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'sentence-transformers', 'huggingface_hub']) == 0
rc = sh([sys.executable, '-X', 'utf8', '-c',
         "import sys, os; sys.path.insert(0, os.getcwd()); sys.path.insert(0, 'eval/controls/stage2_v20_diagnosis_2026_12_24'); "
         "import replay_retrieval_v20 as R; R.main()"])
print('REPLAY EXIT CODE', rc, '(0 = replay reproduced the recorded run, summary printed, JSON uploaded; 3 = it did not reproduce: read nothing; anything else = an error)')
```

## What to report back
The printed `replay agreement` line, the three `summary` lines (`all_400`, `judge_wrong`, `judge_correct`), and the upload line (path, bytes, sha256 prefix, commit). The founder does not paste the JSON; the diagnosis session fetches it from the private repo.

## Not done by this file
No v21 decision, no index change, no regen, no deploy.
