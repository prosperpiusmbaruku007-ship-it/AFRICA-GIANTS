# -*- coding: utf-8 -*-
"""Writes the CPU cells around the v21 stage 2, each into its run page: the live re-judge (API, about $0.21), the classifier retrain (founder, 2026-12-29, item 3), and the sealed judge again after an API failure (founder, 2026-12-30).
    python scripts/qwen17/make_v21_stage2_cells.py --pin rejudge|w5|sealed COMMIT     # COMMIT is pushed and holds everything the cell needs
    python scripts/qwen17/make_v21_stage2_cells.py                                  # rewrite the pages from the committed pins
    python scripts/qwen17/make_v21_stage2_cells.py --check"""
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_v21_train_cell as TC  # noqa: E402

PINS = os.path.join(HERE, "v21_stage2_cells_pin.json")
PAGES = {"rejudge": "kaggle/RUN_V21_LIVE_REJUDGE.md", "w5": "kaggle/RUN_V21_W5_CLASSIFIER.md", "sealed": "kaggle/RUN_V21_SEALED_REJUDGE.md"}
TAIL = {"rejudge": '''import live_rejudge_v21

live_rejudge_v21.main(CLONE)
''', "sealed": '''import v21_sealed_rejudge

v21_sealed_rejudge.main(CLONE)
''', "w5": '''subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub", "scikit-learn", "joblib"], check=True)
from kaggle_secrets import UserSecretsClient

env = dict(os.environ, HF_TOKEN=UserSecretsClient().get_secret("AFRICA_GIANTS"))      # the child's environment only; never printed
p = subprocess.Popen([sys.executable, "-X", "utf8", "scripts/qwen17/w5_train_classifier_v21.py"], cwd=CLONE, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="")
assert p.wait() == 0, "the classifier run refused or failed: nothing was uploaded"
'''}
HEAD = {"rejudge": '''# RE-JUDGE THE LIVE BASELINE FOR v21 STAGE 2: DONE, the bar is 0.8378. Do not run it again. %(state)s

**Accelerator: None. Internet: On. Secret: `OPENROUTER_API_KEY`. Dataset: none. Cost: about $0.21 of judge calls, 10 to 20 minutes, no GPU.** One cell, no edits.

**What it does.** It grades the live system's stored replies to the 400 gate questions again, with the signed judge sentence and your settled answer keys. That number replaces 0.8189 as the judge400 bar for v21. No model of ours runs and nothing is uploaded.

**When.** Now: all 41 answer keys are settled (`docs/review/v21_gate_key_conflicts.md`). It must run **before stage 2**. It may be run again only if the judge API failed.

**Send me** the lines that start with `RELAY |`. The long `RELAY | RESULT {...}` line is the record: ids and one letter each, no text.

**If it says REFUSED**, send me that line. Nothing was spent.

''', "w5": '''# RETRAIN THE SAFETY CLASSIFIER FOR v21: DONE on 2026-12-30, do not run it again (it refuses: the file exists). %(state)s

**Accelerator: None. Internet: On. Secret: `AFRICA_GIANTS`. Dataset: none. Cost: none (CPU, a few minutes, no GPU).** One cell, no edits.

**What it does.** It trains the small second-tier safety classifier on the v21 TRAIN split only, and takes tau by the signed rule: the largest threshold whose out-of-fold recall over 5 folds is at least 0.99. It opens no other data file. One commit goes to the private repo `prospAprospA007/africa-giants-diagnostics-private`, and an existing path is never overwritten.

**When.** As soon as the v21 dataset is frozen (I pin its hash and this cell again), and **before the DEV check**, because one DEV bar needs the classifier. Tau is committed before any stage-2 output exists.

**Send me** the printed block from `RELAY | =====W5 RESULT BEGIN` to `RELAY | =====W5 RESULT END`.

**If it says REFUSED**, send me that line. Nothing was trained or uploaded.

''', "sealed": '''# GRADE THE SEALED REPLIES AGAIN, ONLY IF THE JUDGE API FAILED: NOT RUN. %(state)s

**Accelerator: None. Internet: On. Secrets: `AFRICA_GIANTS` and `OPENROUTER_API_KEY`. Dataset: none. Cost: under $0.10 of judge calls (an estimate), about 10 minutes, no GPU.** One cell, no edits.

**When.** Only when I tell you to: after the real stage 2, if its `J:sealed` line is not ok because the judge API failed. If the sealed judge answered, it refuses.

**What it does.** It takes the replies stage 2 already stored in the private sealed repo and grades them again: the same judge, majority of five, the same frozen sealed keys. No model of ours runs. Only N1 and `J:sealed` can change. The same decision rules then read the result.

**Send me** the lines that start with `RELAY |`. They hold ids, one letter each and counts, never a sealed question or reply. A copy goes to the private sealed repo.

**If it says REFUSED**, send me that line. If the API failed again, nothing was stored and you may run the same cell later.

'''}


def pins():
    with io.open(PINS, encoding="utf-8") as f:
        return json.load(f)


def cell(kind, pin):
    body = TC.CELL[TC.CELL.index("\nimport os\n"):TC.CELL.index("import v21_train_run\n")]
    s = 'PIN = "%s"\n' % pin + body.replace("%%", "%") + TAIL[kind]
    compile(s, kind, "exec")
    assert not re.search(r"(?m)^\s*[!%]", s)
    return s


def ready(kind, pin):
    """does the pinned commit hold what the cell needs?"""
    show = lambda f: json.loads(subprocess.run(["git", "show", "%s:%s" % (pin, f)], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8"))      # noqa: E731
    if kind == "sealed":
        p = show("scripts/qwen17/v21_stage2_pin.json")
        return len(p["sealed_answers_sha256"]) == 64 and len(p.get("sealed_hf_commit") or "") == 40
    if kind == "w5":
        return bool(show("scripts/qwen17/v21_stage2_pin.json")["train_jsonl_sha256"])
    return all(v["founder"] in ("fix", "keep") for v in show("eval/controls/v21_gate_keys/verdicts.json")["conflicts"].values())


def page(kind, pin):
    wait = {"rejudge": "NOT READY, it refuses: the answer keys are not settled in the pinned commit.", "w5": "NOT READY, it refuses: the v21 dataset is not frozen in the pinned commit.", "sealed": "NOT READY, it refuses: the sealed v21 set is not frozen in the pinned commit, so no stage 2 has run."}
    return HEAD[kind] % {"state": "%s" % ("READY." if kind == "sealed" else "") if ready(kind, pin) else wait[kind]} + "```python\n" + cell(kind, pin) + "```\n"


def main(argv):
    import v21_g0
    v21_g0.require_g0()
    if argv[:1] == ["--pin"]:
        full = subprocess.run(["git", "rev-parse", "--verify", argv[2] + "^{commit}"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
        p = pins() if os.path.exists(PINS) else {}
        p.update({k: full for k in PAGES if argv[1] == k})
        with io.open(PINS, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(p, indent=1, sort_keys=True) + "\n")
    bad = 0
    for kind, rel in PAGES.items():
        s, path = page(kind, pins()[kind]), os.path.join(REPO, rel)
        if "--check" in argv:
            if not os.path.exists(path) or io.open(path, encoding="utf-8").read() != s:
                print("STALE:", rel)
                bad = 1
        else:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(s)
            print("wrote", rel)
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
