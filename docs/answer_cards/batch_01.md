# ANSWER CARDS: BATCH 01 (21 approved by the founder, 1 draft)

**Nothing here is served.** A card is served only after the founder's approval is recorded, and then only model-free, and nothing reads this folder yet. Each card was drafted from its fact's text alone and passed the mechanical checks (`python scripts/answer_cards.py check 01`).
Each card is shown with the fact it is pinned to (`fact_sha256` = sha256 of the fact text + correct_value + primary_source): if the fact changes, the card is STALE and is never served until re-approved. An approval is pinned to the card text AND the fact.

## card_001 — `sdl_rate` — register: business_market — churn: **medium** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho. Kiwango hiki kimeanza tarehe 1 Julai 2023 (Sheria ya Fedha 2023 ilishusha kutoka asilimia 4). Kinahusu waajiri wenye wafanyakazi 10 au zaidi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- merged with sdl_rate_2025 (2026-08-17, duplicate-key sweep) |
| effective date | 2023-07-01 |
| primary source | https://www.tra.go.tz/page/skills-development-levy-sdl |
| verified_by | Finance Act 2023 -- changed from 4% to 3.5%; PWC Tax Summaries 2025 | R28 2026-12-04 (founder, 'every Finance-Act-driven card against Finance Act 2026'): UNCHANGED by Finance Act 2026: its only amendment to the Vocational Education and Training Act Cap.82 is s.98 (s.19(1), the funding wording); the levy provision s.14 is not touched. Source: Finance Act 2026 (No. 2 of 2026; s.2: in operation on 1 July 2026; tra.go.tz |
| fact_sha256 | `d0f3b2a646c083a4c3fce2744a36af86df8641e8d5ea51dabb65d089d33f2b72` |
| card_sha256 | `043700f20313552e5c374e038d134604b296b9edaf6353eb246b5bd4a903fd5e` |

**The fact it is drawn from (side by side):**

> SDL rate is 3.5% of total gross monthly emoluments (VETA Act Cap.82 R.E.2023 s.14(2)-(3): wages, salary, leave pay, sick pay, bonus, commission, gratuity and allowances; the Act names no benefit in kind) effective 1 July 2023 (Finance Act 2023 reduced from 4%). Minimum 10 employees threshold applies.

correct_value: `3.5%`

---

## card_002 — `sdl_threshold` — register: business_market — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2021-07-01 |
| primary source | https://www.tra.go.tz/page/skills-development-levy-sdl |
| verified_by | Finance Act 2021 — changed threshold from 4 to 10 | R28 2026-12-04 (founder, 'every Finance-Act-driven card against Finance Act 2026'): UNCHANGED by Finance Act 2026: Part XXVII amends only s.19(1) of Cap.82 (s.98). Source: Finance Act 2026 (No. 2 of 2026; s.2: in operation on 1 July 2026; tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2026.pdf, cached). |
| fact_sha256 | `37f9aa33b00771a320bcf9ce1200d8eb82cc718e6874cf6c48624c7605ba0445` |
| card_sha256 | `6c1d452399c879e612862d84593a195201631feef76b882515438f6c0731a209` |

**The fact it is drawn from (side by side):**

> SDL applies to employers with 10 or more employees on Mainland Tanzania — NOT 4 employees

correct_value: `10 employees`

**Note for the reviewer:** Trimmed 2026-12-04 (founder): the 'threshold 4 / Finance Act 2021' sentence is gone: a card states the fact only (R2 amended).

---

## card_003 — `sdl_payer` — register: business_market — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2023-07-01 |
| primary source | Vocational Education and Training Act, Cap.82 R.E.2023, s.14(2): 'The levy shall be the sum of money equal to three point five per centum of the total gross monthly emoluments payable BY THE EMPLOYER to his employees' |
| verified_by | Direct read (2026-09-02) of VETA Act Cap.82 R.E.2023 PDF, s.14(2) -- the levy is defined and imposed as an amount payable by the employer; no provision anywhere in ss.14-19 makes any part of it deductible from employee emoluments. Cross-checked against TRA's own SDL page. | R28 2026-12-04 (founder, 'every Finance-Act-driven card against Finance Act 2026'): UNCHANGED by Finance Act 2026: Part XXVII amends only s.19(1) |
| fact_sha256 | `f343389d17035d71d191a23cddde8014a62d7fcca942184ced371590b08750c7` |
| card_sha256 | `6886d5402fbba4dbb1eec22e426fe57ad028d57fe4ca8cb145233f0272555d1c` |

**The fact it is drawn from (side by side):**

> SDL is paid by the employer only — NOT deducted from employee wages

correct_value: `Employer only — not from employee`

---

## card_004 — `paye_bands_monthly_2025_26` — register: formal — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2021-07-01 (rates in effect since 1 July 2021 per TRA's 2025/26 guide; unchanged by Finance Act 2026, in operation 1 July 2026; TRA live page 2026-12-04) |
| primary source | TRA, Taxes and Duties at a Glance 2025/26 (July 2025), section 4.0 Resident Individual Income Tax, monthly table (tra.go.tz/images/uploads/pages/TAXES_AND_DUTIES_AT_A_GLANCE_2025_2026.pdf, cached sha256 3f2b62ca...); Income Tax Act Cap.332 R.E.2023, First Schedule para 1(1), annual table: NIL to 3,240,000; 8% over 3,240,000; 240,000 + 20% over 6,240,000; 816,000 + 25% over 9,120,000; 1,536,000 + 30% over 12,000,000 (the monthly figures are these divided by 12). Finance Acts 2024, 2025 and 2026 read in full: none amends para 1(1). Re-checked 2026-12-04 against Finance Act 2026 (No. 2 of 2026; s |
| verified_by | R28 pass 2026-12-04: the TRA 2025/26 guide's monthly table AND the Income Tax Act R.E.2023 First Schedule para 1(1) (annual) read directly, and the monthly figures re-derived from the annual ones (/12); Finance Acts 2024-2026 searched for the band amounts: none. (Earlier: PWC Tanzania Individual Tax Summary reviewed Jan 2026; Habib Advisory 2025/26.) | R28 2026-12-04 (founder): UNCHANGED by Finance Act 2026 (para 1(1 |
| fact_sha256 | `0d72d7960a03684700097f235b4ad76cf61ea1bbe8fabaf7c8160d5aaa7e84cf` |
| card_sha256 | `a34c3e66cdd3903be3d47e6d8d54c7a67c2ca76bb8c453a47efa59e4ab794e68` |

**The fact it is drawn from (side by side):**

> PAYE monthly bands 2025/26: Band 1: 0-270,000=0%; Band 2: 270,001-520,000=8%; Band 3: 520,001-760,000=20%; Band 4: 760,001-1,000,000=25%; Band 5: above 1,000,000=30%. No personal relief of TZS 26,000 exists.

correct_value: `NIL / 8% / TZS 20,000 + 20% / TZS 68,000 + 25% / TZS 128,000 + 30% of the excess over the band floor (monthly; TRA 2025/26 guide s.4.0)`

**Note for the reviewer:** REWRITTEN 2026-12-04 (founder) in marginal form. R28 against Finance Act 2026 DONE (founder: the Act is in operation from 1 July 2026): para 1(1) of the First Schedule is not among the paragraphs it amends (2 and 4), and TRA's LIVE individual income tax page (captured 2026-12-04) prints the same monthly table with no year label. No 2026/27 'Taxes and Duties at a Glance' was found. So the label the sources support is 'in effect since 1 July 2021' (TRA's 2025/26 guide), not a fiscal year, and the card says that. HIGH CHURN: re-read TRA's page before every batch.

---

## card_005 — `paye_personal_relief` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Tanzania haina punguzo tofauti la kibinafsi (personal relief) kwenye PAYE. Bendi ya kwanza ya asilimia 0, yaani TZS 270,000 za kwanza kwa mwezi, ndiyo kiasi kisicholipiwa kodi.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, absence-of-provision, 2026-09-02) -- was CONFIRMED (portal-tier citation only) |
| effective date | 2025-07-01 |
| primary source | Income Tax Act, Cap.332 R.E.2019 (no personal relief provision found); Finance Acts 2022, 2023, 2024, 2025, 2026 (none introduces one) |
| verified_by | PWC Tanzania Individual Tax Summary Jan 2026 + Habib Advisory 2025/26 — NO personal relief line item exists | Backfilled 2026-09-02, sync-gap: this session's Tier 1 pass (PROGRESS.md, 2026-09-01) recorded 'confirmed by direct search of Cap.332 AND all five Finance Acts 2022-2026, no relief provision anywhere' after a direct read (2026-09-02) of the primary text, but the citation was never written into this object's o |
| fact_sha256 | `2463be525fdf0769a81a8dde97d7bbb5cc73b6e1cea9fb2d4b7311e50af909b9` |
| card_sha256 | `46ba7f501317d9cbeb85e228cb9931c01aed6342823dfabde04c6abb7e8d0334` |

**The fact it is drawn from (side by side):**

> Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS 26,000 and TZS 27,000 'personal relief' figures are WRONG.

correct_value: `No personal relief — 0% band on first TZS 270,000/month`

**Note for the reviewer:** Trimmed 2026-12-04 (founder): the 'TZS 26,000 / 27,000' rebuttal is gone. HIGH CHURN (it stands or falls with the bands; same R28 pass as card_004).

---

## card_006 — `paye_remittance_deadline` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mwajiri analipa TRA PAYE aliyokata ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Income Tax Act Cap.332 R.E.2023 (tra.go.tz/images/uploads/acts/The_Income_Tax_Act.pdf), s.109(1) (withholding agent pays within seven days after the end of each calendar month) read with s.104 (employer withholds). TRA's own withholding page (captured 2026-07-01) says the same. s.109(2) (monthly statement) is worded awkwardly and is deliberately NOT stated: confirm with TRA. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: Finance Acts 2024 (No.6), 2025 (No.11) and 2026 (No.2) read in full for amendments to the cited sections: none changes them | R28 2026-12-04 (founder, 'every Finance-Act-driven card against Finance Act 2026'): UNCHANGED by Finance Act 2026: the Income Tax Act sections it amends are ss.10, 33A, 44, 116, 118 and the First  |
| fact_sha256 | `3b8dcdb692292c4a293888c0b59366eb17b403aef41b0d977fb55c7646c4e6f9` |
| card_sha256 | `a930dddae4d5c100a08b2a2292705898cb18f96d4d399ca85ba413f7dd5293a1` |

**The fact it is drawn from (side by side):**

> PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.

correct_value: `by the 7th of the following month (within 7 days after month end)`

---

## card_007 — `nssf_total_rate` — register: business_market — churn: **medium** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mchango wa NSSF ni asilimia 20 ya mshahara ghafi: asilimia 10 ni sehemu ya mwajiri na asilimia 10 ni sehemu ya mfanyakazi.

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, re-read in R.E.2023 on 2026-10-05) |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd36059, 773,203 bytes, 50pp), confirmed the same edition BEFORE either was used. First Schedule, contribution period "(a)  |
| fact_sha256 | `292f24884f8943908ca01653e9488c15bc90d375931783b4d343efd3c08e1c51` |
| card_sha256 | `860bdc3110be7a27d3c8785dea7c5ba0b8a73877be36d810b1d7fd1ac019ef43` |

