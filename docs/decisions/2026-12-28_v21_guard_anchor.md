# The "Zero-rated input VAT" guard anchor (2026-12-28)

**Decided by the founder, 2026-12-28, before the retrieval replay was run.** One line of `kaggle/regenerate_rag_e5.py` (an R10 file) changes; nothing else in it does. No bar changes.

| | anchor | rows of the frozen 396-row index it names |
|---|---|---|
| before | `input vat` | 2: the zero-rated / exempt row, and the new row `vat_output_tax_meaning` |
| after | `Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT` | 1: the zero-rated / exempt row |

**Why.** The guard asks "can I claim input VAT on zero-rated goods?" and passes when a row holding its anchor is in the top 3. Two bare words named the new definition row as well, so the guard could have passed on a row that does not answer the question. The file's own rule is that an anchor is the phrase that carries the claim and names exactly one row.

**Kept by a test.** `tests/test_v21_index_freeze.py::test_every_replay_anchor_names_exactly_one_row_of_the_frozen_index` counts all 116 anchors of the 109 guards against the frozen index (failed before the change, passes after). 110 name exactly one row.
**The six that do not** belong to four guards the regen file had already adjudicated (every row they match states the same correct fact): OSHA/WCF small-count (3 anchors), the 0.25% service levy, its non-corporate row, and PAYE by the 7th. They are listed in the test with their counts, so a new row under one of them fails too. They were not changed.

**Effect on the replay.** Bar (e) had one open anchor and now has none (`scripts/v21_index_freeze.json`, `open_bar_e: []`). The frozen text (`27790bb552d8`) and the passages are unchanged.
