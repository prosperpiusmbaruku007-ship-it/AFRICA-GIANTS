# v21 T1: retrieval V2, pre-registered before any run (2026-12-29)

**Not run.** Follows `docs/decisions/2026-12-29_v21_replay_result.md`: no arm cleared, the index is not frozen.
**This version replaces the one of commit `192f9e66` (two arms, V2 and V2A, that had to clear every bar at once). The founder changed the rule on 2026-12-29, before any V2 run.** The signed master plan and pre-registration were not edited.

## 1. The founder's decision, word for word
> C. FOUNDER DECISION (before V2 runs; no bar loosened): PER-CHANGE ADOPTION. The all-or-nothing gate is replaced by: adopt only the changes that pass, measured cumulatively in a fixed, pre-registered order; rows no change reaches stay as they are, with no claim.
> - R24 first, as before (exit 3 on any mismatch).
> - Start from the served v20.1 index. Candidate changes, in this fixed order: (1) the 26 sibling texts (EFD, VAT-threshold, GN 487A list), by key; (2) the 12 target texts, by target row id; (3) the 13 new facts, by key; (4) the approved alias lines, by target row id.
> - Add each candidate to the CUMULATIVE index and keep it only if ALL hold on the cumulative index: (b) zero rank-1 changes, zero previously shown correct facts lost, zero guards broken, on every control (the 370 gate rows, the probes, all 109 guards), compared with the served v20.1 baseline; (e) every anchor names one fact; and its own keep-criterion: a sibling or target text or alias keeps only if it raises at least one target row's expected fact (rank improves; a row that reaches top 4 AND shown counts as reached); a new fact keeps only if it passes (c) and (d) AND its fact reaches top 4 AND is shown on at least one of the gate rows it was written for. Otherwise it is rejected and the index stays as before that step.
> - Report per step: kept/rejected and why; per target row: rank and shown in the final index; the final index's full bars (a) reported per row, (b) (c) (d) (e) (f).
> - The final cumulative index is the v21 index; freeze it only if (b) and (e) hold on it as a whole (they must, by construction; check anyway).
> - Record the top 10 for every row.
> - Known consequence, recorded now: a change that is an improvement but moves any control row's rank-1 (e.g. vat_output_tax_meaning on eval_008) is rejected; that is accepted.

**What this replaces.** The C3 plan froze an index only if one arm cleared all of (a) to (e) at once. Now (b) and (e) decide every step and the freeze; (c) and (d) decide each new fact when it is added; (a), 14 of 14 targets, is reported per row and is no longer a condition of the freeze. The numbers inside each bar did not change.

## 2. How the decision is carried out
Readings I had to choose, all fixed before the run:
1. **"26 siblings" is 17 sibling texts and 9 reworded new facts.** The 9 facts are not in today's index, so there is nothing to reword at stage 1. Each enters once, at stage 3, with its approved V2 text. The other 4 new facts enter with the text approved on 2026-12-28. All 38 approved texts are tried, in 54 steps.
2. **"Raises" is measured against the index just before the step.** It means a better rank, or newly in the top 4 AND shown. (b) is always measured against today's index.
3. **An alias line is tried only while at least one target row of its fact is still not reached.** That is the standing limit on aliases. Otherwise the step reads "not needed".
4. **A step may push another target down.** The decision does not make that a reason to reject. Every step lists such rows (`targets_fell`), and so does the final table.
5. **A new fact kept early may later fall on (c) or (d).** The final (c) and (d) show it; the decision does not remove a kept fact.
6. A shown fact that is lost on a control row but was never recorded as the correct one does not reject. It is listed to be read, as before.
7. Facts are compared by key, so a reworded fact is still the same fact. On unchanged texts the count equals the first script's (tested).
8. The salon text sits on two rows. Both change at that step, and row 381 keeps its own vector.

R24 stop: 400/400, 220/220, 159/159, 10/10, else exit 3. Without a recorded verdict on every text: exit 4, nothing encoded.
Verdicts: `docs/decisions/2026-12-29_v21_v2_verdicts.md`.

