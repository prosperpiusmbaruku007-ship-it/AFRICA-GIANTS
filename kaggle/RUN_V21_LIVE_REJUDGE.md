# RE-JUDGE THE LIVE BASELINE FOR v21 STAGE 2: NOT RUN. NOT READY, it refuses: the answer keys are not settled in the pinned commit.

**Accelerator: None. Internet: On. Secret: `OPENROUTER_API_KEY`. Dataset: none. Cost: about $0.21 of judge calls, 10 to 20 minutes, no GPU.** One cell, no edits.

**What it does.** It grades the live system's stored replies to the 400 gate questions again, with the signed judge sentence and your settled answer keys. That number replaces 0.8189 as the judge400 bar for v21. No model of ours runs and nothing is uploaded.

**When.** After you have answered `docs/review/v21_gate_key_conflicts.md` (I record the answers and pin this cell again), and **before stage 2**. It may be run again only if the judge API failed.

**Send me** the lines that start with `RELAY |`. The long `RELAY | RESULT {...}` line is the record: ids and one letter each, no text.

**If it says REFUSED**, send me that line. Nothing was spent.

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
import live_rejudge_v21

live_rejudge_v21.main(CLONE)
```
