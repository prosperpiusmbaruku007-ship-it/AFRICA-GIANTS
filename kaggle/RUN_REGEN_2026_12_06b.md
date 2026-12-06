# R15 REGEN PACKAGE, 2026-12-06 (second): FOUR rows revised in place AND ONE ROW ADDED (224 -> 225). **HELD, not run (R48: regens are batched; runs at the next milestone).** Row 74 (minimum wage) is the one to ship first.

The six-row index (landed earlier today) is live. This package **revises FOUR rows in place and ADDS ONE (`zanzibar_individual_income_tax_same_bands`, appended as row 224)**, so `rag_fact_count` goes **224 -> 225**: `kaggle/chike_config.json` is bumped IN THE SAME COMMIT as the fetched artifacts, never before (modal_app refuses to serve on a mismatch). It bundles every served-row fix pending (`docs/regen_pending.md`).

| row (0-indexed) | key | served now -> will say | measured reach (offline e5, `scratch`-free harness `eval/index_quality/measure_ranks_2026_12_06.py`) |
|---|---|---|---|
| **74** | `GN605A_rate_range` | English `key: value` row, "Agricultural/general floor is TZS 175,000" (a live reply read it as the START of the range) -> Swahili-first: the lowest monthly rate is **TZS 80,000** (domestic workers), the highest TZS 765,900, **175,000 is agriculture and the unspecified-sector rate, not the lowest** (GN 605A) | served ranks **101 / 80 / 93** -> prospective **1 / 1 / 1** (three natural phrasings). This is the common-question fix. |
| **1** | `paye_penalty_rate` | "alama 5 / alama 15" -> **TZS 100,000 (currency points 5) / TZS 300,000 (currency points 15); one currency point is TZS 20,000** (founder-approved statement; 5 x 20,000, 15 x 20,000, FA2024 s.97) | rank 1 before and after |
| **207** | `late_return_penalty` | same "alama 5 / 15" for the VAT / income-tax return penalty (same s.89(2) penalty, same point) -> TZS 100,000 / 300,000, point TZS 20,000 | consistency; guard added |
| **214** | `severance_pay_income_tax` | the colloquial word was absent -> leads with "Severance au kiinua mgongo (malipo ya kuachishwa kazi)" | worst phrasing **rank 7 -> 1-2** (candidate B of three; A and C measured worse) |
| **224 (NEW)** | `zanzibar_individual_income_tax_same_bands` | no row: a Zanzibar PAYE question could only be refused or answered from the Mainland row -> "PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: ..." (founder + R28: TRA's own pages print identical Mainland and Zanzibar bands; individual income tax / PAYE ONLY) | the first draft ranked **13** for "kodi ya mapato ya mfanyakazi wa Unguja inakatwa vipi?"; the 303-character wording ranks **1 / 1 / 1 / 1 / 1** over five phrasings (candidates A, B, C measured, B chosen) |

Row 62 (`vat_late_registration_penalty`, English-key, ranks **27 / 14 / 3**) is deliberately NOT changed (founder, 2026-12-06: the retrain addresses it). Its three phrasings are re-asked LIVE in the deploy window below, so the rank and the reply are logged together.

## Local dry run: DONE (`eval/results/dryrun_regen_2026_12_06b.json`)

`VERDICT: SAFE TO RUN`. 224 -> **225** rows; **27 payload gates** executed from `scripts/rag_payload_gates.py` (23 before, +4: `paye_penalty_rate`, `late_return_penalty`, `severance_pay_income_tax`, `zanzibar_individual_income_tax_same_bands`; the row-74 gate `GN605A_rate_range` was already in); the **seven** new guards all at **rank 1**; **109 committed guards, 0 displacement regressions, 0 pre-existing failures**; the 5 changed or added rows self-retrieve; 3 anchor faults, all adjudicated-benign (the same three as the previous package; the script may print 1 of them: paste it back and I compare, do not guess).

## Kaggle settings

- **Accelerator: none needed.** **Internet: ON.** **Secret attached: `AFRICA_GIANTS`** (the HuggingFace token; the log prints only its length and a fingerprint).
- Paste this ONE cell (plain Python, no `!` or `%` lines):

```python
import os
import shutil
import subprocess
import sys

REPO_URL = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
os.chdir("/kaggle/working")
if os.path.isdir("AFRICA-GIANTS"):
    shutil.rmtree("AFRICA-GIANTS")                     # always a fresh clone: never a stale one
subprocess.run(["git", "clone", REPO_URL], check=True)
os.chdir("AFRICA-GIANTS")
print(subprocess.run(["git", "log", "--oneline", "-1"], capture_output=True, text=True).stdout)
rc = subprocess.run([sys.executable, "kaggle/regenerate_rag_e5.py"]).returncode
print("regen exit code:", rc)
```

## Exact expected output (the lines that matter, in order)

1. `[auth] HF token from Kaggle secret (len=<n>, fingerprint=<8 hex>)`
2. The `git log` line: **the commit named in the message that gave you this cell** (`EXPECTED_HEAD` in the script is the packaging commit and must be an ancestor; the script aborts itself otherwise).
3. `[fetch] GitHub main HEAD = <sha>`: **must equal the `git log` sha above.** If not, stop: a cached raw.githubusercontent.com copy.
4. `[OK] 27 payload gates exercised from .../scripts/rag_payload_gates.py`, preceded by twenty-seven `[OK] payload gate: ...` lines; the new ones read `GN605A_rate_range states the primary-source claim and carries no superseded wording`, and the same for `paye_penalty_rate`, `late_return_penalty`, `severance_pay_income_tax`, `zanzibar_individual_income_tax_same_bands`.
5. `Total facts checked: 225` and `Self-retrieval failures: 0` or `1` (the one known miss is row 188; any other row, or more than one, is a problem).
6. `[OK] every anchor across 109 guards resolves to exactly one fact (1 adjudicated-benign exception(s))` (or 3; paste it back if it differs from the dry-run JSON).
7. Every guard `[PASS]` (**109**), including `GN 605A lowest rate is TZS 80,000 (not 175,000)`, `GN 605A lowest rate, second phrasing`, `PAYE late payment: shilling values`, `Late return penalty: shilling values` and `Severance: kiinua mgongo`; rank gate `PASS`; the `CORRECTION-SYNC GATE` section ends CLEAN.
8. `VERIFICATION PASSED` (225/225, or `224/225` with the known miss) then `Saving and uploading...`
9. `[save] rag_embeddings.npy (225, 768) + rag_facts_text.json (225 facts)`, `[upload] ... -> prospAprospA007/africa-giants-dataset (one commit)`, `[done] FINAL SHAPE: (225, 768)  |  facts: 225`, `regen exit code: 0`.

**Stop and paste the output back if** any line is `[FATAL]`, `[DEAD-ANCHOR]`, `[AMBIGUOUS]`, `[REGRESSED]` or `VERIFICATION FAILED`, or the exit code is not 0. Nothing uploads on a failure.

## Then, in order (Claude Code does these after you paste the output)

1. Fetch the two files; verify the text equals `build_fact_texts()` row for row (225), that **only rows 1, 74, 207, 214 differ** and that **row 224 is the new row**.
2. **One commit:** both files into **both** `chike-inference/` and `kaggle/`; bump `rag_fact_count` to 225 in `kaggle/chike_config.json` (same commit) and flip `tests/test_check_rag_index_freshness.py` back to FRESH (43rd flip, REAL == SERVED at 225 rows).
3. **ONE R16 window, `chike-inference` only**: `python scripts/preflight_deploy.py chike-inference/modal_app.py` exit 0 BEFORE `app stop`, then `python scripts/post_deploy_warm.py > warm.txt 2>&1` (never piped).
4. **Targeted live check (R12c), inside that same window:** one question per changed row (74: "kima cha chini cha mshahara kiko chini kabisa ni kiasi gani?" must state 80,000 or say it depends on the sector and must NOT say it starts at 175,000; PAYE penalty states TZS 100,000/300,000 and the TZS 20,000 point; severance with "kiinua mgongo"), **plus a Zanzibar PAYE question ("PAYE Zanzibar inakatwa vipi?" must state the same bands and never name ZRA) and a Zanzibar VAT negative ("VAT Zanzibar inalipwa lini?" must still be declined), plus the three row-62 phrasings** (rank 27/14/3, log the reply beside the rank), plus negatives (SDL date 7th, VAT rate 18%).

## GPU cost of the single window (R46, stated first; the regen is Kaggle CPU, $0 on Modal)

Estimate from the window of 2026-12-06 (warm 181 s, 8 live calls, 150 s scaledown): chike-inference (T4, $0.59/h) about 14 calls x 14 s + warm 47 s + 150 s tail = ~400 s = **$0.07**; chike-core (L4, $0.74/h) 123 s start + 150 s tail = ~275 s = **$0.06**; if the first start also builds a GPU snapshot (measured 120-243 s) add up to **$0.03**. **Total about $0.15, far under the $1 limit; the row-62 live re-ask is inside it, not a second window.**
