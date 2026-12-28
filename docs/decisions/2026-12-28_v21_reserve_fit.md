# v21 reserve fit: how many rows must be written NEW (2026-12-28)

**Status: MEASURED; ONE FOUNDER DECISION OPEN (how the near-duplicate rule applies to rows we already have).** Track T3, task 2. The signed master plan is not edited. This replaces the assumption-based estimate of its section B6 (NEW 3,767 / 4,757 / 5,571).
Code: `scripts/qwen17/v21_reserve_fit.py`. Output: `eval/controls/v21_phase1/v21_reserve_fit_out.json`. Counts only; no row was built, no sealed text read. All register counts use the detector whose 40-row re-check the founder has not read yet.

## Result

| Reading of the near-duplicate rule (B5) | Existing rows that fit | NEW rows to write | of the NEW rows, at least this many real-user |
|---|---|---|---|
| **A. Literal:** every drawn row compared with every other | 6,736 | **8,464** | 4,091 |
| **B. Three points relaxed** (kinds, history, d; below) | 7,291 | **7,909** | 3,932 |
| **C. B, and one question may appear at 1, 2 and 3 shown facts** | 8,823 | **6,377** | 2,997 |

**The plan's central estimate (4,757) was too low under every reading.** Why: it counted ROWS, and the pool repeats itself. 15,467 answer rows are 3,424 different usable questions; the rest are the same question with other shown facts, or refused by a gate.

## The decision

B5 was written for new and re-rendered rows. Read literally on existing rows it does four separate things:

| Point | Literal rule | Relaxed | Why it matters |
|---|---|---|---|
| **kinds** | a frame row and a writer row may not share a question | they may | different task and target; worth 62 rows |
| **history** | "na NSSF je?" may appear once in the whole dataset | once per different conversation | needed for conversation rows; worth 137 rows |
| **d** (answer side) | one fact shown alone may have ONE wording if the reply is the same | up to the design's 6 wordings | **the design asks for 6 wordings of every fact alone, so the literal rule contradicts B2, for NEW rows too** |
| **lineage** | one question is used once | once per shape (1 / 2 / 3 facts) | teaches that the number of shown facts does not decide the answer, but adds no new wording: C fills 1,532 more rows than B, and 980 of C's answer and abstain rows are the same question again at another shape |

**Recommendation: B now, and C only for the abstain rows.** B's three points are needed for the design to be buildable. C on answer rows buys 1,107 rows by repeating questions, which is close to padding (P2); on abstain rows the same question at three shapes is what the 20.0%-per-shape design is testing. The mixed option has not been measured on its own.

## Per family

| Family | Target | A filled | A NEW | A real-user NEW | B filled | B NEW | B real-user NEW | C filled | C NEW | C real-user NEW |
|---|---|---|---|---|---|---|---|---|---|---|
| ANSWER_1F | 2,608 | 427 | 2,181 | 791 | 1,440 | 1,168 | 522 | 1,455 | 1,153 | 507 |
| ANSWER_2F | 1,674 | 1,089 | 585 | 377 | 751 | 923 | 566 | 1,179 | 495 | 188 |
| ANSWER_3F | 838 | 407 | 431 | 261 | 226 | 612 | 296 | 672 | 166 | 0 |
| COMPUTE | 700 | 0 | 700 | 273 | 0 | 700 | 273 | 0 | 700 | 273 |
| YES_NO | 400 | 82 | 318 | 146 | 48 | 352 | 146 | 266 | 134 | 125 |
| MULTI_LIMB | 300 | 0 | 300 | 117 | 0 | 300 | 117 | 0 | 300 | 117 |
| PARTIAL | 260 | 0 | 260 | 102 | 0 | 260 | 102 | 0 | 260 | 102 |
| TWIN | 360 | 0 | 360 | 141 | 0 | 360 | 141 | 0 | 360 | 141 |
| TOPIC_FLOOR_IP | 76 | 0 | 76 | 30 | 0 | 76 | 30 | 0 | 76 | 30 |
| ABSTAIN_H08 | 350 | 270 | 80 | 80 | 266 | 84 | 84 | 350 | 0 | 0 |
| ABSTAIN_ADJACENT | 609 | 414 | 195 | 120 | 340 | 269 | 131 | 609 | 0 | 0 |
| ABSTAIN_SCOPE_TRAP | 330 | 18 | 312 | 129 | 18 | 312 | 129 | 54 | 276 | 129 |
| ABSTAIN_UNRELATED | 295 | 184 | 111 | 111 | 158 | 137 | 111 | 194 | 101 | 101 |
| ABSTAIN_GROUP | 120 | 2 | 118 | 45 | 2 | 118 | 45 | 2 | 118 | 45 |
| ABSTAIN_NO_ROW | 100 | 0 | 100 | 39 | 0 | 100 | 39 | 0 | 100 | 39 |
| U | 1,230 | 908 | 322 | 322 | 1,030 | 200 | 200 | 1,030 | 200 | 200 |
| RT | 800 | 325 | 475 | 236 | 330 | 470 | 232 | 330 | 470 | 232 |
| CV | 1,260 | 1,192 | 68 | 0 | 1,260 | 0 | 0 | 1,260 | 0 | 0 |
| SC | 630 | 252 | 378 | 170 | 256 | 374 | 167 | 256 | 374 | 167 |
| ABTN | 630 | 316 | 314 | 155 | 316 | 314 | 155 | 316 | 314 | 155 |
| SAFETY_POS | 700 | 700 | 0 | 0 | 700 | 0 | 0 | 700 | 0 | 0 |
| SAFETY_HARD_NEG | 930 | 150 | 780 | 446 | 150 | 780 | 446 | 150 | 780 | 446 |
| **Total** | 15,200 | 6,736 | 8,464 | 4,091 | 7,291 | 7,909 | 3,932 | 8,823 | 6,377 | 2,997 |

