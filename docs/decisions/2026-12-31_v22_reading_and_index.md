# v22: first reading result, index texts frozen, hard abstains built

**2026-12-31, the founder with the advisor.** Nothing trained, nothing deployed, no sealed file read.

## 1. Minimal pairs, batches 05 to 08: PASS
- **155 ok, 5 BAD of 160 = 96.9%** (bar 90%). By facts shown: 1 fact 42 of 44, 2 facts 79 of 80, 3 facts 34 of 36.
- First read by the advisor (`docs/review/v22_reads/advisor_05-08.md`); **signed by the founder** on each sheet.
- BAD: 05#18, 06#33, 07#7, 07#10, 08#36. They are **dropped**, not rewritten, and stay BAD in the number. 155 rows are usable.
- Batches 9 to 17 are pre-approved for the pairs half. The hard-abstain half waits for its own read.

## 2. Rule for pair batches 9 to 17
In 05 to 08 the unanswered half (B) asked for a fee, a deadline or a form more often than the answered half (A). A model can learn that shortcut and refuse real fee and deadline questions.

| asks for | A, advisor | B, advisor | A, by the script | B, by the script |
|---|---|---|---|---|
| fee or amount | 17 | 27 | 14 | 24 |
| deadline or days | 24 | 38 | 23 | 36 |
| form | 1 | 5 | 1 | 5 |

From batch 9 the builder stops a batch when B's share is more than **5 points** over A's, for any of the three, or when who / what / when / where are not spread evenly (counts within 2 of each other). The script finds asks by words, so its counts are close estimates. Shares are reported per batch (`scripts/qwen17/v22_pair_shares.py`).

## 3. The v22 index: texts frozen
`scripts/v22_index_frozen.json`: the v21 index with five new texts, **text sha256 `01da8cec35fae23b003aa8e851625d622183e4ff2b9d0048e7f5f312bc38e787`**.

| fact | founder's verdict |
|---|---|
| `vat_standard_rate`, `efd_device_failure_steps` | approved as drafted |
| `vat_reduced_rates` | approved; the 5% / 10% sentence stays |
| `risk_assessment_frequency` | approved with "si lazima kwa kila sehemu ya kazi". "Mali au mazingira" **is** the Act's wording: s.60, "serious damage to property or environment" |
| `OSHA_safety_officer_threshold` | approved as drafted. The advisor read the 2003 Act as gazetted (TanzLII scan): s.11(1) has the same "more than twenty" / "exceeds four". This session could not open the scan. The factory ratio, **one per fifty or part of fifty**, is confirmed in s.11(4)(b) of the TanzLII text of 31 December 2023. The official 2023 print is still not compared; if it settles the number, the text changes then |

**Not done: the vectors.** Four facts need a new one (`vat_reduced_rates` is searched by a separate English passage that is never shown, so it keeps its vector). Whether search still finds these four facts as well as before is **not measured**. It needs one CPU cell run by the founder. A text that makes search worse comes back to the founder.

## 4. The 248 training rows that show a changed fact
| group | rows | sheets |
|---|---|---|
| (a) the reply stated a changed claim, so it was rewritten | 29 | `reread_01.md` |
| (b) the reply stays, confirm it with the new text | 219 (169 answers, 50 abstains) | `reread_02.md` to `reread_07.md` |

Group (a): one OSHA threshold 17, manual receipts with no condition 6, the English-only text 5, the 16% sentence 1. **No reply gave 16% as already in force, and none held a dropped sentence.** Two old replies about the safety committee did not answer the question; their rewrites do. The sheets have their own names so they cannot be mixed up with pair batches 09 to 17. Order: the advisor, then the founder signs. They are not part of the 90% number.

## 5. Hard abstains, batches 01 to 04
- **Ranking file:** sha256 `791184dbe8634d11e379aaef6acc482df0f1c0df8b19092535b2260066bd0298`, matches. The founder's lines:
  - `RELAY | RANK | agreement with the recorded search: {"checked": 25, "keys": 25, "scores": 25}`
  - `RELAY | RANK | questions 1524, answered questions 6956, file v22_question_ranks.json, sha256 791184db...`
- **Why 1,524 and not 1,564:** 1,804 abstain rows, less 240 that already show a same-topic fact, is 1,564. Of those, 40 show one of the five changed facts and are left out.
- **Each batch:** 40 rows, 11 / 20 / 9 with 1 / 2 / 3 facts, 19 of 40 real-user wording. No row shows a changed fact. No picked fact is used more than 6 times.
- **One more rule was added.** With the approved rules, the assistant read the 160 picks and found 11 that clearly answered the question in passing ("kiwango cha SDL" got a worked example that says 3.5%). The picker now also refuses a fact that states the same figure as a fact answering a close question. All 11 are gone.
- **Refused above the 160 picks:** 415 same-topic facts.

| reason | facts refused | rows affected |
|---|---|---|
| **answers a nearby answered question** | **199** | **96 of 160** |
| states the same figure (new) | 92 | 59 |
| the older word rule | 109 | 58 |
| under review | 15 | 11 |

- The assistant did not re-read all 160 after the change, only the 65 that changed. A few doubtful rows were left in on purpose, so the advisor's number measures the picker.

## Next
1. Advisor reads batches 01 to 04, then `reread_01.md` to `reread_07.md`. The founder signs.
2. This session prepares the CPU cell for the four vectors, and pair batches 09 to 17 under the new rule.
