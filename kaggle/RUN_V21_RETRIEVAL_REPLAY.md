# v21 retrieval replay: NOT RUN (the founder runs it on Kaggle CPU)

**Accelerator: None. Internet: On. Secret attached: `AFRICA_GIANTS`. One cell.** No GPU cost (R46); about 2,200 short CPU encodings, some minutes.
It changes nothing and deploys nothing. It uploads one JSON (ids, keys, ranks, scores; no question or fact text) to the private `prospAprospA007/africa-giants-diagnostics-private`, path `v21_phase1/retrieval_replay_v21.json`.
Bars and how they are read, fixed before the run: `docs/decisions/2026-12-28_v21_replay_prerun.md`.

**Ready to run.** The alias verdicts are recorded and applied (founder, 2026-12-28: `docs/decisions/2026-12-28_v21_replay_alias_review.md`) and the cell is pinned to the commit that holds them.

## Steps
1. Kaggle: New Notebook. Settings: Accelerator **None**, Internet **On**.
2. Add-ons, Secrets: attach `AFRICA_GIANTS` to this notebook.
3. Paste the cell below into one cell and run it.
4. Check that the first commit line starts with the first 8 characters of `PIN`.
5. Copy back the lines listed under "What to relay".

## The cell
```python
import os, sys, subprocess

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'
PIN = '73dbc6e39139cbfead2dd6bc887fda50ab546e9f'      # the one commit this cell runs
SCRIPT = 'eval/controls/v21_phase1/replay_retrieval_v21.py'
os.chdir('/kaggle/working')
if not os.path.isdir('AFRICA-GIANTS'):
    assert sh(['git', 'clone', URL]) == 0, 'clone failed'
os.chdir('AFRICA-GIANTS')
assert sh(['git', 'fetch', '-q', 'origin']) == 0, 'fetch failed'
assert sh(['git', 'checkout', '-q', '--detach', PIN]) == 0, 'the pinned commit is not on GitHub'
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == PIN, 'this is not the pinned commit'
assert os.path.isfile(SCRIPT), 'the clone lacks the replay script'
sh(['git', 'log', '--oneline', '-1'])
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'sentence-transformers', 'huggingface_hub']) == 0
rc = sh([sys.executable, '-X', 'utf8', SCRIPT])
print('REPLAY EXIT CODE', rc, '(0 = measured and uploaded; 3 = it did not reproduce the recorded run: read nothing; anything else = an error)')
```

## What to relay
Copy these printed lines back: the commit line, `R24 agreement with the recorded run`, the four arm lines (`V`, `VA`, `S`, `SA`) each with its `PC1` line, `FIRST ARM CLEARING EVERY BAR`, the `uploaded ...` line, and `REPLAY EXIT CODE`. If the code is 3, relay the agreement line only. If it is anything else, relay the last 20 lines.

**Expected now:** `(e) 0 open` in every arm (the anchor was fixed before the run: `docs/decisions/2026-12-28_v21_guard_anchor.md`).
