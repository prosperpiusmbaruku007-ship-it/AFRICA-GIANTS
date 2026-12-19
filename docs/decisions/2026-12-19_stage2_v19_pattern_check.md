# 2026-12-19: four-pattern check on NON-SEALED stage-2 data, v19 against v18 (feeds the v20 plan; no fix)

Harness `eval/controls/stage2_diagnosis_2026_12_19/s19_patterns.py` (tests `tests/test_s19_patterns.py`, every detector planted); output `s19_patterns_out.json` (counts and ids only, no row text). Suites: valid split (frame level), holdout v1/v2, conversation v1 (+ the 9 turns of conversation v2 that are not in v1: the two files overlap on 321 conversations and were not counted twice), gate400 and its judge-wrong subset (112 v19, 130 v18). The sealed set is not used.

## Result (v19 / v18; "both" = the same ids in both)
| pattern | suite | v19 | v18 | both | denominator (v19) |
|---|---|---|---|---|---|
| (a) number words, frame slot missing the stated value | holdout v1 | 2 | 2 | 2 | 3 turns with number words |
| | holdout v2 | 2 | 2 | 2 | 5 |
| | valid split (gold vs predicted slots) | **0** | **2** | 0 | 141 rows |
| | conversations / gate (validator drop) | 0 | 1 | 0 | 43 / 22 turns |
| (b) ask for a value the user already stated | holdout v1 | 1 | 1 | 1 | 1 ask turn |
| | gate400 | 2 | 2 | 2 | 21 ask turns |
| | judge400 wrong subset | 2 | 2 | 2 | 5 |
| | conversation v1 / holdout v2 | 0 / 0 | 0 / 0 | | 81 / 2 |
| (b') confirm-the-meaning ask on a stated amount (separate, design-intended) | holdout v2 | 2 | 2 | 2 | |
| | conversation v1 | 1 | 1 | 1 | |
| (c) worked-example base echoed | every suite | **0** | **0** | | |
| (d) fidia: WCF question answered with termination facts, the reverse, or a wrong authority, in replies | every suite | 0 | 0 | | 16 conversation + 17 gate questions in scope |
| (d) fidia: WCF / termination question, **predicted topic wrong** (valid split, frame level) | valid split | **7** | **2** | 2 | |

## What the numbers say, and their limits
- **Every pattern is rare in these suites and none is new in v19 except one.** Counts are small because the suites are small and the detectors are narrow (a lower bound, R21). The one that grew is **(d) at frame level: 5 of the 7 are workers' compensation occupational-disease questions (gold topic `wcf`) predicted as `osha`** (ids q17_17230, q17_17231, q17_17234, q17_17235, q17_17237; **all 5 are new in v19**); the other 2 are "kiinua mgongo" severance questions (q18_12098 predicted `other`, q18_12150 predicted `paye`), which are the only 2 v18 had. That is the WCF/OSHA authority confusion at the understanding step, and it is the only regression the check found.
- **(a)** improved on the valid split (0 vs 2). The 2 holdout hits in each version are frame-slot misses where the existing engine path still recovered the value (a reply used it): they are a frame defect, not proof the value never reached an answer. "laki 4 na nusu" and compound "laki tisa na elfu 20" are read by the detector (planted).
- **(b)** 3 distinct rows across suites (`eval_281`, `eval_326`, holdout `C03/0`; the judge-subset hits are the same two gate rows), all also present in v18: `eval_281` (a stated 920,000 asked again) is a clear loop; `eval_326` (one amount for two employees) is borderline. A first pass flagged 16 conversation rows that were all LEGITIMATE (a stated total payroll; the ask is for the per-person salary and the suite expects CLARIFY); those are excluded by design, as are per-trip / per-week rates and several-amount messages.
- **(c)** zero after tightening: the first-pass hits were a derived result (PAYE 78,000 on a user's own 800,000; 4.0% of 20,000,000 = 800,000) and a labelled "kwa mfano" string in the fixed not-understood reply (which does show 800,000: a deliberate example, not an echo).
- **(d) in replies** none: the suites hold 16 + 17 questions in scope and no reply mixes the two compensation regimes by these markers.
- **Not covered, and why this is not a clean bill:** conversation suites store no frame slots, so (a) there is only the validator-drop and not-understood signal; the detectors read markers, not meaning; the suites hold few such questions (3 + 5 holdout turns with number words). Absence here is a statement about these suites, not about users.
- **R39 note for the next author:** the first version of one pattern was written through a non-raw string and compiled to a literal backspace (matched nothing, looked right in the source). A test now fails on any compiled pattern holding a control character.
