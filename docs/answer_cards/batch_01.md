# ANSWER CARDS: BATCH 01 (DRAFT, for the founder's approval)

**Nothing here is served.** A card is served only after the founder records an approval below, and then only model-free. Each card was drafted from its fact's text alone, and passed the mechanical checks before being shown (`python scripts/answer_cards.py check 01`).
Each card is shown with the fact it is pinned to (`fact_sha256` = sha256 of the fact text + correct_value + primary_source): if the fact changes, the card is STALE and is never served until re-approved.

**How to approve:** edit this file, set `APPROVED: <your name>, <date>` under a card (or `CHANGES:` / `REJECT:` with the reason); the approval is then pinned into `batch_01.json` by a separate step. Nothing is approved by silence.

## card_001 — `sdl_rate` — register: business_market — churn: **medium**

**CARD (what a participant would read, before the authority line):**

> SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho. Kiwango hiki kimeanza tarehe 1 Julai 2023 (Sheria ya Fedha 2023 ilishusha kutoka asilimia 4). Kinahusu waajiri wenye wafanyakazi 10 au zaidi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- merged with sdl_rate_2025 (2026-08-17, duplicate-key sweep) |
| effective date | 2023-07-01 |
| primary source | https://www.tra.go.tz/page/skills-development-levy-sdl |
| verified_by | Finance Act 2023 -- changed from 4% to 3.5%; PWC Tax Summaries 2025 |
| fact_sha256 | `d0f3b2a646c083a4c3fce2744a36af86df8641e8d5ea51dabb65d089d33f2b72` |
| card_sha256 | `043700f20313552e5c374e038d134604b296b9edaf6353eb246b5bd4a903fd5e` |

**The fact it is drawn from (side by side):**

> SDL rate is 3.5% of total gross monthly emoluments (VETA Act Cap.82 R.E.2023 s.14(2)-(3): wages, salary, leave pay, sick pay, bonus, commission, gratuity and allowances; the Act names no benefit in kind) effective 1 July 2023 (Finance Act 2023 reduced from 4%). Minimum 10 employees threshold applies.

correct_value: `3.5%`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_002 — `sdl_threshold` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara. Kizingiti cha wafanyakazi 4 hakitumiki tena; kilibadilishwa kuwa 10 na Sheria ya Fedha 2021.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2021-07-01 |
| primary source | https://www.tra.go.tz/page/skills-development-levy-sdl |
| verified_by | Finance Act 2021 — changed threshold from 4 to 10 |
| fact_sha256 | `37f9aa33b00771a320bcf9ce1200d8eb82cc718e6874cf6c48624c7605ba0445` |
| card_sha256 | `97c3d4482bef1ffe0cc26931cd85e9bd573fb468dc9a7bbe02ddadd477172703` |

**The fact it is drawn from (side by side):**

> SDL applies to employers with 10 or more employees on Mainland Tanzania — NOT 4 employees

correct_value: `10 employees`

**Note for the reviewer:** The year 2021 matches the fact's effective_date (2021-07-01). That it was the FINANCE ACT 2021 that changed the threshold from 4 to 10 is stated in the fact's verified_by field, not in the fact text itself.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_003 — `sdl_payer` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2023-07-01 |
| primary source | Vocational Education and Training Act, Cap.82 R.E.2023, s.14(2): 'The levy shall be the sum of money equal to three point five per centum of the total gross monthly emoluments payable BY THE EMPLOYER to his employees' |
| verified_by | Direct read (2026-09-02) of VETA Act Cap.82 R.E.2023 PDF, s.14(2) -- the levy is defined and imposed as an amount payable by the employer; no provision anywhere in ss.14-19 makes any part of it deductible from employee emoluments. Cross-checked against TRA's own SDL page. |
| fact_sha256 | `f343389d17035d71d191a23cddde8014a62d7fcca942184ced371590b08750c7` |
| card_sha256 | `6886d5402fbba4dbb1eec22e426fe57ad028d57fe4ca8cb145233f0272555d1c` |

**The fact it is drawn from (side by side):**

