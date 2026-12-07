# Download list: the 13 facts blocked on a missing source (2026-12-07)

Each row is one file to save. **TanzLII sits behind a Cloudflare challenge (R30): download it in a browser, never by script.** `mof.go.tz`, `brela.go.tz`, `osha.go.tz`, `tra.go.tz` answer `curl` and I can fetch those myself if you prefer; the rows marked **you** need your browser or an account.
Where I name a TanzLII path I name the title and the edition to pick, not a URL: I will not write a TanzLII address from memory (R34). When a file lands I assert its edition from the cover page and add it to `data/source_documents/MANIFEST.json` (sha256 and quoted edition) before any fact is read against it.

## A. OSH Act (3 facts)

| # | Document | Edition to take | Where | Save as | Unblocks |
|---|---|---|---|---|---|
| 1 | Occupational Health and Safety Act, Cap. 297 (No. 5 of 2003), full text | the **latest consolidation** (R.E. 2023, "eng@2023-12-31" on TanzLII, the version you used on 2026-12-06) | tanzlii.org, **you** | `data/source_documents/osha/osh_act_cap297_re2023.pdf` | `osha_registration_before_operations` (read ss.16(2), 17; also re-checks the 2017 amendment) |
| 2 | The OSHA fees and charges instrument currently in force (the Government Notice that sets inspection, electrical-test and registration fees). **Title not confirmed by me**: search osha.go.tz for "ada" / "fees and charges" and TanzLII for "Occupational Health and Safety (Fees ...) Regulations" or an Order | the current one with its GN number and year | osha.go.tz or tanzlii.org | `data/source_documents/osha/osha_fees_gn_<NNN>_<year>.pdf` | `electrical_test_fee_reduction_initial`, `electrical_test_fee_reduction_final` (today they rest on a press release only) |
| 3 | OSHA training page, dated recapture of the course-fee table | today's page | osha.go.tz, I can fetch | `data/source_documents/osha/osha_training_20261207.html` | `course_fee` (hedge by design; only needed to settle which course the "250,000" belonged to) |

## B. Local Government Finance Act (6 facts)

| # | Document | Edition to take | Where | Save as | Unblocks |
|---|---|---|---|---|---|
| 4 | Local Government Finance Act, Cap. 290, full text with the Schedule (service levy cap, market and stand dues exemptions) | the **latest R.E.** on TanzLII (the `mof.go.tz` copy named in the facts, `en-1676544247-CHAPTER_290-...pdf`, is a Feb 2023 upload whose edition I have not asserted; take it as well so the two can be compared) | tanzlii.org (**you**) and mof.go.tz (I can fetch) | `data/source_documents/general/local_government_finance_act_cap290_<edition>.pdf` | `council_service_levy_is_a_cap_not_a_rate`, `council_service_levy_non_corporate_conflict`, `market_dues_no_national_amount`, `market_dues_exemptions` |
| 5 | **Finance Act 2025 and Finance Act 2026: the parts that amend Cap. 290** (both amend it; I need the section text, not a summary). I already hold the Finance Acts for other reads: tell me if you want me to pull the Cap. 290 parts from the copies on disk first | the enacted Acts (Gazette copies) | tanzlii.org (**you**), or the copies already cached | already in `data/source_documents/` if cached; otherwise `.../general/finance_act_2025.pdf`, `finance_act_2026.pdf` | the same four, plus `business_licence_fee_national_schedule_local_collection` |
| 6 | The Act the market-dues fact cites as "Sheria ya Masoko (Cap 106)". **Title to be confirmed on TanzLII** (the fact's own citation is the only evidence of the chapter number) | latest R.E. | tanzlii.org (**you**) | `data/source_documents/general/markets_act_cap106_<edition>.pdf` | `market_dues_no_national_amount` |
| 7 | The Business Licensing Act's **fee schedule** (the "fees fixed nationally" limb) is inside Cap. 101 R.E. 2023, which is already cached; **no download needed**: I will read its Schedule when the Cap. 290 files arrive. If the Schedule is by Order or Regulation, I will name it then | n/a | cached | n/a | `business_licence_fee_national_schedule_local_collection`, `business_licence_authority` |

## C. Intellectual property (4 facts)

| # | Document | Edition to take | Where | Save as | Unblocks |
|---|---|---|---|---|---|
| 8 | Patents (Registration) Act, Cap. 217, full text. The fact cites **R.E. 2002**, an old edition (R29 mode 2 not ruled out) | the **latest R.E.** on TanzLII (check the cover for the year) | tanzlii.org, **you** | `data/source_documents/brela/patents_registration_act_cap217_<edition>.pdf` | `patent_term` (s.39 base term and the two 5-year extensions) |
| 9 | Patents (Registration) Regulations including the **fees schedule** (the 12,000 TZS application fee is cited only to the BRELA FAQ). Title and GN number to be confirmed on TanzLII | current, as amended | tanzlii.org, **you** | `data/source_documents/brela/patents_registration_regs_gn_<NNN>_<year>.pdf` | `application_fee_patent` |
| 10 | Trade and Service Marks Act, Cap. 326, full text (registration and renewal term) | latest R.E. | tanzlii.org, **you** | `data/source_documents/brela/trade_service_marks_act_cap326_<edition>.pdf` | `trademark_renewal_period` (today UNCONFIRMED: the 7-year figure could not be sourced) |
| 11 | Trade and Service Marks Regulations including the fees schedule | current, as amended | tanzlii.org, **you** | `data/source_documents/brela/trade_service_marks_regs_gn_<NNN>_<year>.pdf` | `trademark_renewal_period` (renewal fee), `trademark_fees` (no `verified_by`) |
| 12 | BRELA's current trademark and patent fee pages, dated recapture (the portal tier for the figures while the Regulations are not found) | today's pages | brela.go.tz, I can fetch | `data/source_documents/brela/brela_ada_alama_20261207.html`, `brela_ada_hataza_20261207.html` | the figures only (not the term), `trademark_fees` |

**Order of value:** 4 and 5 unblock six facts and both Finance Acts amended the Act, so they are first; then 1 (one fact, but a registration duty every employer asks about); then 8 and 10 (the terms are statute, the fees are not). Rows 3, 7 and 12 I can do myself without you.

*Not asked for, deliberately:* `stamp_duty_property_transfer` and the other never-statement facts; the BRELA re-reads (item 3 of today's list) need only files already cached.

## D. Added by today's re-reads (items 3), not part of the original 13

| # | Document | Edition to take | Where | Save as | Unblocks |
|---|---|---|---|---|---|
| 13 | Value Added Tax Act, Cap. 148, clean text (the cached `vat_act_cap148_re2023.pdf` has a watermark interleaved with the body at ss.11 and 33-35, so those sections cannot be read) | latest R.E. (R.E. 2023) | tanzlii.org, **you** | `data/source_documents/tra/vat_act_cap148_re2023_tanzlii.pdf` | `vat_registration_notification_deadline_commissioner` (the Act limb: Commissioner-initiated registration), `vat_deferment_threshold_percentage` (the 90% limb, s.11), `vat_deferment_limit_date` (the 30 June 2026 cut-off limb) |
| 14 | Companies Rules, 2006 (made under Companies Act Cap. 212), rr.2-3 on names; plus the Companies Act R.E. 2023 clean text for the minimum-members provisions (the cached copy's text layer is garbled there) | as amended | tanzlii.org, **you** | `data/source_documents/brela/companies_rules_2006.pdf`, `companies_act_cap212_re2023_tanzlii.pdf` | `name_similarity_threshold`, `minimum_shareholders` |
