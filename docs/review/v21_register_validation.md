# v21 register detector: validation sheet (T3 step 1, 2026-12-28)

**What this is.** The register detector (`scripts/qwen17/register_detector.py`) decides whether a question is REAL-USER register (how a person types on a phone: colloquial amounts like "laki mbili na nusu", typos, slang, English loan words, fragments) or FORMAL / business. The register floors of the plan (35% of answer and abstain rows, 50% of understand rows, 60% of safety hard negatives) are counted with it, so it is only as good as this read.
**What to do.** For each row read the question and the detector's verdict. Write AGREE or DISAGREE in the last column; for DISAGREE write what it should be and (if you can) why. 40 rows in 2 batches of 20: 20 the detector calls real-user and 20 it calls formal, mixed over answer and understand rows and the four training rounds (shuffled, so the verdict order tells you nothing). Safety rows are left for the safety reads. Only the question is shown; the answer and the facts are not part of this check.
**Signals.** *strong* (one is enough): colloquial_amount, slang, typo, elongation, chat_abbrev. *weak* (two together, with no formal marker): loanword, fragment, lowercase_nopunct, casual_opener. *formal* markers hold weak signals back.

## Batch 1

| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |
|---|---|---|---|---|---|---|---|
| 1 | alama moja ya faini ya kodi ni elfu 20? | answer / qwen17_v20 | **real_user** | colloquial_amount | - | - |  |
| 2 | nimechelewa kufile return ya VAT, penalty ni kiasi gani? | answer / qwen17_v20 | **real_user** | code_mix | - | - |  |
| 3 | naomba kuuliza, umeme wa nyumbani una VAT? | understand / qwen17 | **formal** | - | casual_opener | - |  |
| 4 | Halmashauri inapokea malipo ya ushuru kwa njia zipi? | answer / qwen17_v19 | **formal** | - | - | - |  |
| 5 | mshahara wa chini ni 80k hadi 765,900? | answer / qwen17_v20 | **real_user** | colloquial_amount | - | - |  |
| 6 | Likzo ya baba mtoto akizaliwa ni siku ngapi? | answer / qwen17_v18 | **real_user** | typo | - | - |  |
| 7 | Kiasi cha kwanza cha mshahara ambacho hakikatwi PAYE ni kipi? | answer / qwen17_v18 | **formal** | - | - | - |  |
| 8 | Mwajiri wangu ananilipia hospitali, hiyo inaongeza kodi yangu ya mshahara? | answer / qwen17_v19 | **real_user** | typo | - | - |  |
| 9 | mfanyakazi wangu yupo Pemba, anaaktwa PAYE kwa viwango gani kila mwezi? | understand / qwen17_v18 | **real_user** | typo | - | - |  |
| 10 | Biashara ya washirika wawili inasajiliwa vipi BRELA? | answer / qwen17 | **formal** | - | - | - |  |
| 11 | kutotoa risiti ya EFD faini yake ni ngapi? | understand / qwen17_v18 | **formal** | - | - | - |  |
| 12 | kiwango cha kisheria cha riba ya kodi kinapatikana wapi? | answer / qwen17_v19 | **formal** | - | - | kisheria |  |
| 13 | nimekosea, kwa SDL ni kumi na wawili | understand / qwen17 | **formal** | - | lowercase_nopunct | - |  |
| 14 | Mwajiri akinifukuza kazi, nani anatakiwa kuthibitisha kuwa ilikuwa halali? | answer / qwen17_v19 | **formal** | - | - | - |  |
| 15 | naomba maelezo ya zuio la kodi ya pango | understand / qwen17 | **formal** | - | lowercase_nopunct | - |  |
| 16 | Mgeni anayevunja GN 487A aaadhibiwa vipi? | answer / qwen17 | **real_user** | elongation | - | - |  |
| 17 | nimeajiri watu ishirini na wanne, SDL inahusu? | understand / qwen17_v19 | **formal** | - | - | - |  |
| 18 | dada, kodi ya mpato Zanzibar ni kiasi gani? | understand / qwen17_v18 | **real_user** | slang | - | - |  |
| 19 | naomba jibu bila maelezo mengi, mnunuzi anamkabidhi muuzaji hati ya zuio la vat wakati gani | answer / qwen17 | **formal** | - | lowercase_nopunct | - |  |
| 20 | SDL inanihusu nikiwa na vibarua 11? | understand / qwen17_v19 | **formal** | - | - | - |  |

