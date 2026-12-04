# 2026-12-04: the served WCF contribution statement says MONTHLY earnings, not annual (founder: the primary source wins; queue item 6) — with the R37 check

## What changed
`chike/rules_engine/fixed_statements.py` (`wcf_base`, model-free, founder-approved 2026-11-25) and the locked fact `wcf_contribution_base`: the first sentence no longer says the base is "MAPATO YA KILA MWAKA (annual earnings)". It now says the contribution is calculated on the MONTHLY gross earnings (basic salary and fixed monthly allowances paid with it; not "fedha taslimu" only), citing the Regulations and the WCF contribution page. The locked fact's `correct_value`, `primary_source` and `verified_by` carry the reading below.

## The primary text, read directly 2026-12-04 (cached, edition asserted)
- **Workers Compensation Regulations 2016 (GN 185/2016) reg 13(1):** "Tariff determined under regulation 11 shall be paid on monthly basis."
- **reg 13(3):** "The payment of tariff relating to a particular month shall be made within a period of one month after the end of the month to which the tariff relates."
- **reg 13(5)-(6):** an employer MAY opt to prepay annually, semiannually or quarterly, communicated in writing.
- **reg 14(1):** the return of earnings (Form WCR-3) is due not later than 31 March each calendar year. **Act s.73(1):** the same return, "showing the amount of earnings up to the maximum contemplated in section 74(7) paid ... from the first day of March of the immediately preceding year up to and including the last day of February".
- **GN 668/2021** amends reg 13 only in sub-regulation (7) ("ten" to "two", the interest cap). 13(1), (3), (5) are unchanged.
- The WCF page's own sentence ("ndani ya mwezi husika au mwezi unaofuata") gives no usable deadline; the Regulation does, and card_011 now states it.

## WHERE "ANNUAL" CAME FROM, AND WHY IT WAS HALF RIGHT
The word came from the **annual RETURN of earnings** (Act s.73(1), reg 14(1)): that return IS annual. It was written into the statement as if it described the contribution BASE and payment. The return is annual; the contribution is monthly. Both are true of different things, and the old sentence conflated them.

## R37: did the fix take anything CORRECT with it? (checked sentence by sentence)
| old statement said | verdict | after the change |
|---|---|---|
| base = basic salary AND fixed monthly allowances, not "fedha taslimu" only | **CORRECT** (reg 2 "earnings"; the WCF page) | **kept** |
| "Ritani ya mwaka inaonyesha mapato hadi kiwango cha juu ambacho Waziri anaweza kukitangaza" | **CORRECT** (Act s.73(1)(a), s.74(7)) | **kept** |
| tariff % set by the Director-General from earnings and risk; currently 0.5% per WCF | **CORRECT** | **kept** |
| "Michango ya mwezi hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi huo" | **CORRECT**, exactly reg 13(3) | **kept** (it was already the Regulation's wording, not the page's) |
| the employer may not deduct it from the employee's pay | **CORRECT** (the WCF page; Act) | **kept** |
| "Msingi ... ni MAPATO YA KILA MWAKA (annual earnings)" | **WRONG as a description of the base/payment** | **replaced** by "MAPATO GHAFI ya kila mwezi (si mapato ya mwaka)" |

**One correct thing the old text did NOT say and the new text still does not:** the 31 March return deadline (reg 14(1), Act s.73(1)). It is primary-sourced and not yet a locked fact or a card. Queued, not added to a founder-approved served statement without a decision.

## Other places checked for the old claim
A sweep for the annual-earnings claim in code, JSON, JSONL and Markdown found it only in the card tool's reviewer notes, PROGRESS history and a historic apply script (`eval/controls/apply_batch_2026_11_24b.py`); no training pair and no gold key carries it. The served index row for the WCF base (row 223) already said monthly, so **no R15 regen is owed for this change** (`check_rag_index_freshness`: FRESH after the edit).
