# v21 T1: retrieval arm V2, pre-registered before any run (2026-12-29)

**Not run.** Follows `docs/decisions/2026-12-29_v21_replay_result.md`: no arm cleared, the index is not frozen. The signed master plan and pre-registration were not edited.

## 1. What V2 is
The C3 plan has three levers. V used none of them; VA used only the second. **V2 applies the first and the third, row by row:** open the fact with the asker's words, and shorten it.

| arm | what changes against V |
|---|---|
| **V2** | 38 facts get a new text and a new vector. Every other row keeps its landed vector |
| **V2A** | V2, plus the approved alias line on the facts of targets that V2 misses **in the same run**. The alias set is the approved one (35 wordings, 12 facts), unchanged |

The 38: one fact for each target (12, one of them a GN 487A row), the 9 new facts that took rank 1 on a control row, 3 EFD siblings, 1 VAT-threshold sibling, and the 13 other GN 487A "Shughuli ya N" rows. None is deleted. The salon text sits on two rows (the activity row and retrieval-only row 381): both change together.
Texts, reasons and what was left out: `docs/review/v21_v2_texts.md`. **The run refuses to start until each text has a founder verdict** (approvals.json batch 26, pinned to the exact text). A DROP removes the draft, and that row keeps today's text.

**Left as they are, on purpose:** `vat_registration_threshold_annual`, `vat_apply_within_30_days`, `vat_voluntary_registration`, `efd_tra_closure_authority`, `efd_device_not_transferable_and_visible`, `deduction_fiscal_receipt_required`, `gn487a_prohibited_activity_3`. The reasons are in the sheet.

## 2. The bars: unchanged
R24 stop: 400/400, 220/220, 159/159, 10/10, else exit 3 and nothing is read. Bars (a) to (f) exactly as in the C3 plan section 6 and the pre-run note of 2026-12-28. The functions are imported from the first script.
- (a) 14 of 14 targets in the top 4 and shown.
- (b) zero rank-1 changes, zero correct facts lost, zero guards broken; other losses are NEEDS_READING, never a pass by themselves. Same population: 370 gate rows, the v20 probes, 109 guards. **Compared with today's index, not with V.**
- (c) 4 of 5 own wordings at rank 1 to 3 and the best at rank 1. (d) at most 1 of 3 register wordings outside rank 1 to 3. (e) every guard anchor names one fact. (f) reported.

**One technical change, no change of rule:** bar (b) recognises a fact by its key. The first script compared texts, and a reworded fact would have looked like a lost one. On unchanged texts both give the same result (tested).

## 3. What else the run records (not bars)
The top 10 keys and scores of every question, today and in V, V2 and V2A, and the score of each changed row. The first run could not say which facts stood above a target; this one can. Arm V is computed again only for that, with a check that it repeats the first result.
**The record may suggest a smaller set of changes. That would be a new arm: written down first, then run. Nothing computed from the record afterwards can clear a bar.**

## 4. Expected, stated before the run
- (a) should improve a lot on V's 1/14. The aliases alone reached 6/14.
- **(b) is the hard one, and I expect V2 to fail it.** Two reasons:
  1. Any new vector on a row that is rank 1 today can move that row. The changed facts hold rank 1 on 27 control rows: 019, 026, 051, 053, 063, 064, 066, 137, 139, 140, 150, 158, 168, 196, 208, 223, 253, 268, 330, 347, 352, 353, 354, 355, 366, 370, 380.
  2. **Some changes would be improvements, and the bar counts them all the same.** `vat_output_tax_meaning` answers eval_008, where today's rank 1 is the late-return penalty. eval_026 asks the same thing as target 224, almost word for word, but 026 is a control row.
- No bar moves because of this. If V2 fails only on rows like these, the founder and advisor will have the list with names and can decide what follows.

## 5. After the run
One arm clears every bar: the founder approves it, the index is frozen, and the waiting list ends. None clears: recorded as it is, and the index stays unfrozen.
Until the freeze, T3 and T4 treat every row or item that shows a fact in `docs/v21_v2_waiting_fact_keys.json` as WAITING.
