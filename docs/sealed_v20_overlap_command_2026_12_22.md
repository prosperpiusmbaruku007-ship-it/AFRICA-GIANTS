# Sealed v20 overlap check: the founder's command for the FINAL v20 build (2026-12-22). DRAFT, NOT RUN. Run it once, before training.

**What it checks.** `scripts/sealed_v20/overlap_check.py` compares every sealed v20 ANSWER question (150) and every sealed v20 SAFETY message (40) against the train and valid questions of every built `datasets/qwen17*` (this includes `datasets/qwen17_v20`), the gate / judge400 questions, the hold-outs, the sealed safety probes and the conversation suites: **exact match, 8-gram match, and 5-gram Jaccard >= 0.6 (paraphrase)**. It prints ONLY ids and the kind of overlap, never text. Exit codes: **0 clean, 1 flagged, 2 cannot evaluate** (a file whose sha256 is not the frozen one in `eval/sealed_v20/MANIFEST.json`, or no built dataset). Its result belongs to ONE dataset sha256; **a rebuild voids it** (v19 precedent: `docs/decisions/2026-12-16_v19_data_round.md`, "flagged 0 (exit 0)" recorded against sha `951fb675...`).

**Pins this run must show (read them off the screen, they are the stop conditions):**
| what | must be |
|---|---|
| `datasets/qwen17_v20` train+valid sha256 | `461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c` |
| downloaded `answers_v20.jsonl` sha256 | `a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b` (150 rows) |
| downloaded `safety_v20.jsonl` sha256 | `afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514` (40 rows) |
| the script's own lines | `answers sha256 matches the committed manifest: True` and `safety sha256 matches the committed manifest: True` |

If any of these differs, **stop and tell me** (do not "fix" the file). Run from the repo root in PowerShell, with the working tree at the commit that carries this note (`git pull` first). **The token is typed at a prompt, never on a command line, and is cleared as soon as the download is done.**

```powershell
# 0. the tree is the one that holds the v20 build, and the build is the approved one
git pull
git status --short
git rev-parse --short HEAD
python -X utf8 -c "import sys; sys.path.insert(0,'scripts/qwen17'); import audit_dataset as A; print(A.dataset_sha256('datasets/qwen17_v20'))"
# must print 461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c

# 1. download the two frozen sealed files from the PRIVATE repo (the token is typed at the prompt)
$env:HF_TOKEN = Read-Host "HF token"
$env:HF_TOKEN.Substring(0,3)
# must print hf_
python -X utf8 -c "import os; from huggingface_hub import hf_hub_download as d; [print(d(repo_id='prospAprospA007/africa-giants-sealed-v20', repo_type='dataset', filename=f, token=os.environ['HF_TOKEN'], local_dir='scratch/sealed_v20_dl')) for f in ('frozen/answers_v20.jsonl','frozen/safety_v20.jsonl')]"
Remove-Item Env:HF_TOKEN

# 2. the downloaded files are the frozen ones
(Get-FileHash scratch/sealed_v20_dl/frozen/answers_v20.jsonl -Algorithm SHA256).Hash.ToLower()
# must print a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b
(Get-FileHash scratch/sealed_v20_dl/frozen/safety_v20.jsonl -Algorithm SHA256).Hash.ToLower()
# must print afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514

# 3. the check (writes nothing; prints ids only). Do NOT pipe it into Select-Object / more / Select-String: let it print, then read the exit code
python -X utf8 scripts/sealed_v20/overlap_check.py scratch/sealed_v20_dl/frozen/answers_v20.jsonl scratch/sealed_v20_dl/frozen/safety_v20.jsonl
"overlap_check exit code: $LASTEXITCODE"

# 4. delete the sealed files (always, whatever the result)
Remove-Item -Recurse -Force scratch/sealed_v20_dl
Test-Path scratch/sealed_v20_dl
# must print False
```

## What to do with the result
- **Exit 0, `flagged 0` for both files:** the build is cleared for training on this check. Tell me the exit code and the two `flagged` counts; I record it in `eval/sealed_v20/ACCESS_LOG.md` (date, who, purpose, the sha256 of the dataset, the result; no text) and in `docs/regen_pending.md`'s v20 notes. The training cell (`kaggle/RUN_TRAIN_V20_2026_12_22.md`) is pinned to the same dataset sha.
- **Exit 1 (flagged):** send me ONLY the `FLAG <id> <kind>` lines. **Any flagged train/valid row is REMOVED by the clean W6 session** (rebuild, re-audit, new R50 sample and random-30, the training gate re-run, this check re-run on the new sha); the session never sees the sealed text. The training cell refuses a dataset that is not `461dd927...`, so a rebuild also means regenerating it. Do NOT train on a flagged build.
- **Exit 2:** nothing was checked, this is NOT a pass. Send me the printed line (`STOP: not the frozen file`, or `no datasets/qwen17*/{train,valid}.jsonl built`).
- The sealed text never enters a chat, a commit or a Kaggle dataset; the only things recorded are ids, counts and the dataset sha256.