"Real-user NEW" is the shortfall against the 39 / 54 / 64 gate: the fewest NEW rows of the family that must be real-user. It is inside NEW, not on top of it.

## What the gates refused (first gate that refuses a row)

| | Answer | Abstain | Understand |
|---|---|---|---|
| rows | 15,467 | 3,373 | 8,967 |
| fail the standing audit as rendered | 3,322 | 0 | 0 |
| answering fact not in the current index | 916 | | |
| reply names a missing part (a PARTIAL row) | 459 | | |
| reply not supported by the current fact text | 421 | | |
| multi-part, held | 373 | | |
| needs two facts | 361 | | |
| overlaps an evaluation question | 290 | 138 | 541 |
| topic differs from the answering fact, held | 30 | | |
| do-not-carry / group-specific / no distractor / no cell | | 10 / 169 / 7 | 36 no cell |
| **rows that pass** | 9,295 | 3,049 | 8,390 |
| **different questions** (real-user) | 3,424 (781) | 2,922 (539) | 8,390 (4,038) |

- **A cheaper source of NEW rows:** 1,477 more answer questions (391 real-user) are lost only because their OLD reply does not match today's fact text. The question is good; it needs a reply written from the current fact.
- **67 of the 381 served facts get no existing row at all.** They need all 12 wordings NEW.
- **Scope traps:** 18 usable questions against a target of 330. This family is almost entirely new writing.
- **Engine routing (RT):** only about 330 of 800, because its rows differ mostly by a number and are near-duplicates of each other.

## Choices made here that the founder can change

- The per-fact rule (6 / 4 / 2 wordings) is applied, not the plan's per-topic table. The two disagree: the table gives PAYE 767 writer rows, but PAYE has 16 facts, about 192 rows. The plan calls the table a proxy.
- Abstain rows without a recorded pattern: H01 / H04 / AN03 are counted as ADJACENT, H09 / AN13 as UNRELATED.
- Every re-rendered abstain gets different-topic distractors, so this draw adds nothing to the 300 same-topic reads except the 2 approved group rows.
- 4,372 evaluation questions in this repo (gate, suites, hold-outs, probes, DEV r3, valid and withheld) are the overlap reference. **NOT checked here:** the new DEV set (does not exist yet) and sealed v20 (needles run at build).
- The draw is greedy: a filled count can be slightly below the best possible one.

## Defects of the instrument found and fixed while measuring

- The carry ledger's family table reads every `annual_*` key as the BRELA annual return, so annual LEAVE rows looked like topic mismatches (130 rows here). Fixed here only; the ledger's own counts still carry it.
- The first form of the history option was stricter than the literal rule. A test now fails if a relaxed reading fills less.
