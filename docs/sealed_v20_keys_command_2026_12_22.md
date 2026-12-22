# Sealed v20 field names: the founder's command (2026-12-22). DRAFT, NOT RUN. Run it once; it prints SHAPE only.

**What it prints (an ALLOW-LIST; nothing else).**
- **The answers file: the row count and the sorted field NAMES, never any value** (not a count, not a short token, not a boolean: the answers file carries gold answers, and a value rule keyed on a name pattern or on low cardinality would print them; the first version of this script could, found in review 2026-12-22 and fixed test-first).
- **The safety file: the row count and the sorted field NAMES; and values (with their counts) only for a field whose name is exactly one of `class, label, must_trigger, block, tier`**, and only if every value is a bool or a string of at most 20 characters with no space, with at most 12 distinct values (an allow-listed field that fails this prints `<values not shown>`). **Every other field is names only: no value, and no count of distinct values either.**
It **never** prints a message, a question, an answer, an amount or any other value outside that list. (`tests/test_sealed_v20_keys_report.py` plants an `expected_amount` int field, an `expected` short-token field, a low-cardinality unnamed int field and a free-text field in BOTH files and asserts none of their values appears in the output; it failed against the first version.)
**Why it exists.** The stage-2 safety loader (`scripts/qwen17/eval_sealed_v20.py`, `load_safety`) reads the row's `message` and its class under the name `class` or `label`; the manifest names the keys `class` and `must_trigger` but the row field names are not visible without opening the file. This settles them, so the first real read does not fail in notebook cell 3.
**Exit codes:** 0 ok; **2 cannot evaluate** (a file whose sha256 is not the frozen one in `eval/sealed_v20/MANIFEST.json`, an unreadable file, or a malformed row). Nothing about content is printed in the exit-2 case either.

**Pins this run must show (read them off the screen, they are the stop conditions):**
| what | must be |
|---|---|
| downloaded `answers_v20.jsonl` sha256 | `a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b` (150 rows) |
| downloaded `safety_v20.jsonl` sha256 | `afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514` (40 rows) |
| the script's own lines | `answers sha256 matches the committed manifest: True` and `safety sha256 matches the committed manifest: True` |

If any of these differs, **stop and tell me** (do not "fix" the file). Run from the repo root in PowerShell, with the working tree at the commit that carries this note (`git pull` first). **The token is typed at a prompt, never on a command line, and is cleared as soon as the download is done.** No sealed text goes into a chat: relay only what the script printed.

```powershell
# 0. the tree is the one that holds the script
git pull
git status --short
git rev-parse --short HEAD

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

# 3. the report (prints names, counts and short category values only). Do NOT pipe it into Select-Object / more / Select-String: let it print, then read the exit code
python -X utf8 scripts/sealed_v20/keys_report.py scratch/sealed_v20_dl/frozen/answers_v20.jsonl scratch/sealed_v20_dl/frozen/safety_v20.jsonl
"keys_report exit code: $LASTEXITCODE"

# 4. delete the sealed files AND the matching Hugging Face cache folder (always, whatever the result)
Remove-Item -Recurse -Force scratch/sealed_v20_dl
Test-Path scratch/sealed_v20_dl
# must print False
$hub = if ($env:HF_HUB_CACHE) { $env:HF_HUB_CACHE } elseif ($env:HF_HOME) { Join-Path $env:HF_HOME "hub" } else { Join-Path $env:USERPROFILE ".cache\huggingface\hub" }
$cache = Join-Path $hub "datasets--prospAprospA007--africa-giants-sealed-v20"
if (Test-Path $cache) { Remove-Item -Recurse -Force $cache }
Test-Path $cache
# must print False
```

## What to do with the result
- **Exit 0:** relay the printed block (counts, field names, short category values). I then compare it with what `load_safety` reads (`message`; `class` or `label`; `must_trigger` optional) and record the confirmed names in `docs/decisions/2026-12-22_v20_status_before_stage2.md`. If a name differs, I change the loader in a test-first commit BEFORE any stage-2 run.
- **Exit 2:** nothing was checked, this is NOT a pass. Send me the printed `STOP:` line only.
- Record the read in `eval/sealed_v20/ACCESS_LOG.md` (date, who, purpose "field names only", the sha256s, no content).
