# v21 PILOT 2 (v21p2): founder run steps (prepared 2026-12-28). NOT RUN, NOT APPROVED. Nothing here deploys anything.

Pilot 2 = the first pilot's two arms (A2, B2) PLUS one identical 1,463-row replay set from v20 train, because both v21p arms tripped the CLEAN-slice guard at step 23 (A 0.07398, B 0.08129 > 0.0695) after training 0 understand rows while 71% of the guard slice is understand frames.
Design and why: `docs/decisions/2026-12-28_v21_pilot2_design.md`. The frozen prediction carries over unchanged; the dated addendum is `docs/decisions/2026-12-28_v21_pilot2_addendum_for_signature.md`. **The adapters are instruments, never stage-2 candidates.**

**R46 estimate (Kaggle free quota, no Modal GPU): A2 about 2.6 h, B2 about 2.8 h (1.17M and 1.27M tokens at about 200 tok/s, plus 0.5 h load and about 0.5 h of guard evaluations), eval 1.0-1.5 h: about 6.5-7 GPU hours, three sessions.** An arm that trips the guard stops after about 12 steps (about 0.6 h in all).

## Step 0. Before anything: the two founder records (the gates REFUSE until both exist)
1. Read and decide the design's D1-D7 and the addendum. When you sign, on your reply to me:
```powershell
cd C:\Users\jhjh\AFRICA-GIANTS
python scripts/qwen17/pilot2_gate.py sign
```
It writes `docs/pilot2_signoff.json` pinned to the sha256 of the design and of the addendum (editing either afterwards voids it).
2. The advisor reads `docs/pilot2_replay_sample.md` (20 random replay rows, a light check: v20 train rows approved in the v20 round) and replies per row `approve` or `reject: reason`. On your reply, write the verdicts to a JSON file `{"<row id>": "approve", ...}` for the 20 ids and run `python scripts/qwen17/pilot2_gate.py record-replay VERDICTS.json`. A reject refuses the gate (the row is excluded and the set rebuilt).
Then commit and push `docs/pilot2_signoff.json` and `docs/pilot2_replay_sample.json` (the cell clones `main` and runs the gate there), one push, confirm with `git ls-remote origin refs/heads/main`.

## Step 1. On the PC: pull, check, build the bundles (PowerShell)
```powershell
cd C:\Users\jhjh\AFRICA-GIANTS
git pull
git log --oneline -1
git status --short
python scripts/qwen17/pilot2_gate.py --data datasets/qwen17_pilot_v21p2_A
python scripts/qwen17/pilot2_gate.py --data datasets/qwen17_pilot_v21p2_B
python scripts/qwen17/make_pilot2_bundle.py --arm A
python scripts/qwen17/make_pilot2_bundle.py --arm B
Get-FileHash scratch\kaggle_bundle_pilot2_A\train.jsonl, scratch\kaggle_bundle_pilot2_B\train.jsonl -Algorithm SHA256
```
Both gate commands must print `PILOT-2 GATE: CLEARED`. Both bundle commands must print `pilot-2 bundle written: 2567 train / 5047 valid`. The `train.jsonl` hashes must equal the pins at the top of `kaggle/RUN_PILOT2_TRAIN_V21P2_A_2026_12_28.md` and `_B_` (train.jsonl sha256 row); the receipt (train + valid) sha256 is the third pin row. If any differs, STOP and tell me.
The three cell files to paste are `kaggle\pilot2_train_A_cell.py`, `kaggle\pilot2_train_B_cell.py` and `kaggle\pilot2_eval_cell.py` (Python only, no `!` or `%` lines; local, in `.git/info/exclude`; ask me to regenerate them if missing: they are the code block of the matching `kaggle/RUN_PILOT2_*.md`).

