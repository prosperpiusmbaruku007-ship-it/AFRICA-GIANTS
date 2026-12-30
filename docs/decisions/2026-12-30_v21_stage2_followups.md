# v21 stage 2: three follow-ups (founder with the advisor, 2026-12-30)

**1. The leak scan stays as it is.** The rule of 2026-12-24 stands: a gold sentence is never exempt, even when it also stands in public text. A withheld file costs nothing in the decision. The founder's steps for one are in `kaggle/RUN_V21_STAGE2.md`.

**2. The sealed judge may be repeated, only after an API failure.** `scripts/qwen17/v21_sealed_rejudge.py`, run by `kaggle/RUN_V21_SEALED_REJUDGE.md`.
- It refuses off Kaggle, before the sealed set is pinned, when the sealed judge answered, when no failure is recorded, when a repeat is already stored, and when the stored replies are not the ones that run scored.
- It calls the function stage 2 calls (`eval_sealed_v21.run_judge`): the pinned judge, majority of 5, the frozen sealed keys. **That judge does not carry the sentence signed on 2026-12-27.** The signed text gives that sentence to `Q:judge400` only, and N1 grades the ANSWER block, which has no partial items.
- Only N1 and the `J:sealed` coverage change. The same rules read the same stored inputs.
- It prints ids, one letter each and counts. A result that holds sealed text is stored privately and not printed.
- If both judges failed, the sealed result is recorded first, then `v21_judge400.py rerun` takes that new file.

**3. conversation_v2: 327 and 328.** The live baseline (302 passed) was measured on 2026-12-05, on 327 conversations. `live2_06` was added on 2026-12-06, so the report counted v21 over 328. The other five (`live2_07` to `live2_11`) are reported apart. The report printed the baseline's own 327.

**Decision (founder with the advisor, 2026-12-30): the decision counts v21 over the SAME 327.** The bar of 299 comes from the live count over 327, so `live2_06` is left out. v21's count over 328 is printed beside it, REPORT ONLY.
- This replaces the 328 default in item 6a of the signed pre-registration. That file is not edited.
- The bar is unchanged (299) and cannot become easier: the count over 327 is never higher than the count over 328.
- The suite still runs all 333 conversations.
- Test: `test_the_decision_counts_the_live_systems_327_conversations_and_live2_06_only_beside_it`. A run with 298 of the 327 and `live2_06` passed (299 of 328) fails the bar.
