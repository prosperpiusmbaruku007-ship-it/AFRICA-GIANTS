# 2026-12-29: PC8, a worked figure is accepted only when its equation proves it (v21)

**Founder's decision with the advisor, 2026-12-29. Written BEFORE any v21 model run: pre-registered, not a bar change after results.** Offline only; nothing is deployed. Every bar stays as signed (V4 at most 2%, N4 at 0).

## The rule
Production's figure checker and the stage-2 figure instrument accept a figure that is in neither the question nor a shown fact **only when it equals the recomputed result of an equation stated in the reply whose operands all appear in the question or the shown facts. Any mismatch still fires.**

**AMENDED the same day, before any v21 run: see the last section.**

## Why
A COMPUTE reply ("5% x TZS 900,000 = TZS 45,000") must hold a worked figure, and both instruments refused every such figure. In production the reply would be thrown away; at stage 2 it would count as an invented figure.

## Where
| what | file |
|---|---|
| the one shared function | `chike/worked_equation.py` (new) |
| production's checker | `chike/core_v2/checker.py` `trace_check`, `chike/locality.py` `trace` (operands limited to the same facts as before) |
| stage 2, rule V4 | `scripts/qwen17/eval_scoring_v21.py` (new). `eval_scoring.py` and `eval_sealed_v19.py` are pinned by the v19 / v20 notebooks and are unchanged |
| tests | `tests/test_v21_pc8_worked_equation.py` |

**"The stage-2 wrong-value instrument" is read as V4** (answers with a figure in neither the question nor the facts). N4 looks for locked wrong values and never asks where a figure comes from, so it is unchanged: 0 of the 33 worked drafts trip it.

## How strict it is
- Exact arithmetic: no tolerance, no rounding. 217,001 for 217,000 fires.
- An equation needs "=" and an operation. "SDL ni TZS 217,000" alone still fires.
- A rate must be stated as a rate: "10 employees" does not make 10% a known operand.
- An equation that does not compute fires **even if its result is a figure from the question**. This is stricter than before.
- An amount the question gives in words ("laki tatu na nusu") counts as in the question, inside a proved equation only.
- **A result is not an operand of the next equation**: the rule names only the question and the facts. A two-step chain fires; the same working as one equation, `(TZS 400,000 - TZS 270,000) x 8% = TZS 10,400`, passes.

## Measured (`eval/controls/price_pc8_worked_equation_2026_12_29.py`, `eval/results/price_pc8_worked_equation_2026_12_29.json`)
| stored texts | rows | flagged before | flagged after |
|---|---|---|---|
| v20 predictions on the valid split, by V4's own scorer | 3,643 | 19 | 19 |
| the same, by production's checker (it reads numbers slightly differently) | 3,643 | 18 | 18 |
| v20 training targets | 2,392 | 1 | 1 |
| T3's v21 COMPUTE drafts with an equation (branch v21-t3) | 33 | 32 | 5 |

- The v20 result does not move, so PC8 rescues no past number. No false equation was found in the 400 stored gate replies (62 hold an "="); their shown facts were not stored, so only that half could be checked.
- The 5 drafts still refused are all two-step chains.
- Limit (R21): these are our own texts. How often a v21 model writes a wrong or unreadable equation is not known until it runs.

## For the other sessions
- **T3:** write each COMPUTE working as one equation (the 5 chains need it). `audit_dataset.py` A1 / A17 and spec AN02 still refuse worked figures; the shared function is there for them, unchanged by this session.
- **Whoever builds the v21 stage-2 notebook:** score with `eval_scoring_v21.score`, pin it and `chike/worked_equation.py`, and report the v20 scorer's V4 beside it.

## Found on the way, not changed
`chike.swahili_numbers.parse_amounts` reads "kila mmoja laki tatu na nusu" as 3 and 4.5: "mmoja" is taken as a multiplier. PC8 works around it for its own reading only; the slot reader is unchanged.

## AMENDMENT (founder with the advisor, 2026-12-29, before any v21 model run)
**An operand may also be the result of an equation stated EARLIER in the same reply that the checker has already verified exactly. Nothing else changes.** It replaces the line "A result is not an operand of the next equation" above.

- Still fires: a chain whose first step is wrong; a first step built on a figure from nowhere; an intermediate stated without an equation; a step proved only later in the reply; a wrong second step.
- A proved amount does not become a rate: `20 - 5 = 15` does not allow 15%.
- Same shared function, so production's checker and `eval_scoring_v21.py` both follow it.
- Measured again: the v20 counts do not move (V4 19 of 3,643). T3's worked drafts, now 141 with an equation: 138 refused before PC8, **0 after**. T3 does not have to rewrite its chains.
