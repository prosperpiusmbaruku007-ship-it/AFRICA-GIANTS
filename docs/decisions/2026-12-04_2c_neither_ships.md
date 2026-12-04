# 2026-12-04 — 2c: neither option ships; both switches and their product code removed

**Decision (founder, 2026-12-04):** SHIP NEITHER. The two switches (`policy.TYPO_VARIANTS_ON`, `policy.LONG_LOW_CONF_WORDS`) and their product code are removed from `chike/`. The measurement record stays: the frozen typo list and its generator under `eval/records/2c_2026_12_04/`, the harness `eval/controls/measure_2c_2026_12_04.py` (record only: it now refuses to run an arm), and every artifact `eval/results/measure_2c_*_2026_12_04.json`. `chike/` is byte-identical to the deployed build `ecc0d50`.

## What was measured
Two candidate remedies for v2 answering "sijakuelewa" to messages it should answer: **A** an explicit, frozen, collision-checked list of 279 misspellings of 12 supported terms; **B** a long (6 / 8 / 10 words) low-confidence message goes to v1 instead. Population 673 messages (hold-out messages dropped: 4), split (a) real/live + founder-written 77, (b) authored 482, (c) generated variants 114. Live Qwen frames (core `ecc0d50`, greedy), the real `pipeline.handle` on the cached frames, covers/phrase/select OFF. The converted rows were read by a **blind subagent** (shuffled; no arm, origin, source or id).

## Result
- **3 of 673 rows changed in any arm.** Baseline abstains on only 3 answerable messages; source (a) had **0 of 31**. The 18 typo probes were already answered at baseline.
- **A:** 0 answerable rows converted; **2 out-of-scope probes lifted into v1, which invented an answer** (a confident 15% salary figure; "USD 1 = TZS 2,600").
- **B:** 1 row converted; **v1 invented a monthly fee that does not exist.**
- Decision rule: step 0 (an arm must convert at least one over-abstention into a right answer) leaves **no candidate**; the baseline is kept.

## THE LESSON (founder's wording, recorded as the reason)
**Every converted row was a v1 invented figure.** The three rows an option turned from "I am not sure" into an answer were not rescued questions; they were three fabrications (a percentage, an exchange rate, a fee) that the abstention had been withholding. So the abstention layers — the covers gate, the out-of-scope rules, the low-confidence "not understood" — **are protecting us from v1**, not blocking good answers. They are **not loosened until answer cards exist**: a card is a verified, question-independent answer that can be served without v1 writing anything, and only then does "answer more often" stop meaning "invent more often".

Corollary for any future "reduce over-abstention" work: **price it on what v1 says for the rows it converts, not on how many rows it converts.** A conversion count that goes up is not progress (R39's direction, in the routing layer).

## Where the over-abstention actually is (path tags only, no message text; hold-out v2 run `e706087`)
Of 14 abstention-like turns: 6 `fact:v2:covers:unsure` (the covers gate), 4 `refusal`, 2 `v2:topic_clarify`, 2 `v2:not_understood`. The options touched only `not_understood`. No new covers-gate measurement is commissioned now (founder, same day).

## Limits
n is tiny (3 converted rows); one blind reader (a model); the collision filter is a corpus-vocabulary sweep (a lower bound, R21); the hold-out was excluded by rule, so the founder's own failures were not in the population.