> SDL is paid by the employer only — NOT deducted from employee wages

correct_value: `Employer only — not from employee`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_004 — `paye_bands_monthly_2025_26` — register: formal — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED**

**CARD (what a participant would read, before the authority line):**

> Viwango vya PAYE kwa mwezi, mwaka 2025/26, ni vitano: TZS 0 hadi 270,000 ni asilimia 0; TZS 270,001 hadi 520,000 ni asilimia 8; TZS 520,001 hadi 760,000 ni asilimia 20; TZS 760,001 hadi 1,000,000 ni asilimia 25; zaidi ya TZS 1,000,000 ni asilimia 30.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Income Tax Act Cap.332 R.E.2023, First Schedule para 1(1) -- same statute-tier grounding as paye_all_bands_sequence, this key adds the 'no TZS 26,000 personal relief' claim and the 2025/26-year framing |
| verified_by | PWC Tax Summaries Tanzania (reviewed Jan 2026); Habib Advisory Tax Guide 2025/26; upgraded to statute-tier 2026-09-02 via direct read of Income Tax Act Cap.332 R.E.2023's First Schedule para 1(1) -- see paye_all_bands_sequence for the full quoted annual table and the FA2024/2025/2026 non-amendment c |
| fact_sha256 | `6e1ce37798a803a110927dc17b611b6c8b057074e8ff255abc5bd8b68c7d436a` |
| card_sha256 | `84e3b4b1eaea533a947736aa2a9c3e086dc9bbde7cca9f07197e9da502bdb118` |

**The fact it is drawn from (side by side):**

> PAYE monthly bands 2025/26: Band 1: 0-270,000=0%; Band 2: 270,001-520,000=8%; Band 3: 520,001-760,000=20%; Band 4: 760,001-1,000,000=25%; Band 5: above 1,000,000=30%. No personal relief of TZS 26,000 exists.

correct_value: `0%/8%/20%/25%/30% — confirmed PWC Jan 2026`

**Note for the reviewer:** Only the five bands are stated: this fact lists bands, not the base amounts or the 'excess over' wording (those live in other facts). No personal-relief claim here: see card_005. HIGH CHURN: R28 current-version check required.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_005 — `paye_personal_relief` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED**

**CARD (what a participant would read, before the authority line):**

> Tanzania haina punguzo tofauti la kibinafsi (personal relief) kwenye PAYE. Bendi ya kwanza ya asilimia 0, yaani TZS 270,000 za kwanza kwa mwezi, ndiyo kiasi kisicholipiwa kodi. Namba za TZS 26,000 au TZS 27,000 za personal relief si sahihi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, absence-of-provision, 2026-09-02) -- was CONFIRMED (portal-tier citation only) |
| effective date | 2025-07-01 |
| primary source | Income Tax Act, Cap.332 R.E.2019 (no personal relief provision found); Finance Acts 2022, 2023, 2024, 2025, 2026 (none introduces one) |
| verified_by | PWC Tanzania Individual Tax Summary Jan 2026 + Habib Advisory 2025/26 — NO personal relief line item exists | Backfilled 2026-09-02, sync-gap: this session's Tier 1 pass (PROGRESS.md, 2026-09-01) recorded 'confirmed by direct search of Cap.332 AND all five Finance Acts 2022-2026, no relief provision |
| fact_sha256 | `2463be525fdf0769a81a8dde97d7bbb5cc73b6e1cea9fb2d4b7311e50af909b9` |
| card_sha256 | `935cf4a7d5776ba65ae60f86b7b0bd0c7f01aa1c43b8cc2dce240815694cc8af` |

**The fact it is drawn from (side by side):**

> Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS 26,000 and TZS 27,000 'personal relief' figures are WRONG.

correct_value: `No personal relief — 0% band on first TZS 270,000/month`