**The fact it is drawn from (side by side):**

> NSSF total contribution is 20% of gross wage (10% employer + 10% employee)

correct_value: `20% total (10+10)`

**Note for the reviewer:** Founder: 'drop si asilimia 6' applies to card_008; this card never carried it.

---

## card_008 — `nssf_employer_rate` — register: business_market — churn: **medium** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Sehemu ya mwajiri ya NSSF ni asilimia 10 ya mshahara ghafi.

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, re-read in R.E.2023 on 2026-10-05) |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd36059, 773,203 bytes, 50pp), confirmed the same edition BEFORE either was used. First Schedule, contribution period "(a)  |
| fact_sha256 | `b2602d0f4f10a2c25e5cd24244909b317e7f2db381b750f4587ae39800ab3cc7` |
| card_sha256 | `efe590b26624cf5c4a28acb01ee8551936137de05d072d62228bacdfa8ac8232` |

**The fact it is drawn from (side by side):**

> NSSF employer contribution is 10% of gross wage — NOT 6%

correct_value: `10% employer`

**Note for the reviewer:** Trimmed 2026-12-04 (founder): 'si asilimia 6' is gone.

---

## card_009 — `nssf_payment_deadline` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi ambao michango hiyo inahusu. Mchango usiolipwa ndani ya muda huo unatozwa adhabu ya asilimia 5 kwa kila mwezi au sehemu ya mwezi (Sheria ya NSSF).

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- grounded against primary Act text, hedge removed |
| effective date | not recorded in the fact (none invented) |
| primary source | NSSF Act, Cap.50 R.E.2023, s.14(1) and (3) |
| verified_by | Direct read (2026-09-02) of NSSF Act Cap.50 R.E.2015 s.14, cached locally at data/source_documents/nssf/nssf_act_cap50.pdf: "A contributing employer shall pay contributions to the Fund... within one month after the end of the month in respect of which the contributions are due and payable" (s.14(1)); "If any contribution is not paid within the period stated under subsection (1), a sum equal to five per centum of the  |
| fact_sha256 | `6d61c8f34f0856b50669237c28b8b233ed924796c1e0356e022f5b5283b2c2b4` |
| card_sha256 | `940959b88b5cdcf2ff096f196d206307c361c702efbd215fe5e9e80eeeeee1c4` |