## 3. The order (54 steps, tested against the script)
1. (1) text `depreciation_efd_and_exploration_100_percent`
2. (1) text `efd_not_every_business`
3. (1) text `efd_threshold_tzs_11m`
4. (1) text `gn487a_prohibited_activity_1`
5. (1) text `gn487a_prohibited_activity_10`
6. (1) text `gn487a_prohibited_activity_11`
7. (1) text `gn487a_prohibited_activity_12`
8. (1) text `gn487a_prohibited_activity_13`
9. (1) text `gn487a_prohibited_activity_14`
10. (1) text `gn487a_prohibited_activity_15`
11. (1) text `gn487a_prohibited_activity_4`
12. (1) text `gn487a_prohibited_activity_5`
13. (1) text `gn487a_prohibited_activity_6`
14. (1) text `gn487a_prohibited_activity_7`
15. (1) text `gn487a_prohibited_activity_8`
16. (1) text `gn487a_prohibited_activity_9`
17. (1) text `vat_required_from_first_day_of_month`
18. (2) text `vat_registration_threshold_six_months`
19. (2) text `vat_refund_when`
20. (2) text `efd_device_failure_steps`
21. (2) text `efd_customer_must_demand_receipt`
22. (2) text `efd_approved_supplier_verification`
23. (2) text `tin_apply_duty_scope`
24. (2) text `nssf_penalty`
25. (2) text `gn487a_msaidizi_definition`
26. (2) text `gn487a_prohibited_activity_2`
27. (2) text `gn487a_visa_revocation`
28. (2) text `gn487a_penalty_noncitizen`
29. (2) text `tra_vat_registration_online`
30. (3) new fact `brela_search_name_before_registering`
31. (3) new fact `brela_what_is_brela`
32. (3) new fact `efd_how_tra_finds_non_issuers`
33. (3) new fact `efd_transmits_to_tra_automatically`
34. (3) new fact `gn487a_wholesale_retail_meaning`
35. (3) new fact `gn605a_underpayment_legal_consequences`
36. (3) new fact `gn605a_underpayment_what_to_do`
37. (3) new fact `nssf_director_liability_unpaid_contributions`
38. (3) new fact `nssf_employer_registration_documents`
39. (3) new fact `vat_output_tax_meaning`
40. (3) new fact `vat_rolling_twelve_months_meaning`
41. (3) new fact `vat_unregistered_cannot_charge_vat`
42. (3) new fact `vat_withholding_none_when_no_vat_charged`
43. (4) alias `vat_registration_threshold_six_months`
44. (4) alias `vat_refund_when`
45. (4) alias `efd_device_failure_steps`
46. (4) alias `efd_customer_must_demand_receipt`
47. (4) alias `efd_approved_supplier_verification`
48. (4) alias `tin_apply_duty_scope`
49. (4) alias `nssf_penalty`
50. (4) alias `gn487a_msaidizi_definition`
51. (4) alias `gn487a_prohibited_activity_2`
52. (4) alias `gn487a_visa_revocation`
53. (4) alias `gn487a_penalty_noncitizen`
54. (4) alias `tra_vat_registration_online`

## 4. What comes out
One JSON (steps with reasons, final bars, top 10 of every question today and in the final index, hashes) and one vector file of the final index. The vectors are saved so the freeze needs no second run. `freeze_allowed` is true only when (b) and (e) hold on the final index.
The freeze itself is a separate commit in this repository, after the two files are read. Until then T3 and T4 treat every row or item that shows a fact in `docs/v21_v2_waiting_fact_keys.json` as WAITING.

## 5. Expected, stated before the run
- **Few sibling texts will be kept.** Each must raise a target on its own, and one sibling out of fifteen rarely does. At most a handful of the 17.
- **Target texts:** some kept. The risk is on facts that are rank 1 on a control row today. The 38 drafted facts together hold rank 1 on 27 control rows: 019, 026, 051, 053, 063, 064, 066, 137, 139, 140, 150, 158, 168, 196, 208, 223, 253, 268, 330, 347, 352, 353, 354, 355, 366, 370, 380.
- **New facts:** the four with an unchanged text took no control row's rank 1 in the first run and reached their own gate rows, so I expect them to be kept: `brela_search_name_before_registering`, `gn605a_underpayment_legal_consequences`, `nssf_director_liability_unpaid_contributions`, `vat_rolling_twelve_months_meaning`. The nine that took rank 1 depend on their new wording. `vat_output_tax_meaning` is expected to be rejected on eval_008.
- **Aliases:** they reached 5 more targets in the first run, with 14 more rank-1 changes, so some are kept and some are not.
- The final (a) stays well below 14 of 14. **Rows not reached get no claim.** Row 164 is a training defect as well (`docs/v21_training_defects.json`).