## Step 2. Create the two PRIVATE Kaggle datasets
Kaggle > Datasets > New Dataset > **Private**: `qwen17-pilot-v21p2-a` (upload `scratch\kaggle_bundle_pilot2_A\`, 3 files) and `qwen17-pilot-v21p2-b` (upload `scratch\kaggle_bundle_pilot2_B\`). Check each shows 3 files and "Private".

## Step 3. Train A2, then B2 (two SEPARATE notebooks, never both in one session)
- **GPU T4 x2, Internet On, secret `AFRICA_GIANTS` attached, ONLY that arm's dataset attached.** Paste ONE cell: the whole contents of the arm's `pilot2_train_<A|B>_cell.py`, no edits.
- It starts from the read-only v20 adapter (`cec71076...`), writes ONLY to the private repo `prospAprospA007/africa-giants-pilot-v21p`, folders `checkpoints_pilot2_<arm>/` and `adapter_pilot2_<arm>/` (the first pilot's folders are never touched).
- **Lines to relay (copy from the log):** (1) `PILOT TRAINING GATE CLEARED for datasets/qwen17_pilot_v21p2_<A|B>, sha256 ...` and `PILOT-2 bundle OK: the approved sha ...`; (2) `GPU ... x 2` and the first tokens/s (expect about 184-225; if materially different, stop and tell me); (3) **every `eval_loss` line on the 121 CLEAN rows** (steps 12, 24, ..., 156, 161; the guard line shows 0.0695) and the `INFO` lines, and **how long one evaluation took**; (4) `UPLOADED the final adapter ... adapter_pilot2_<A|B>`, or `NOT FINISHED ...`, or `STOP RULE: ...`.

**STOP RULES (do not work around any):**
- `STOP RULE: ...` (CLEAN-slice eval_loss above 0.0695 at ANY eval step): nothing is published as final, a marker is left, **send me the line, do not re-run, do not start the other arm until I tell you** (the addendum: the pilot's verdict is NOT REACHED; the next step is a new signed design).
- `STOP MARKER FOUND: ...`, or any refusal (`assert` / `REFUSED`) before GPU work: send me the full message; do not edit the cell.
- `NOT FINISHED` (session ended early): run the SAME notebook again; it resumes from the last mirrored checkpoint. Send me the line first. If the weekly quota runs out, stop and resume next period. Do not change `EPOCHS`, `LORA_R`, `MAX_SEQ`, the learning rate or the guard value.
- `HEADROOM: ...` is a proposal only: send it to me.

## Step 4. Pin the two adapters (on the Hugging Face website)
The worker does not print the weights hash. For EACH arm, on the private repo `prospAprospA007/africa-giants-pilot-v21p`: open the commit that uploaded `adapter_pilot2_<A|B>` and copy its full 40-character **revision**; open `adapter_pilot2_<A|B>/adapter_model.safetensors` and copy the **SHA256** shown under the LFS details. Send me, per arm: `revision` and `sha256`.

## Step 5. The frames-only eval notebook (only after BOTH arms finished without a stop rule)
**GPU T4 (one is enough), Internet On, secret `AFRICA_GIANTS`, no dataset.** Paste ONE cell: `kaggle\pilot2_eval_cell.py`, then edit ONLY these in the PASTED copy: `SPOT_SAMPLE_DONE = True` (your call; the record: the 30-item spot-sample and the full abstain review are recorded and DEV was re-frozen as r3), and `ADAPTERS["A"]` / `["B"]` `"revision"` and `"sha256"` with the step-4 values (leave `repo`, `subdir` and the `v20` entry alone). `DROP_ITEMS` stays `[]`.
**Lines to relay:** `DEV files match their pins | prompts 582 | dropped items 0 | prompts measured per adapter 582`; `adapters fetched and byte-checked`; `base model loaded once (NF4)`; the progress line every 50 prompts; one metrics line per adapter (`v20`, `A`, `B`: M1, M3, G, R_1, R_2, R_3, R); `PREMISE HOLDS: ... | VERDICT: ...`; the `within one standard error of a threshold` list; and `pilot_eval_verdict.json`.
**Read ONCE. DEV r3 is BURNED when these numbers are read (R21): do not re-run to tune anything; v21 needs a NEW DEV set.** A result of INCONCLUSIVE is a result. I report the B2 / A2 token ratio (1.084) beside the verdict, per the addendum.

## What I do not do
No deploy, no Modal, no sealed file, no model load on this PC; I never see your token; I record neither the signature nor any verdict on my own initiative.
