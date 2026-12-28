# v21 PC7: a figure of VAT-exempt sales gets no "register" verdict (2026-12-28)

**Built and tested offline. Nothing deployed.** Test: `tests/test_v21_pc7_exempt_sales_registration.py` (15 of 23 failed before the change).

## The rule (VAT Act Cap.148 R.E. 2023, `data/source_documents/tra/vat_act_cap148_re2023.pdf`, `assert_edition` passed first)
> s.28(6): "The following amounts shall be excluded when calculating the person's turnover for the purpose of this Part- (a) the value of a supply that would not be a taxable supply if the person were a taxable person"

> definition: "'taxable supply' means- (a) a supply, **other than an exempt supply**, that is made in Mainland Tanzania by a taxable person ..."

So exempt sales are not compared with TZS 200,000,000 (12 months) or TZS 100,000,000 (6 months). Zero-rated sales are taxable supplies and still count. The Act does not say whether a person with ONLY exempt sales may register.
**Unchanged by Finance Acts 2024 (No. 6), 2025 (No. 11) and 2026 (No. 2)**, read 2026-12-28 with each edition asserted. Their VAT parts amend sections 2, 6, 11, 29, 51, 55A, 55B (2024); 2, 5, 29, 46, 51, 56, 57, 70, 71, 72 (2025); 5, 6, 11, 51, 71 (2026). None touches s.28, and the two s.2 amendments add other terms or change "resident", not "taxable supply".

## Cause
The registration route read the figure and the period and nothing else. No code read "zilizosamehewa". Only the no-period branch added in PC2 refused such a question.

## Fix
A VAT-registration question that states a money figure and says that all or some of the goods are exempt now gets the statement **the founder approved on 2026-11-25** (`VAT_EXEMPT_SALES_THRESHOLD_TEXT`), word for word, on the reviewed route `fixed_statement` (never auto-sent). No new user-facing wording is live. It does not fire on: zero-rated goods, "bila bidhaa za msamaha", "zisizosamehewa", "si exempt", a waived fine ("nilisamehewa faini"), an EFD question.
Sweep: 1 of 2,394 committed non-sealed questions changed (`eval/results/v21_pc7_sweep_diff_2026_12_28.txt`), read and correct.

**Not covered:** a trader who names goods that are exempt but does not say so ("nauza mahindi, mauzo milioni 250 kwa mwaka, nisajili VAT?") still gets "Ndiyo". Whether an item is exempt depends on the schedule, and for medicines on the Minister's approval, so a list of goods is a separate decision.

## REVIEW: proposed wording (NOT live, nothing uses it)
The approved statement gives the rule but does not speak of the asker's own figure first. Two proposed opening sentences, each followed by the approved statement unchanged:

| # | when | proposed opening | verdict |
|---|---|---|---|
| 1 | all the goods are exempt | "Mauzo ya TZS 250,000,000 uliyotaja ni ya bidhaa zilizosamehewa VAT, kwa hiyo hayahesabiwi kwenye kizingiti cha usajili." |  |
| 2 | only some are exempt | "Kabla ya kulinganisha na kizingiti, toa mauzo ya bidhaa zilizosamehewa VAT. Niambie mauzo ya bidhaa zinazotozwa VAT tu, na kama ni ya miezi 12 au miezi 6." |  |