**Note for the reviewer:** HIGH CHURN (it stands or falls with the bands): R28 current-version check required.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_006 — `paye_remittance_deadline` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Mwajiri analipa TRA PAYE aliyokata ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Income Tax Act Cap.332 R.E.2023 (tra.go.tz/images/uploads/acts/The_Income_Tax_Act.pdf), s.109(1) (withholding agent pays within seven days after the end of each calendar month) read with s.104 (employer withholds). TRA's own withholding page (captured 2026-07-01) says the same. s.109(2) (monthly statement) is worded awkwardly and is deliberately NOT stated: confirm with TRA. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: Finance Acts 2024 (No.6), 2025 (No.11) and 2026 (No.2) read in full for amendments to the cited sections: none changes them |
| fact_sha256 | `3b8dcdb692292c4a293888c0b59366eb17b403aef41b0d977fb55c7646c4e6f9` |
| card_sha256 | `a930dddae4d5c100a08b2a2292705898cb18f96d4d399ca85ba413f7dd5293a1` |

**The fact it is drawn from (side by side):**

> PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.

correct_value: `by the 7th of the following month (within 7 days after month end)`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_007 — `nssf_total_rate` — register: business_market — churn: **medium**

**CARD (what a participant would read, before the authority line):**

> Mchango wa NSSF ni asilimia 20 ya mshahara ghafi: asilimia 10 ni sehemu ya mwajiri na asilimia 10 ni sehemu ya mfanyakazi.

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, re-read in R.E.2023 on 2026-10-05) |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd3 |
| fact_sha256 | `292f24884f8943908ca01653e9488c15bc90d375931783b4d343efd3c08e1c51` |
| card_sha256 | `860bdc3110be7a27d3c8785dea7c5ba0b8a73877be36d810b1d7fd1ac019ef43` |

**The fact it is drawn from (side by side):**

> NSSF total contribution is 20% of gross wage (10% employer + 10% employee)

correct_value: `20% total (10+10)`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_008 — `nssf_employer_rate` — register: business_market — churn: **medium**

**CARD (what a participant would read, before the authority line):**

> Sehemu ya mwajiri ya NSSF ni asilimia 10 ya mshahara ghafi, si asilimia 6.

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, re-read in R.E.2023 on 2026-10-05) |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd3 |
| fact_sha256 | `b2602d0f4f10a2c25e5cd24244909b317e7f2db381b750f4587ae39800ab3cc7` |
| card_sha256 | `3c1c31b0d7781b4dc18f3a78980d3476f21062ea0f3704b1709dd632bb208291` |

**The fact it is drawn from (side by side):**

> NSSF employer contribution is 10% of gross wage — NOT 6%

correct_value: `10% employer`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_009 — `nssf_payment_deadline` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi ambao michango hiyo inahusu. Mchango usiolipwa ndani ya muda huo unatozwa adhabu ya asilimia 5 kwa kila mwezi au sehemu ya mwezi (Sheria ya NSSF).

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- grounded against primary Act text, hedge removed |
| effective date | not recorded in the fact (none invented) |
| primary source | NSSF Act, Cap.50 R.E.2023, s.14(1) and (3) |
| verified_by | Direct read (2026-09-02) of NSSF Act Cap.50 R.E.2015 s.14, cached locally at data/source_documents/nssf/nssf_act_cap50.pdf: "A contributing employer shall pay contributions to the Fund... within one month after the end of the month in respect of which the contributions are due and payable" (s.14(1)) |
| fact_sha256 | `6d61c8f34f0856b50669237c28b8b233ed924796c1e0356e022f5b5283b2c2b4` |
| card_sha256 | `940959b88b5cdcf2ff096f196d206307c361c702efbd215fe5e9e80eeeeee1c4` |

**The fact it is drawn from (side by side):**

> NSSF contributions are due "within one month after the end of the month in respect of which the contributions are due and payable" (NSSF Act Cap.50 s.14(1)) -- i.e. employers must remit within one calendar month of the payroll month ending. A contribution unpaid within that period draws a 5% per-month-or-part-month penalty (s.14(3)).

correct_value: `Within one month after the payroll month ends (NSSF Act Cap.50 s.14(1)); 5%/month penalty if late (s.14(3))`

**Note for the reviewer:** Overlaps card_010 on purpose: two question shapes (the deadline; the penalty) for the same primary text. Cites no section number (R44).

