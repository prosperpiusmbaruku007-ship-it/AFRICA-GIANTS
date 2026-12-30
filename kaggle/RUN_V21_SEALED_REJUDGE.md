# GRADE THE SEALED REPLIES AGAIN, ONLY IF THE JUDGE API FAILED: NOT RUN. NOT READY, it refuses: the sealed v21 set is not frozen in the pinned commit, so no stage 2 has run.

**Accelerator: None. Internet: On. Secrets: `AFRICA_GIANTS` and `OPENROUTER_API_KEY`. Dataset: none. Cost: under $0.10 of judge calls (an estimate), about 10 minutes, no GPU.** One cell, no edits.

**When.** Only when I tell you to: after the real stage 2, if its `J:sealed` line is not ok because the judge API failed. If the sealed judge answered, it refuses.

**What it does.** It takes the replies stage 2 already stored in the private sealed repo and grades them again: the same judge, majority of five, the same frozen sealed keys. No model of ours runs. Only N1 and `J:sealed` can change. The same decision rules then read the result.

**Send me** the lines that start with `RELAY |`. They hold ids, one letter each and counts, never a sealed question or reply. A copy goes to the private sealed repo.

**If it says REFUSED**, send me that line. If the API failed again, nothing was stored and you may run the same cell later.

```python
PIN = "9da1a0d142a4897f77963ec44c476cf3e8814a5d"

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
import v21_sealed_rejudge

v21_sealed_rejudge.main(CLONE)
```
