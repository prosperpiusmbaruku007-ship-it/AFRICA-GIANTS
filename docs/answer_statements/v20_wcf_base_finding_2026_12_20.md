# v20 C8: the WCF contribution base, checked against the primary sources (2026-12-20)

**Finding: the base is the employee's basic salary plus the fixed allowances paid with it every month. Served row `wcf_threshold_no_minimum` states this correctly. Served row `wcf_paid_to_fund_not_tra` is the wrong one: it says "gross emoluments" (`mapato ghafi`), which is the SDL base and is wider.** A third served row, `wcf_contribution_base` (row 221), already states the correct base in Swahili.

## The quotes (editions asserted with `assert_edition` / the manifest)
1. **Workers Compensation Regulations, GN No. 185 of 2016** ("published 27/5/2016", `wcf/gn185_2016_workers_compensation_regulations.pdf`), regulation 2, definition: *"annual earnings" means the annual amount which is paid by an employer to his employees during tenancy of their employment contracts and include basic salaries and other fixed allowances which are paid on monthly basis along with basic salaries and subject to sections 58, 73(1)(a), 73(5) and 73(6);*
2. Same Regulations, definition: *"tariff" means the sum of money equal to percentage of annual earnings of employees paid to the Fund as per requirement of these Regulations;* and reg 11(2)(a): the tariff is determined taking into consideration *"the annual earnings of the employees"*; reg 13(1): *"Tariff determined under regulation 11 shall be paid on monthly basis."*; reg 13(3): paid *"within a period of one month after the end of the month to which the tariff relates."*
3. **Workers Compensation Act Cap.263 R.E.2023** (`wcf/wca_cap263_re2023_osg.pdf`, R.E. 2023), s.74(1): *"...assessed ... according to a tariff of assessment calculated on the basis of the percentage of the annual earnings of the employer's employees as the Board may ... deem necessary."* The Act defines "earnings" only as "the remuneration of an employee at the time of the accident ... as calculated under this Act" (a benefits definition, not the contribution base); the contribution base is the Regulations' "annual earnings".
4. **WCF portal capture** `wcf/wcf_contribution_2026_11_24.html` (captured 2026-11-24T08:31:54Z; the later capture `contribution_20261215T105912Z.html` reads the same): *"...michango katika sekta binafsi ni asilimia 0.5% na sekta ya umma asilimia 0.5% ya mapato ya mfanyakazi kila mwezi ... c) Michango hiyo hulipwa na mwajiri na haitakiwi kukatwa kwenye mishahara ya wafanyakazi; d) Mapato ya mfanyakazi yanajumuisha mshahara (basic salary) na posho anazolipwa pamoja na mshahara na zisizobadilika; e) ... riba ya asilimia mbili (2%) ..."*

## Forward check
Finance Acts 2024, 2025 and 2026 contain no amendment of the Workers Compensation Act or its Regulations in the Parts I searched by name (searched "Workers Compensation"). GN 668 of 2021 (amendment Regulations, edition declared) was not opened for this question; it amends benefit amounts, and I did not read it for the base. Say if you want it read.

## Verdict per served row
| row | says | verdict |
|---|---|---|
| `wcf_threshold_no_minimum` | "0.5% of earnings (basic salary and fixed monthly allowances)" | correct |
| `wcf_contribution_base` (row 221, Swahili) | "mshahara wa msingi NA posho zisizobadilika ... kiwango asilimia 0.5" | correct |
| `wcf_paid_to_fund_not_tra` | "WCF = 0.5% of gross emoluments" | **wrong: not the WCF base** |

## Proposed rewrites with the confirmed base (HELD rows 18 and 19 of batch 04; for your approval)
**`wcf_threshold_no_minimum`:**
> WCF inawahusu waajiri gani? Inawahusu waajiri wote wa Tanzania Bara kuanzia mfanyakazi wa kwanza; hakuna kiwango cha chini cha wafanyakazi. Mchango ni asilimia 0.5 ya mapato ya mfanyakazi ya kila mwezi, yaani mshahara wa msingi na posho zisizobadilika zinazolipwa pamoja na mshahara, na unalipwa kila mwezi tangu mfanyakazi wa kwanza. SDL ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi (posho zote zikijumuishwa), kuanzia mfanyakazi wa 10.

**`wcf_paid_to_fund_not_tra`** (the only change from batch 04 is the base: "mapato ya mfanyakazi (mshahara wa msingi na posho zisizobadilika)" instead of "mapato ghafi"):
> WCF inalipwa wapi, TRA au WCF? Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. WCF na SDL ni ushuru tofauti unaokusanywa na taasisi tofauti: WCF ni asilimia 0.5 ya mapato ya mfanyakazi (mshahara wa msingi na posho zisizobadilika), inalipwa Mfuko wa WCF na inagharamia fidia ya majeraha kazini; SDL ni asilimia 3.5 ya jumla ya mapato ghafi (waajiri wenye wafanyakazi 10 au zaidi), inalipwa TRA na inagharamia mafunzo ya ujuzi. Mfanyakazi hachangii WCF; ni kosa la jinai kwa mwajiri kukata mchango wa WCF kutoka kwa mfanyakazi.

The 'wrong' base ("mapato ghafi" for WCF) goes to the fact's wrong_patterns only if you want it; the served text states only the correct base.
