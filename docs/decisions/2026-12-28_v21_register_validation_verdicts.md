# v21 register detector: founder verdicts on the 40-row sheet, the fix, and the floor MARGIN (2026-12-28)

**Status: DECIDED (the founder, with the advisor).** Track T3 step 1. The signed master plan and pre-registration are not edited; this document says how their register floors are MEASURED.

## Verdicts (sheet: `docs/review/v21_register_validation.md`)

| Detector said | Correct | Wrong |
|---|---|---|
| real-user (20) | 18 | #8 and #22: the typo signal fired on correct words |
| formal (20) | 17 | #25: the typo `masidizi` was missed. #13 and #19 (casual lowercase, no punctuation) are ACCEPTABLE misses |

## Decision (a): the typo signal, fixed test-first

| Row | Token that fired or was missed | Cause | Fix |
|---|---|---|---|
| #8 | `inaongeza` fired | one letter from the commoner passive `inaongezwa` | known-word list |
| #22 | `inatoza` fired | one letter from the commoner passive `inatozwa` | verb-morphology rule |
| #25 | `masidizi` missed | the swapped letters are the 2nd and 3rd; edits that early were taken for a prefix change | a swap of two adjacent letters is now a slip anywhere in the word |

- Verb-morphology rule (`is_verb_form`): a token that parses as subject + tense + object + a verb stem the corpus holds, with an ordinary ending, is not a typo.
- Known-word list (`scripts/qwen17/register_known_words.json`): correct words chosen by reading the distinct tokens the signal fired on. **It was read by Claude Code, not by the founder.**
- Regression tests for #8, #22, #25, and pins that #13 and #19 stay formal: `tests/test_v21_register_detector.py`.
- Limit: both clearing rules were built from the tokens of this same corpus. They say nothing about words in rows not yet written, and the detector's precision has NOT been re-measured on a fresh sample. The 1-in-10 figure below is the measurement BEFORE the fix.

## Re-measure, the 16,019 unique v17-v20 train rows

| Rows | real-user before | real-user after | left real-user | became real-user |
|---|---|---|---|---|
| answer 7,052 | 2,126 (30.1%) | **1,888 (26.8%)** | 323 | 85 |
| understand 8,967 | 4,274 (47.7%) | **4,238 (47.3%)** | 116 | 80 |

Artifact: `eval/controls/v21_phase1/register_measure_out.json`. The lexicon is unchanged. A re-measure no longer redraws a sheet that holds verdicts.

## Decision (b): every register floor is met with a 4-point MARGIN (a v21 BUILD GATE)

About 1 in 10 detected real-user calls was false, so a share measured by the detector overstates the true share. The founder's floors do not change; the margin is how the build measures them.

| Rows | Founder's floor | The build must measure at least |
|---|---|---|
| answer and abstain | 35% | **39%** |
| understand | 50% | **54%** |
| safety hard negatives | 60% | **64%** |

A build below any measured figure REFUSES. A floor is reached by adding rows, never by removing formal ones (P2).

## Later the same day: the known-word list was read again, 6 words taken out (137 -> 131), and the re-check drawn

`hapuui`, `inaipa`, `kuidhuru`, `kutua`, `niumie` and `usaili` look like Swahili words, but every question that holds one meant another word (hapumui, inalipa, kujidhuru, kuua, nitumie, usajili). They count as typos now. Re-measured: answer **1,889** of 7,052 (26.8%), understand **4,241** of 8,967 (47.3%); these replace the counts in the table above, and the percentages do not move.
The sheet now holds rows 41-80 (fresh) and the 131-word list, unread. **The shares stand only after the founder's verdicts on them.**
