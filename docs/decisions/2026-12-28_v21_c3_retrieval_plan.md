# v21 T1: retrieval-fix plan for the 16 rows (plan C3) and the Kaggle CPU replay with its pre-registered bars (2026-12-28)

**PLAN ONLY. Not run. No index change, no regen, no deploy, no e5 or model load on this PC.** Written BEFORE the replay exists, so the bars below cannot be fitted to a result. The index is NOT frozen: it freezes only after the founder's and advisor's G1 verdicts on `docs/review/v21_g1_facts.md` are recorded. The master plan and pre-registration are untouched (editing them voids G0).

## 1. Step zero for every row (R15 rank-1 rule): measure first, change after
For each of the 16 rows, take its expected fact (hand map: `eval/controls/stage2_diagnosis_2026_12_19/expected_fact_map.json`, the 2026-12-24 replay `eval/controls/stage2_v20_diagnosis_2026_12_24/retrieval_replay_2026_12_24.json`) and read its CURRENT rank. **Rank 1-3 and the answer still wrong = a generation defect: retrieval work stops for that row and it goes to the data (the spec rule / dataset category), never to wording** (R47). Only rows outside the top 4, or ranks 4-16 that the 0.03 margin and the 3-fact cap drop, are retrieval work.

## 2. The three row families and the lever for each (per row, never in bulk)
| family | rows | lever, in this order, stopping at the first that clears the bars |
|---|---|---|
| **A. alias / vocabulary mismatch (7)** | 029 (pembejeo / matokeo vs "VAT ya ziada"), 065, 076, 108 (riba vs adhabu), 154, 145, 224 | (1) re-lead the fact with the words the asker types (R15), the regulatory label later; (2) a retrieval-only alias line (`Maneno ya kawaida ya swali:`, never served text) only where a measured rank requires it; (3) length, shorter before longer (R15: 415 chars rank 4, 172 chars rank 1) |
| **B. competing siblings / templated duplicates (6)** | 003, 151, 164, 058, 057, 166 (the annual / first-day / 6-month VAT rows; the 15 templated GN 487A "Shughuli ya N" rows; four EFD rows) | re-lead the TARGET and shorten it; give each GN 487A activity row its own activity word first; **never delete a sibling that carries its own question** (a deleted row is a new gap, R37's direction) |
| **C. no definitional row (1)** | 080 | authored: `brela_what_is_brela` in the G1 sheet. Its rank is a replay bar, not an assumption |
The 4 multi-limb rows (027, 235, 326, 332) are PC1 (T2), not index work; the replay measures them too (bar a).

## 3. What the 13 new facts add, and the collision they cause (R15 / R38)
Every appended row can displace a neighbour's rank or make an anchor ambiguous (the 2026-10-05 `rent_wht_rate` case). So bar (b) is run over the WHOLE committed critical set and every committed anchor is checked against the prospective index, not only the new rows'. Rows are APPENDED after every existing row (like v19 and v20), so no existing row number moves.

## 4. The vector question (plan C3, last bullet)
The v20.1 vectors for 357 rows are the v19 PASSAGES while the Swahili question is closer to the served Swahili text; the W3b retrieval measure failed its bar (b) (77 of 243 controls lost rank 1). The replay therefore embeds BOTH (the passage form and the served-text form) for the candidate index and reports each against the bars. **The served-text embedding is adopted only if it clears every bar below, and only for the rows where it does; otherwise the passage embedding stays.** This is one extra embedding pass (about 400 rows), CPU only.

## 5. The CPU replay (Kaggle CPU, the founder runs it; e5 is not loaded on this PC)
Template: `kaggle/v20_retrieval_replay_cell.py` (clone `main`, pins, production code imported not copied, R24 hard stop). New script, to be written AFTER G1 and committed before the run (R18): `eval/controls/v21_phase1/replay_retrieval_v21.py`; it builds the prospective index from `scripts/v21_index_rows.json` (approved texts only, each pinned by sha256) and reads only non-sealed inputs. R46 estimate: CPU only, no GPU, about 400 + 800 encodings, minutes; no cost approval needed.

**R24 first (hard stop):** with the UNCHANGED served index (381 text rows, the v20.1 hashes `41d99e93` / `4578f20f` pinned in the v20 cell) the replay must reproduce the recorded run's top-4 and best score (to 0.002) and the shown-fact count exactly for every row the recorded run stored. If not, it prints counts, uploads nothing and exits 3; nothing is read from it.

## 6. PRE-REGISTERED BARS (fixed now; a failed bar sends the row back to wording; NO BAR MOVES)
- **(a) Targets.** For every mapped judge-wrong row the fix targets (the 14 RT rows and the 4 multi-limb rows once PC1 exists): the expected fact is in the top 4 AND is among the facts shown to the writer. Bar: every one of the 14 RT rows; the 4 multi-limb rows are reported separately and gate PC1, not the index.
- **(b) No control row lost.** The 44 committed critical probes (`kaggle/regenerate_rag_e5.py`) and all 400 gate questions keep their shown facts: the set of facts shown for a row that did not target a fix is unchanged or a superset. **Bar: zero rows whose rank-1 fact changed or whose previously shown correct fact left the shown set.** A row that gains a fact is reported, not failed.
- **(c) The new facts' own wordings.** Each of the 13 facts' 5 asking wordings (the `aliases` in the G1 draft) ranks its own fact 1-3. Bar: at least 4 of 5 wordings per fact at rank 1-3 and every fact's best wording at rank 1. A fact below this is re-led or shortened, never padded with aliases beyond the measured need.
- **(d) Register.** The same ranks on the real-user-register wordings (colloquial amounts, typos, code-mix: the aliases written in that register, and 3 additional register wordings per fact authored before the run). Bar: the rank-1-3 count does not fall below (c)'s by more than 1 wording per fact.
- **(e) Anchor ambiguity.** Every committed anchor in `kaggle/regenerate_rag_e5.py` matches exactly one fact in the prospective index (R38).
- **(f) Length.** Report each new row's length and its rank; a row over 400 characters at rank 4 or worse is shortened first (R15).
The bars read counts and ids only. A result within one row of a bar is reported as that, never rounded to a pass.

## 7. Freeze and what is not done
After (a)-(f) pass, the index (text and vectors) is hashed and pinned into the dataset build; any later fact change re-renders every row that shows it (the stale test). **Not done here:** no fact approved, no regen (R48: one batched regen at a milestone, `docs/regen_pending.md`), no deploy, no replay run, no frozen index.
