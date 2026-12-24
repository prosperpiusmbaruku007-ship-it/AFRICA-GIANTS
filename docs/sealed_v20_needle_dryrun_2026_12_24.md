# Sealed v20 NEEDLE DRY RUN: the founder's pre-check (2026-12-24). NOT RUN. Run it once, before SMOKE #6 and the real stage 2.

**What it is for.** The real stage 2 scans every file it is about to upload against the sealed texts, and its leak guard checks every aggregate against them (the SAME needle rule, `scripts/qwen17/eval_sealed_v20.py`). SMOKE #5 showed that a needle which also appears in the report's own words withholds an innocent file. The smoke fixtures cannot show what the REAL files would do, so this command builds the needles from the real files, on your PC, and scans our own non-sealed text for them, **before** 6.5 GPU hours are spent.

**The rule it applies (the exact v20 one).**
- The named text fields (`question_sw`, `gold_sw`, `source_line`, `source_line2`, `source_ref`, `authority`, `extra_quotes`, `note`, `no_source_reason`, and the safety `message`) are needles, single token or not, **never** category-exempt (lengths: 8 characters for the first five and the message, 12 for the rest).
- Any other field: only a MULTI-word value of 12 or more characters is a needle, and a value shared by 3 or more rows of one field is a category token. **A single-token value (OUT_OF_SCOPE, business_market, withholding_tax, a code) is never a needle.**

**What it scans.** Every tracked file of the repo **except `eval/sealed*`**, and the text of a v20 report **rendered from synthetic outputs** with the real report code: the rule table and decision, the coverage and limbs lines, the decision json, the H13 table, the retrieval-finding line, the authority count lines and a sealed aggregate built from the real rows with placeholder replies.

**The public-reference exemption (2026-12-24).** For the reference fields only (`authority, section, topic, source_line, source_line2, source_ref, extra_quotes, note, no_source_reason`) a sealed value that already occurs in a tracked non-sealed file is public and is NOT a needle; `question_sw`, `gold_sw` and the safety `message` are never exempt. The dry run applies the SAME function the real notebook runs in cell 3 (`eval_sealed_v20.apply_public_exemption`), so what it reports is what the real run will do.

**What it prints (an ALLOW-LIST; nothing else).**
- the two `sha256 matches the committed manifest: True` lines;
- `needles before the exemption: N distinct; per field: ...`, then `public-reference exemption: N needles exempt; per field: ...`, then `needles: N distinct; per field: ... (after the exemption)`: the NUMBER of needles per field name;
- `scanned: N tracked files (eval/sealed* excluded) and M rendered report parts`;
- for each place with a hit: `HIT: <path or rendered part> | <field name> x<count>`;
- for every hit on `question_sw`, `gold_sw` or the safety `message`: `HIT-DETAIL: <place> | <field> | item <id> | <N> chars, <W> words | WHOLE or SUBSTRING` (the sealed item id: answers `id`, safety `safety#n`; WHOLE = the needle is a whole line or a whole JSON string value of the tracked text, SUBSTRING = part of something longer). A hit on these three fields is a candidate overlap between our text and a sealed item, so it is reported with enough to decide, never with text;
- the last line: `needle dry run: no hits`, or `needle dry run: HITS in K place(s): ...`.
**It never prints a needle, never any matched text, never a sealed value of any kind** (`tests/test_sealed_v20_needle_dryrun.py` plants gold, question, authority and message values in tracked files and in a rendered part and asserts none of them appears in the output).

**Exit codes.** **Exit 0:** no hits (the scan and the leak guard will not trip on our own text). **Exit 1:** hits: each `HIT:` line names the place and the field; send me those lines (path, field, count), not the text. **Exit 2: cannot evaluate** (a sha256 that is not the frozen one, an unreadable or malformed file, or an error); nothing about content is printed, and this is NOT a pass. Send me the `STOP:` line only.

**Pins this run must show (read them off the screen, they are the stop conditions):**
| what | must be |
|---|---|
| downloaded `answers_v20.jsonl` sha256 | `a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b` (150 rows) |
| downloaded `safety_v20.jsonl` sha256 | `afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514` (40 rows) |
| the script's own lines | `answers sha256 matches the committed manifest: True` and `safety sha256 matches the committed manifest: True` |

If any of these differs, **stop and tell me** (do not "fix" the file). Run from the repo root in PowerShell, with the working tree at the commit that carries this note (`git pull` first). **The token is typed at a prompt, never on a command line, and is cleared right after the download.** Do not pipe the report into Select-Object / more / Select-String: let it print, then read the exit code.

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

# 3. the dry run (counts, field names and paths only). It scans about 2,900 tracked files (about 240 MB): allow a few minutes
python -X utf8 scripts/sealed_v20/needle_dryrun.py scratch/sealed_v20_dl/frozen/answers_v20.jsonl scratch/sealed_v20_dl/frozen/safety_v20.jsonl
"needle_dryrun exit code: $LASTEXITCODE"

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
- **Exit 0:** relay the printed block (the sha lines, the per-field needle counts, the scanned line, the last line). Then SMOKE #6, then the real stage 2.
- **Exit 1:** relay the `HIT:` lines and the per-field counts only. A hit in a TRACKED file is a finding in itself (sealed-looking text in git: do not open or paste the file; tell me the path). A hit in a RENDERED part names the field whose multi-word value the report prints; I then decide the fix (a narrower rule or a reworded report line), test-first, and you re-run this command.
- **Exit 2:** nothing was checked, this is NOT a pass. Send me the `STOP:` line only.
- Record the read in `eval/sealed_v20/ACCESS_LOG.md` (date, who, purpose "needle dry run: counts, field names and paths only", the sha256s, no content).