APPROVED: 
CHANGES: 
REJECT: 

---

## card_010 — `nssf_penalty` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Adhabu ya kuchelewa kulipa NSSF ni asilimia 5 kwa mwezi ya michango ambayo haijalipwa (Sheria ya NSSF).

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, 2026-10-05) -- was portal-only, and that portal route (nssf.go.tz/pages/payment-of-contributions) returns HTTP 500 |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, s.14(3) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd3 |
| fact_sha256 | `fb698b0f592c3923525c74e0e8d80f2dad912208925ebd664ee88677f7cb221a` |
| card_sha256 | `7f8d359d3a5a59307b5bb0c5b8fb7383073123f0710d75d42b6355e282b80a2f` |

**The fact it is drawn from (side by side):**

> NSSF late payment penalty is 5% per month of unpaid contributions

correct_value: `5% per month`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_011 — `wcf_contribution_base` — register: formal — churn: **medium**

**CARD (what a participant would read, before the authority line):**

> Michango ya WCF hukokotolewa kwa mapato ya kila mwaka ya wafanyakazi: mshahara wa msingi pamoja na posho nyingine zisizobadilika zinazolipwa kila mwezi pamoja na mshahara, si fedha taslimu pekee. Kiwango cha sasa ni asilimia 0.5 kwa mujibu wa WCF. Michango hii haikatwi kwenye mshahara wa mfanyakazi.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Workers Compensation Act, Cap.263 R.E.2023, ss.60(1), 73(1)(a), 74(1),(7); Workers Compensation Regulations 2016 (GN 185/2016) regs 3, 11, 13; WCF contribution page https://www.wcf.go.tz/pages/contribution (captured 2026-11-24T08:31:54Z) |
| verified_by | Act: data/source_documents/wcf/wca_cap263_re2023_osg.pdf (assert_edition 'R.E. 2023'). s.74(1) 'according to a tariff of assessment calculated on the basis of the percentage of the annual earnings of the employer's employees as the Board may ... deem necessary'; s.73(1)(a) the annual return shows 't |
| fact_sha256 | `e1238e69c7c2f8b42ee39583bbb5ed4ce7c4e119fc6f6fa13889cbb5f069a99b` |
| card_sha256 | `d3c22886b18e0b3062875bd2c1d0515f1336a8f02eaf6151c62b1b3c0bb274ea` |

**The fact it is drawn from (side by side):**

