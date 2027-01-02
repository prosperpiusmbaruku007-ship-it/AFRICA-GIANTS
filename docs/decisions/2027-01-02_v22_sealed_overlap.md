# v22 questions against the sealed v21 set: 7 too close, 10 rows removed

**2027-01-02, founder with the advisor.** Ids, scores and counts only. The DEV author must not read this file.

## Result, as relayed
Cell pinned to `25c8a363`, status ok: 15,256 questions against 400 sealed items. **7 are too close,** all by a shared run of 8 words (Jaccard 0.32 to 0.62). The rule stands: the questions leave v22 training, the sealed items do not change.

Recorded with `--record` from the cell's own line: `eval/results/v22_sealed_overlap.json`. Its 7 question hashes are exactly the 7 in the removal list.

## Removed
| question of | rows that carried it |
|---|---|
| `v22_306d116fd6ab` | it and `v22_e50802438a09` (same card, 1 fact) |
| `v22_1a0ce6f8d968` | it and `v22_ce989df65f4b` (same card, other facts) |
| `v21_0f9cc10cf97c` | it and its pair half `v21_7c0efad669ad` |
| `v21_06ab920c1e7f`, `v21_7d1f4bee5dd2`, `v21_a8a0a9fef25f`, `v21_fc78f3a05873` | one row each |

- **Rows: 15,783 before, 15,773 after** (dry run). Shape-check flags: **0 before, 0 after.** All 17 build gates pass.
- The list is `docs/v22_new_rows/sealed_overlap_removed.json`, by question hash, so a removed question cannot return at another fact count.
- The signed-reads list (`docs/review/v22_check_reads.md`) lost the two cards too.

## The five v21 rows: were they checked against the sealed set for v21?
**No check of v21's rows against the sealed v21 set is recorded, and no v21 gate asked for one.**
- v21's overlap guard (`v21_overlap_guard.py`) reads three sets: the new DEV set, its waiting items, and DEV r3. Not the sealed set.
- v21's build gate "evaluation overlap" covers the gate, suites, hold-outs, probes, valid and withheld questions. Not the sealed set.
- The signed master plan asked for it (section E, and track T5: "independence is checked by hash needles AFTER the train and DEV hashes exist"). The sealed set was frozen on 2026-12-30 with "five independent rounds, all clean". **The founder confirmed on 2027-01-02: no.** The rounds reviewed the sealed items themselves; none compared them with v21's training rows. The 5 v21 hits found now by the same rule show that no such check ran.

So this is not a changed rule, a changed normalisation or a changed row. The v22 cell is the first recorded run of this check, and it uses the same rule and code as the DEV guard.

**What it means for v21:** it trained on these five questions. Nothing scored is affected: v21 never ran stage 2 and the sealed set was never opened for it. If v21 is ever scored on that set, for instance as a baseline beside v22, these sealed items must be left out of its score: `a089`, `a077`, `a065`, `a261`, `a134`.

## Gate and cell
- **The gate changed with the decision, and the founder approved it (2027-01-02).** It asked for 0 hits, which could never pass once there are hits. It now asks that no hit is in the **built** file and that every built question was compared. Tested both ways.
- **The cell does not need to run again.** Removing questions only makes the list shorter: every question left is among the 15,256 compared. It would be needed only if a question is added or reworded.
