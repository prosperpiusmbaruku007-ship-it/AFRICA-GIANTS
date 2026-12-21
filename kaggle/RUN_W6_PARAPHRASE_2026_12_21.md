# W6 PARAPHRASE GUARD (v20 NEW rows) — ONE KAGGLE CPU CELL, RUN BY THE FOUNDER — written 2026-12-21, NOT RUN

**Run it AFTER the stop-point-2 commit is pushed** (the cell clones the repo and reads `datasets/qwen17_v20/`). A clone of an older commit guards older rows: the cell prints the clone's HEAD and the sha256 of the two files it read; both must match the commit/hashes the session reports.

**The cell sets `HF_HUB_OFFLINE=0` and `TRANSFORMERS_OFFLINE=0` first: `paraphrase_guard.py` forces offline mode with `setdefault`, and a fresh Kaggle machine has no cached model, so without this the model load fails.** **Accelerator: None. Internet: On (the e5 model downloads from Hugging Face). Secret: not needed (the sealed v19 / pre-v20 families the guard reads are in the repo clone; if `strict_sealed` finds none the program stops with an assertion, say so). ONE cell, pure Python, no `!` or `%` lines.** R46: no GPU; one CPU encoding of the unique new questions (a few minutes). Nothing is uploaded or deployed. **e5 is never run on the working machine.**

## What it does
`scripts/qwen17/w6_paraphrase_cell.py` runs `scripts/qwen17/paraphrase_guard.py` unchanged: e5 `query:` cosine >= 0.95 between each NEW training question (ids `q20_*` of `train.jsonl` and `withheld_h13.jsonl`) and every question of the STRICT sealed families. **It prints ids and counts only, no question text and no sealed text.** The sealed v20 set is NOT in this guard (the founder's local `scripts/sealed_v20/overlap_check.py` covers it).

## The cell
```python
import os, sys, subprocess

# paraphrase_guard.py forces HF_HUB_OFFLINE=1 / TRANSFORMERS_OFFLINE=1 (os.environ.setdefault), and a fresh Kaggle machine has no cached e5 model:
# set both to 0 BEFORE the program runs, or the model load fails (found on the first founder run, 2026-12-22).
os.environ['HF_HUB_OFFLINE'] = '0'
os.environ['TRANSFORMERS_OFFLINE'] = '0'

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
assert os.path.isdir('datasets/qwen17_v20'), 'no v20 dataset in this clone: push it first'
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'sentence-transformers', 'numpy']) == 0
rc = sh([sys.executable, '-I', '-X', 'utf8', 'scripts/qwen17/w6_paraphrase_cell.py',
         '--data', 'datasets/qwen17_v20', '--out', '/kaggle/working/w6_paraphrase.json'])
print('PARAPHRASE EXIT CODE', rc, '(0 = guard ran; anything else: nothing is usable, read the last lines)')
```

## What to send back
Everything between `=====W6 PARAPHRASE RESULT BEGIN` and `=====W6 PARAPHRASE RESULT END` (one JSON line) plus the `git log` line. The session removes the `flagged_row_ids` (and every row of the same question), rebuilds and re-audits. **EXPECTED:** exit 0, `flagged_row_ids` short or empty.
