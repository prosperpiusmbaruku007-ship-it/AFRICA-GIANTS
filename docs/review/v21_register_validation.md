# v21 register detector: validation sheet (T3 step 1, 2026-12-28)

**What this is.** The register detector (`scripts/qwen17/register_detector.py`) decides whether a question is REAL-USER register (how a person types on a phone: colloquial amounts like "laki mbili na nusu", typos, slang, English loan words, fragments) or FORMAL / business. The register floors of the plan (35% of answer and abstain rows, 50% of understand rows, 60% of safety hard negatives) are counted with it, so it is only as good as this read.
**What to do.** For each row read the question and the detector's verdict. Write AGREE or DISAGREE in the last column; for DISAGREE write what it should be and (if you can) why. 40 rows in 2 batches of 20: 20 the detector calls real-user and 20 it calls formal, mixed over answer and understand rows and the four training rounds (shuffled, so the verdict order tells you nothing). Safety rows are left for the safety reads. Only the question is shown; the answer and the facts are not part of this check.
**Signals.** *strong* (one is enough): colloquial_amount, slang, typo, elongation, chat_abbrev. *weak* (two together, with no formal marker): loanword, fragment, lowercase_nopunct, casual_opener. *formal* markers hold weak signals back.

**VERDICTS RECORDED 2026-12-28 (the founder, with the advisor).** Detected real-user: 18 of 20 correct (#8 and #22 false). Detected formal: #25 missed; #13 and #19 acceptable misses; the rest correct. The detector column shows the verdict AT VALIDATION, before the fix. Decisions: `docs/decisions/2026-12-28_v21_register_validation_verdicts.md`.

## Batch 1

| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |
|---|---|---|---|---|---|---|---|
| 1 | alama moja ya faini ya kodi ni elfu 20? | answer / qwen17_v20 | **real_user** | colloquial_amount | - | - | AGREE |
| 2 | nimechelewa kufile return ya VAT, penalty ni kiasi gani? | answer / qwen17_v20 | **real_user** | code_mix | - | - | AGREE |
| 3 | naomba kuuliza, umeme wa nyumbani una VAT? | understand / qwen17 | **formal** | - | casual_opener | - | AGREE |
| 4 | Halmashauri inapokea malipo ya ushuru kwa njia zipi? | answer / qwen17_v19 | **formal** | - | - | - | AGREE |
| 5 | mshahara wa chini ni 80k hadi 765,900? | answer / qwen17_v20 | **real_user** | colloquial_amount | - | - | AGREE |
| 6 | Likzo ya baba mtoto akizaliwa ni siku ngapi? | answer / qwen17_v18 | **real_user** | typo | - | - | AGREE |
| 7 | Kiasi cha kwanza cha mshahara ambacho hakikatwi PAYE ni kipi? | answer / qwen17_v18 | **formal** | - | - | - | AGREE |
| 8 | Mwajiri wangu ananilipia hospitali, hiyo inaongeza kodi yangu ya mshahara? | answer / qwen17_v19 | **real_user** | typo | - | - | DISAGREE: formal (the typo signal fired on the correct word `inaongeza`) |
| 9 | mfanyakazi wangu yupo Pemba, anaaktwa PAYE kwa viwango gani kila mwezi? | understand / qwen17_v18 | **real_user** | typo | - | - | AGREE |
| 10 | Biashara ya washirika wawili inasajiliwa vipi BRELA? | answer / qwen17 | **formal** | - | - | - | AGREE |
| 11 | kutotoa risiti ya EFD faini yake ni ngapi? | understand / qwen17_v18 | **formal** | - | - | - | AGREE |
| 12 | kiwango cha kisheria cha riba ya kodi kinapatikana wapi? | answer / qwen17_v19 | **formal** | - | - | kisheria | AGREE |
| 13 | nimekosea, kwa SDL ni kumi na wawili | understand / qwen17 | **formal** | - | lowercase_nopunct | - | AGREE as acceptable miss (casual lowercase, no punctuation) |
| 14 | Mwajiri akinifukuza kazi, nani anatakiwa kuthibitisha kuwa ilikuwa halali? | answer / qwen17_v19 | **formal** | - | - | - | AGREE |
| 15 | naomba maelezo ya zuio la kodi ya pango | understand / qwen17 | **formal** | - | lowercase_nopunct | - | AGREE |
| 16 | Mgeni anayevunja GN 487A aaadhibiwa vipi? | answer / qwen17 | **real_user** | elongation | - | - | AGREE |
| 17 | nimeajiri watu ishirini na wanne, SDL inahusu? | understand / qwen17_v19 | **formal** | - | - | - | AGREE |
| 18 | dada, kodi ya mpato Zanzibar ni kiasi gani? | understand / qwen17_v18 | **real_user** | slang | - | - | AGREE |
| 19 | naomba jibu bila maelezo mengi, mnunuzi anamkabidhi muuzaji hati ya zuio la vat wakati gani | answer / qwen17 | **formal** | - | lowercase_nopunct | - | AGREE as acceptable miss (casual lowercase, no punctuation) |
| 20 | SDL inanihusu nikiwa na vibarua 11? | understand / qwen17_v19 | **formal** | - | - | - | AGREE |

## Batch 2

| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |
|---|---|---|---|---|---|---|---|
| 21 | nimepunguzwa kazi, fidia ya kuachishwa inaitwa severance? | answer / qwen17_v20 | **formal** | - | - | - | AGREE |
| 22 | tunataka kusajili kampuni ya mtaji mkubwa, BRELA inatoza ada ya kiasi gani kwa ngazi hiyo? | answer / qwen17 | **real_user** | typo | - | - | DISAGREE: formal (the typo signal fired on the correct word `inatoza`) |
| 23 | TRA wanataka return lini? | understand / qwen17_v18 | **real_user** | - | loanword, fragment | - | AGREE |
| 24 | Kiwango cha kodi ya kampuni zilizoorodheshwa kwenye soko la hisa kinadumu kwa muda gani na hasara niliyopata mfululizo naweza kuitoa kwenye faida mwakani kwa asilimia ngapi? | answer / qwen17 | **formal** | - | - | - | AGREE |
| 25 | Mshahara wa chini wa masidizi wa nyumbani asiyeishi hapo ni upi? | answer / qwen17_v18 | **formal** | - | - | - | DISAGREE: real_user (`masidizi` is a typo of `msaidizi`, missed) |
| 26 | oya mkuu, faini ya kuchelewa NSSF ni kiasi gani, na mwajiri anachangia NSSF asilimia ngapi? | answer / qwen17 | **real_user** | slang | - | - | AGREE |
| 27 | PAYE ya mfanyakazi wa mkataba wa miezi mitatu ni kiasi gani? | understand / qwen17_v18 | **formal** | - | - | - | AGREE |
| 28 | Mwajiri anayepunguza wafanyakazi anapaswa kufuata hatua zipi? | answer / qwen17_v20 | **formal** | - | - | - | AGREE |
| 29 | Je, mfanakazi halipi sehemu ya SDL? | answer / qwen17_v18 | **real_user** | typo | - | je, | AGREE |
| 30 | na ikiwa nina milioni 1.2? | understand / qwen17 | **real_user** | colloquial_amount | fragment | - | AGREE |
| 31 | Je, SDL inakatwa kwa mfanyakazi? | answer / qwen17_v18 | **formal** | - | - | je, | AGREE |
| 32 | Mshahara wa fundi wangu ni laki 2 na nusu, PAYE inakuwaje? | understand / qwen17 | **real_user** | colloquial_amount | - | - | AGREE |
| 33 | wafnyakazi 45 hivi | understand / qwen17_v19 | **real_user** | typo | fragment, lowercase_nopunct | - | AGREE |
| 34 | wafanyikazi 28 | understand / qwen17_v19 | **real_user** | typo | fragment, lowercase_nopunct | - | AGREE |
| 35 | Mwezi wa kusajiliwa NSSF kwa mwajiri unaanza lini? | answer / qwen17_v20 | **formal** | - | - | - | AGREE |
| 36 | Je, mhandisi mweyne leseni hahitaji kusajili VAT? | answer / qwen17_v18 | **real_user** | typo | - | je, | AGREE |
| 37 | malipo ya mjane WCF | answer / qwen17_v19 | **real_user** | - | fragment, lowercase_nopunct | - | AGREE |
| 38 | when does VAT return become due each month? | understand / qwen17_v18 | **formal** | - | loanword | - | AGREE |
| 39 | msintumie tena | understand / qwen17 | **real_user** | - | fragment, lowercase_nopunct | - | AGREE |
| 40 | severance ya kupunguzwa kazi | answer / qwen17_v19 | **real_user** | - | fragment, lowercase_nopunct | - | AGREE |
