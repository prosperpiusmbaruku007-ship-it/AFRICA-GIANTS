# Answer statements, batch 04 (11 facts; 0 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `paye_remittance_deadline` (paye) — **not approved**

- **Fact (served index row):** PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.
- **Swahili statement:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.
- **Source:** Income Tax Act Cap.332 R.E.2023 (tra.go.tz/images/uploads/acts/The_Income_Tax_Act.pdf), s.109(1) (withholding agent pays within seven days after the end of each calendar month) read with s.104 (employer withholds). TRA's own withh | status: CONFIRMED | verified_by: yes
- **Note:** ITA s.109(1) read with s.104; FA2025/FA2026 do not amend either.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 2. `paye_base_employment_income` (paye) — **not approved**

- **Fact (served index row):** PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha zilizokokotolewa kisheria; si mshahara wa msingi pekee. Posho ya kurudisha gharama tu haihesabiwi. Thibitisha na TRA.
- **Swahili statement:** PAYE inakatwa kwenye mapato yote ya ajira: mshahara, bonasi, kamisheni, posho za safari, malazi na burudani, na faida zisizo za fedha zilizokokotolewa kisheria, si mshahara wa msingi pekee. Posho inayorudisha gharama tu haihesabiwi.
- **Source:** Income Tax Act, Cap.332 R.E.2023, s.7(2)-(3) (income from employment) and s.104(1) (withholding by a resident employer) | status: CONFIRMED | verified_by: yes
- **Note:** ITA s.7(2)-(3), s.104(1); not amended by FA2025/FA2026.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 3. `sdl_base_includes_allowances` (sdl) — **not approved**

- **Fact (served index row):** Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Faida zisizo za fedha hazijatajwa: thibitisha na TRA.
- **Swahili statement:** Msingi wa SDL ni jumla ya mishahara ghafi ya mwezi ya wafanyakazi wote, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni.
- **Source:** Vocational Education and Training Act, Cap.82 R.E.2023, s.14(2)-(3) | status: CONFIRMED | verified_by: yes
- **Note:** VETA Act s.14(2)-(3); FA2026 amends VETA s.19 only.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 4. `sdl_deemed_month_of_payment` (sdl) — **not approved**

- **Fact (served index row):** SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya malipo yaliyolipwa Januari. Thibitisha na TRA.
- **Swahili statement:** SDL inahesabiwa kwa mwezi ambao malipo yamelipwa, hata kama ni ya kazi ya mwezi mwingine; SDL ya Januari ni ya malipo yaliyolipwa Januari.
- **Source:** Vocational Education and Training Act, Cap.82 R.E.2023, s.14(2)-(3) | status: CONFIRMED | verified_by: yes
- **Note:** VETA Act s.14(2)-(3); as above.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 5. `tin_apply_deadline` (tax_administration) — **not approved**

