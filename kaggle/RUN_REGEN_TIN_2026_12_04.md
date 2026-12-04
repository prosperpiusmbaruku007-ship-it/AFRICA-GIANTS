# R15 REGEN PACKAGE — 2026-12-04: TIN row 197 revised in place (Finance Act 2026 s.72)

The 224-row index of the 2026-11-24b run is live. This package **REVISES ONE row in place (197, `tin_apply_deadline`) and adds no row. 224 → 224**, so `rag_fact_count` does NOT change.

| | row (0-indexed) | what |
|---|---|---|
| REVISED in place | **197** | "Nitapataje TIN? **Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji** aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo …" (was "Anayeanza biashara aombe … tangu aanze biashara"). Tax Administration Act s.22(1) as substituted by **Finance Act 2026 s.72**, in operation 1 July 2026 (read from the Act's own text, 2026-12-04). The 15 days and the 7 days are unchanged. |

**Why it matters.** The served row said business only after the law also covered employment and investment: a live wrong answer. The model-free served statement, the clarification table and the locked fact carry the new wording already (no regen needed for those); only the retrieved index row waits for this run.

**Not in this package (still owed to a later regen, no decision yet to apply them):** `paye_bands_monthly_2025_26` (marginal form) and `wcf_new_employer_registration` ("30 calendar days", Form WCR-1) keep their new wording in `_pending_fact_text_r15`; the WCF annual-vs-monthly base is the founder's decision (docs/r28_queue.md items 6-7).

## Local dry run — DONE (`eval/results/dryrun_regen_tin_2026_12_04.json`)

`VERDICT: SAFE TO RUN`: 224 → 224 rows, 0 displacement regressions caused by the package, 0 pre-existing failures, 0 blocking anchor faults (3 adjudicated-benign), all payload gates executed including the NEW TIN gate (`scripts/rag_payload_gates.py`, 12 gates; `tests/test_tin_payload_gate.py` watched it pass on the new text and refuse the old and a row that drops "uwekezaji"). **Stated limit:** the harness's own self-retrieval list is hard-coded to the 11-24b rows, so row 197's rank for "Nitapataje TIN?" was NOT measured offline; the run's rank gate and critical queries do not include a TIN query either. Measure it after landing (step 4).

## Run it

```bash
!git clone https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git
%cd AFRICA-GIANTS
!git log --oneline -1          # must have EXPECTED_HEAD (see regenerate_rag_e5.py) as an ancestor, or the script aborts
!python kaggle/regenerate_rag_e5.py
```
Expect: **`224 facts`**, 0–1 self-retrieval failures (the known `[188]`), all payload gates `[OK]` (**12**), every guard `[PASS]` (**95**, unchanged), rank gate `PASS`, `correction_sync=CLEAN`. Verify `GitHub main HEAD = <sha>` matches the pushed commit before trusting it.

## Then, in order

1. Fetch `rag_embeddings.npy` + `rag_facts_text.json` from the HF dataset repo; verify the text equals `build_fact_texts()` row for row (224) and that **only row 197** differs from the served index.
2. **One commit:** both files into **both** `chike-inference/` and `kaggle/`; re-derive `EXPECTED_SERVED_SHA256`; flip `tests/test_check_rag_index_freshness.py` back to FRESH (thirty-fifth flip: the two assertions flipped on 2026-12-04, thirty-fourth).
3. **One R16 window, `chike-inference`** (`python scripts/preflight_deploy.py` exit 0 BEFORE `app stop`), then `python scripts/post_deploy_warm.py > warm.txt 2>&1`.
4. **Targeted live check (R12c):** "Nitapataje TIN?" and an employee-framed phrasing ("nimeajiriwa, nahitaji TIN lini?"); both must state employment/investment, with a negative (an unrelated levy question unchanged). Measure row 197's rank for both phrasings first (R15 step zero).