**The fact it is drawn from (side by side):**

> NSSF contributions are due "within one month after the end of the month in respect of which the contributions are due and payable" (NSSF Act Cap.50 s.14(1)) -- i.e. employers must remit within one calendar month of the payroll month ending. A contribution unpaid within that period draws a 5% per-month-or-part-month penalty (s.14(3)).

correct_value: `Within one month after the payroll month ends (NSSF Act Cap.50 s.14(1)); 5%/month penalty if late (s.14(3))`

**Note for the reviewer:** Overlaps card_010 on purpose: two question shapes (the deadline; the penalty) for the same primary text. Cites no section number (R44).

---

## card_010 — `nssf_penalty` — register: business_market — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Adhabu ya kuchelewa kulipa NSSF ni asilimia 5 kwa mwezi ya michango ambayo haijalipwa (Sheria ya NSSF).

Authority line appended deterministically: *Thibitisha na NSSF (nssf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (statute-tier, 2026-10-05) -- was portal-only, and that portal route (nssf.go.tz/pages/payment-of-contributions) returns HTTP 500 |
| effective date | 2018-07-01 |
| primary source | NSSF Act, Cap.50 R.E.2023, s.14(3) |
| verified_by | Direct read (2026-10-05) of NSSF Act, Cap.50 R.E.2023, fetched from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and independently from https://oagmis.oag.go.tz/portal/acts/revised/155/download -- both routes byte-identical (sha256 2a820e67ed109cd36059, 773,203 bytes, 50pp), confirmed the same edition BEFORE either was used. s.14(3) verbatim: "Where any contribution |
| fact_sha256 | `fb698b0f592c3923525c74e0e8d80f2dad912208925ebd664ee88677f7cb221a` |
| card_sha256 | `7f8d359d3a5a59307b5bb0c5b8fb7383073123f0710d75d42b6355e282b80a2f` |

**The fact it is drawn from (side by side):**

> NSSF late payment penalty is 5% per month of unpaid contributions

correct_value: `5% per month`

---

## card_011 — `wcf_contribution_base` — register: formal — churn: **medium** — **APPROVED by founder, 2026-12-05**

**CARD (what a participant would read, before the authority line):**

> Mwajiri anachangia WCF asilimia 0.5 ya mapato ghafi ya wafanyakazi kila mwezi. Mapato ghafi ni mshahara wa msingi pamoja na posho nyingine zisizobadilika zinazolipwa kila mwezi pamoja na mshahara. Mwajiri analipa mwenyewe, na mchango huu haukatwi kwenye mshahara wa mfanyakazi. Mchango wa kila mwezi hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi husika.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | WCF contribution page (https://www.wcf.go.tz/pages/contribution, captured 2026-11-24 and re-read 2026-12-04): 'asilimia 0.5% ... ya mapato ya mfanyakazi kila mwezi'; 'Mapato ghafi ya mfanyakazi yanajumuisha mshahara (basic salary) na posho anazolipwa sambamba na mshahara wa kila mwezi na zisizobadilika'; 'Michango hiyo hulipwa na mwajiri na haitakiwi kukatwa kwenye mishahara'; 'inapaswa kulipwa ndani ya mwezi husika au mwezi unaofuata' (the page's wording gives no usable deadline; the Regulation does: reg 13(3), below). Workers Compensation Act, Cap.263 R.E.2023, ss.60(1), 73(1)(a), 74(1),(7); |
| verified_by | R28 pass 2026-12-04: the WCF contribution page read directly. It states the contribution as 0.5% of the employee's MONTHLY gross earnings; the earlier wording of this fact ('MAPATO YA KILA MWAKA') came from the Act's annual-return provisions and was the wrong basis to tell a trader. Act and Regulations read earlier (assert_edition R.E.2023). | R28 2026-12-04 (founder, queue item 6): GN 185/2016 reg 13 read directly.  |
| fact_sha256 | `c715eccfcf4146a31bc96093e2dd4fc1f05dd731e70f2aad397346c4e626a9fb` |
| card_sha256 | `ba73d42444aeb5eb5fc86bc308a13861fb57fd39b9ba9be6c1ad7bcb8bfd989e` |

**The fact it is drawn from (side by side):**

> Michango ya WCF inakokotolewa kwenye MAPATO GHAFI ya kila mwezi ya wafanyakazi (si mapato ya mwaka): kiasi anacholipa mwajiri kwa wafanyakazi wake, kinachojumuisha mshahara wa msingi NA posho nyingine ZISIZOBADILIKA zinazolipwa kila mwezi pamoja na mshahara (Kanuni za Fidia kwa Wafanyakazi, 2016; ukurasa wa michango wa WCF); si 'fedha taslimu' tu. Ritani ya mwaka inaonyesha mapato hadi kiwango cha juu ambacho Waziri anaweza kukitangaza kwenye Gazeti (Sheria ya Fidia kwa Wafanyakazi). Kiwango (tariff) cha asilimia kinatolewa na Mkurugenzi Mkuu kwa kuzingatia mapato na kiwango cha hatari; kiwango cha sasa ni asilimia 0.5 kwa mujibu wa WCF. Michango ya mwezi hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi huo. Mwajiri haruhusiwi kukata mchango huu kutoka kwenye mshahara wa mfanyakazi (Sheria ya Fidia kwa Wafanyakazi). Thibitisha na WCF. (English: the contribution is on MONTHLY gross earnings = basic salary plus fixed monthly allowances paid with it, not cash only; the rate is 0.5% per WCF; paid monthly; the employer may not deduct it from the employee's earnings.)

correct_value: `WCF = 0.5% of monthly gross earnings (basic salary + fixed monthly allowances), not cash only; paid by the employer, no deduction from the employee; each month's contribution within one month after the end of that month (GN 185/2016 reg 13(1),(3))`

**Note for the reviewer:** REWRITTEN 2026-12-04 after the R28 check against the WCF contribution page: the page says 0.5% of the employee's MONTHLY gross earnings (basic salary + fixed allowances paid with the monthly salary), paid by the employer, within the month or the next. The earlier 'mapato ya kila mwaka' came from the Act's annual-return provisions. NOTE FOR THE FOUNDER: the served fixed statement (founder-approved 2026-11-25) and the index still say 'annual earnings'; see docs/r28_queue.md item 6. MEDIUM churn. 2026-12-04: the page's 'ndani ya mwezi husika au mwezi unaofuata' gave no usable deadline (founder), so the card now states the Regulation's rule: each month's contribution is due within one month after the end of that month (GN 185/2016 reg 13(3), read directly; GN 668/2021 touches only reg 13(7)). Same wording as card_009's NSSF deadline.

---

## card_012 — `wcf_new_employer_registration` — register: business_market — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2015-07-01 |
| primary source | Workers Compensation Regulations 2016 (GN 185/2016) regulation 9(1): 'Every employer shall, within thirty calendar days from the date of recruitment of the first employee, submit his particulars of registration to the Director General in Form WCR-1' (read directly 2026-12-04; GN 668/2021 amends regulation 13 only and leaves regulation 9 unchanged); the registration duty itself: Workers Compensation Act Cap.263 R.E.2023, s.71(1). |
| verified_by | R28 pass 2026-12-04: regulation 9(1) of GN 185/2016 read in the cached official PDF (assert_edition: GN No. 185 published 27/5/2016); the previous source string said the 30-day figure was 'stated elsewhere', which is not a source. |
| fact_sha256 | `85371f183098776868b3b2c62a780419b7fd16dd0ac5640f540c2a7cb432c688` |
| card_sha256 | `3d3837e1151ad1d81f603baf0a696d45f42422052b8bb23315102015080411e1` |

**The fact it is drawn from (side by side):**

> A new employer must register with WCF within 30 days of hiring their first employee

correct_value: `30 calendar days from recruitment of the first employee (Form WCR-1)`

**Note for the reviewer:** R28 DONE 2026-12-04: the provision is GN 185/2016 regulation 9(1), 'within thirty calendar days from the date of recruitment of the first employee ... Form WCR-1'; GN 668/2021 amends regulation 13 only. The card now says 'siku 30 za kalenda'. The fact's source string no longer says 'stated elsewhere'.

---

## card_013 — `wcf_accident_reporting_deadline` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mfanyakazi akiumia kazini, anamjulisha mwajiri wake ndani ya siku 2 za kazi. Mwajiri anaijulisha WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa ajali imetokea, si tangu tarehe ya ajali.

Authority line appended deterministically: *Thibitisha na WCF (wcf.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- corrected 2026-11-16 (see correction_note) |
| effective date | GN 185/2016 published 2016-05-27; Act text as at R.E.2023 |
| primary source | Workers Compensation Act Cap.263 R.E.2023, s.34(1): 'an employer shall, within seven days after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred, report the accident to the Director-General' | Workers' Compensation Regulations 2016 (GN 185/2016), Reg.15(1) employee to employer within 2 working days; Reg.15(2) employee may notify the Director General within 7 working days after the accident; Reg.15(3) employer acknowledges within 7 working days; Reg.15(4) 'Subject to section 34(1) of the Act, employer shall, within seven worki |
| verified_by | Direct read (2026-09-02) of Workers Compensation Act Cap.263 R.E.2023 PDF, s.34(1) -- the Act's own text says 'seven days' without the word 'working'; WCF's live FAQ (wcf.go.tz/faqs, re-fetched same day) states 'siku saba (7) za kazi' (7 WORKING days) explicitly. Both cited; the 'working' qualifier is portal-sourced, not found in the Act text itself. R29 check: FA2024/FA2025/FA2026 searched directly for 'Workers Comp |
| fact_sha256 | `7a7690ef08f6ce872c66aeaa98751a093cf87eca4192af857871078fac4baff0` |
| card_sha256 | `40670ca8a60c4775aa2eef025a71ac1ccdc08cb25a299825d3766aeebe691195` |

**The fact it is drawn from (side by side):**

> Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali (au ajue ajali) -- SI tangu tarehe ya ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.

correct_value: `None`

**Note for the reviewer:** Approved as written. It keeps 'si tangu tarehe ya ajali' (a contrast that fixes the clock's start, also in the fact itself); the rebuttal check looks for figures and history words and does not catch it. RULE (R2, amended): when an Act and its Regulation disagree on a deadline the card uses the stricter / shorter one and records the discrepancy: here 'siku 7' (calendar) beats 'seven working days'.

---

## card_014 — `annual_leave_days` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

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

---

## card_015 — `maternity_leave_days` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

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

---

## card_016 — `maternity_leave_premature_birth` — register: formal — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mtoto akizaliwa kabla ya wakati, mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kama ilivyorekebishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Labour Laws (Amendments) Act, 2025 (Act No. 4 of 2025, Gazette Supplement No. 4 Vol. 106 of 14 March 2025; text read from the National Assembly's copy at polis.bunge.go.tz and confirmed word-for-word identical to the FB Attorneys scan), s.8 (adds s.33(8) of Cap.366 R.E.2019). |
| verified_by | Direct read of the primary text on 2026-11-13; RE-READ 2026-12-04 (R28): Labour Laws (Amendments) Act 2025 s.8 adding s.33(8): paid maternity leave from the date of giving birth up to completion of the forty weeks of pregnancy AND the maternity leave period under s.33(6) within the leave cycle. This IS the amendment; the 2023 consolidation predates it. |
| fact_sha256 | `57b5aff7c7898d235a0825f4e8cadc2d4481839d4e472159f0195d1999302012` |
| card_sha256 | `15c8d60985f71b764cd56f86911dbf48a92235ac01581153de957fbf8f5bacfe` |

**The fact it is drawn from (side by side):**

> Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).

correct_value: `premature birth: paid leave from birth until completion of 40 weeks of pregnancy, plus the 84 days within the leave cycle`

**Note for the reviewer:** R28 DONE 2026-12-04: Act No. 4 of 2025 s.8 adding s.33(8) read from the Act's own text: paid leave from the date of birth up to completion of the 40 weeks of pregnancy AND the s.33(6) period within the leave cycle. The card matches it.

---

## card_017 — `paternity_leave_days` — register: business_market — churn: **low** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia kuna siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto, au kifo cha mke au mume, mzazi, babu au bibi, mjukuu au ndugu (ELRA, kama ilivyorekebishwa mwaka 2025).

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Employment and Labour Relations Act Cap.366 s.34(1)(a),(b) (R.E.2019 numbering; TanzLII consolidation 'Legislation as at 31 December 2023', media.tanzlii.org source file 382795, shows it as s.35(1)), AS AMENDED BY the Labour Laws (Amendments) Act, 2025 (Act No. 4 of 2025, Gazette Supplement 14 March 2025) section 9, which inserts 'or in case of premature birth 7 days,' into s.34(1)(a). The 3 days and the 4 days are the ELRA's own text: the 2025 Act adds ONLY the premature case (read from the Act's own PDF 2026-12-04, cached). |
| verified_by | Direct read of the primary text on 2026-11-13; RE-READ 2026-12-04 (R28): the Labour Laws (Amendments) Act 2025 read from its own text, s.9 inserts only the premature-birth words into s.34(1)(a); the 2023 consolidation PREDATES the amendment (March 2025) so the premature limb comes from the Act, the base days from the ELRA. |
| fact_sha256 | `78a3c8bc4ac08d8a443217e37c627cccf012a4072d5fdec137ed3999633ddc21` |
| card_sha256 | `00138e108752ed7c80ff555b767a94fdb825e52115e1cf02e28e7d55bb53bd1e` |

**The fact it is drawn from (side by side):**

> Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).

correct_value: `3 paid days within 7 days of birth (7 days if premature); 4 paid days for a child's sickness/death or a close relative's death`

**Note for the reviewer:** R28 DONE 2026-12-04: Act No. 4 of 2025 s.9 inserts ONLY 'or in case of premature birth 7 days,' into ELRA s.34(1)(a). The 3 days and the 4 days are the ELRA's own s.34 text, which the 2025 Act does not restate, so the source is ELRA s.34 AS AMENDED BY the 2025 Act (the fact now says so), not the 2025 Act alone. FOUNDER: your instruction said the Amendments Act alone; the Act itself does not carry the base days.

---

## card_018 — `gn605a_effective_date` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — **APPROVED by founder, 2026-12-04**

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

**Note for the reviewer:** Approved as a POINTER ONLY (founder 2026-12-04). No sector-rate cards until those facts have verified_by (`GN605A_key_sector_rates` is LOCKED with none) (R5). R28 DONE: the Order comes into force on 1 January 2026 (para 1) and revokes GN 687 of 2022 (para 7). HIGH CHURN.

---

## card_019 — `domestic_worker_minimum_wage` — register: rural_conversational — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani kwa mwezi, kwa GN 605A kuanzia tarehe 1 Januari 2026, ni: anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; maafisa wenye stahili TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.

Authority line appended deterministically: *Thibitisha na Wizara ya Kazi (kazi.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | not recorded in the fact (none invented) |
| primary source | Labour Institutions (Minimum Wage for Private Sector) Order, 2025, GN 605A of 2025, Second Schedule item 4 'Domestic Work or Services' (a)-(d) (tanzlii.org, media.tanzlii.org source file 381234); in force 1 January 2026; First Schedule lists 'Domestic work or services' as sector 4. |
| verified_by | Direct read of the primary text on 2026-11-13, RE-READ 2026-12-04 (R28, founder's instruction): GN 605A Second Schedule item 4(a) 328,000, 4(b) 265,000, 4(c) 160,000, 4(d) 80,000 per month, all four read from the official kazi.go.tz copy (assert_edition: GN No. 605A published 13/10/2025); the Order comes into force on 1 January 2026 (para 1) and revokes the 2022 Order, GN 687 of 2022 (para 7). |
| fact_sha256 | `eec7544bc45f5618d59636b2e32ad4d2714518db837226fc59020135cc69f4e4` |
| card_sha256 | `4fba29aa6f9d2fb4859bc465c87059dc6f9131cf42737a23165b569ced8d91a5` |

**The fact it is drawn from (side by side):**

> Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; na maafisa wenye stahili (entitled officers) TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.

correct_value: `TZS 328,000 / 265,000 / 160,000 / 80,000 per month by category`

**Note for the reviewer:** R28 DONE 2026-12-04 against the official GN 605A PDF, Second Schedule item 4: (a) diplomats and major businessmen 328,000; (b) entitled officers 265,000; (c) not resident in the household 160,000; (d) others 80,000 (monthly). All four match. HIGH CHURN.

---

## card_020 — `tin_apply_deadline` — register: business_market — churn: **medium** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji anaomba Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote, na raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED |
| effective date | 2026-07-01 (s.22(1) as substituted by Finance Act 2026 s.72; the 15 days were already in the earlier wording) |
| primary source | Tax Administration Act Cap.438 R.E.2023 (tra.go.tz/images/uploads/acts/Tax_Administration_Act.pdf), s.22(1) AS SUBSTITUTED BY the Finance Act 2026 (No. 2 of 2026; s.2: in operation on 1 July 2026; tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2026.pdf, cached), section 72: 'A person who becomes potentially liable to pay tax by reason of employment or carrying on a business or investment shall apply for Tax Identification Number within fifteen days from the date of commencing such activity'; s.22(2),(3),(4) and s.24(1),(3) of R.E.2023 are not amended by it. |
| verified_by | Direct read of the primary text on 2026-11-13 (see primary_source); amending instruments checked: Finance Acts 2024 (No.6), 2025 (No.11) and 2026 (No.2) read in full for amendments to the cited sections: none changes them | R28 2026-12-04 (founder): CHANGED by Finance Act 2026 s.72. Read from the Act's own text: the 15 days are unchanged but the duty now covers a person liable by reason of EMPLOYMENT or INVESTMENT, n |
| fact_sha256 | `6b0b03497eed4f2294217330f1608794404c98630d967a0a0432a42e5b903393` |
| card_sha256 | `f40b26b11c94444d18dcfac8afe9c59f49a4d1deb532035d6cd984e959497331` |

**The fact it is drawn from (side by side):**

> Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).

correct_value: `apply within 15 days of commencing the activity that makes you potentially liable to tax (employment, business or investment); one TIN per person; may be issued within 7 days`

**Note for the reviewer:** R28 against Finance Act 2026: CHANGED. FA2026 s.72 substitutes Tax Administration Act s.22(1): the 15-day TIN duty now covers a person potentially liable to tax by reason of EMPLOYMENT or carrying on a business or INVESTMENT, not only one who starts a business. The approved text said business only, so the founder's approval is VOIDED (docs/answer_cards/batch_01_voided.json) and the card is a DRAFT on the new text. The fact's `fact` field (served in the index) still says business only until the R15 regen. MEDIUM churn.

---

## card_021 — `vat_registration_threshold` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — DRAFT: awaiting approval

**CARD (what a participant would read, before the authority line):**

> Kizingiti cha kusajiliwa VAT ni TZS 200,000,000 kwa mwaka AU TZS 100,000,000 kwa miezi 6 (Kanuni za VAT, GN 448Y ya 2023). Mtoa huduma za kitaalamu mwenye leseni au chama cha taaluma anajisajili VAT bila kujali kiasi cha mauzo (Sheria ya VAT).

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED -- re-sourced 2026-08-31 (see correction_note on vat_threshold_200m_july2024_increase) |
| effective date | 2023-07-01 |
| primary source | Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015), made under VAT Act Cap.148 s.94/s.28(4) |
| verified_by | Direct read of GN 448Y/2023 (tra.go.tz) and the original GN 225/2015 Reg.14 (tanzlii.org), 2026-08-31. GN 448Y s.4: "deleting the phrase 'one hundred million shillings' and substituting for it the phrase 'two hundred million shillings'" -- confirmed against Reg.14's original 2015 text (100M). Commencement clause: "deemed to have come into operation on the 1st day of July, 2023." Two other candidate amending GNs from  |
| fact_sha256 | `9175eb78189d3cf278f73446c4c31c538d938db2a84f896fe35dce93da316b95` |
| card_sha256 | `abe5338b8e3990b284b165311d71db60d2791c3a0ad729ec621d5a80de9ffd3e` |

**The fact it is drawn from (side by side):**

> VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months

correct_value: `TZS 200M/year or TZS 100M/6 months`

**Note for the reviewer:** AMENDED 2026-12-05 (founder: incomplete for professional service providers): one sentence added from locked fact vat_registration_who_must (CONFIRMED, direct read of the VAT Act Cap.148 R.E.2023 s.29(1) on 2026-11-13; FA2025 s.126 amends s.29 only by adding extension subsections): a licensed professional service provider registers regardless of turnover. The card stays pinned to vat_registration_threshold (its figures); the added sentence has no figure and its source is the other fact. The approval is VOIDED (batch_01_voided.json): RE-APPROVAL NEEDED, and it does not serve until then. Earlier note: Approved (founder 2026-12-04): citing GN 448Y is correct. R2 is AMENDED to 'the instrument that sets the figure (Act or GN, with year)'. HIGH CHURN. TRA public notices checked 2026-12-04 by the founder (web search, list current to 2 December 2026): no notice activating the 16% rate (the latest is still the 2 September 2025 notice that it 'awaits further notice') and no notice changing the VAT registration threshold (TZS 200M / 12 months or TZS 100M / 6 months confirmed by 2026/27 sources). The only 2026 VAT notice (6 August 2026) concerns international transport zero-rating and affects neither card_021 nor card_022. Both cards stand.

APPROVED: 
CHANGES: 
REJECT: 

---

## card_022 — `vat_standard_rate` — register: business_market — churn: **high** — **R28 CURRENT-VERSION CHECK REQUIRED** — **APPROVED by founder, 2026-12-04**

**CARD (what a participant would read, before the authority line):**

> Kiwango cha VAT Tanzania Bara ni asilimia 18. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia.

Authority line appended deterministically: *Thibitisha na TRA (tra.go.tz).*

| | |
|---|---|
| fact status | CONFIRMED (18% general rate, primary; the 16% provision CONFIRMED at statute tier, read directly 2026-12-04) -- APPLICATION OF THE 16% PENDING the Commissioner General's public notice (TRA notice 2 Sep 2025) |
| effective date | 2015-07-01 (18% general rate); 2025-09-01 (16% carve-out) |
| primary source | VAT Act, Cap. 148, s.5(1) (18%, read directly); Finance Act 2025 (No. 11) section 124 adding s.5(5) and s.5(6) to the VAT Act, and section 131 adding s.70(3) (proof of bank or electronic payment for supplies at 16%) (tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf, cached); TRA Public Notice 'Effective application of VAT reduced rate of 16%', 2 September 2025 (tra.go.tz/images/uploads/public_notice/english/, cached sha256 62e67fb5...); TRA VAT page captured 2026-11-16 and TRA Taxes and Duties at a Glance 2025/26 (both list 16%). |
| verified_by | R28 pass 2026-12-04 (founder's instruction): Finance Act 2025 ss.124 and 131 and TRA's public notice of 2 Sep 2025 read directly from the cached primary documents. The 16% limb was CONFIRMED-SECONDARY until this pass; it is now statute-tier for WHAT the provision says and WHEN it is in operation, and the notice records that its APPLICATION awaits the Commissioner General's implementing notice. No later notice was fou |
| fact_sha256 | `e1f0d01660d399044ba419c5ea9041fefd3d6ac6e68e7da49ee2bc55f070857f` |
| card_sha256 | `6f38aa003298f5abfdd3338e22d7e5803e49342f33e1633ebc45c7ff995b1af1` |

**The fact it is drawn from (side by side):**

> Tanzania's GENERAL VAT standard rate is 18% (VAT Act, Cap.148, s.5(1)). EXCEPTION, added to s.5 as subsection (6) by Finance Act 2025 (No. 11), section 124, in operation on 1 September 2025 by the Act's own proviso: where a supply taxable at the standard rate is made in Mainland Tanzania to an unregistered person who pays the consideration through a bank or an electronic payment system approved by the Commissioner General, the rate is 16%. BUT subsection (6)'s first proviso leaves 'the persons eligible and the manner in which the arrangement shall be implemented' to a public notice of the Commissioner General, and TRA's public notice of 2 September 2025 states that effective application of the provision DEPENDS on that notice, which the Commissioner General 'is currently working on' (not yet issued on 2 September 2025). No implementing notice was found on 2026-12-04; TRA's VAT page and its 2025/26 guide list the 16% rate without that condition.

correct_value: `18% general standard rate (s.5(1)); 16% for a standard-rated supply to an unregistered person paying through a bank or a Commissioner General-approved electronic payment system (s.5(6), operation date 1 Sep 2025), its APPLICATION dependent on the Commissioner General's implementing public notice (TRA notice 2 Sep 2025: not yet issued)`

**Note for the reviewer:** Founder's wording, 2026-12-04: the advisor's 'in force' premise was wrong (TRA notice 2 Sep 2025: application depends on a further Commissioner General notice; none found since); approved with HIGH churn. His text ended 'Thibitisha na TRA.'; the tool forbids that sentence inside a card because the authority line is appended deterministically, so it is dropped from the stored text and still reaches the reader. Finance Act 2026 s.91 leaves s.5(6) unchanged. RE-CHECK TRA's public notices page before every card batch (a web search on 2026-12-04 found no implementing notice; the notices page itself was not browsed). TRA public notices checked 2026-12-04 by the founder (web search, list current to 2 December 2026): no notice activating the 16% rate (the latest is still the 2 September 2025 notice that it 'awaits further notice') and no notice changing the VAT registration threshold (TZS 200M / 12 months or TZS 100M / 6 months confirmed by 2026/27 sources). The only 2026 VAT notice (6 August 2026) concerns international transport zero-rating and affects neither card_021 nor card_022. Both cards stand.

---
