# W3b FAIL DIAGNOSIS, item (a): selected-set classification of the 243 controls — 2026-12-21 (CPU ONLY, NO GENERATION, NOT RUN)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`.** Pure Python, ONE cell, no `!` or `%`. Runs `eval/controls/w3b_selected_set_2026_12_21.py` (method in its docstring). Diagnosis only: nothing about the index changes. CPU: about 490 e5 query encodings. Stops with exit 3 unless every control reproduces the founder's uploaded W3b run (R24).
Prints, per lost control, DEMOTED_BUT_SELECTED or DROPPED with the v20 rank and the shown keys (keys only, no row text); uploads `w3b/selected_set_2026_12_21.json` to the private diagnostics repo.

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
print('SELECTED-SET EXIT CODE', rc, '(0 = done, 3 = the baseline did not reproduce the founder run: read nothing)')
```
