# R28 reads, 2026-12-12: business licence and council levies (fill plan item 5a)

Primary sources only. Every file is cached under `data/source_documents/` with its sha256 and edition in `MANIFEST.json` (edition asserted before reading, `scripts/check_source_editions.py`). **Nothing here is a statement and nothing is approved**: the drafts are in `docs/answer_statements/business_licence_batch_2026_12_12.md`.

## What was read

| source | file | edition (read from the document) | read for |
|---|---|---|---|
| Business Licensing Act | `brela/business_licensing_act_cap101_re2023.pdf` | **Cap.101 R.E.2023** (running header; amendment notes to Act 12 of 2023) | who needs a licence (s.3, s.4), one per place (s.4(2)), authority (s.6, s.9), validity and multi-year (s.7), fees (s.8), late penalty (s.11), application and TRA clearance (s.13), eligibility (s.14), display and inspection (s.18, s.19), offences and penalties (s.22) |
| Local Government Finances Act | `general/local_government_finance_act_cap290_re2023_tra.pdf` (NEW, fetched 2026-12-12 from tra.go.tz, sha256 `51fe55f6b349...`) | **Cap.290 R.E.2023** (amendment notes to Act 7 of 2023; NOT amended by 2024-2026) | service levy (s.6(1)(v), s.7(1)(z), s.17(7)), hotel levy, Schedule 4 and 5 |
| Local Government Finance Act (older) | `general/local_government_finance_act_cap290_mof_1676544247.pdf` | R.E.2019 | compared only: shows what the existing facts were written from |
| Finance Act 2024 | `tra/finance_act_2024_no6.pdf` | No.6, 1 July 2024 | Part XIII amends LGFA **s.37A only** (loans): no bearing |
| Finance Act 2025 | `tra/finance_act_2025_no11.pdf` | No.11, in operation 1 July 2025 | **Part VI** amends the Business Licensing Act (s.21 definition, **s.22 deletes s.4(4)**, s.23 adds s.14A for non-citizens); **Part XVI ss.68-72** amend the LGFA: hotel levy 10% to 2% (s.6(1)(q), s.7(1)(t), s.8(1)(l)); service levy "not exceeding 0.3 percent" to "of 0.25 percent" (s.6(1)(v), s.7(1)(z)); Schedule 4(a) "cap 0.3%" to "0.25%"; loading and offloading items added |
| Finance Act 2026 | `tra/finance_act_2026_no2.pdf` | No.2, in operation 1 July 2026 | **Part XIII ss.48-53** amend the LGFA: land-rent share 20% to 10% (s.6(1)(s), s.7(1)(x)), property rate and advertisement fee collection (s.34), set-asides (s.41). No Business Licensing Act amendment. Nothing on the service levy |
| BRELA site | `brela/brela_services_licences_20261207T182818Z.html`, `brela_ada_leseni.html` | live captures, 2026-12-07 / undated | the site lists "Utoaji wa Leseni za Biashara kundi A" and "Mfumo wa Leseni za Biashara" (business.go.tz); the licence-fee page links Finance Act 2014 as the fee instrument |

## Findings

1. **The service levy is now a fixed 0.25%, not a 0.3% cap, since 1 July 2025.** R.E.2023 still prints "at the rate not exceeding 0.3 percent"; Finance Act 2025 ss.69(b), 70(b) replace it with "of 0.25 percent" and s.72(c) the Schedule. The existing fact `council_service_levy_is_a_cap_not_a_rate` (0.3%) is stale. It was written from the R.E.2019 consolidation, which is exactly the consolidated-Act trap (and the manifest's note on that file already said the 2025 and 2026 Finance Acts amend this Act).
2. **The levy now carries a threshold in the text:** payable by corporate entities or any person conducting business with a business licence **whose annual turnover exceeds TZS 4,000,000** (present in R.E.2023, absent from R.E.2019). The existing conflict fact omits it. **The Schedule 4(a) conflict is still there:** its third column still lists "non-corporate entities" as exempt.
3. **Hotel levy is 2%** (was 10%) from 1 July 2025.
4. **Chapter number:** the Business Licensing Act is **Cap.101** (R.E.2023); the 2002 print was Cap.208 and 208 now belongs to the Business Activities Registration Act. Searching "Cap.208" finds a different Act.
5. **Finance Act 2025 s.22 deleted Cap.101 s.4(4)**, the licensing authority's power to close the premises of a trader without a licence. Nothing was drafted about closure.
6. **Market dues:** the R.E.2023 Schedule 5(b) says "as prescribed under the Business Licensing Act, Cap. 101" (R.E.2019: "Markets Ordinance (Cap.106)"). The existing `market_dues_no_national_amount` cites Cap.106. Conclusion unchanged; citation to review.
7. **Numbering offsets noticed (R44 reason for no section numbers in answers):** Finance Act 2025 cites LGFA paragraphs by R.E.2023 letters ((q), (t), (v), (z)); in R.E.2019 the service levy is (u) in s.6(1) and (y) in s.7(1). Finance Act 2025 s.21 cites Cap.101 "section 3" for the interpretation clause, which is s.2 in R.E.2023: a drafting mismatch in the Finance Act, immaterial to the batch.

## Not done / open (recorded, not hidden)
- **Written Laws (Miscellaneous Amendments) Acts of 2024, 2025 and 2026** were not searched for Cap.101 or Cap.290 amendments (only the Finance Acts and the R.E.2023 consolidations were read). The R.E.2023 notes show Acts 12 of 2023 for Cap.101.
- **The current business licence fee Schedule / Minister for Finance's order** was not located (the existing fact stays "amount blocked"); no fee figure is in the batch.
- **business.go.tz returned 503 on 2026-12-12**, so the online portal could not be read; the MITI and individual council (LGA) pages were not read: the councils' by-laws vary by council and are out of scope for a national statement.
- **Markets Act Cap.106** was not re-read (the R.E.2023 Schedule now points at Cap.101).
- tanzlii.org (Cloudflare Turnstile) and the Parliament portal were not used; the TRA-hosted R.E.2023 was the readable primary copy.
