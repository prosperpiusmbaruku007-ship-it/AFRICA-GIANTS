# Stage 2: the "index gap" proxy read by hand (20 of 47 rows), 2026-12-10

**Question (founder, item 3):** of the 47 writer-path wrong rows where no fact in the whole 224-row served index overlapped the gold by 30%, how many are a REAL index gap, and which facts would fix them? Method: 20 rows in sha256(id) order (`eval/controls/stage2_diagnosis_2026_12_10/index_gap_sample.py`), each read against the gold, the AWQ reply, the top-3 facts retrieval served and the best-overlap fact of the whole index (R38: the served row first).

**Result: the proxy overstated the gap. 9 of 20 are a real gap in the SERVED index (45%; with n = 20 the honest range for the 47 is roughly 11 to 32 rows), 11 are not.** Two reasons the proxy fails: it tokenises Swahili prose, so an English-keyed row (`GN605A rate range: ...`) never overlaps; and a gold of long advisory prose overlaps no short fact even when the fact answers the question.

| row | verdict | what I read |
|---|---|---|
| eval_098 voluntary NSSF for the self-employed | **GAP (served)** | no served row; locked fact `nssf_coverage_scope` (CONFIRMED) says the Act applies to the self-employed. Top-3 was the employer 10% row |
| eval_126 is TZS 500,000 public-sector from GN 605A | **GAP** | no served row and no locked fact for the public-sector TZS 500,000 (CLAUDE.md Section 11 carries it, sourced to the 1 May 2025 announcement). The reply read the private-sector order as the answer. The stage-1 key diagnosis stands: key correct, model wrong |
| eval_082 what is a BRELA annual return | **GAP** | rows give the fee, the penalty and the deadline; none says what the return IS (directors, registered office, shareholders) |
| eval_104 NSSF registration documents | **GAP, needs a source** | no row; the gold's list (form, BRELA certificate, TIN, IDs) is practitioner advice, not yet read against an NSSF page |
| eval_057 EFD broken: need TRA permission? | **GAP, needs a source** | no row on the broken-machine procedure (eval_062 and eval_064 and holdout H2_A01 ask the same) |
| eval_157 what does GN 487A prohibit | **GAP (served)** | `gn487a_nature` says 15 activities; the served index has per-activity rows but no overview naming the 15 |
| eval_174 GN 487A enforcement exercise Sep-Oct 2025 | **GAP** | the index has the 28 Jul effective date (#19) and the penalties; no row for the 11 Sep - 8 Oct 2025 exercise (CLAUDE.md Section 11 only, from practitioner alerts, which are eval-family, R6: needs a primary read) |
| eval_047 VAT-return day vs withholding-certificate date | **GAP (served)** | locked fact `vat_withholding_certificate_timing` exists; no served row says the certificate is issued by the day VAT becomes payable |
| eval_132 backpay after paying under GN 605A | advice, no fact to add | a procedure from a consultant, no primary source; the right reply is the TRA / labour-officer pointer, which is writer behaviour, not an index row |
| eval_120 highest GN 605A rate | NOT a gap | `GN605A rate range` (#74, English key) states TZS 80,000 to 765,900 at rank 3 (0.852, inside the 0.03 margin) and `MAX_FACTS = 2` cut it. The gold's "mining/energy" wording is the conflation CLAUDE.md corrected (it is the energy sector, international companies). Selection, not index |
| eval_268 1,500 customers: VAT? | NOT a gap | #15 / #104 / #105 carry the threshold; retrieval's top-1 was `application fee patent` (#119, a junk English fragment). Retrieval rank, not index |
| eval_278 income in Kenya shillings | NOT a gap (partial) | threshold facts exist; "convert the currency first" is writer behaviour, not a fact |
| eval_007 months to the 100M threshold | NOT a gap | #105 is rank 1; the arithmetic (100 / 20 = 5) is an engine job |
| eval_190, eval_176 safety-officer threshold | **WRONG GOLD candidates** | #87 states "HAPANA ... ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi"; the golds say the threshold is "not confirmed". CLAUDE.md already lists this gold as probably stale. Two rows for hand adjudication; not booked |
| eval_094 which body fines NSSF arrears | NOT a gap (partial) | #159 and #63 state the NSSF penalties; the reply is correct and does not say "NSSF, not TRA" |
| eval_072 how often is the annual return filed | NOT a gap (partial) | #215 says every year; the reply is correct in substance |
| eval_103 can NSSF be deferred | NOT a gap (partial) | #63 gives the 5% a month penalty, which answers "Hapana"; the "contact NSSF early" advice is not a fact |
| eval_187 three years unregistered with OSHA | NOT a gap | #173 (register BEFORE starting) and #76 (fine TZS 1M-5M) exist; #76 was not in the top 3 |
| eval_027 invoicing a ministry (VAT withholding) | **GOLD INCONSISTENT, flag** | eval_027's gold says the ministry withholds 6% of the VAT AMOUNT (6% of TZS 180,000 = TZS 10,800); eval_035's gold says 6% of the VALUE (6% of TZS 3,000,000 = TZS 180,000), and the served row `VAT withholding base disputed ... RESOLVED (2026-07-25) by primary legislation: the base is the CONSIDERATION` agrees with eval_035. One of the two golds is wrong |

## Facts to add to the HELD regen (candidates; none is in the package until read against a primary source and approved)

| # | served row to write | source state | needed before it ships |
|---|---|---|---|
| a | NSSF voluntary membership for the self-employed (Swahili-first) | locked `nssf_coverage_scope` CONFIRMED | a served row from the existing fact; payload gate; rank check |
| b | VAT withholding certificate: issued by the day VAT becomes payable, NOT the 20th (the 20th is the return) | locked `vat_withholding_certificate_timing` | the same |
| c | GN 487A overview: the Order lists 15 prohibited activities, with a one-line list | locked `gn487a_nature` + the per-activity rows | the same |
| d | Public-sector minimum wage TZS 500,000 (announced 1 May 2025, from July 2025) is NOT GN 605A | no locked fact | an official source read; a new locked fact; founder approval |
| e | What a BRELA annual return is | none | a BRELA page read, then a fact |
| f | EFD broken or in repair: report to TRA; the permission wording | none | a TRA page read; the gold line "must get TRA permission" is unsourced |
| g | NSSF employer registration documents | none | an NSSF page read |
| h | GN 487A enforcement exercise 11 Sep - 8 Oct 2025, led by the Immigration Services Department | CLAUDE.md Section 11 only, from eval-family alerts (R6) | a primary or official source |
| i | the `OSHA safety officer` golds (eval_176 / eval_190) | served row #87 is specific and sourced | no row: re-source the gold (R28) |

Rows (a)-(c) need no new sourcing. Rows (d)-(h) each need a read and the founder's approval (R28); they are NOT added by this note.

## Selection note (a v18 design input, not an index fact)
Of the 11 rows that are not gaps, at least 3 are `MAX_FACTS = 2` or retrieval-rank cuts (eval_120, eval_187, eval_268; eval_007 is an engine job). That supports folding `MAX_FACTS` 3 into the v18 design, which is the founder's decision: the v18 writer rows then need 3-fact prompts.


## CORRECTIONS AND OUTCOME (2026-12-10, later the same day, CPU: `eval/index_quality/measure_gap_rows_2026_12_10.py`, `dryrun_regen_2026_12_10.py`)

- **The served index has 224 rows, not 184** (a label error of mine: the live 2026-10-09 gate had 184; the stage-2 run and every analysis here used `kaggle/rag_embeddings.npy`, which has 224). The numbers stand; the label was wrong.
- **Two of the three "no new sourcing" candidates were NOT missing, and my table said they were.** `vat_withholding_certificate_timing` is SERVED (row 80, a Swahili-first row since 2026-12-06): eval_047 failed because the row ranked **6** for that phrasing, i.e. retrieval rank, not an index gap. `gn487a_nature` is SERVED (row 18) as an English `key: value` fragment ranking **7 / 2 / 8**: a rewrite, not a new row. My grep for "certificate" missed row 80 because the row says "Cheti ... VAT ya zuio" (R34: a pattern in the wrong language, again).
- **`nssf_coverage_scope` is already a row of the held package (229), and it deliberately never says "voluntary"**: the fact says the Act "does NOT say compulsory or voluntary" for the self-employed and its payload gate refuses `ya lazima` / `ya hiari`. So eval_098's "Ndiyo ... kwa hiari" gold is only partly supported (flagged in `eval/results/gate_key_sidecar_2026_12_10.json`, not changed).
- **What changed in the package (238 rows, no row moved):** three rows revised IN PLACE, each draft ranked in memory BEFORE the package file was touched (`eval/controls/stage2_diagnosis_2026_12_10/cand_rank_a.py`, `cand_rank_b.py`: seven drafts, lengths 280 to 425 characters; the final texts are in `scripts/precompute_rag_embeddings.py`) and gated: `vat_withholding_certificate_timing` ranks 6 / 3 / 4 -> **1 / 1 / 1**; `gn487a_nature` 7 / 2 / 8 -> **1 / 1 / 1** (Swahili-first, the 15 activities from the 15 CONFIRMED activity facts, exceptions stay in their own rows); `nssf_coverage_scope` 3 / 6 / 2 -> **1 / 1 / 1** (a sentence added from the fact itself: the Act does not say compulsory or voluntary). 48 payload gates (47 + 1 new), planted both ways (`tests/test_payload_gates_2026_12_10.py`). Dry run: **SAFE TO RUN, 0 displacement over 109 committed guards**; it first said DO NOT RUN because my first GN 487A draft contained "ukarabati wa simu", which made the committed `Phone repair activity` guard anchor ambiguous (two rows): reworded, re-run. (R39 / the 2026-10-05 lesson, found by the harness, not by me.)
- **The five that need an R28 read stay queued, not added:** public-sector TZS 500,000 vs GN 605A; what a BRELA annual return is; the EFD broken-machine procedure; NSSF registration documents; the 11 Sep - 8 Oct 2025 GN 487A enforcement exercise (today eval-family alerts only, R6). See `docs/post_training_queue.md` item 7.
- **The regen's own committed critical-query list (`kaggle/regenerate_rag_e5.py`, R10 territory) is NOT edited here**: the nine new guards live in the dry run; moving them into the regen is part of finalising the package at its milestone.
