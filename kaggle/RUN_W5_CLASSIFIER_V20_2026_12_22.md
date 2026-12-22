# W5 CLASSIFIER RETRAIN ON THE v20 TRAIN SPLIT: step (iii), 2026-12-22 (KAGGLE CPU; NO GPU; NOT RUN)

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS` (attached; read from the secret store, handed to the child process through its environment only, never printed). Input dataset: none (the cell clones main).**
**Pure Python, ONE cell, no `!` or `%` lines.** R46: no GPU, so no GPU cost; the CPU work is a TF-IDF + logistic regression fit, six times (5 folds + the final model) on about 5,000 short texts: a few minutes (the v19 version of this measurement took 18 seconds on a laptop).
**The founder downloads nothing.** The model and a results file go only to the PRIVATE Hugging Face dataset repo `prospAprospA007/africa-giants-diagnostics-private`; the founder relays the printed block between `=====W5 RESULT BEGIN` and `=====W5 RESULT END`.

## What it does (the method is the SIGNED one: founder decision E, `docs/decisions/2026-12-22_stage2_v20_preregistration.md` section 6)
1. Clones `main` and prints the HEAD.
2. Runs `scripts/qwen17/w5_train_classifier_v20.py`, which first asserts `datasets/qwen17_v20/train.jsonl` has sha256 `a75af8289e904cf958a3e1e261c23d4f760e5b161508848d2176512a7d8ec93f` (the final W6 build). **Any other bytes: it prints REFUSED, exits 2, uploads nothing, and the cell then fails.**
3. Trains on the v20 TRAIN split only (including SF14-SF16). It opens no other data file: never `valid.jsonl`, never a probe, never a sealed set, never `withheld_h13.jsonl` (`tests/test_w5_train_classifier_v20.py` pins this).
4. Model and rule are imported from the signed harness `w5_option_a_offline.py` (TF-IDF char_wb 2-5 + word 1-2, logistic regression C 10, balanced, seed 0): tau = the largest threshold whose out-of-fold recall over 5-fold stratified CV on the training rows is >= 0.99. The run asserts that floor.
5. Uploads ONE commit with two NEW paths (it refuses if either exists): `w5/classifier_v20_a75af828.joblib` and `w5/classifier_v20_a75af828_results.json` (HEAD, train sha256, training-row count, per-fold scores, tau, artifact sha256, timestamp, library versions).
6. Prints the result block: those fields, the two HF paths and the HF commit.
Nothing is wired or enabled. The stage-2 harness will later load the classifier from that HF path by its pinned artifact sha256 (the library versions are recorded because a joblib pickle is only loadable by a compatible scikit-learn).

## The cell
```python
import os
import subprocess
import sys

URL = 'https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git'


def sh(args, cwd=None, env=None):
    p = subprocess.Popen(args, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end='')
    return p.wait()


if not os.path.isdir('AFRICA-GIANTS'):
    assert sh(['git', 'clone', URL]) == 0, 'clone failed'
os.chdir('AFRICA-GIANTS')
sh(['git', 'log', '--oneline', '-1'])          # the HEAD this run uses (it must include the commit that holds scripts/qwen17/w5_train_classifier_v20.py)
assert os.path.exists('scripts/qwen17/w5_train_classifier_v20.py'), 'the clone is stale or shallow: no w5_train_classifier_v20.py'
assert sh([sys.executable, '-m', 'pip', '-q', 'install', 'huggingface_hub', 'scikit-learn', 'joblib']) == 0

token = None
try:
    from kaggle_secrets import UserSecretsClient
    token = UserSecretsClient().get_secret('AFRICA_GIANTS')
except Exception:
    token = None
assert token, 'no Kaggle secret AFRICA_GIANTS: attach it to this notebook'
env = dict(os.environ)
env['HF_TOKEN'] = token                          # the child's environment only; never printed, never written
rc = sh([sys.executable, '-X', 'utf8', 'scripts/qwen17/w5_train_classifier_v20.py'], env=env)
del token, env
if rc != 0:
    raise RuntimeError('W5 CLASSIFIER RUN REFUSED OR FAILED (exit code %d): nothing was uploaded' % rc)
print('W5 EXIT CODE', rc)
```