> Msingi wa michango ya WCF ni MAPATO YA KILA MWAKA (annual earnings) ya wafanyakazi: kiasi anacholipa mwajiri kwa wafanyakazi wake, kinachojumuisha mshahara wa msingi NA posho nyingine ZISIZOBADILIKA zinazolipwa kila mwezi pamoja na mshahara (Kanuni za Fidia kwa Wafanyakazi, 2016); si 'fedha taslimu' tu. Ritani ya mwaka inaonyesha mapato hadi kiwango cha juu ambacho Waziri anaweza kukitangaza kwenye Gazeti (Sheria ya Fidia kwa Wafanyakazi). Kiwango (tariff) cha asilimia kinatolewa na Mkurugenzi Mkuu kwa kuzingatia mapato na kiwango cha hatari; kiwango cha sasa ni asilimia 0.5 kwa mujibu wa WCF. Michango ya mwezi hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi huo. Mwajiri haruhusiwi kukata mchango huu kutoka kwenye mshahara wa mfanyakazi (Sheria ya Fidia kwa Wafanyakazi). Thibitisha na WCF. (English: the base is annual earnings = basic salary plus fixed monthly allowances paid with it, not cash only; the rate is 0.5% per WCF; paid monthly; the employer may not deduct it from the employee's earnings.)

correct_value: `WCF base = earnings (basic salary + fixed monthly allowances), not cash only; 0.5% per WCF; monthly; no deduction from the employee`

**Note for the reviewer:** Founder (2026-12-04): approve. The rate-only fact `wcf_rate_0_5_percent_confirmed` is status PARTIAL and was NOT used; this base fact carries 0.5% itself and is CONFIRMED. Effective date not recorded in the fact: none is invented. MEDIUM churn (the tariff is set by the Director-General).

APPROVED: 
CHANGES: 
REJECT: 

---

## card_012 — `wcf_new_employer_registration` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 tangu amwajiri mfanyakazi wake wa kwanza.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2015-07-01 |
| primary source | Workers Compensation Act Cap.263 R.E.2023, s.71(1) (employer registration obligation, timing delegated to 'the prescribed period') -- the specific 30-day figure is stated directly on https://www.wcf.go.tz/faqs: 'Mwajiri aliyekuwepo baada tarehe 01 Julai 2015, anawajibika kujisajili kwenye mfuko ndani ya siku thelathini (30) baada ya kuajiri mfanyakazi wa kwanza' |
| verified_by | Direct read (2026-09-02) of Workers Compensation Act Cap.263 R.E.2023 PDF (elibrary.osg.go.tz, the Office of the Solicitor General's e-library -- tanzlii and wcf.go.tz/kazi.go.tz do not host the Act text itself), s.71(1): the registration duty exists in the Act but the deadline is delegated to 'the  |
| fact_sha256 | `6fc6dc1db7b76e9105e3cbd3420bd6eddf5131289df2d500577b06e9699a2e0f` |
| card_sha256 | `ed620f65ee68a8702adb04d63c171a7686e450f2b343704335baa1118ff10828` |

**The fact it is drawn from (side by side):**

> A new employer must register with WCF within 30 days of hiring their first employee

correct_value: `30 days from first hire`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_013 — `wcf_accident_reporting_deadline` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Mfanyakazi akiumia kazini, anamjulisha mwajiri wake ndani ya siku 2 za kazi. Mwajiri anaijulisha WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa ajali imetokea, si tangu tarehe ya ajali.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- corrected 2026-11-16 (see correction_note) |
| effective date | GN 185/2016 published 2016-05-27; Act text as at R.E.2023 |
| primary source | Workers Compensation Act Cap.263 R.E.2023, s.34(1): 'an employer shall, within seven days after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred, report the accident to the Director-General' | Workers' Compensation Regulations 2016 (GN 185/2016), Reg.15(1) employee to employer within 2 working days; Reg.15(2) employee may notify  |
| verified_by | Direct read (2026-09-02) of Workers Compensation Act Cap.263 R.E.2023 PDF, s.34(1) -- the Act's own text says 'seven days' without the word 'working'; WCF's live FAQ (wcf.go.tz/faqs, re-fetched same day) states 'siku saba (7) za kazi' (7 WORKING days) explicitly. Both cited; the 'working' qualifier  |
| fact_sha256 | `7a7690ef08f6ce872c66aeaa98751a093cf87eca4192af857871078fac4baff0` |
| card_sha256 | `40670ca8a60c4775aa2eef025a71ac1ccdc08cb25a299825d3766aeebe691195` |

**The fact it is drawn from (side by side):**

> Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali (au ajue ajali) -- SI tangu tarehe ya ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.

correct_value: `None`

**Note for the reviewer:** Founder (2026-12-04): approve 'siku 7'. The Act says 'seven days' and GN 185/2016 says 'seven working days' for the employer's report; RULE (R2, amended): when an Act and its Regulation disagree, the card uses the stricter / shorter deadline, and the discrepancy is recorded. Here 'siku 7' (calendar) is the shorter one; 'za kazi' is not added to it.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_014 — `annual_leave_days` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, sikukuu zilizo ndani zikihesabiwa, na mfanyakazi analipwa mshahara wake. Mwajiri anapanga ichukuliwe ndani ya miezi 6 baada ya mzunguko, au miezi 12 kwa ridhaa ya mfanyakazi na sababu ya kiutendaji (Sheria ya Ajira na Mahusiano Kazini, ELRA).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Employment and Labour Relations Act Cap.366 (TanzLII consolidation 'Legislation as at 31 December 2023', media.tanzlii.org source file 382795, revised and consolidated as at 30 November 2019), 'Annual leave', s.32(1)-(4) TanzLII = s.31 R.E.2019. TanzLII numbers this section one higher (s.32); the R.E. 2019 number is the one Act 4 of 2025 and the courts use. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: not amended by Act 4 of 2025 |
| fact_sha256 | `729523bf0b8587a27aa0580ff829b75847699ae65c7dfa68fab4a963802c2d96` |
| card_sha256 | `14c73968c1060c7668e9bb335e8b6d4effac6b28bf8347104901fccbd90de411` |

**The fact it is drawn from (side by side):**

> Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake. Mwajiri apange ichukuliwe ndani ya miezi 6 baada ya mzunguko, au miezi 12 kwa ridhaa ya mfanyakazi na sababu ya kiutendaji (ELRA).

correct_value: `at least 28 consecutive days per leave cycle, paid, public holidays included; to be taken within 6 months (12 with consent)`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_015 — `maternity_leave_days` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Likizo ya uzazi ni siku 84 zenye malipo. Ni siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja, na siku 84 za ziada mtoto akifa ndani ya mwaka. Mfanyakazi atoe notisi miezi 3 kabla ya tarehe ya kujifungua pamoja na cheti cha daktari, na asifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Employment and Labour Relations Act Cap.366 (TanzLII consolidation 'Legislation as at 31 December 2023', media.tanzlii.org source file 382795, revised and consolidated as at 30 November 2019), 'Maternity leave', s.34(1),(3),(6),(7) TanzLII = s.33 R.E.2019. TanzLII numbers this section one higher (s.34); the R.E. 2019 number is the one Act 4 of 2025 and the courts use. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: Act 4 of 2025 s.8 adds subsection (8) (premature birth) and renumbers the later subsections; subsections (6)-(7) are unchanged. See maternity_leave_premature_birth. |
| fact_sha256 | `3fcd919e2375f0d63f0f0d1467d46b16cc4cb07350c4575f803602984baed269` |
| card_sha256 | `368dd29ce937520578184112204ea57b183a03ed2b83fe52b17f4645768ce956` |

**The fact it is drawn from (side by side):**

> Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).

correct_value: `84 paid days; 100 for multiple births; +84 if the child dies within a year; 3 months' notice with medical certificate`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_016 — `maternity_leave_premature_birth` — register: formal — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Mtoto akizaliwa kabla ya wakati, mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kama ilivyorekebishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Labour Laws (Amendments) Act, 2025 (Act No. 4 of 2025, Gazette Supplement No. 4 Vol. 106 of 14 March 2025; text read from the National Assembly's copy at polis.bunge.go.tz and confirmed word-for-word identical to the FB Attorneys scan), s.8 (adds s.33(8) of Cap.366 R.E.2019). |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: this IS the amendment; the 2023 consolidation predates it |
| fact_sha256 | `57b5aff7c7898d235a0825f4e8cadc2d4481839d4e472159f0195d1999302012` |
| card_sha256 | `15c8d60985f71b764cd56f86911dbf48a92235ac01581153de957fbf8f5bacfe` |

**The fact it is drawn from (side by side):**

> Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).

correct_value: `premature birth: paid leave from birth until completion of 40 weeks of pregnancy, plus the 84 days within the leave cycle`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_017 — `paternity_leave_days` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia kuna siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto, au kifo cha mke au mume, mzazi, babu au bibi, mjukuu au ndugu (ELRA, kama ilivyorekebishwa mwaka 2025).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Employment and Labour Relations Act Cap.366 (TanzLII consolidation 'Legislation as at 31 December 2023', media.tanzlii.org source file 382795, revised and consolidated as at 30 November 2019), 'Paternity and other forms of leave', s.35(1) TanzLII = s.34 R.E.2019; Labour Laws (Amendments) Act, 2025 (Act No. 4 of 2025, Gazette Supplement No. 4 Vol. 106 of 14 March 2025; text read from the National A |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: amended by Act 4 of 2025 s.9, applied here |
| fact_sha256 | `050c532065c54f44eb1f106756c586d1c1606f26fcb74cd31eb02053b4377592` |
| card_sha256 | `00138e108752ed7c80ff555b767a94fdb825e52115e1cf02e28e7d55bb53bd1e` |

**The fact it is drawn from (side by side):**

> Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).

correct_value: `3 paid days within 7 days of birth (7 days if premature); 4 paid days for a child's sickness/death or a close relative's death`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_018 — `gn605a_effective_date` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED**

**CARD (what a participant would read, before the authority line):**

> Kima cha chini cha mshahara kwa sekta binafsi kinatolewa na Amri ya GN 605A, iliyoanza kutumika tarehe 1 Januari 2026. Ili kujua kiwango cha sekta yako, tazama Amri hiyo.

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2026-01-01 |
| primary source | https://tanzlii.org/akn/tz/act/gn/2025/605a/eng@2025-10-13 |
| verified_by | TanzLII gazette |
| fact_sha256 | `6736e83bd9409a2fdb8847ad5699a5efa17e63af4d8090f458ca9835c2a140b6` |
| card_sha256 | `79ce3ac85be989d86b25e8f72ad869da02382ff9155e7c260575189bc1deb150` |

**The fact it is drawn from (side by side):**

> GN 605A Private Sector Wage Order came into effect on 1 January 2026

correct_value: `1 January 2026`

**Note for the reviewer:** Founder (2026-12-04): approve as a POINTER ONLY. No sector-rate cards until those facts have verified_by (`GN605A_key_sector_rates` is LOCKED with none) (R5). HIGH CHURN: R28 current-version check required.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_019 — `domestic_worker_minimum_wage` — register: rural_conversational — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED**

**CARD (what a participant would read, before the authority line):**

> Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani kwa mwezi, kwa GN 605A kuanzia tarehe 1 Januari 2026, ni: anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; maafisa wenye stahili TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Labour Institutions (Minimum Wage for Private Sector) Order, 2025, GN 605A of 2025, Second Schedule item 4 'Domestic Work or Services' (a)-(d) (tanzlii.org, media.tanzlii.org source file 381234); in force 1 January 2026; First Schedule lists 'Domestic work or services' as sector 4. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: GN 605A revoked GN 687 of 2022. The chike rules engine's wage_schedule rows for sector 4 match these figures exactly (checked). |
| fact_sha256 | `eec7544bc45f5618d59636b2e32ad4d2714518db837226fc59020135cc69f4e4` |
| card_sha256 | `4fba29aa6f9d2fb4859bc465c87059dc6f9131cf42737a23165b569ced8d91a5` |

**The fact it is drawn from (side by side):**

> Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; na maafisa wenye stahili (entitled officers) TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.

correct_value: `TZS 328,000 / 265,000 / 160,000 / 80,000 per month by category`

**Note for the reviewer:** HIGH CHURN (a wage): R28 current-version check required against the current GN 605A text.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_020 — `tin_apply_deadline` — register: business_market — churn: **low**

**CARD (what a participant would read, before the authority line):**

> Anayeanza biashara anaomba Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze biashara, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote, na raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Tax Administration Act Cap.438 R.E.2023 (tra.go.tz/images/uploads/acts/Tax_Administration_Act.pdf), s.22(1),(2),(3),(4) and s.24(1),(3). |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: Finance Acts 2024 (No.6), 2025 (No.11) and 2026 (No.2) read in full for amendments to the cited sections: none changes them |
| fact_sha256 | `d76766bf30869ac7b5b975a3bdf25b5d71cd6da28d147be4f5d7c9e9d91506b8` |
| card_sha256 | `7d7060497ba83980ebbbe3daebd7e605d8c36d71cbf70e69effcdfd31aeebe11` |

**The fact it is drawn from (side by side):**

> Nitapataje TIN? Anayeanza biashara aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze biashara, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).

