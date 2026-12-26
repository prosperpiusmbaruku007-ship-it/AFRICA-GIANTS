# Abstain-label audit (v21 phase 0d), 2026-12-26. No training, no GPU, no model. Non-sealed only.

## 1. Founder spot-sample verdicts (2026-12-25, founder + advisor), recorded
All 22 ANSWER items OK. ABSTAIN items: `dev21_075` OK, `dev21_021` OK. **BAD-LABEL (the shown fact DOES answer): `dev21_041`, `dev21_058`, `dev21_011`, `dev21_073`, `dev21_175`.** Ambiguous, drop: `dev21_091`. 5 clear + 1 ambiguous of 8 abstain items is above the ">2 wrong in 30" rule: **the DEV set is NOT usable as built.** Recorded in `docs/review/dev_v21_spot_sample.md` (a test pins the five ids). `DROP_ITEMS` in the eval cell still lists only `dev21_041`; the cell stays blocked (`SPOT_SAMPLE_DONE = False`).

## 2. Decisions recorded
1. **THE PILOT IS ON HOLD** (arm A reuses v20's abstain wordings). Not run, samples not approved (`docs/review/pilot_samples_for_review.md` carries the hold banner).
2. **Audit first**: `eval/controls/v21_phase0/abstain_label_audit.py` (outputs `abstain_label_audit_out.json`, `abstain_label_audit_rows_out.json`), review sheet `docs/review/abstain_label_audit_sample.md`. Nothing in `datasets/` was changed (the valid file is untouched).

## 3. The flag rules (a row is flagged when any fires) and their calibration
(i) a shown fact's leading question (text to the first `?`, within 220 chars) is near the row's question: word-set Jaccard >= 0.5 **or** char-3-gram Jaccard >= 0.55 (both scores recorded per row); (ii) the row's question appears elsewhere as an ANSWER wording (authored files, any v19/v20 answer row) whose expected key is among the shown facts; (iii) the authored item's declared key (or the row's `source` key) exists in the v20.1 index and its text IS shown. A shown fact maps to a key by exact normalised match to the 381 index texts; rows with a fact that maps to nothing (stale text) are counted.
**Calibration on the founder's verdicts (thresholds set before, never tuned): recall on the 5 BAD-LABEL items 3 of 5 (`dev21_058` iii; `dev21_011` i+iii; `dev21_175` iii); NOT caught: `dev21_041`, `dev21_073` (no leading question, declared key not shown); false flags on the 2 OK items 0 of 2; `dev21_091` (ambiguous) not flagged.** So the counts below are a LOWER BOUND on defective rows (recall about 3/5 on this tiny set). A supplementary content-word-cover score (not a flag rule) was recorded: the 5 bad items 0.5-0.8, the 2 OK items 0.22 and 0.33.
**Rule (iii) is partly a jurisdiction artefact**: Zanzibar / Unguja / Pemba questions deliberately abstain on a mainland fact (H08 / AN13). The counts are therefore given with and without a Zanzibar cue in the question.

## 4. Counts (abstain rows flagged / all abstain rows)
| set | abstain rows | flagged | share | reasons i / ii / iii | with Zanzibar cue | flagged WITHOUT a Zanzibar cue | rows with an unmapped (stale) fact |
|---|---|---|---|---|---|---|---|
| **v20 train** | 464 | **38** | 8.2% | 6 / 14 / 37 | 15 | **23** | 81 |
| v19 train | 654 | 39 | 6.0% | 0 / 1 / 39 | 20 | 19 | 231 |
| v20 valid (= v19 valid, byte-identical; counts only, file unchanged) | 586 | 45 | 7.7% | 0 / 0 / 45 | 34 | 11 | 348 |
| **DEV abstain, 1-fact prompt of each item** | 53 | **28** | **52.8%** | 7 / 0 / 27 | 1 | 27 | 0 |
| DEV abstain, items flagged in at least one of 3 shapes | 53 items | 38 | 71.7% | | | | |

(Reasons per row can overlap, so they do not sum to the flagged count. v19 and v20 valid are the same abstain rows; the valid unmapped counts are high because many valid facts are older texts, so rules (ii)/(iii) under-detect there.)

**v20 train, flagged rows by rule_id** (of all abstain rows in that rule): SC07 15 of 20, H04 7 of 17, AN03 7 of 14, AN11 5 of 17, **H10 3 of 110, H11 1 of 114, H12 0 of 88, H09 0 of 50, H01 0 of 34**. By authored item rule (w6): SZ 15 of 20, B0 3 of 6, R 1 of 171, **B 0 of 49**, A 0 of 55, M 0 of 27, FD 0 of 2. **By fact count: 1-fact 19 of 392, 2-fact 19 of 72, 3-fact none exist.** By topic (flagged): employment_terms 8, tax_administration 6, vat 6, nssf 3, company_registration 3, income_tax 2, withholding_tax 2, and one each in 8 more.
**v19 train by rule_id**: H08 20 of 348, H04 7, AN03 7, AN11 5, AN13 0 of 47, H09 0 of 177; by fact count 1-fact 20, 2-fact 19.
**DEV, 1-fact prompts, by authored rule**: **B 19 of 25**, FD 6 of 9, BD 2 of 6, T 1 of 11, B0 0 of 2; by topic wcf 7, employment_terms 6, company_registration 3, vat 3, sdl 3, nssf 3, others 1 each.

## 5. What it says about the hypothesis (two halves, and they differ)
- **DEV half: CONFIRMED and large.** About half of the DEV abstain items (28 of 53 on the 1-fact prompt; 38 of 53 in some shape) show a fact that answers, mostly by rule (iii); the founder's 5-of-8 spot-sample agrees. The DEV builder took the TOP-RANKED production rows for B / BD / FD / T items without the "does not answer" check, so the shown rows are the ones most likely to answer. **The DEV set needs rebuilding, not patching.**
- **TRAINING half: NOT supported at the same scale.** In v20 train only 38 of 464 abstain rows (8.2%) are flagged, and the big families built by distractor mining (H10 / H11 / H12 / H09 / H01: 312 of the 464 rows) are almost clean (4 flagged), because their shown facts were chosen from the mining result's non-answering rows. Authored B rows in train: 0 of 49 flagged vs 19 of 25 in DEV. The flagged train rows sit in SC07 (15 of 20), H04, AN03, AN11. **This is a lower bound (recall about 3/5 on the DEV calibration; stale-text rows are mapped less well), so "v20 was not trained to abstain while shown the answer" is NOT proved; it is only not seen at scale by these three rules.** The review sheet (40 rows) is the check on the rules' precision and on what they miss.
- **The one-fact pattern survives excluding flagged rows**: v20 train abstain share by fact count, all rows 1-fact 0.359 / 2-fact 0.068 / 3-fact 0.000; **excluding the 38 flagged rows 0.348 / 0.051 / 0.000**. v19 0.244 / 0.155 / 0.100, excluding flagged (39) 0.225 / 0.149 / 0.100. The one-fact excess is not explained by the flagged rows.
- **Overlap with the 133 valid flips**: flagged v20-train rows whose key is the source key of a flipped valid row 2 of 38 (v19: 4 of 39); flagged train questions near a flipped valid question (word-Jaccard >= 0.5) 0. The flags and the flips do not overlap in any useful way.

## 6. What the founder has to do
Read `docs/review/abstain_label_audit_sample.md` (40 rows: 30 flagged + 10 unflagged controls, shuffled, 4 batches of 10, the flag reasons in the answer key at the end) and reply per row OK-ABSTAIN / BAD-LABEL / AMBIGUOUS. That gives the precision of the flags, the rate of defective labels among UNFLAGGED rows (the miss rate), and settles whether v20's training abstain rows share the DEV defect. Until then: pilot on hold, DEV set not to be used, no run.
