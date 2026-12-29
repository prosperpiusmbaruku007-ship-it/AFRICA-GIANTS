# v21 DEV set: the founder's second round of verdicts (with the advisor), 2026-12-29

**Status: verdicts recorded; the set is still a DRAFT and NOT frozen.** Read at commit `9ffc5d2b`. Record by DEV id: `eval/dev_v21_full/verdicts.json`. Round 1: `2026-12-28_v21_dev_review_verdicts.md`.

## Verdicts
- **Changed items, all OK (9):** a015r1, p011r1, p024r1, p027r1, p031r1, p035r1, s053r1, c018r1, s037.
- **Pairs TOO CLOSE (10, and p029 with its twin):** s131, s084, f007 (only the head-count changed), f046, s114, s145 (same as DEV r3 dev21_070), e032, h008 (training phrase plus filler and tag), t029, m030.
- **Pairs INDEPENDENT (13):** v055r1, h023, c033, a019, c035, w015, v025, v017, o008, f035, f050, c029, v056.
- **Same-fact neighbours (95):** 63 TOO CLOSE, 32 INDEPENDENT. p023, p012, t022 and t019 were rewritten with their partners.

## Rule recorded
**TOO CLOSE** = the same ask about the same subject in the same structure as an earlier question (key phrase or word order mirrored), or the same specific situation (same occupation, place, or a number giving the same answer).
**INDEPENDENT** = a different ask (compute vs lookup, another part), or a materially different situation.
**A bare topic name** (no verb or question word, up to 4 words) is NOT an earlier question, for containment or closeness.
**Why:** training already holds 6 or more wordings of most facts, so the plain lookup is already in it, and the one-fact over-abstention bar (M1) would read better than it is.

This replaces the 40% share test of round 1. The verb test in `closeness.py` is a rough one that errs strict: a noun taken for a verb makes a message count as an earlier question. Bare topic names are also left out of the same-fact neighbours. They stay in the independence score, which only orders pairs for a person to read.

## What was done
| | |
|---|---|
| Rewritten on the founder's verdicts | 72 |
| Self-applied to the 75 items at 0.35 to 0.45 | 60 TOO CLOSE (rewritten), 15 INDEPENDENT (kept) |
| Rewritten on the containment check | 1 (`c010`) |
| **Rewritten in total** | **133** |

- Kept in every rewrite: the fact, the label, the expected value and the missing part. The facts added in the 2-fact and 3-fact shapes are drawn by item id, so a new id gets a new draw; every draw passes the different-topic check.
- One rewritten item (`s084r1`) landed at 0.35 to 0.45 and has its own decision, so the sheet's section "Self-applied, 0.35-0.45" holds 76, with a fixed random draw of 20 for the advisor.
- The build refuses an item at 0.35 to 0.45 that has no recorded decision.
- A same-fact verdict stays valid only while the question is unchanged and every neighbour at 0.45 or above was on the page when it was given.

## Results
| | 9ffc5d2b | now |
|---|---|---|
| Same-fact items at 0.45 or above | 95 (92 under the new bare-topic rule) | 29 |
| Same-fact median (334 items) | 0.359 | 0.258 |
| Independence, 730 items: median / p90 / p99 / max | 0.378 / 0.536 / 0.665 / 0.782 | 0.335 / 0.511 / 0.661 / 0.782 |
| Containment, blocking | 0 outside the founder's rulings | 0 outside the founder's rulings (v021, v047); 37 bare topic names reported |

The score is a lower bound: it does not see the same situation told in other words. The self-applied decisions were made by the author of the items, so the advisor's 20 are the check on them.

## Still open
43 empty verdict fields (31 changed items, 10 pairs that moved into the top 30, 2 same-fact items with a neighbour not seen before) and T1's index freeze for the 26 WAITING items.