correct_value: `apply within 15 days of starting business; one TIN per person; may be issued within 7 days`

APPROVED: 
CHANGES: 
REJECT: 

---

## card_021 — `vat_registration_threshold` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED**

**CARD (what a participant would read, before the authority line):**

> Kizingiti cha kusajiliwa VAT ni TZS 200,000,000 kwa mwaka AU TZS 100,000,000 kwa miezi 6 (Kanuni za VAT, GN 448Y ya 2023).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- re-sourced 2026-08-31 (see correction_note on vat_threshold_200m_july2024_increase) |
| effective date | 2023-07-01 |
| primary source | Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015), made under VAT Act Cap.148 s.94/s.28(4) |
| verified_by | Direct read of GN 448Y/2023 (tra.go.tz) and the original GN 225/2015 Reg.14 (tanzlii.org), 2026-08-31. GN 448Y s.4: "deleting the phrase 'one hundred million shillings' and substituting for it the phrase 'two hundred million shillings'" -- confirmed against Reg.14's original 2015 text (100M). Commen |
| fact_sha256 | `9175eb78189d3cf278f73446c4c31c538d938db2a84f896fe35dce93da316b95` |
| card_sha256 | `0a560ca34de8f5a6d218b6f5c9bbe0a37e2731e86bf0725796a7cb34e2d0b150` |

