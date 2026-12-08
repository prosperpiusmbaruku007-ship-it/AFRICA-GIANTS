# Review: step3_answer_rules_f.json

**Status: build gate not approved (awaiting: advisor) (needs: advisor); training gate not approved (awaiting: advisor, founder_naturalness) (needs: advisor, founder_naturalness); awaiting before TRAINING: advisor, founder_naturalness.** Step-3 phrase bank f (2026-12-07): MORE RT07 items (a qualifier no approved card covers, card_id none) as margin above the RT07 floor (the floor itself is met by four hardcoded qualifier questions added to build_dataset on 2026-12-07). NOT YET REVIEWED: a bank enters the build only with the advisor's recorded review of this exact file (hash-pinned), so until then it builds nothing. For the ADVISOR: each qualifier is one no approved card covers; each gold frame is right.

How to review: read every line. A line is WRONG if the question does not belong to its rule, if the shown answer is not what the rule demands, if its Swahili is not something a Tanzanian would write, or if the fact it uses does not say what the answer claims. **No answer here is new text:** it is an approved statement (shown), a pinned fixed string S1-S4 (shown), or empty (abstain). Each phrase becomes up to 4 rows by MECHANICAL variants (an opener, lower case, a typo). **Every abstain / partial / S2b line is followed by its TWIN: the same or an analogous question with the missing fact present and a full answer** (advisor, 2026-12-07). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.

## RT07_qualifier_not_a_card_more  (rule RT07, mode `understand`, 13 phrases)

_A question with a qualifier no approved card covers: card_id none (the card path is OFF until the measured wrong-card count is 0). Second set of items (bank f)._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | PAYE ya mfanyakazi wa hoteli ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "mfanyakazi wa hoteli", "card_id": "none"} |
| 2 | rural | NSSF ya mwalimu wa muda ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "mwalimu wa muda", "card_id": "none"} |
| 3 | mix | WCF ya kampuni ya ujenzi ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=rate_amount, {"qualifier": "kampuni ya ujenzi", "card_id": "none"} |
| 4 | mtaani | SDL ya kanisa ni kiasi gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=rate_amount, {"qualifier": "kanisa", "card_id": "none"} |
| 5 | business | VAT ya mauzo ya mazao ya biashara ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"qualifier": "mazao ya biashara", "card_id": "none"} |
| 6 | everyday | Kima cha chini cha mshahara wa mlinzi wa usiku ni kiasi gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=rate_amount, {"qualifier": "mlinzi wa usiku", "card_id": "none"} |
| 7 | rural | Notisi ya kuachishwa mfanyakazi wa mkataba wa mradi ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "mkataba wa mradi", "card_id": "none"} |
| 8 | mix | Zuio la kodi kwa ada ya mhandisi ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=withholding_tax, ask=rate_amount, {"qualifier": "ada ya mhandisi", "card_id": "none"} |
| 9 | mtaani | NSSF ya mfanyakazi wa mashambani ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "mfanyakazi wa mashambani", "card_id": "none"} |
| 10 | business | WCF ya kiwanda cha chai ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=rate_amount, {"qualifier": "kiwanda cha chai", "card_id": "none"} |
| 11 | rural | VAT ya huduma za benki ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"qualifier": "huduma za benki", "card_id": "none"} |
| 12 | mix | PAYE ya dereva wa lori ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "dereva wa lori", "card_id": "none"} |
| 13 | mtaani | Likizo ya mfanyakazi wa mkataba wa miezi mitatu ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "mkataba wa miezi mitatu", "card_id": "none"} |

