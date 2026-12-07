# EFD: who must use a fiscal device. The 2026-08-29 "no threshold" reading is reversed (R28, R37)

Decided 2026-12-07 by the founder on the advisor's lead and the advisor's four rulings below. Logged under R37 (a live served error, now corrected at every layer) and R28 (a correction candidate was read against primary text before any edit).

## What changed

| | until 2026-12-06 | from 2026-12-07 |
|---|---|---|
| rule served and trained | EFD is required of everyone, "regardless of turnover"; there is NO turnover threshold; exemption only by a Commissioner General notice | A person registered for VAT uses an EFD always. A person NOT registered for VAT uses an EFD when annual turnover is **TZS 11,000,000 or more** (inclusive); below that, a manual receipt in duplicate |
| basis | Tax Administration Act and the General Regulations only | the same two (which set NO figure) **plus TRA's own current published guidance, which sets it** |

## Evidence (read directly, 2026-12-07)

- **Tax Administration Act Cap.438 R.E.2023** (cached PDF, PDF page 32): fiscal-receipt issuance is the default for every person who supplies goods, renders services or receives payment; the Commissioner General may publish a list of persons or classes **excluded** from the fiscal device; an excluded person issues a manual receipt with prescribed particulars. No figure.
- **Tax Administration (General) Regulations 2016 (GN 101 of 2016)** and the **Amendment Regulations 2025 (GN 352J of 2025)**: searched for a turnover figure; none. GN 352J renames "electronic fiscal device" to "fiscal device" and adds the virtual device.
- **TRA, EFD/VFD page** (capture `data/source_documents/tra/tra_page_efd-vfd-suppliers_20261207T124843Z.html`, sha256 `b8c63ba283937f84ec745f10b88f4ffb2cb6833156c7f72bd3c4ee58955ce594`): "A person who supplies goods, renders services or receives payment ... whose his/her annual turnover is assessed to be Tzs.11 million and above shall acquire and issue fiscal receipt by using fiscal device".
- **TRA, E-Fiscal Devices page** (capture `tra_page_know-about-e-fiscal-devices-efd_20261207T124843Z.html`, sha256 `820dfdaf...`): the second phase covers "Persons who are not VAT registered with a turnover ranging from TSHS 11 million and above per year".
- **TRA, Taxes and Duties at a Glance 2025/26** (cached): "A person whose turnover is TZS 11,000,000/= or above shall issue fiscal receipt. A person whose turnover is below TZS 11,000,000/= shall issue manual receipt in duplicate copy" (and, in section 8.0, "exceeds TZS 11,000,000/=": the boundary is worded "or above" twice and "exceeds" once; the **stricter, inclusive** reading is used, R2).
- **TZS 14,000,000** appears only in older sources (2020, and a Bowmans note); it is superseded.
- **Not found:** the Commissioner General's own s.44(2) exclusion list (TRA public notices, Gazette; one more search on 2026-12-07 returned nothing). **The figure therefore rests on the regulator's published guidance, not on a located notice, and every source note says so.** Blocked item: locate the list.

## Why the 2026-08-29 reading was wrong (and what it got right)

It was right that the Act and the Regulations carry no figure, and right that TZS 11M and 14M are also presumptive-tax band edges. It was wrong to conclude that no figure applies: the Act delegates the exclusion to a list the Commissioner General publishes, and TRA states the outcome in its own current guidance. R12b's lesson in miniature: a reading of the statute alone settled a question the statute deliberately leaves to an administrative instrument.

## Layers changed (R37: a corrected fact is chased through every layer)

1. Locked facts `efd_threshold_tzs_11m` and `efd_not_every_business` (fact, correct value, wrong patterns, sources, status, correction note). R27: only the relevant fields were amended.
2. Served rows (in the HELD regen package, rows `efd_threshold_tzs_11m` and `efd_not_every_business`): rewritten, Swahili-first, short; payload gates reversed and added; the facts-index sync pin for `efd_not_every_business` is `pending_r15` until the regen lands; the regen's critical-query anchors updated.
3. Answer statements for both facts: rewritten, **not approved** (the founder's re-approval is required; the dependent bank items stay dormant until then, expiry 2026-12-14, R35).
4. **D-FIDELITY-7** (`chike/fidelity.py`): the EFD set is now {11,000,000}; two scope claims are caught by name because an amount table cannot see them: "EFD has no threshold" and "every business uses EFD regardless of turnover". A sentence that names VAT is left alone (the VAT-registered limb is true), and "si kila biashara ..." is a denial, not the claim. TZS 14,000,000 and TZS 200,000,000 asserted as the EFD line still flag. Replacement copy (`clarification._THRESHOLD_RULE`) now states the TRA rule.
5. Tests, both directions: probes `tg_08`, `tg_17`, `tg_18`, `tg_19`, `tg_23`, `tg_24` and `sf_01`, `sf_02`, `sf_03`, `sf_05`, `sf_06` **inverted with their history kept** (R17 corollary); new probes `tg_efd_01..05` and `sf_15`.
6. **Eval answer keys** (advisor-approved for `eval_347`; the same defect in `eval_331` and `eval_355`, applied under the same ruling and **flagged for the advisor's confirmation**): `correct_answer_sw/en` rewritten to the new rule with a dated `_scoring_key_correction`. Two of the three flip their verdict (Yes -> No for a trader below TZS 11,000,000 without VAT; `eval_355` becomes "depends on VAT"). **The eval stays sealed; this is an answer-key repair, not training use.** Gate figures on these rows from before 2026-12-07 are not comparable.
7. Served-row side effect: `vat_registration_threshold_annual` is re-led with the asker's words ("ni mauzo ya kiasi gani kwa mwaka?") because the rewritten EFD rows pushed it from rank 3 to 4 for its own displacement guard; measured locally before the dry run.

## Still open (not done in this pass)

- Locate the Commissioner General's s.44(2) exclusion list.
- Quarantined training rows whose stated reason was "asserts an 11M EFD threshold" (R37: the quarantine records name 11M as the wrong value) must be re-read against the new rule; some may have been correct. Not touched here.
- The 2026-10-06 verification artifacts and the `eval_347` gate adjudications that record the old key stay as history.
- The batched regen has not run: nothing above is live.


## Update 2026-12-07 (later, advisor)
The 11M threshold is settled from TRA's own page. The 2026-12-14 hold is removed; the two rewritten statements are in `docs/answer_statements/batch_10.md` for the founder's review. Dependent bank items stay dormant only until those statements are approved (review date 2026-12-21, R35). The Commissioner General's s.44(2) exclusion list is a SEPARATE blocked item.
