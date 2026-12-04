# R28 queue: primary-source passes owed before a fact or a card can be trusted

R28: a correction candidate or a missing fact is a claim, not a verdict. Each item below needs a fetch of the PRIMARY text (R30: use `curl`, assert the edition) before any locked fact, card or served index row is written or changed. Order = founder's priority. Added 2026-12-04.

| # | item | why it is queued | blocks | status |
|---|---|---|---|---|
| 1 | **Sick leave (ELRA): add locked facts** (days, pay, certificate) | **No sick-leave fact exists** in `scripts/locked_facts.json`. Live probe 2026-12-04 (path tags only): a sick-leave question takes the `fact` path and **v1 answers it** (covers judge "covered" on retrieval of nearby leave facts). | batch-2 cards for sick leave; the interim block (see PROGRESS 2026-12-04) | OPEN |
| 2 | **Probation: add locked facts** (maximum period, notice during probation) | **No probation fact exists.** Same probe: the `fact` path, answered by v1. | batch-2 cards for probation; the interim block | OPEN |
| 3 | **VAT 16% B2C e-payment carve-out** (effective 1 Sep 2025): is it real, and what exactly is the condition? | The fact `vat_standard_rate` carries it as CONFIRMED-SECONDARY (R4/R28: secondary sources only). Card_022 states 18% only and omits it deliberately; a user asking about it gets no card. | a B2C-VAT card | OPEN (founder's question, 2026-12-04) |
| 4 | **Current-version checks for the HIGH-churn batch-1 cards**: PAYE bands (card_004, card_005), GN 605A date and domestic-worker wages (card_018, card_019), VAT registration threshold (card_021) | These figures change by Finance Act / Order. R28 asks for a check against the CURRENT official version, not only the locked fact. | approval of those five cards | OPEN |
| 5 | MEDIUM-churn batch-1 cards (SDL rate, NSSF rates, WCF 0.5%, VAT 18%): recommended current-version check | Set by Finance Act / GN / the WCF Director-General; they change less often. | none (recommended) | OPEN |
