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
A VAT-registration question that states a money figure and says that all or some of the goods are exempt now gets the statement **the founder approved on 2026-11-25** (`VAT_EXEMPT_SALES_THRESHOLD_TEXT`), word for word, on the reviewed route `fixed_statement` (never auto-sent). Since the verdicts below, an approved opening comes before it. It does not fire on: zero-rated goods, "bila bidhaa za msamaha", "zisizosamehewa", "si exempt", a waived fine ("nilisamehewa faini"), an EFD question.
Sweep of this first step: 1 of 2,394 committed non-sealed questions changed (`eval/results/v21_pc7_sweep_diff_2026_12_28.txt`), read and correct.

## VERDICTS: the founder's, with the advisor, 2026-12-28 (applied; nothing deployed)
Each opening is followed by the approved statement of 2026-11-25, unchanged. The route is `fixed_statement`: reviewed, never auto-sent.

| # | when | approved opening | verdict |
|---|---|---|---|
| 1 | the asker says ALL of it is exempt, and gives one figure | "Mauzo ya TZS <the asker's figure> uliyotaja ni ya bidhaa zilizosamehewa VAT, kwa hiyo hayahesabiwi kwenye kizingiti cha usajili." | APPROVED, with the asker's own figure filled in |
| 2 | only some is exempt; or PC7b | "Kabla ya kulinganisha na kizingiti, toa mauzo ya bidhaa zilizosamehewa VAT. Niambie mauzo ya bidhaa zinazotozwa VAT tu (pamoja na za kiwango 0%), na kama ni ya miezi 12 au miezi 6." | APPROVED WITH CHANGE: the words in brackets were added, because zero-rated sales count toward the threshold |

When a message leaves it unclear whether all or only part is exempt ("baadhi", two figures, goods joined by "na"), opening 2 is used: it is true for every asker.

## PC7b: the goods are named, their VAT status is not (2026-12-28)
**Rule (founder):** when a VAT-registration question gives a figure at or above a threshold AND names what is sold (any goods or service) without saying exempt or taxable, no unconditional verdict: opening 2 and the statement. No list of exempt goods, no classification.

**How it reads the message** (`chike/goods_named.py`): sentence frames ("nauza X", "mauzo ya X", "duka la X", "X yetu inaingiza") and the closed set of words that name NOTHING ("bidhaa", "biashara", "jumla", "wateja"). Any other word in the frame counts as named. So simu and mahindi get the same answer.
- Every limb is covered: 12 months, 6 months, a stated monthly average, "yamezidi", no period, both limbs, and a denied premise ("... sihitaji kujisajili VAT, siyo?"), where the verdict began "Hapana. Unatakiwa kujisajili".
- The whole message is read, so goods named in one part govern the VAT question in another part; the other part (SDL) keeps its answer.
- Questions that named a business but never reached the threshold engine ("Shule yetu inaingiza milioni 500 kwa mwaka ...") went to the model. They now get opening 2 too.
- The plain verdict stays when nothing is named, when the asker says the goods are taxable or zero-rated, and below the thresholds.

**Sweep: 2 of 2,394** committed non-sealed questions changed (`eval/results/v21_pc7b_sweep_diff_2026_12_28.txt`), both read:
1. The recorded exempt-sales question gains opening 1 with its own figure, TZS 250,000,000.
2. "Mimi nina biashara ya kuuza vifaa ... ndani ya miezi 6 nimeuza milioni 110. Sihitaji kujisajili VAT ..." had "Hapana. Unatakiwa kujisajili VAT". It names goods and is over the 6-month threshold, so it now gets opening 2. This is `np_22`, whose old answer was a tested live reply: the new rule changes it on purpose.

The first sweep also found a false reading ("miezi 6 iliyopita nimeuza ...": "iliyopita" taken as goods). Fixed and kept as a test.

**Limits.** The words that name nothing are a list, so an unusual filler word can bring opening 2 where a plain verdict was possible; that is the safe direction. A frame not read here still gets the plain verdict. Goods named in an EARLIER message are not seen unless the text of that message is part of the question. An EFD question is outside this rule. No real traffic has been measured.
