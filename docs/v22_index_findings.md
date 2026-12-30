# v22 index findings

Things to put right in the next index. Nothing here changes v21 (its index is frozen at 389 rows).

| found | key | finding | wanted |
|---|---|---|---|
| 2026-12-29 (founder, assembly decision 4) | `risk_assessment_frequency` | the served text is English only; accepted for v21 | a Swahili text that opens with the words an employer would use, from the same source |

## Replies

- 2026-12-30 (founder with the advisor, G2 round): a reply should state the conclusion for the person's case first, then the rule. No change in v21.
- 2026-12-30 (advisor): replies that state the rule and never the conclusion: batch_15 rows 7, 14, 36; batch_16 rows 5, 22, 32.

## Data

- 2026-12-30 (founder with the advisor): the validation rows `q18_11156` to `q18_11160` say "au chini ya usimamizi wake", which their fact does not say. v21 keeps v20's pinned file; correct them when v22 builds its own.
- 2026-12-30 (R50): in topic-switch rows (CV04) a topic name must not be an aspect ("usajili wa VAT"; "pensheni ya NSSF" is fine, advisor, UPDATE 3), because the frame inherits the previous ask.