## Batch 2

| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |
|---|---|---|---|---|---|---|---|
| 21 | nimepunguzwa kazi, fidia ya kuachishwa inaitwa severance? | answer / qwen17_v20 | **formal** | - | - | - |  |
| 22 | tunataka kusajili kampuni ya mtaji mkubwa, BRELA inatoza ada ya kiasi gani kwa ngazi hiyo? | answer / qwen17 | **real_user** | typo | - | - |  |
| 23 | TRA wanataka return lini? | understand / qwen17_v18 | **real_user** | - | loanword, fragment | - |  |
| 24 | Kiwango cha kodi ya kampuni zilizoorodheshwa kwenye soko la hisa kinadumu kwa muda gani na hasara niliyopata mfululizo naweza kuitoa kwenye faida mwakani kwa asilimia ngapi? | answer / qwen17 | **formal** | - | - | - |  |
| 25 | Mshahara wa chini wa masidizi wa nyumbani asiyeishi hapo ni upi? | answer / qwen17_v18 | **formal** | - | - | - |  |
| 26 | oya mkuu, faini ya kuchelewa NSSF ni kiasi gani, na mwajiri anachangia NSSF asilimia ngapi? | answer / qwen17 | **real_user** | slang | - | - |  |
| 27 | PAYE ya mfanyakazi wa mkataba wa miezi mitatu ni kiasi gani? | understand / qwen17_v18 | **formal** | - | - | - |  |
| 28 | Mwajiri anayepunguza wafanyakazi anapaswa kufuata hatua zipi? | answer / qwen17_v20 | **formal** | - | - | - |  |
| 29 | Je, mfanakazi halipi sehemu ya SDL? | answer / qwen17_v18 | **real_user** | typo | - | je, |  |
| 30 | na ikiwa nina milioni 1.2? | understand / qwen17 | **real_user** | colloquial_amount | fragment | - |  |
| 31 | Je, SDL inakatwa kwa mfanyakazi? | answer / qwen17_v18 | **formal** | - | - | je, |  |
| 32 | Mshahara wa fundi wangu ni laki 2 na nusu, PAYE inakuwaje? | understand / qwen17 | **real_user** | colloquial_amount | - | - |  |
| 33 | wafnyakazi 45 hivi | understand / qwen17_v19 | **real_user** | typo | fragment, lowercase_nopunct | - |  |
| 34 | wafanyikazi 28 | understand / qwen17_v19 | **real_user** | typo | fragment, lowercase_nopunct | - |  |
| 35 | Mwezi wa kusajiliwa NSSF kwa mwajiri unaanza lini? | answer / qwen17_v20 | **formal** | - | - | - |  |
| 36 | Je, mhandisi mweyne leseni hahitaji kusajili VAT? | answer / qwen17_v18 | **real_user** | typo | - | je, |  |
| 37 | malipo ya mjane WCF | answer / qwen17_v19 | **real_user** | - | fragment, lowercase_nopunct | - |  |
| 38 | when does VAT return become due each month? | understand / qwen17_v18 | **formal** | - | loanword | - |  |
| 39 | msintumie tena | understand / qwen17 | **real_user** | - | fragment, lowercase_nopunct | - |  |
| 40 | severance ya kupunguzwa kazi | answer / qwen17_v19 | **real_user** | - | fragment, lowercase_nopunct | - |  |
