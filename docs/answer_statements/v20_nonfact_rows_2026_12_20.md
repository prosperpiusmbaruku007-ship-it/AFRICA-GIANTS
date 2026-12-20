# v20: non-fact rows in the served index (scan of all 373 rows, 2026-12-20). RECOMMENDATIONS ONLY; none is translated.
Method: every row whose key starts with "_" or whose key/text mentions tooling, search, training, verification state, "never state / must not", resolution history or unresolved lists; each read.

| row (0-based) | key | what it is | recommendation |
|---|---|---|---|
| 41 | `brave_search_blocked_tanzania` | a note about a search tool | REMOVE (founder approved) |
| 48 | `_unresolved_items` | empty internal key | REMOVE (founder approved) |
| 79 | `BRELA_fees_hedge` | instruction to authors ("Training pairs must direct users to brela.go.tz..."), says the annual return fee is "approximately TZS 22,000 ... must be verified"; the real fee row exists (annual_return_filing_fee, TZS 22,000) | REMOVE: an internal instruction, and it contradicts the stated fee rows by hedging |
| 122 | `course_fee` | "UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee ... could not be identified" (a verification remark about a figure nobody asked) | REMOVE; also OSHA-dependent (parked) |
| 103 | `risk_assessment_frequency` | a fact, but rests on OSH Act Cap.297 s.60 | KEEP as a fact; add to the PARKED OSH set ("unverified since 2017") |
| 77 | `VAT_withholding_base_disputed` | a fact (base = consideration, exclusive of VAT) written as resolution history ("RESOLVED (2026-07-25)") | REWRITE as a plain fact; drop the history (no-history rule) |
| 150 | `minimum_contribution_months_health_insurance` | "NOT SETTLEABLE FROM Cap.50 ..." (tells the model a claim is unverified) | REWRITE as a Swahili "haijathibitishwa" statement, or REMOVE if you prefer no claim; your call |
| 127, 128 | `gn487a_full_legal_name`, `gn487a_vs_gn605a_disambiguation` | facts phrased as instructions ("never state ... is 605A") | REWRITE as plain facts (names and numbers unchanged) |
| 102 | `act_section_12` | a fact with Part numbers of the Companies Act (R44) | REWRITE; numbers to metadata |
| 3, 4 | `paye_p9_deadline`, `p45_not_tanzanian` | facts; row 4 has a project-internal clause | REWRITE (done in batch 03; clause dropped) |
