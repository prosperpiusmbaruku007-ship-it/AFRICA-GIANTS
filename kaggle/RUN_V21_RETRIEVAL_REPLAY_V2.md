# v21 retrieval replay, arm V2: NOT RUN (the founder runs it on Kaggle CPU)

**NOT READY: the 38 changed texts have no verdicts yet** (`docs/review/v21_v2_texts.md`). If you run the cell now it refuses with exit code 4 and uploads nothing. When the verdicts are recorded, this cell is pinned again to the commit that holds them, and this line says so.

**Accelerator: None. Internet: On. Secret attached: `AFRICA_GIANTS`. One cell.** No GPU cost (R46); about 2,300 short CPU encodings, some minutes.
It changes nothing and deploys nothing. It uploads one JSON (ids, keys, ranks, scores; no question or fact text) to the private `prospAprospA007/africa-giants-diagnostics-private`, path `v21_phase1/retrieval_replay_v21_v2.json`.
Bars and expectations, written before the run: `docs/decisions/2026-12-29_v21_v2_preregistration.md`.

## Steps
1. Kaggle: New Notebook. Settings: Accelerator **None**, Internet **On**.
2. Add-ons, Secrets: attach `AFRICA_GIANTS` to this notebook.
3. Paste the cell below into one cell and run it.
4. Check that the first commit line starts with the first 8 characters of `PIN`.
5. Copy back the lines listed under "What to relay", and attach the JSON file.

## The cell
```python
import os, sys, subprocess

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'
PIN = '5e5bb810ff360dd0d33745646994030806829787'      # the one commit this cell runs
SCRIPT = 'eval/controls/v21_phase1/replay_retrieval_v21_v2.py'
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
print('REPLAY EXIT CODE', rc, '(0 = measured and uploaded; 3 = it did not reproduce the recorded run: read nothing; 4 = refused, a text has no recorded verdict; anything else = an error)')
```

## What to relay
Copy these printed lines back: the commit line, `R24 agreement with the recorded run`, `Arm V again`, the two arm lines (`V2`, `V2A`) each with its `PC1` line, `FIRST ARM CLEARING EVERY BAR`, the `uploaded ...` line, and `REPLAY EXIT CODE`. If the code is 3, relay the agreement line only. If it is 4, relay the REFUSED line. If it is anything else, relay the last 20 lines.
