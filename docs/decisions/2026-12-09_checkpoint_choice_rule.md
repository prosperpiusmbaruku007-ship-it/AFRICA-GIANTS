# Checkpoint-choice rule (written 2026-12-09, BEFORE any epoch-2 eval_loss was seen)

> Addendum to `2026-12-09_post_training_rules.md` (that note's frozen thresholds are untouched; its hash test still holds). Written at the founder's instruction while training session 1 was at about step 810 of 1,682, with only the epoch-1 evals known. **Frozen from this date: a different rule needs a new dated note written before the next result is read, never an edit of this one.**

## The rule
1. **Eligible** = a mirrored checkpoint that has an `eval_loss` logged **at its own step**, read from the `trainer_state.json` inside that very mirror commit (not from a log or from memory). Mirrors are saved every 100 steps but evaluated every 200, so checkpoints at 100, 300, 500, 700, 900 ... are NOT eligible (they are kept and recoverable, never chosen by this rule).
2. **Best** = the eligible checkpoint with the LOWEST `eval_loss`; an exact tie goes to the later step.
3. **Choice:** the adapter for stage 1 and stage 2 is the **FINAL** adapter if its `eval_loss` is **within 0.005 of the best** (or is the best); otherwise it is the **best checkpoint**.
4. **The final's eval_loss** is the value logged at the final step (1682) in the last mirror's `trainer_state.json`. If no eval was logged at the final step, the last eval before it stands in as a **declared proxy** and the script prints `proxy_step`. (Fixed now: written before the first epoch-2 eval. Training LR has decayed to about zero by then, so the proxy sits within noise of the true final.)
5. **Cannot evaluate is not a choice:** no eligible mirror, or no final eval_loss, or a sha that is not 40 hex: the script raises and nothing is chosen.
6. **The same eval rows every time** (`enc_valid[:eval_rows]` in `train_worker.py`), so the numbers compare. Nothing here is a quality claim: eval_loss is the adapter's loss on rows of its own generators; R38 (a person reads the changed rows) and the stage rules in the main note still decide go / no-go.

## How it is applied (executed, not remembered)
- `python scripts/qwen17/choose_checkpoint.py` reads the Hub history of the private repo, applies the rule (`choose()`, planted both ways in `tests/test_qwen17_checkpoint_choice.py`) and prints **`ADAPTER_REVISION`** and **`ADAPTER_SUBDIR`**. Final: `ADAPTER_SUBDIR = ""` and the sha of the `qwen17 adapter, dataset sha256 ...` commit. Checkpoint: `ADAPTER_SUBDIR = "checkpoints/latest"` and the sha of that mirror's commit (at that sha, `checkpoints/latest` holds exactly that checkpoint).
- **Both notebooks take the adapter by Hugging Face commit sha** (`ADAPTER_REVISION`, same style as `CORE_ADAPTER_REVISION`): `serving_smoke_qwen17.ipynb` (stage 1) and `eval_qwen17.ipynb` (stage 2) share one adapter cell, which **refuses** an empty value, a branch name or a short sha, and downloads with `snapshot_download(revision=...)`. Both reports record `adapter_revision` and `adapter_subdir`. Stage 1 and stage 2 must carry the SAME sha.
- **Production caveat (not decided here):** `chike-core/modal_core.py` loads the adapter from the repo ROOT at `CORE_ADAPTER_REVISION`. If the rule picks a mid-run checkpoint, serving it would need a subfolder option in chike-core (not built); the final adapter needs none. That is a separate founder decision if it arises.

## Mirrors so far (read from the Hub history of `prospAprospA007/africa-giants-adapter-v17`, 2026-12-09; `eval_loss` from each mirror's own `trainer_state.json`)
| step | commit sha | mirrored (UTC) | eval_loss at its own step | eligible |
|---|---|---|---|---|
| 100 | `d46490b80bdbdf672f2259597bb2dfa38b8be416` | 12-08 22:16 | none (no eval yet) | no |
| 200 | `8531ddbecc53fbc99f25c4d032f9bd034f2849f3` | 12-08 23:21 | **0.19525** | yes |
| 300 | `713e53d01d48a5a1071d79a013e8d7d81c21822c` | 12-09 00:25 | none | no |
| 400 | `6dc65cc64589cb6237f8ed12a782f41745fa9280` | 12-09 01:30 | **0.13866** | yes |
| 500 | `fa40667c13a017616cc414282d98620a1167625c` | 12-09 02:32 | none | no |
| 600 | `ffabfc60ecc9eee4e4750c945cce9be7e673a106` | 12-09 03:38 | **0.09819** | yes |
| 700 | `fdf601e26a6e059560a2ae1d65f597ac414e741f` | 12-09 04:41 | none | no |
| 800 | `68291dc4d595c8ddc5e5f981182b4ca296274e47` | 12-09 05:45 | **0.09222** | yes |
| 900 | `79f4a91f2b9eb4dc45549e7a0ba4bcb3bdaeaf87` | 12-09 06:48 | none (next eval at 1000) | no |

Also in the history: `c4470793aa3f3a22ac956af417fe2c20ea122658` (initial commit). At this moment the best eligible is **step 800 (0.09222)**. The 900 mirror already existed when this was written; its trainer_state still shows only the four evals above.

## Each mirror is its own commit, and nothing deletes them (checked)
- **Own commit:** the Hub history above has one commit per mirror (`checkpoint checkpoint-N`, 9 of them). `mirror_checkpoint_now` (`scripts/qwen17/train_worker.py:246-251`) is one `upload_folder(path_in_repo="checkpoints/latest", delete_patterns=["checkpoints/latest/*"], commit_message="checkpoint checkpoint-N")`: the delete is part of the SAME commit and is confined to that one folder, so it only changes what the head shows. Every older checkpoint stays reachable at its commit sha (verified by listing the files at the 200, 800 and 900 shas: `adapter_config.json`, `adapter_model.safetensors`, `trainer_state.json` all present).
- **Nothing deletes or rewrites history:** a search of `scripts/`, `chike-core/`, `chike-inference/`, `chike-whatsapp/`, `qwen17_kaggle/` finds no `super_squash_history`, `delete_repo`, `delete_branch` or commit-deleting call (`tests/test_qwen17_checkpoint_choice.py` re-checks this on every run). The only other Hub delete helper, `scripts/hf_clean_upload.py`, is hard-wired to the DATASET repo. `save_total_limit=2` prunes only the LOCAL Kaggle disk, not the Hub.
- **What is NOT protected** (stated, because "recoverable" has limits): nothing stops a person with a write token squashing the repo's history or deleting the repo by hand, and a Hub repo is not a backup of itself. Do not squash or clean this repo until the choice is made and the chosen sha is recorded.

---

# OUTCOME (executed 2026-12-09, after training finished; the rule above was not edited)
Training ended with "UPLOADED the final adapter" at step 1682 (epoch 2). `python scripts/qwen17/choose_checkpoint.py` read the Hub history of `prospAprospA007/africa-giants-adapter-v17` (each mirror's own `trainer_state.json`) and returned **`kind: checkpoint`**, matching the founder's hand reading before it ran.

## Every mirror (19 commits: initial + 18 mirrors + the final adapter)
| step | commit sha | mirrored (UTC) | eval_loss at its own step | eligible |
|---|---|---|---|---|
| 100 | `d46490b80bdbdf672f2259597bb2dfa38b8be416` | 12-08 22:16 | none | no |
| 200 | `8531ddbecc53fbc99f25c4d032f9bd034f2849f3` | 12-08 23:21 | 0.19525 | yes |
| 300 | `713e53d01d48a5a1071d79a013e8d7d81c21822c` | 12-09 00:25 | none | no |
| 400 | `6dc65cc64589cb6237f8ed12a782f41745fa9280` | 12-09 01:30 | 0.13866 | yes |
| 500 | `fa40667c13a017616cc414282d98620a1167625c` | 12-09 02:32 | none | no |
| 600 | `ffabfc60ecc9eee4e4750c945cce9be7e673a106` | 12-09 03:38 | 0.09819 | yes |
| 700 | `fdf601e26a6e059560a2ae1d65f597ac414e741f` | 12-09 04:41 | none | no |
| 800 | `68291dc4d595c8ddc5e5f981182b4ca296274e47` | 12-09 05:45 | 0.09222 | yes |
| 900 | `79f4a91f2b9eb4dc45549e7a0ba4bcb3bdaeaf87` | 12-09 06:48 | none | no |
| 1000 | `fc39dfff6b527608a6ab4e445a8100fa79a9abac` | 12-09 07:53 | 0.08925 | yes |
| 1021 | `2a32bb9c4c02e2bf3c395389401f16b72b64d32a` | 12-09 08:06 | none (an unscheduled save) | no |
| 1100 | `e072a48cafc5477c635fa2af619767e513f4f2ca` | 12-09 09:02 | none | no |
| 1200 | `593933ff01a895e0fec3c3e738df570c7d923314` | 12-09 10:04 | 0.06685 | yes |
| 1300 | `bef79bea627f56698415cd2b324bd5c52f8db1ed` | 12-09 11:02 | none | no |
| **1400** | **`a0923094f062cf16a4f315e45b48fac5bf7f4886`** | 12-09 12:03 | **0.06662** | **yes, BEST** |
| 1500 | `8d2e570675e511254528d373da8dffbe54938c5e` | 12-09 13:02 | none | no |
| 1600 | `15bf7f418dace0c7c8de16b1fb3bfd59bf41c1de` | 12-09 14:03 | 0.07226 | yes |
| 1682 | `648f473c12732dafd13e58556109e4fe6e31d622` | 12-09 14:52 | 0.07211 (the FINAL's own value; no proxy needed, `proxy_step: null`) | the final, not a candidate |
| final adapter | `343a76793ff6e5e75e303e0cbc2861178b838d6f` | 12-09 14:53 | (title `qwen17 adapter, dataset sha256 5c5df31c002a...`) | tested by rule 3 |

## The decision
- Best eligible: **step 1400, eval_loss 0.06662**. Final (step 1682): **0.07211**, which is **0.00549 above the best, more than the 0.005 tolerance**, so rule 3 selects the **best checkpoint, not the final**.
- **ADAPTER_REVISION = `a0923094f062cf16a4f315e45b48fac5bf7f4886`**
- **ADAPTER_SUBDIR = `checkpoints/latest`** (at that sha the folder holds exactly checkpoint-1400: `adapter_config.json`, `adapter_model.safetensors`, `trainer_state.json`, plus optimizer/scheduler/rng files; verified by listing the files at the sha).
- **The margin is thin and is stated as such:** 0.00549 against a tolerance of 0.005 is 0.00049 over. The rule was frozen before any epoch-2 number was seen and is applied as written; eval_loss is on rows of the adapter's own generators and is not a quality claim (R38 and the stage rules still decide go / no-go). The final adapter (`343a7679...`) and every other mirror stay on the Hub and nothing here deletes them.
- **Serving consequence (done, not deployed):** a checkpoint needs `CORE_ADAPTER_SUBFOLDER=checkpoints/latest` with `CORE_ADAPTER_REVISION=a0923094...` (commit a47bc84); the Hub history must not be squashed.
- **Dataset-match check:** a mid-run checkpoint has no `training_manifest.json`, so the notebook prints that the dataset match could not be checked (it is a print, not an assert) and shows the bundle sha256; the final commit's title names dataset `5c5df31c002a`, which the notebook's bundle sha256 prefix should equal.
- Stage 1 and stage 2 must carry this same sha and subfolder.
