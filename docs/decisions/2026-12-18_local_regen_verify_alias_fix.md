# 2026-12-18 — Local run of the regen's own verification suite, and the batch-10 alias fix (founder, Part B)

## Root cause
The Kaggle CPU regen on 0257915 refused (correct). The 2026-12-16/17 pre-checks said "unchanged" / "SAFE TO RUN" because neither executes the regen's CRITICAL queries or its RANK_GATE_CASES (the v19 rank check measures its own query sets; the dry run re-implements payload gates, anchors and displacement). R38's shape.
`eval/index_quality/local_regen_verify.py` now executes the regen's OWN source cut at the SAVE + UPLOAD marker (same text, same e5 CPU embedder, same `build_fact_texts()` / `embed_passages()`), so it cannot disagree with that run and cannot save or upload (`assert_cannot_write` checks the cut text by AST, planted in `tests/test_local_regen_verify.py`). It stops under 10 GB free commit memory.

The local run on the unchanged index reproduced all five failures exactly. They are one mechanism: the 119 v19 rows and the batch-8 aliases on the English rows pulled four old, Swahili-first rows (which carry no aliases) from rank 1-3 to 4-5, with margins of 0.001-0.03 in cosine; nat_23's sdl_rate went 45 -> 62.

| check | target row | displaced by | before | after (uncached local run) |
|---|---|---|---|---|
| SDL exempt employers | sdl_exemption_categories | sdl_threshold, sdl_domestic_workers_scope, sdl_payer | rank 4 | top 3 |
| VAT standard rate (nat_27) | vat_standard_rate | vat_withholding_goods/services/formula (aliased in batch 8) | rank 5 | top 3 |
| AMT loss-making | minimum_turnover_tax | loss_carryforward_finance_act_2024, new loss_relief_floor_exceptions | rank 4 | rank 1 |
| Late return penalty | late_return_penalty | new tax_late_filing_penalty, vat_late_payment_consequence | rank 4 | rank 1 |
| nat_23 rank gate | sdl_rate | NSSF example, VAT threshold, fee rows | 62 (limit 50) | 31 |

## The fix (retrieval text only)
`docs/answer_statements/v19_batch_10_alias_fix_2026_12_18.json`: asker-word aliases on the five target rows, merged by a loader in `scripts/precompute_rag_embeddings.py` (existing rows only; the new rows' aliases stay in batches 8/9). Aliases reach only the EMBEDDED copy; no served statement text, guard, tolerance or rank gate was changed, and no new row aliases were narrowed.
First draft of the sdl_rate aliases fixed nat_23 but pushed the plain "SDL rate" critical query to rank 3 with a 0.0002 margin (the full suite caught it: `[FAIL] SDL rate`). The shipped sdl_rate aliases were chosen from six options measured on all three SDL cases (SDL rate rank 1, nat_05 rank 3, nat_23 rank 31).

## Late return penalty: no conflict; a benign-exception proposal (NOT applied)
Old `late_return_penalty`, new `tax_late_filing_penalty`, new `vat_late_payment_consequence` all state: monthly or part-month penalty, 2.5% of tax due less tax paid, or TZS 100,000 (individual) / TZS 300,000 (company), whichever is greater. Differences are additions, not contradictions: the old row adds "currency point = TZS 20,000"; the tax_late row adds that provisional and final returns are penalised separately; the VAT row adds statutory interest and that the VAT Act sets no penalty rate itself. Wording nuance for the founder: old row "kodi inayotakiwa ukiondoa iliyolipwa" vs new "kodi iliyokadiriwa kwenye ritani ukitoa uliyolipa".
Because the aliases fixed the guard (old row now rank 1), no exception is needed. If the founder prefers not to ship the alias, the proposal would be: accept tax_late_filing_penalty as an alternate top-3 hit for guard 'Late return penalty', evidence above. Not applied.

## Records
`eval/results/local_regen_verify_2026_12_18.json` (uncached CPU run: critical, contrast, disambig, rank gate, anchors PASS; correction_sync CLEAN; 373 facts; self-retrieval failures 5, tolerance 37). That run's harness text differed from the committed one only in the `assert_cannot_write` check (replacing a vacuous `or True` assertion). The Kaggle CPU run remains the record.