**The fact it is drawn from (side by side):**

> VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months

correct_value: `TZS 200M/year or TZS 100M/6 months`

**Note for the reviewer:** Founder (2026-12-04): citing GN 448Y is correct. R2 is AMENDED to 'the instrument that sets the figure (Act or GN, with year)'. HIGH CHURN: R28 current-version check required.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_022 — `vat_standard_rate` — register: business_market — churn: **medium**

**CARD (what a participant would read, before the authority line):**

> Kiwango cha kawaida (standard rate) cha VAT Tanzania ni asilimia 18. Hakijabadilika tangu 2015 na hakijawahi kuwa asilimia 14 (Sheria ya VAT).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (18% general rate, primary); 16% carve-out CONFIRMED-SECONDARY -- corrected 2026-08-29 (see correction_note) |
| effective date | 2015-07-01 (18% general rate); 2025-09-01 (16% carve-out) |
| primary source | VAT Act, Cap. 148, s.5(1) (18% general rate — read directly); Finance Act 2025 B2C e-payment VAT provision effective 1 Sep 2025 per EY/KPMG/Global VAT Compliance Finance Act 2025 summaries — the Finance Act 2025 provision's own text could not be rendered this pass, so the 16% carve-out itself remains one hop removed even though the 18% general rate is now primary-confirmed |
| verified_by | VAT Act Cap.148 s.5(1), direct read, 2026-08-29 (18% general rate — primary); 16% carve-out per CLAUDE.md §11 / EY Tanzania Finance Act 2025 analysis / KPMG Tax News Flash Oct 2025 (secondary — not yet independently confirmed against Finance Act 2025's own text) |
| fact_sha256 | `285b3dd2fb1677c135e5508b84ab3f6a238a836cf1f169df6b09d3d4c999ef09` |
| card_sha256 | `b739ca93571a43b7bdc50914868d0f034819de9c7d38c936154690b48fb144f0` |

**The fact it is drawn from (side by side):**

> Tanzania's GENERAL VAT standard rate is 18% — unchanged since 2015 (VAT Act, Cap.148, s.5(1)). It was NEVER 14%. EXCEPTION: effective 1 September 2025 (Finance Act 2025), a narrower 16% rate applies specifically to B2C taxable supplies made to a person in Mainland Tanzania who is NOT VAT-registered, where payment is made through a bank or electronic payment system approved by the Commissioner General — this is a transaction-specific carve-out, not a general rate change, and does not apply to B2B, exports, or cash transactions.

correct_value: `18% general standard rate (s.5(1), unchanged since 2015); 16% narrow carve-out for B2C sales to unregistered customers paid via approved e-payment channel, effective 1 Sep 2025`

**Note for the reviewer:** Founder (2026-12-04): approve 18%, worded as the STANDARD rate (kiwango cha kawaida). The 16% B2C e-payment carve-out is DELIBERATELY OMITTED (CONFIRMED-SECONDARY, R4/R28) and its primary-source question is in docs/r28_queue.md. MEDIUM churn.

APPROVED: 
CHANGES: 
REJECT: 

---
