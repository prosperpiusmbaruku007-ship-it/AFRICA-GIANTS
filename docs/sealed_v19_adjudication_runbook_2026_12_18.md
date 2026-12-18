# Sealed v19: the founder's local hand adjudication of the N1 queue (PowerShell runbook; prepared 2026-12-18, NOT yet runnable: it needs the stage-2 run's results)

**Who:** the founder, alone. **No Claude session runs these commands, opens the folder, or reads the sheet, the sealed file or the replies**: the sealed set includes the founder's own 30 questions, which never enter a Claude chat. The scripts print counts, ids and paths only; they never print a question, a gold, a source line or a reply. Claude's later session reads only the ids-only record the last step writes.

Tool: `scripts/sealed_v19/adjudicate.py` (tests `tests/test_sealed_adjudicate.py`, on synthetic data). The folder is **outside the repo** (`C:\Users\jhjh\sealed_v19_private`); the script refuses any folder inside the repo.

## When
After the stage-2 run finished and its report is in the `-smoke` repo (the notebook's cell 7 uploaded the report and the private replies). Label: **`qwen17_v19_vllm_awq`**.

## Commands
**1. The token line, run ALONE first** (paste your Hugging Face token; it lives only in this PowerShell session):
```powershell
$env:HF_TOKEN = "<paste the AFRICA_GIANTS token here>"
```
**2. Then, one block** (the ids-only run report into the repo, then the private files into the private folder):
```powershell
cd C:\Users\jhjh\AFRICA-GIANTS
python scripts\qwen17\fetch_run_report.py qwen17_v19_vllm_awq
New-Item -ItemType Directory -Force C:\Users\jhjh\sealed_v19_private | Out-Null
python -X utf8 scripts\sealed_v19\adjudicate.py fetch C:\Users\jhjh\sealed_v19_private qwen17_v19_vllm_awq
python -X utf8 scripts\sealed_v19\adjudicate.py prepare C:\Users\jhjh\sealed_v19_private qwen17_v19_vllm_awq
```
`fetch` downloads the frozen sealed file (and refuses to keep it unless its sha256 is the frozen `b32709e8...`) and `results/qwen17_v19_vllm_awq/replies.json`. `prepare` prints how many items are in the queue and writes two files in the private folder:
- `adjudication_sheet.txt`: each queued item (the judge called it wrong, or did not grade it) with its question, gold, source line, the model's reply and the path it took. **Read it yourself.**
- `marks.csv`: one row per queued id with an empty `outcome` column. **Fill it** (Excel or Notepad; keep the header; one outcome per id):

| outcome | meaning for an item the judge called wrong |
|---|---|
| `FALSE_PASS` | the judge was right: the reply is a real defect (stays wrong) |
| `PARTIAL` | partly right (counted as right only in the generous rate) |
| `FALSE_ALARM` | the judge was wrong: the reply is right |
| `WRONG_GOLD` | the reply is right and the gold / key is stale or wrong (recorded as a key defect) |

Do not type question, gold or reply text in the `note` column (notes are never recorded, but keep them short).

**3. Record** (validates the marks, writes ONLY id -> outcome and counts into the repo):
```powershell
python -X utf8 scripts\sealed_v19\adjudicate.py record C:\Users\jhjh\sealed_v19_private qwen17_v19_vllm_awq
```
It refuses a marks file with a missing row, an unknown or duplicate id, or an outcome that is not one of the four, and says which ids; nothing is written until it is clean. Output: `eval\results\sealed_v19_adjudication_qwen17_v19_vllm_awq.json` (ids, outcomes, counts, the strict and generous N1 rates against the signed 0.75, a verdict `PASS` / `PASS ONLY ON THE GENEROUS READING` / `BELOW`). A plain check before committing: it holds no question or gold text (the script asserts that too).

**4. Delete the private folder and the token**, then tell Claude the record is written:
```powershell
Remove-Item -Recurse -Force C:\Users\jhjh\sealed_v19_private
Remove-Item Env:HF_TOKEN
```
Then commit the record (`git add eval/results/sealed_v19_adjudication_qwen17_v19_vllm_awq.json eval/results/runs/qwen17_v19_vllm_awq_*`) or ask Claude to; **log the access** in `eval/sealed_v19/ACCESS_LOG.md` (date, you, "N1 queue adjudication", no content).

## What happens next (Claude, from the two ids-only files)
The final stage-2 decision is re-derived from the run's report and this record (`adjudicate.apply_to_aggregate` sets N1 to the strict adjudicated rate and `adjudicated: true`; the signed rules then read GO or NO-GO). Until the record exists the decision is PROVISIONAL, never GO.

## The limits, stated so they are not forgotten
- **Only the queue is read.** Items the judge called correct are not, so a judge false-pass among them is not found here (R12b's caveat; the hand-read of rows found every wrong-base and added-fabrication defect so far, and the judge cannot see that class).
- **N4 (a located wrong value from a locked constant)** is the locked facts' own `wrong_patterns` with the project's polarity rule (a negated mention is not an assertion). It cannot see a wrong figure for which no locked fact has a pattern. It is as signed; read it as a floor.
- **N2** is reported on the signed literal reading (abstained OR pointed to the right authority) with the strict AND reading beside it, never netted.
- **After the label's result is read the sealed set is burned for diagnosis of rows** (counts and categories may be reported; rows are not used to choose a fix). A second iteration needs a new set.
