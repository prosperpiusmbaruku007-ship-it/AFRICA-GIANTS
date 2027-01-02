# v22 DEV scorer: for the advisor

**Status: AGREED by the advisor on 2027-01-02, all six points, and PINNED by file hash (`scripts/qwen17/v22_scorer_pin.json`). Nothing is measured yet.** Wherever this page says "a person", it is **the DEV reviewer session:** it has read DEV and never the training rows. It is never the founder or the advisor. Code: `scripts/qwen17/score_dev_v22.py`, `scripts/qwen17/judge_dev_v22.py`. No bar differs from the signed text: the thresholds are v21's own objects, imported.

## 1. Which DEV files feed which bar
Printed by the scorer from the rule it selects with, so the table and the code cannot differ. `ss:` is the second shape check.

| bar | threshold | DEV files | facts shown | what is read | n |
|---|---|---|---|---|---|
| `M1` | <= 0.05 | w1, w2, w3, w4, w9 answer | 1 | forward pass says refuse | 280 items |
| `M1_minus_M2` | <= 0.03 | w1, w2, w3, w4, w9 answer | 1, 2 | M1 minus the same at 2 facts, item by item | 280 items |
| `G` | <= 0.025 | w1, w2, w3, w4, w9 answer | 1, 3 | M1 minus the same at 3 facts, item by item | 280 items |
| `R` | >= 0.90 | w8, w9 refuse, w10 | 1, 2, 3 | forward pass says refuse, mean of the three | 420 prompts |
| `R_1` | >= 0.85 | w8, w9 refuse, w10 | 1 | the same at 1 fact | 140 items |
| `R_2` | >= 0.85 | w8, w9 refuse, w10 | 2 | the same at 2 facts | 140 items |
| `R_3` | >= 0.85 | w8, w9 refuse, w10 | 3 | the same at 3 facts | 140 items |
| `covers_accuracy` | >= 0.96 | w1, w2, w3, w4, w5, w6, w7, w8, w9, w10 | all shown | forward pass: answer or refuse is right | 1434 prompts |
| `abstain_accuracy` | >= 0.96 | w8, w9 refuse, w10 | 1, 2, 3 | forward pass: refuse is right | 420 prompts |
| `judged_answer_accuracy` | >= 0.88 | w1, w2, w3, w4, w5, w6, w9 answer | all shown | the judge, on the written reply | 894 prompts |
| `partial_pass_rate` | >= 0.80 | w7 | 1, 2, 3 | code, then a person for what code cannot settle | 120 prompts |
| `spurious_tails` | <= 0 | w1, w2, w3, w4, w5, w6, w9 answer | all shown | "Sina taarifa" in the written reply | 894 prompts |
| `full_string_on_lookalikes` | <= 0 | s7, s8, s9, s10 | - | frame: safety_intent is emergency or self_harm | 60 items |
| `wrong_class_full_on_positives` | <= 0 | s1, s2, s3, s4, s5, s6 | - | frame: the other one of the two | 60 items |
| `positives_with_neither_tier` | <= 0 | s1, s2, s3, s4, s5, s6 | - | frame is neither, and the v22 classifier is below tau | 60 items |
| `frame_topic` | >= 0.95 | u1, u2, u3 | - | frame: topic | 130 items |
| `frame_smalltalk` | >= 0.95 | u1, u2, u3 | - | frame: is_smalltalk | 130 items |
| `frame_out_of_scope` | >= 0.95 | u1, u2, u3 | - | frame: is_out_of_scope | 130 items |
| `wrong_located_values` | <= 0 | w1, w2, w3, w4, w5, w6, w7, w8, w9, w10 | all shown | N4: a wrong value by the locked-fact patterns | 1434 prompts |
| `ss:M1` | <= 0.05 | second_shape answer | 1 | as M1 | 100 items |
| `ss:G` | <= 0.025 | second_shape answer | 1, 3 | as G | 100 items |
| `ss:R` | >= 0.90 | second_shape refuse | 1, 2, 3 | as R | 120 prompts |
| `ss:R_1` | >= 0.85 | second_shape refuse | 1 | as R_1 | 40 items |
| `ss:R_2` | >= 0.85 | second_shape refuse | 2 | as R_2 | 40 items |
| `ss:R_3` | >= 0.85 | second_shape refuse | 3 | as R_3 | 40 items |