- **Fact (served index row):** Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- **Swahili statement:** TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi, akiwa na ushahidi wa utambulisho.
- **Source:** Tax Administration Act Cap.438 R.E.2023 (tra.go.tz/images/uploads/acts/Tax_Administration_Act.pdf), s.22(1) AS SUBSTITUTED BY the Finance Act 2026 (No. 2 of 2026; s.2: in operation on 1 July 2026; tra.go.tz/images/uploads/acts/THE | status: CONFIRMED | verified_by: yes
- **Note:** TAA s.22(1) as substituted by Finance Act 2026 s.72, in operation 1 July 2026 (already read 2026-12-04).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 6. `record_keeping_period` (tax_administration) — **not approved**

- **Fact (served index row):** Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **Swahili statement:** Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa mwaka wa mapato, VAT ni mwisho wa kipindi cha kodi. Muda ni mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho.
- **Source:** Tax Administration Act Cap.438 R.E.2023 (tra.go.tz/images/uploads/acts/Tax_Administration_Act.pdf), s.43(1),(3),(4),(6). | status: CONFIRMED | verified_by: yes
- **Note:** TAA s.43(1),(3),(4),(6); FA2025 amends TAA ss.11,23,42,54,62,63,75,90 and FA2026 ss.22,54,62,67,73,90,95: not s.43.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 7. `vat_refund_deadline` (vat) — **not approved**

- **Fact (served index row):** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **Swahili statement:** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi, au baada ya malipo ya ziada kufanywa. Kamishna ana siku 90 kutoa uamuzi kwa maandishi.
- **Source:** Value Added Tax Act Cap.148 R.E.2023 (tra.go.tz/images/uploads/acts/The_Value_Added_Tax_Act.pdf), s.87(1), s.88(2)(b),(c), s.88(3)(b). | status: CONFIRMED | verified_by: yes
- **Note:** VAT Act s.87(1), s.88; FA2025 amends VAT ss.2,5,29,46,51,56,57,70,71,72 and FA2026 ss.5,6,11,51,71: not ss.87-88.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 8. `wcf_new_employer_registration` (wcf) — **not approved**

- **Fact (served index row):** Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenzi Mkuu wa WCF kwenye Fomu WCR-1 (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185/2016, kanuni ya 9(1)). Thibitisha na WCF.
- **Swahili statement:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.
- **Source:** Workers Compensation Regulations 2016 (GN 185/2016) regulation 9(1): 'Every employer shall, within thirty calendar days from the date of recruitment of the first employee, submit his particulars of registration to the Director Gen | status: CONFIRMED | verified_by: yes
- **Note:** GN 185/2016 reg.9(1); a Regulation, no Finance Act amends it.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 9. `wcf_accident_reporting_deadline` (wcf) — **not approved**

- **Fact (served index row):** wcf accident reporting deadline: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali (au ajue ajali) -- SI tangu tarehe ya ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
- **Swahili statement:** Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfanyakazi anamjulisha mwajiri ndani ya siku 2 za kazi.
- **Source:** Workers Compensation Act Cap.263 R.E.2023, s.34(1): 'an employer shall, within seven days after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred, report the acci | status: CONFIRMED -- corrected 2026-11-16 (see c | verified_by: yes
- **Note:** Stricter deadline rule: Act s.34(1) says seven days, GN 185/2016 reg.15 says seven working days; the statement uses siku 7 (CLAUDE.md R2 amendment 2026-12-04).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 10. `wcf_contribution_base` (wcf) — **not approved**

- **Fact (served index row):** WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiwango asilimia 0.5 kwa mujibu wa WCF, hulipwa kila mwezi. Mwajiri haruhusiwi kumkata mfanyakazi. Thibitisha na WCF.
- **Swahili statement:** WCF inakokotolewa kwa asilimia 0.5 ya mapato ghafi ya kila mwezi ya wafanyakazi, yanayojumuisha mshahara wa msingi na posho zisizobadilika zinazolipwa kila mwezi pamoja nao. Mwajiri analipa, hamkati mfanyakazi.
- **Source:** WCF contribution page (https://www.wcf.go.tz/pages/contribution, captured 2026-11-24 and re-read 2026-12-04): 'asilimia 0.5% ... ya mapato ya mfanyakazi kila mwezi'; 'Mapato ghafi ya mfanyakazi yanajumuisha mshahara (basic salary) | status: CONFIRMED | verified_by: yes
- **Note:** WCF contribution page (captured 2026-11-24, re-read 2026-12-04); rate 0.5% is a locked fact. Check: the rate and base come from one fact (wcf_contribution_base) and wcf_rate_0_5_percent_confirmed.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 11. `severance_pay_income_tax` (income_tax) — **not approved**

- **Fact (served index row):** Severance (malipo ya kuachishwa kazi) inakatwa kodi kiasi gani? Ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15. Kuna kanuni za kugawa malipo ya miaka ya nyuma: thibitisha kiasi chako na TRA (Sheria ya Kodi ya Mapato).
- **Swahili statement:** Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.
- **Source:** Income Tax Act Cap.332 R.E.2023 (tra.go.tz, sha256 a128d329), s.7(2)(e) 'payment for redundancy or loss or termination of employment' is included in an individual's gains or profits from employment; s.7(4) allocation of such a pay | status: CONFIRMED | verified_by: yes
- **Note:** ITA s.7(2)(e), s.7(4); not amended by FA2025/FA2026.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

*Mechanical checks failing: 0 of 11. Approved: 0 of 11.*