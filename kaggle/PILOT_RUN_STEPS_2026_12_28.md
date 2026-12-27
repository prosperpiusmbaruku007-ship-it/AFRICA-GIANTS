# v21 PILOT: founder run steps (prepared 2026-12-27 for 2026-12-28). NOT RUN. Nothing here deploys anything.

The pilot is an INSTRUMENT: two small training runs (arm A, arm B, each starting from the read-only v20 adapter) and one frames-only eval. **The two pilot adapters are never stage-2 candidates and never go anywhere near the live system.**
Design and frozen prediction: `docs/decisions/2026-12-24_v21_pilot_and_dev_design.md` section 4 (thresholds never loosened after results). Record of what was built and why: `docs/decisions/2026-12-27_v21_pilot_samples_recorded.md`.

**R46 estimate (Kaggle free quota, no Modal GPU): training about 1.2-1.4 h per arm (about 2.4-2.8 h for both), eval about 1.0-1.5 h; about 4 GPU hours in all.** Founder-approved 2026-12-25.

State this was prepared at: `origin/main` carries the two datasets, the gate, the cells and this file (the commit message names the SHA; step 1 checks it). Both pilot gates CLEAR (sample of 29 approved picks per arm, recorded as yours on the advisor's verdicts).

## Step 1. On the PC: pull, check, build the bundles (PowerShell)
```powershell
cd C:\Users\jhjh\AFRICA-GIANTS
git pull
git log --oneline -1
git status --short
python scripts/qwen17/pilot_gate.py --data datasets/qwen17_pilot_v21p_A
python scripts/qwen17/pilot_gate.py --data datasets/qwen17_pilot_v21p_B
python scripts/qwen17/make_pilot_bundle.py --arm A
python scripts/qwen17/make_pilot_bundle.py --arm B
Get-FileHash scratch\kaggle_bundle_pilot_A\train.jsonl, scratch\kaggle_bundle_pilot_B\train.jsonl -Algorithm SHA256
```
Both gate commands must print `PILOT GATE: CLEARED ... sample of 29 approved`. Both bundle commands must print `pilot bundle written: 1104 train / 5047 valid` with these receipt hashes:

| arm | receipt sha256 (train + valid) | `train.jsonl` sha256 (the `Get-FileHash` line) |
|---|---|---|
| A | `1c8aca75f9921cf9fcfe7e0c56e2d78b347d3719591b3843da64bdae0d4be27f` | `d0203a3dd01396c8cccbab50f8b18ec44775323251fdc3a9eb2ab9da463fe812` |
| B | `a52e00a29cf3d584d353ec42d99fdf0a48b9f684967aaee2af29dafd9fb33ae7` | `bcc691d97b8e9e27244c0a9a19e6c251979138f552d76d955ed554a1f702519d` |

Each bundle folder holds exactly three files: `train.jsonl`, `valid.jsonl`, `training_receipt.json` (no eval file, no sealed file). If a hash differs, STOP and tell me: the bundle is not the approved one. (The two cell files for pasting are already on the PC: `kaggle\pilot_train_A_cell.py`, `kaggle\pilot_train_B_cell.py`, `kaggle\pilot_eval_cell.py`; they are in `.git/info/exclude`; if one is missing, ask me to regenerate it. They are Python only, no `!` or `%` lines.)

## Step 2. Create the two PRIVATE Kaggle datasets
Kaggle > Datasets > New Dataset > **Private**:

| dataset name | upload this folder's three files |
|---|---|
| `qwen17-pilot-v21p-a` | `scratch\kaggle_bundle_pilot_A\` |
| `qwen17-pilot-v21p-b` | `scratch\kaggle_bundle_pilot_B\` |

Check after the upload that each shows 3 files and "Private". Do not attach a dataset to the wrong arm: the cell looks for a dataset whose path contains its own arm's name and checks the receipt sha256 against its own pin.

## Step 3. Train arm A (one Kaggle notebook), then arm B (a SECOND, separate notebook)
Settings for each training notebook (one notebook per arm; never both arms in one session):
- **Accelerator: GPU T4 x2. Internet: On.**
- **Secret:** `AFRICA_GIANTS` (the Hugging Face token) attached to the notebook; the cell reads it from the secret store and never prints it.
- **Input data:** attach ONLY that arm's dataset (`qwen17-pilot-v21p-a` for arm A, `qwen17-pilot-v21p-b` for arm B).
- **Paste:** ONE code cell containing the whole contents of `kaggle\pilot_train_A_cell.py` (arm A) or `kaggle\pilot_train_B_cell.py` (arm B), nothing else, no edits. (Do NOT paste the `.md`: it has the explanation text around the code.)
- The cell clones `main` from GitHub, so step 1's `git pull` is only useful if the commit is on origin; it is (the commit that added this file).

It writes ONLY to the private repo `prospAprospA007/africa-giants-pilot-v21p` (folders `checkpoints_pilot_<arm>/` and `adapter_pilot_<arm>/`, each with `NOT_A_CANDIDATE.txt`) and starts from the v20 adapter (revision `cec71076...`, read-only). It refuses to write anywhere else.

**Lines to relay to me (copy them from the log, no screenshots needed):**
1. `PILOT TRAINING GATE CLEARED for datasets/qwen17_pilot_v21p_<A|B>, sha256 ...` and `PILOT bundle OK: the approved sha ...` (the sha prefixes must be `1c8aca75f992` for A and `a52e00a29cf3` for B).
2. `GPU ... x 2` and the first tokens/s figure the worker prints. **Expect 184-210 tokens/s on two T4s; if it is materially different, stop and tell me before it runs on.**
3. The `eval_loss` lines on the 121 CLEAN rows at steps 23, 46 and 69 (the guard line shows the 0.0695 threshold).
4. `UPLOADED the final adapter to prospAprospA007/africa-giants-pilot-v21p path adapter_pilot_<A|B> (private)`, or `NOT FINISHED ...`, or `STOP RULE: ...`.

**STOP RULES (do not work around any of them):**
- `STOP RULE: ...` (the CLEAN-slice eval_loss above 0.0695 at step 23, 46 or 69): nothing is published as final and a marker is left. Send me the line; **do not re-run**.
- `STOP MARKER FOUND: ...` at the start of a later run: the cell refuses to continue; send me the line.
- A refusal (`assert` / `REFUSED`) before any GPU work: send me the full message; do not edit the cell.
- `NOT FINISHED`: the session ended early (Kaggle stops a session at 12 h; the cell stops cleanly before that). Run the SAME notebook again; it resumes from the last mirrored checkpoint. Send me the line first.
- If the free weekly GPU quota runs out, stop; resume next quota period. Do not change `EPOCHS`, `LORA_R`, `MAX_SEQ` or the learning rate (the design pins them).
- If the headroom report (`HEADROOM: ...`) prints a proposal, it is a proposal only: send it to me.

## Step 4. Pin the two adapters (on the Hugging Face website, as for v20)
The worker does not print the weights hash. For EACH arm, on the private repo `prospAprospA007/africa-giants-pilot-v21p`:
1. Open the **commit** that uploaded `adapter_pilot_<A|B>` ("qwen17 ... top-up adapter, dataset sha256 ...", the one after `UPLOADED`) and copy its full 40-character **commit revision**.
2. Open `adapter_pilot_<A|B>/adapter_model.safetensors`; copy the **SHA256** shown under the file's LFS details.
Send me, for each arm: `revision` and `sha256`. (I never see the token and I do not need it.)

## Step 5. The frames-only eval notebook (after BOTH arms have trained)
Settings: **GPU T4 (one is enough). Internet: On. Secret: `AFRICA_GIANTS`. No input dataset.** Paste ONE code cell: the whole contents of `kaggle\pilot_eval_cell.py`, then edit ONLY these constants in the PASTED copy (the committed file keeps them empty / False so a stale copy can never run):

1. `SPOT_SAMPLE_DONE = True`. **This is your call, not mine.** The record says: the 30-item DEV spot-sample verdicts were recorded 2026-12-26 (5 BAD-LABEL + 1 ambiguous of 8 abstain items, so the whole abstain set was reviewed in full, then re-read by the advisor), and DEV was re-frozen as r3 on 2026-12-27 (37 abstain + 157 answer items, 194 items, 582 prompts). If you accept that as the spot-sample being done, set True. `DROP_ITEMS` stays `[]` (the bad items are already out of r3); add an id only if a later read marks one BAD.
2. `ADAPTERS["A"]` and `ADAPTERS["B"]`: fill `"revision"` and `"sha256"` with the step-4 values (keep `repo` and `subdir` as they are). Leave the `v20` entry alone. The cell refuses an unpinned adapter and re-checks every weights sha256 after the download.

Do not change anything else. R46 estimate: 582 forward passes per adapter x 3 adapters = 1,746 single passes (no generation), about 1.0-1.5 h in one session; the measurement is written after every prompt and resumes if the session dies (a resume restores measurements only and re-derives every verdict).

**Lines to relay:** `DEV files match their pins | prompts 582 | dropped items 0 | prompts measured per adapter 582`; `adapters fetched and byte-checked`; `base model loaded once (NF4)`; the progress line every 50 prompts per adapter; then one metrics line per adapter (`v20`, `A`, `B`: M1, M3, G, R_1, R_2, R_3, R), `PREMISE HOLDS: ... | VERDICT: ...`, the `within one standard error of a threshold` list, and the contents of `pilot_eval_verdict.json`.

**Read ONCE.** The DEV set is BURNED when these numbers are read (R21): do not re-run the eval to tune anything. The verdict is judged against the frozen prediction in the design's section 4; a result of INCONCLUSIVE is a result.

## What I do not do
No deploy, no Modal, no sealed file, no model load on the PC; I do not see your token; I do not record any verdict on my own initiative.