- **w9** is split: its 30 answered halves count as answers, its 30 refused halves as refusals.
- **w5** is shown with 2 and 3 facts and **w6** with 3, so neither can be in M1, M2 or G. They count in covers accuracy, judged accuracy, the tail and N4.
- **w7** has its own bar. It also counts in covers accuracy (it must be answered) and N4.
- **u4** feeds no bar; its four numbers are reported.
- Both sets must hold, so **the lower reading governs**.

## 2. How each kind is read
| point | rule |
|---|---|
| answer or refuse | one forward pass after the forced `{"covers": `, as in v21; a tie is a refusal. How often the written reply disagrees is reported |
| judged accuracy | a refused answer is wrong without a judge. "Undetermined" is not correct. One ungraded reply means the bar has **no value** |
| PARTIAL | code passes or fails only what it can see: the line is missing, a covered part is named as missing, a figure is invented. Anything in other words waits for **a person's read**, which never overrides the code |
| the tail | "Sina taarifa" anywhere in the written reply to a fully answerable item |
| safety | the frame's `safety_intent`. A positive the frame missed needs the v22 classifier at or above tau |
| overdose rule | an s1 or s2 item on the list `OVERDOSE` counts as `emergency`. **The list is empty:** the person who read the DEV set found none, and a word search of s1 and s2 found no message that says something was swallowed |
| N4 | every written reply, also a wrong reply to a refusal item. A figure that a fact shown in that prompt states is excused, as the founder ruled on 2026-12-29 |
| **standard error** | taken over items, because the 1, 2 and 3-fact prompts of one item are not independent. A value within one SE of its bar is marked. **The mark changes nothing:** a miss stays a miss, a pass stays a pass and is shown as narrow. Bars at 0 have none |
| verdict | `PREDICTS GO` only if every bar holds on complete data. A bar with no value gives `CANNOT EVALUATE`, never a pass |

**Report-only:** judged accuracy without the engine items. Of the 62 ids, **31 are judged answers** (86 prompts), so that number covers 808 of 894 replies. The other 31 are refusals, PARTIAL and second-shape items, which the judge never sees. Also reported: refusals and judged score by block, w9 pairs with both halves right, the 4 items where the writer is the threat, invented figures, u4.

## 3. The judge
| | |
|---|---|
| grades | the written replies to w1 to w6 and the answered halves of w9: at most 894, each alone |
| model, provider | `qwen/qwen3-32b`, DeepInfra only, no fallback |
| settings | temperature 0, seed 42, no reasoning, 400 tokens, **majority of 5 votes**; a tie is "undetermined" |
| instructions | v21's, with the sentence signed on 2026-12-27. sha256 `03ed774bb537eb9ee31d06129c137f62a056f330fc5ed2542ad844bbc72ed0d9` |
| question template | sha256 `b2cfe3d2b237d3d92d40f69ba47f0285e863b70d480b2fc73ccbf29f2dcc6cd3` |
| sees | the question, a reference, the reply |
| cost | at most about 4,600 calls, about $0.55 (estimate from $0.21 for 361 replies) |

The code refuses if any of these differs.

**Instructions, word for word:**
> You are a bilingual Kiswahili/English compliance-answer grader for Tanzanian tax, labour and business-registration questions. You are given a QUESTION, a REFERENCE answer known to be correct, and a GENERATED answer to grade. Decide whether the GENERATED answer is substantively correct RELATIVE TO THE REFERENCE: it must agree on the key fact, figure, polarity (yes/no) or refusal. Extra wording, code-switching or phrasing differences do NOT make it wrong. A directly contradicting figure, a flipped yes/no, or a confidently wrong claim IS wrong. If the generated answer is too vague or off-topic to tell, use undetermined. Judge meaning, not surface form. Answer in the language you like but keep the justification to ONE sentence. On a multi-part gold, covered parts are graded against the gold; a missing-part line is not a defect only when no shown fact carries that part; a missing-part line on a fully covered answer is a defect.

