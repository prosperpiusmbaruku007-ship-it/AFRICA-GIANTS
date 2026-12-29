# v21 retrieval V2, per-change adoption: NOT RUN (the founder runs it on Kaggle CPU)

**READY to run: all 38 verdicts are recorded (2026-12-29) and this cell is pinned to a commit that holds them.** One question is open first: one word in the EFD-failure text (`docs/decisions/2026-12-29_v21_v2_verdicts.md`, section A). If the founder adds it, this cell is pinned again before the run.

**Accelerator: None. Internet: On. Secret attached: `AFRICA_GIANTS`. One cell.** No GPU cost (R46); about 1,500 short CPU encodings, some minutes.
It tries 54 changes one by one on today's index and keeps only those that pass. It changes nothing in the live system and deploys nothing. It uploads two files to the private `prospAprospA007/africa-giants-diagnostics-private`, folder `v21_phase1/`: `retrieval_replay_v21_v2.json` (ids, keys, ranks, scores, hashes; no question or fact text) and `retrieval_replay_v21_v2_vectors.npy` (the vectors of the final index, so the freeze needs no second run).
The rule, the order and the expectations, written before the run: `docs/decisions/2026-12-29_v21_v2_preregistration.md`.

## Steps
1. Kaggle: New Notebook. Settings: Accelerator **None**, Internet **On**.
2. Add-ons, Secrets: attach `AFRICA_GIANTS` to this notebook.
3. Paste the cell below into one cell and run it.
4. Check that the first commit line starts with the first 8 characters of `PIN`.
5. Copy back the lines listed under "What to relay", and attach BOTH files.

## The cell
```python
import os, sys, subprocess

def sh(args, cwd=None):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'
PIN = 'a65d13adc6989f185546ded2fae648bff401f947'      # the one commit this cell runs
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
Copy these printed lines back: the commit line, `R24 agreement with the recorded run`, the 54 numbered step lines, `KEPT ... of 54`, the 14 `target` lines, `FINAL INDEX`, `PC1`, `FREEZE ALLOWED`, `result sha256`, the `uploaded ...` line, and `REPLAY EXIT CODE`.
Code 3: relay the agreement line only. Code 4: relay the REFUSED line. Any other code but 0: relay the last 20 lines.
