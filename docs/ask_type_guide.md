# ask_type labelling guide (founder + advisor review, 2026-12-06)

One label per question, chosen from what the person ASKS for. The seven values are the schema's (`rate_amount`, `deadline_when`, `who_pays`, `penalty`, `threshold_count`, `how_process`, `other`). The authored-question codes are R, D, W, P, T, H, O.

| label (code) | the person is asking for | typical words | NOT this label when |
|---|---|---|---|
| **rate_amount (R)** | a rate, a percentage or an amount of money | asilimia ngapi, kiwango, kiasi gani, shilingi ngapi, bei ya, mshahara wa chini ni | the amount is a fine or compensation: that is `penalty` |
| **deadline_when (D)** | WHEN something must be done, paid, filed or applied for: a date or the time allowed to act | lini, tarehe ngapi, mwisho wa, ndani ya siku/muda gani **kufanya / kulipa / kuomba / kuripoti / kujisajili** | the number of days is an ENTITLEMENT or a LIMIT: that is `threshold_count` |
| **threshold_count (T)** | HOW MANY or HOW LONG as an entitlement, limit or threshold; and whether a rule applies to me (applicability) | **siku ngapi for leave, notice, rest**, saa ngapi, miezi mingapi, wafanyakazi wangapi, kizingiti, inanihusu?, ni lazima?, nasajili? | the days are the time allowed to DO something: `deadline_when` |
| **who_pays (W)** | WHO pays, deducts, is responsible or is covered | nani analipa, analipwa na nani, anahusika, inakatwa kwa mfanyakazi au mwajiri | |
| **penalty (P)** | a fine, a penalty or compensation for a wrong | adhabu, faini, nitatozwa, fidia | |
| **how_process (H)** | HOW to do something, a form, or where | naombaje, naipataje, jinsi ya, vipi (a procedure), fomu gani, wapi | "vipi" only asks how a figure is computed: that is `rate_amount` |
| **other (O)** | anything else: what a thing is, what is included, why | ni nini, inajumuisha, kwa nini | a more specific label fits |

**The worked rule the advisor asked for:** "siku ngapi" for LEAVE (annual, maternity, paternity), a notice period or working hours is `threshold_count` (it matches the card tags). "ndani ya siku ngapi" for REGISTERING, REPORTING or APPLYING is `deadline_when`.

`eval/controls/lint_ask_types_2026_12_06.py` applies the unambiguous cases of this guide to EVERY phrase in every bank and EVERY training row, and reports what contradicts it. It checks CONTRADICTIONS only (a question that says "adhabu" labelled `rate_amount`); a borderline question is the reviewer's call, not the lint's.
