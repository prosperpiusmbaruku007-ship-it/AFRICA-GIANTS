# RETRAIN THE SAFETY CLASSIFIER FOR v21: NOT RUN. NOT READY, it refuses: the v21 dataset is not frozen in the pinned commit.

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`. Dataset: none. Cost: none (CPU, a few minutes, no GPU).** One cell, no edits.

**What it does.** It trains the small second-tier safety classifier on the v21 TRAIN split only, and takes tau by the signed rule: the largest threshold whose out-of-fold recall over 5 folds is at least 0.99. It opens no other data file. One commit goes to the private repo `prospAprospA007/africa-giants-diagnostics-private`, and an existing path is never overwritten.

**When.** As soon as the v21 dataset is frozen (I pin its hash and this cell again), and **before the DEV check**, because one DEV bar needs the classifier. Tau is committed before any stage-2 output exists.

**Send me** the printed block from `RELAY | =====W5 RESULT BEGIN` to `RELAY | =====W5 RESULT END`.

**If it says REFUSED**, send me that line. Nothing was trained or uploaded.

```python
PIN = "8ea2d489b51406a01e19f26a517241cd87598a9e"

import os
import subprocess
import sys

CLONE = "/kaggle/working/AFRICA-GIANTS"
URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
if not os.path.isdir(CLONE):
    subprocess.run(["git", "clone", "-q", "--no-checkout", URL, CLONE], check=True)
subprocess.run(["git", "checkout", "-q", "--detach", PIN], cwd=CLONE, check=True)
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=CLONE, check=True, capture_output=True, text=True).stdout.strip()
DIRTY = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=CLONE, check=True, capture_output=True, text=True).stdout.strip()
assert HEAD == PIN and not DIRTY, "the clone is not the pinned commit"
sys.path.insert(0, os.path.join(CLONE, "scripts", "qwen17"))
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub", "scikit-learn", "joblib"], check=True)
from kaggle_secrets import UserSecretsClient

env = dict(os.environ, HF_TOKEN=UserSecretsClient().get_secret("AFRICA_GIANTS"))      # the child's environment only; never printed
p = subprocess.Popen([sys.executable, "-X", "utf8", "scripts/qwen17/w5_train_classifier_v21.py"], cwd=CLONE, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="")
assert p.wait() == 0, "the classifier run refused or failed: nothing was uploaded"
```
