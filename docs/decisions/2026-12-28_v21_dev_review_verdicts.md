# v21 DEV set: the founder's review verdicts (with the advisor), 2026-12-28

**Status: verdicts recorded; the set is still a DRAFT and NOT frozen.** Read at commit `1b38052d`. Record by DEV id: `eval/dev_v21_full/verdicts.json`. Each verdict is pinned to the sha256 of what was read, so an item that changes later loses its verdict and goes back to be read.

## Verdicts
- **171 items:** 169 OK, 2 BAD.
  - `dv21f_a015` BAD: the near-miss fact said the amount is not stated. Question kept; near-miss changed from `wcf_funeral_grant` to `wcf_medical_aid_two_years`. Now `dv21f_a015r1`.
  - `dv21f_s053` BAD: the law names three withholding agents. Narrowed to who appoints a private company as an agent (one complete answer: Kamishna Mkuu). Now `dv21f_s053r1`.
  - Text only: the "why" line of `a034`, `a063`, `a097`; `s037` expects "mwajiri; mwezi wa kwanza".
- **30 pairs:** 22 TOO CLOSE and 8 INDEPENDENT (`v047 v023 h025 v050 v055 m026 v021 h007`). `p031` and `p035` were also ruled TOO CLOSE, through the first part they share with their twins: 24 items.

## Rule recorded
**A DEV item is TOO CLOSE if it contains a whole earlier question (3+ words, normalised) or equals one plus only a name, a filler or a tag; small talk is otherwise independent.** Enforced in `eval/dev_v21_full/closeness.py`: the build refuses an item that breaks it.

### How "a whole earlier question" is read (an interpretation: the founder may overrule it)
- An earlier message with an asking word always blocks. One without ("NSSF mwisho wa kulipa") blocks when it makes up 40% or more of the DEV message.
- An earlier message with no asking word and under 40% is only a topic name or a figure that someone once typed alone ("kima cha chini", "kodi ya mapato", "1 200 000"). It is reported as TOPIC and does not block.
- Every user message of a conversation item is checked, not only the last.
- `v021`, `v023` and `v047` contain earlier words, but the founder ruled them INDEPENDENT with those words on the page, so the rulings stand. `v055` was rewritten: its earlier question was in a history turn that the page did not show beside a matching row.

## Results
| | |
|---|---|
| Items with a blocking hit before the rewrites | 36: 9 already ruled TOO CLOSE, 4 ruled INDEPENDENT (3 kept, `v055` rewritten), 23 more |
| Items rewritten in this pass | 50: 24 TOO CLOSE, 2 BAD, 24 from containment (the 23 and `v055`) |
| Blocking hits now, outside the 3 rulings | 0 |
| Independence, 730 items: median / p90 / p99 / max | 0.378 / 0.536 / 0.665 / 0.782 (was 0.393 / 0.564 / 0.770 / 0.882) |
| Items at 0.7 or above | 4 (was 18), all ruled INDEPENDENT |

Old and new ids and wordings: `eval/dev_v21_full/replaced_items.json`.

## Same-fact neighbours
Every ANSWER, PARTIAL and TWIN item was compared with the train and valid questions of v17-v20 written from **its own fact**. 334 items were scored: 95 are at 0.45 or above, 10 have no train/valid question on their fact. The 95 are the last section of the review sheet. A two-part question is also scored part by part, because scored whole its second part hides a copied first part.

**Limit:** the character score is a lower bound. One rewrite in this pass described the same situation as a training row and was found only by reading; it was changed.
