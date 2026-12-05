# Teacher stage SMOKE TEST (questions only), 2026-12-05

Runs `scripts/qwen17/kaggle_teacher_questions.py` with Qwen/Qwen3-14B (4-bit) to write realistic Swahili USER QUESTIONS for three facts and filter them. **It writes no answers: answer targets stay verified text only.** No participant text, no external API, no Modal. Nothing is uploaded in smoke mode.

## STATUS 2026-12-05 (late): DO NOT RUN THE FULL TEACHER JOB

The smoke run PASSED technically (plan 3/3, accepted 3, exit 0) but all three accepted questions were unusable Swahili ("kiwanza", "kipenye/kusogosha", a nonsense sentence copying the answer's date). Base Qwen3-14B cannot write natural Swahili and its self-check approves its own errors. **Questions are now AUTHORED by the project** (docs/qwen17_authored_questions/); this script stays only for typo/noise augmentation of APPROVED questions, never for writing questions.
Changes in the script: two deterministic filters, `unknown_word` (a Swahili lexicon check) and `copies_answer` (a figure/date/3-word run from the answer), both in `scripts/qwen17/sw_quality.py`, with the three smoke questions pinned as must-reject tests (`tests/test_qwen17_quality.py`); and a **single-instance lock** (`/kaggle/working/teacher.lock`, holds the PID): a second copy exits with code 3 and the message "ANOTHER teacher run is already active (PID ...)". The mode line now prints `pid=`. If a session was killed and the lock remains, the next run takes it over when the PID is gone, or delete the file by hand. The cell below is unchanged.
New valid rejection reasons: `unknown_word`, `copies_answer`.

## What changed from the first version of this script

- **SMOKE is no longer a constant you edit.** The cell sets `TEACHER_SMOKE`. Unset or anything except `0/false/no/off` means SMOKE, so a forgotten variable costs a 3-fact run and never an unintended full one. The first log line prints which mode ran. (`tests/test_qwen17_teacher.py` pins this.)
- **Smoke and full write to different files** (`teacher_questions_smoke.jsonl` / `teacher_questions.jsonl`), so they never resume each other; a smoke run always starts clean.
- **A re-run in the same session pulls** (fetch + reset to `origin/main`) instead of testing a stale checkout.
- **The smoke facts are chosen so the ask FITS the fact:** `sdl_rate` (rate), `paye_p9_deadline` (deadline), `OSHA_penalties` (penalty). The plan's own first three items were three PAYE rate facts all asked for a deadline, which the answerability re-check rejects: a healthy pipeline would have looked like a failed smoke test.
- **Corrected expected output: 3 items for 3 facts** (the earlier text said 9). The full plan is **581 items for 205 facts** (19 of the 224 are hand-authored), not "about 650 for 224".

## Fixed after the first Kaggle attempt (2026-12-05): FileNotFoundError 'scripts/locked_facts.json'

`precompute_rag_embeddings.build_fact_texts` opens `scripts/locked_facts.json` relative to the working directory, and the cell ran the script from `/kaggle/working`. The script now calls `enter_repo(repo)` itself (chdir to the repo root, code on `sys.path`) before it builds anything, so it works from ANY directory and the cell below needs no `os.chdir` into the repo. `tests/test_qwen17_teacher.py::test_the_script_runs_its_setup_from_any_working_directory` runs the real setup from another directory (and a control arm that skips `enter_repo` must fail the same way, so the test cannot be inert). **Pull the commit I give you in the push message before re-running.**

## Kaggle settings

- **Accelerator: GPU** (T4 x2 or P100; the 4-bit 14B model needs it).
- **Internet: ON.**
- **Secret: `AFRICA_GIANTS`** (HuggingFace token) is optional and **unused in smoke mode** (nothing uploads).
- Run as a script. Paste this ONE cell (plain Python, no `!` or `%` lines):

```python
import os
import subprocess
import sys

REPO_URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
os.chdir("/kaggle/working")
if not os.path.isdir("AFRICA-GIANTS"):
    subprocess.run(["git", "clone", "--depth", "1", REPO_URL], check=True)
env = dict(os.environ, TEACHER_SMOKE="1")               # SMOKE; set "0" only for the full run
rc = subprocess.run([sys.executable, "AFRICA-GIANTS/scripts/qwen17/kaggle_teacher_questions.py"], env=env).returncode
print("teacher exit code:", rc)
```

## Exact expected output

```
[mode] SMOKE (TEACHER_SMOKE='1'): 3 facts (sdl_rate / rate, paye_p9_deadline / deadline, OSHA_penalties / penalty), 2 candidates per item, nothing uploaded
[step 1/6] deps ok
[step 2/6] repo at <sha> (fetched and reset to origin/main)
[step 3/6] plan: 3 items for 3 facts
[step 4/6] model loaded in <s>s on Tesla T4 (peak VRAM <x> GiB)
[step 5/6] guards ready: <n> sealed questions, <m> strict
[teacher] 3/3 planned, accepted <a>, rejected <r>
rejected by reason: {...}
[step 6/6] DONE (SMOKE): accepted <a> questions covering <k> facts (plan was 3 items for 3 facts) -> /kaggle/working/teacher_questions_smoke.jsonl in <s>s
teacher exit code: 0
```

(With this cell the clone already exists when the script starts, so the `repo at <sha>` line always says `fetched and reset to origin/main`; `<sha>` must be the latest pushed commit I give you.)

A smoke run plans 3 items and sends 2 candidates each (6 candidates), and keeps at most ONE question per item, so `<a>` is at most 3 and `<a> + <r>` accounts for the 6 candidates only approximately (a rejected candidate can also be a second candidate for an already-accepted item).

**PASS if:** the model loads; the plan line says **3 items for 3 facts**; `<a>` is **2 or 3**; the smoke file exists; exit code 0; and every key in `rejected by reason` is one of `length, not_swahili, id_or_url, section_number, realism, acronym_casing, duplicate, sealed_exact, sealed_8gram, copies_fact, sealed_paraphrase, unparseable, not_answerable_or_wrong_ask`.
**If `<a>` is 0 or 1:** paste the output back, including the rejection reasons, before any full run. That is information about the filters, not a crash.

## Cost

Kaggle only (no Modal credit): GPU quota for about 5-10 minutes (model download dominates). The full run (`TEACHER_SMOKE=0`, 581 items x 4 candidates, batched 16) is a separate, longer session and needs your go-ahead after this smoke result.
