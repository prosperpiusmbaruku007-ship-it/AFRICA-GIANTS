# The other 14 AN11 abstain rows: review (2026-12-26) (ADVISOR VERDICTS RECORDED 2026-12-27; archive copy, the empty sheet is generator-checked)

**Non-sealed only** (v19 / v20 train rows). AN11 = a qualifier the shown facts do not carry. Three AN11 rows were in the audit sample (`q17_15374`, `q17_15461` BAD; `q17_15454` BAD by the advisor's later decision: the general 5-year record rule answers it). Per row reply **OK-ABSTAIN** (no shown fact answers) or **BAD-LABEL** (a shown fact answers) or **AMBIGUOUS**. One batch of 14.

> **ADVISOR VERDICTS RECORDED 2026-12-27:** OK-ABSTAIN 7 (`q17_02795`, `02801`, `02841`, `02849`, `15278`, `15285`, `15311`: the group has, or may have, its own rule); BAD-LABEL 2 (`q17_15391`: the VAT return by the 20th applies to all; `q17_15460`: the TZS 22,000 annual return fee applies to every company); AMBIGUOUS 5 (`q17_02807`, `02809`, `15396`, `15399`, `15405`: a government company may fall under PSSSF). **Carry only the 7 OK rows; the other 7 are in `docs/v21_do_not_carry_rows.json`.**

## Batch 1 of 1

### 1. `q17_02795` (v20 train)
- **Question:** VAT ya huduma za utalii ni asliimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **Shown fact 2:** Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Julai 2026, thamani inayozuiwa inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma (Sheria ya Fedha 2026). Kiwango cha bidhaa ni 3% na cha huduma ni 6%.
- **Founder verdict:** OK-ABSTAIN

### 2. `q17_02801` (v20 train)
- **Question:** dada, SDL ya shule binafsi ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho. Kinahusu waajiri wenye wafanyakazi 10 au zaidi.
- **Shown fact 2:** Nalipa SDL kwa fomu gani? Jina la fomu halijathibitishwa: ritani ya SDL inawasilishwa TRA kupitia IDRAS na malipo kwa Kamishna kufikia tarehe 7. ITX 300.01.E ni ya mwongozo wa zamani, si uhakika. Thibitisha na TRA.
- **Founder verdict:** OK-ABSTAIN

### 3. `q17_02807` (v20 train)
- **Question:** sehemu ya mwajiri ya nssf kwa mfanyakazi wa muda ni ngapi
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Shown fact 2:** nssf employer registration deadline: Every contributing employer must register with NSSF WITHIN ONE MONTH of becoming a contributing employer. NSSF Act Cap.50 R.E.2023 s.11(1): "every contributing employer shall, unless such employer has been registered under the existing Fund, within one month, register under this section in the prescribed manner." s.11(2) fixes when that month starts: "The period of one month mentioned in subsection (1) shall, in every case, begin upon the commencement of this Act or the date when the person concerned becomes a contributing employer." So the clock runs from the date the employer becomes a contributing employer, not from registration of the business.
- **Founder verdict:** AMBIGUOUS

### 4. `q17_02809` (v20 train)
- **Question:** kaka, sehemu ya mwajiri ya NSSF kwa mfanyakazi wa muda ni ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Shown fact 2:** NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri, wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF).
- **Founder verdict:** AMBIGUOUS

### 5. `q17_02841` (v20 train)
- **Question:** poa, VAT ya dawa ni asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **Shown fact 2:** Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).
- **Founder verdict:** OK-ABSTAIN

### 6. `q17_02849` (v20 train)
- **Question:** poa, PAYE kwa mshahara wa mwaka mzima ni ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.
- **Shown fact 2:** paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)). 'Form P9' is Kenyan (KRA) terminology -- Tanzania's TRA has no form by that name; do not use it.
- **Founder verdict:** OK-ABSTAIN

### 7. `q17_15278` (v20 train)
- **Question:** paye ya mfanyakazi wa kidiplomasia ni kiasi gani
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- **Shown fact 2:** PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
- **Founder verdict:** OK-ABSTAIN

### 8. `q17_15285` (v20 train)
- **Question:** poa, PAYE ya mchezaji wa mpira wa kulipwa ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- **Shown fact 2:** PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha zilizokokotolewa kisheria; si mshahara wa msingi pekee. Posho ya kurudisha gharama tu haihesabiwi. Thibitisha na TRA.
- **Founder verdict:** OK-ABSTAIN

### 9. `q17_15311` (v20 train)
- **Question:** Kima cha chini cha mshhara cha mlinzi wa kampuni binafsi ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wengine wa nyumbani); cha juu ni TZS 765,900 (sekta ya nishati, kampuni za kimataifa). TZS 175,000 ni kiwango cha kilimo na cha sekta yoyote isiyotajwa kwenye Agizo, si cha chini kabisa.
- **Shown fact 2:** gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month
- **Founder verdict:** OK-ABSTAIN

### 10. `q17_15391` (v20 train)
- **Question:** Rtani ya VAT kwa duka la dawa inawasilishwa lini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same date VAT itself becomes payable
- **Shown fact 2:** vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s.5(5)). The standard 18% VAT rate is split: the withholding agent remits 6% to TRA and the supplier receives the remaining 12% (the statute states this 12% expressly).
- **Founder verdict:** BAD-LABEL

### 11. `q17_15396` (v20 train)
- **Question:** Kizingiti cha VAT kwa msanii ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6.
- **Shown fact 2:** Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- **Founder verdict:** AMBIGUOUS

### 12. `q17_15399` (v20 train)
- **Question:** Kzingiti cha VAT kwa msanii ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6.
- **Shown fact 2:** Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12.
- **Founder verdict:** AMBIGUOUS

### 13. `q17_15405` (v20 train)
- **Question:** habari, adhabu ya NSSF kwa kampuni ya serikali ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions
- **Shown fact 2:** Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- **Founder verdict:** AMBIGUOUS

### 14. `q17_15460` (v20 train)
- **Question:** poa, ada ya ritani ya mwaka ya kampuni ya kilimo ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Shown fact 2:** business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name active) is TZS 5,000. This is separate from the initial application/registration fee, which is TZS 15,000.
- **Founder verdict:** BAD-LABEL

