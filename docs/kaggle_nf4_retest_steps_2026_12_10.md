# hf_nf4 RE-SERVE TEST on Kaggle (2026-12-10; the founder's decision 1 on the stage-2 NO-GO)

**What it answers:** the SAME adapter (checkpoint-1400, sha `a0923094...`) on the training-matched NF4 base, on the inputs the stage-2 AWQ run got wrong. If NF4 gets them right, the cause is AWQ; if NF4 fails the same rows, it is the data. Nothing here deploys anything. The MAX_FACTS 3 test is NOT in it (folded into the v18 design).

**Before you start: pull and import the notebook FRESH** (`qwen17_kaggle/nf4_retest_qwen17.ipynb`, 6 cells, new).

## A correction to my own estimate (R46: GPU cost first)
I said 0.6-0.8 h. I had taken that from the stage-1 per-call latency (28 s) and not from what the test does, and the first design I considered (the 142 questions through the whole pipeline, as stage 1 did) would take **about 4 h**: stage 1 measured 108 s per gate row on NF4 (median) and 93 s on AWQ. So the test does not run the pipeline. It feeds the writer **the exact facts the stage-2 run served** (re-derived on the PC with the harness's own retrieval, which reproduced the recorded fact count on 142 of 142 rows) and the 82 frames **directly**, in batches of 6. Estimate: load about 7 min on each GPU in parallel, frames about 10 min (GPU 0), writers about 12 min (GPU 1), plus cell 2/3 setup about 5 min: **about 0.4-0.5 h of wall time, hard cap 1 h in the notebook** (`SESSION_LIMIT_HOURS = 1.0`; it stops waiting and keeps what is written). That is inside the ~1.7 h left this week with room for one re-run of a failed start. These are estimates; the log prints the real time.

## Settings
| | |
|---|---|
| Accelerator | **GPU T4 x2** |
| Internet | **On** |
| Persistence | none |
| Input dataset | **`qwen17-full`** (cell 3 reads `valid.jsonl` and `training_receipt.json` only to confirm the bundle) |
| Secrets (Add-ons > Secrets) | **`AFRICA_GIANTS`** only (reads the private adapter, writes the report to the `-smoke` repo). **No OpenRouter key is needed**: the judge is run afterwards on the PC |

## Cell 1: NO edits
The three values are already set: `ADAPTER_SUBDIR = "checkpoints/latest"`, `ADAPTER_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"`, `LABEL = "nf4retest1"`. Then **Save Version > Save & Run All (Commit)**.

## What the log must show, cell by cell
1. **Cell 2** (minutes, no vLLM): `GPUs: [...T4, ...T4]`; `repo HEAD <sha>`; **`eval files match the pins: 12`**. A stale clone stops here (`the eval files in the clone differ from this notebook's pins`): pull and re-import. There must be NO `vllm installed` line (this run builds no vLLM).
2. **Cell 3:** `Hugging Face token found in the Kaggle secret named: AFRICA_GIANTS`; `adapter r = 32 alpha = 64`; `valid rows: 1520`; the line `NO training_manifest.json in this folder (a mid-run checkpoint) ... bundle sha256 5c5df31c002a` (a print, not a failure).
3. **Cell 4:** a progress line per minute for each part: `frames: N/82 rows, Ss` and `writers: N/142 rows, Ss`, then `finished frames on GPU 0` and `finished writers on GPU 1`. A `Traceback` in a worker goes to `smoke_nf4_<part>.log`, not the cell; if a part finishes with fewer rows than 82 / 142, say so.
4. **Cell 5:** `frames | ran: True | rows: 82` and `writers | ran: True | rows: 142`, two JSON lines, then one sentence of numbers ending `CONFOUND: NF4 here is unguided + batched; the AWQ arm was guided on vLLM.` It prints NO verdict: I read the stored replies.
5. **Cell 6 (upload):** `uploaded N files in ONE commit -> prospAprospA007/africa-giants-adapter-v17-smoke reports/nf4retest1/<timestamp>`. If it prints `UPLOAD FAILED`, tell me and download `smoke_out/nf4_retest_frames.json`, `nf4_retest_writers.json` and `nf4_retest_report.json` by hand.

## After the run: you do nothing, I fetch it
`python scripts/qwen17/fetch_run_report.py nf4retest1` downloads it; I commit it unchanged BEFORE reading (R18), score it with `scripts/qwen17/nf4_retest_score.py`, run the judge on the 142 stored writer replies on the PC (about $0.1), read every row that differs from the AWQ reply (R38) and report. The comparison is stated with its confound: NF4 here is **unguided + batched**, the AWQ arm was **guided JSON on vLLM**; if NF4 differs, "AWQ" and "guided decoding" are not separated by this test, and the report will say so.

## Controls inside the test (so a pass cannot be an inert check)
20 of the 82 frames are ones the AWQ run got RIGHT: if NF4 loses many of them, the NF4 setup itself is damaging the model, and its wins on the 62 misses mean less.
