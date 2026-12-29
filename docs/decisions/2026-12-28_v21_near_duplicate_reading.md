# v21: how the near-duplicate rule (B5) is read (2026-12-28)

**DECIDED (founder, 2026-12-28): reading A, the literal signed rule.** B5 as written, confirmed at G0 "as written", never loosened after the counts are known.
- **Reading C is refused for every family:** one question may not appear at 1, 2 and 3 shown facts. It is not a signed exemption.
- **Reading B was judged on 2026-12-29** (the section RESOLVED below). As written on 2026-12-28: The founder asked: for each of its three points, quote the TWO signed clauses that contradict each other; a point that is not such a contradiction is dropped; the advisor judges each. Until then the build uses A.

All quotes below are from the signed `2026-12-28_v21_master_plan.md`.

## Correction to my first report
I described A as "every drawn row compared with every other". **B5 says more.** For a re-rendered row it says: *"against every existing row and every other new row"* and *"against every question of v17-v20 train, valid and withheld"*. The builder now does that: a re-rendered row is refused when ANY other old question is its near-duplicate, drawn or not (its own old copy is the only exception, since every re-render would otherwise refuse itself). Existing rows that fit: **6,485**, not 6,736.

## Point 1, "kinds" (a frame row and a writer row may share a question): **DROPPED**
- Clause 1 (B5 b): *"word-set Jaccard >= 0.7 on the normalised question against every question of v17-v20 train, valid and withheld, the gate, hold-outs, probes, DEV r3, the new DEV and the other new rows"*.
- Clause 2: **none found.** No signed clause asks for the same question in both kinds.

## Point 2, "history" (the same follow-up after two different conversations): **DROPPED**
- Clause 1 (section A, build gates): *"No duplicate rows (exact and near: normalised question + history + shown-fact set)."*
- Clause 2 (B5 b): *"word-set Jaccard >= 0.7 on the normalised question against every question ..."*
- These use different keys, but both can be obeyed at once by following the stricter one, so they do not contradict each other. The conversation family still reaches 1,192 of its 1,260 rows from the reserve under A.

## Point 3, "d" (the same reply over one fact shown alone): **A CONTRADICTION, for the advisor to judge**
- Clause 1 (B2, writer table): *"ANSWER single-fact (398 facts x 6 wordings + 220 real-user-register wordings) | 2,608"*.
- Clause 2 (B5 d): *"the answer side: the same answer text (word-set Jaccard >= 0.8) over the same shown-fact set under a different question is refused."*
- **Why both cannot hold.** The founder's point stands for QUESTIONS: six genuinely different questions about one fact pass (b). But (d) compares the REPLIES. When a fact is shown alone, the shown-fact set is the same for all six rows, and six different questions with one correct reply are five refusals. A reply must also stay grounded in the shown fact (audit A17), so it cannot be made different at will.
- **Measured** (`eval/controls/v21_phase1/measure_one_fact_replies.py`): taking every choice of a fact's own sentences, 155 of the 381 facts have exactly ONE possible reply and 326 have fewer than six. At six per fact B2 wants 2,286 rows; the facts can give about 1,014 (about 1,281 if parts between semicolons also count). A reworded reply could add some, so this is an estimate, not a proof.
- **What it does not affect:** rows with 2 or 3 facts. Their other facts differ, so the shown-fact set differs.
- **If the advisor finds no contradiction,** (d) stands and the one-fact cell cannot reach 2,608 as designed. That is then a design question for the founder, because the target and the 20.0% abstain share per shape are signed too.

## A fourth clause pair, found while checking (not part of reading B)
- Clause 1 (B2, shape balance): *"abstains set to exactly 25% of them per shape: 827 / 662 / 315 = 1,804"*.
- Clause 2: B5 (d) again. Every abstain row has the same reply, the empty text.
- If an empty reply counts as "the same answer text", at most one abstain row may exist per shown fact, about 398 against 827. **The builder does NOT count an empty reply as an answer text.** 70 reserve rows depend on this; they are the one-fact abstains whose shown fact another abstain already shows. The advisor should confirm or refuse it.


## RESOLVED (founder with the advisor, 2026-12-29)
**Point 3 is a real contradiction.** The clause pair:
- B2: *"ANSWER single-fact (398 facts x 6 wordings + 220 real-user-register wordings) | 2,608"*
- B5 (d): *"the answer side: the same answer text (word-set Jaccard >= 0.8) over the same shown-fact set under a different question is refused."*

**Resolution.** For ONE-FACT ANSWER rows, up to **6** rows may share the same reply over the same single shown fact, each question passing B5 (b) against all others; a **7th is refused**. Where the asking angle differs (yes/no, a scenario, a figure), the reply answers that angle from the fact (still grounded, A17). **Two- and three-fact rows: B5 (d) unchanged.** Points 1 and 2 stay dropped; the literal rule holds everywhere else.

**The fourth pair (empty abstain reply): CONFIRMED** as built: an empty reply is not "the same answer text" under B5 (d).

In code: `SAME_REPLY` in `v21_reserve_fit.py`, used by the draw and by the renewed-reply builder. The cap counts every reply over that fact alone, a one-fact yes/no row included. Rows of the reserve and renewed drafts together went from 6,874 to **7,202**.

**DEV is part of B5 (b) again.** `scripts/qwen17/v21_overlap_guard.py` reads the new DEV (704 items and 26 waiting) and DEV r3 (194) and writes `docs/v21_overlap_hits.json`: hashes, DEV ids and scores, never text. 2 of 14,426 row questions were too close and are refused. T4's DEV set is not frozen yet, so the guard is re-run when it changes and before the final assembly.