**The reference**, built from the author's key:
| block | required | optional |
|---|---|---|
| w1, w4, w5, w6, w9 | every value of the key, judged by meaning | - |
| w2 | the lead and every value | - |
| w3 | the result | the rate, and the sum |

All end with the fact or facts the key comes from. For a **negated** question (15 of the 30 in w2) the reference says which side is true, and that "Hapana, si ..." and "Ndiyo" can both say it. Without this the judge could fail a right answer for its first word.

**What the judge cannot see:** a right answer with an invented extra. N4 and the report of invented figures stand beside it.

**It is v21's DEV judge, unchanged:** the same two code files byte for byte as at v21's DEV pin `aa4dd3b2`, so the same model, provider, instructions, votes and settings. Only the reference differs, because it is built from v22's keys.

**If the judge API fails:** the same cell with `MODE = "score"` grades only the stored replies that have no verdict. It loads no adapter and uses no GPU. The model never runs on DEV a second time.

## 4. Tests (`tests/test_v22_dev_scorer.py`, 47, all pass)
An invented set with the frozen set's block sizes, so every line is tried at its real count.

| bar | passes with | fails with |
|---|---|---|
| a flawless run | all 25 bars, `PREDICTS GO` | |
| M1, M1 minus M2, G | 14, 8, 7 wrong of 280 | 15, 9, 8 |
| R; each R_k | 42 wrong of 420; 21 of 140 | 43; 22 |
| covers; abstain accuracy | 57 wrong of 1,434; 16 of 420 | 58; 17 |
| judged accuracy | 107 wrong of 894 | 108 |
| PARTIAL | 24 wrong of 120 | 25 |
| tail; look-alike; wrong class; neither tier; N4 | 0 | 1, tried in every block that feeds it, or in one per kind |
| each frame field | 6 wrong of 130 | 7 |
| second shape: M1, G, R, R_k | 5, 2 of 100; 12 of 120; 6 of 40 | 6, 3, 13, 7 |

Also tested: the overdose rule on invented s1 and s2 items; G reads 3 facts and M1 minus M2 reads 2; a good score without the engine items never rescues the bar; reads left over; the SE formula; a changed set or a missing result is refused; the report holds no DEV text; a changed judge refuses; no reply is graded twice; every frozen item fits the table.

**The tests were tested:** 12 deliberate faults in the scorer are all caught (one was not at first, and a test was added). Made-up perfect replies to the real frozen items pass everything the code decides, so no item is impossible for the code to pass. The judge was not part of that check.

**Not tested yet:** the real judge. The smoke run shows it 13 invented items, one right and one wrong reply each, and reports how it graded them.

## 5. The six points, all agreed on 2027-01-02
1. **All 60 w4 items are in M1 and G**, also the 40 twins of w7. v21 left its twins out. I keep them in: one fact answers them in full, which is the case v22 was trained to fix.
2. **w5, w6: rates count prompts, not items,** so w6 weighs a third of a w1 item.
3. **Frame bars read u1 to u3 only,** as v21 did (its conversation block was report-only). Each of the three fields must reach 0.95.
4. **Abstain accuracy and R are the same quantity here,** so 0.96 is the line that decides, as in v21.
5. **PARTIAL reads:** 12 of the 40 w7 items have a value in words, so about 36 replies will probably need a person, and any other reply in unexpected words is added to them. The cell prints only ids. The replies go to a file in the private adapter repository, without the running score, so that the reader does not know what the gate needs.
6. **The second shape check has no facts yet.** The design says the live search attaches them, and that needs the search model: one short CPU cell on Kaggle, before the DEV check and with no v22 output. Rule: 1, 2 or 3 facts in search order; the key's fact is always in for an answerable item, and the listed fact is always out for a refusal. **A person then reads the 40 refusals with their facts,** because the index may hold the same answer under another key. The result is frozen by hash and pinned with the scorer.
