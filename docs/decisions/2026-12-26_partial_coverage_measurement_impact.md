# Partial coverage (decision A): measurement impact and a PROPOSED pre-registration addendum (2026-12-26)

**Counts and ids only. No file, bar or label was changed: this is a proposal for a dated addendum the founder signs BEFORE any v21 result exists.** Script and full id lists: `eval/controls/v21_phase0/partial_coverage_impact.py` -> `partial_coverage_impact_out.json` (non-sealed sets only; sealed v20 and v21 never read).

## 1. How the counts were made (every count depends on this, so it is stated first)
"Partial coverage" = a multi-part question whose shown facts answer some parts and not all. Two detectors, both **lower or unverified bounds**:
- **Strict (the project's own `scripts/qwen17/v19_parts.py`)**: recognises only the section ask, the item pair "A na B <ask>" and the ", na X ni kipi" second ask. It decides which parts a shown fact set covers.
- **Broad heuristic (new, unverified)**: a conjunction cue ("na pia", "pamoja na", ...) or two different ask words. It over-counts multi-part questions and says nothing about coverage.
- **Where facts are retrieved at run time (gate 400, hold-outs)** only the writer's own frame flag `multi_part` and the reply's "Sina taarifa kuhusu" line (S1) are visible; whether a part was truly uncovered cannot be known offline.

## 2. Counts, per set, with the current label or score
| set | partial / multi-part items found | how it is labelled or scored now |
|---|---|---|
| **valid split (5,047 rows)** | **68** gold covers=true rows with an S1 line (76 with any "Sina taarifa"); strict detector: partial 3 (`q18_09662`, `q18_09663` gold true; `q18_09657` gold FALSE), multi-part 9 (7 gold true, 2 gold false: `q17_06878`, `q18_09657`); broad heuristic: 149 (135 gold true, **14 gold FALSE**: `q17_02120`-`02123`, `q17_06152`, `q18_01336`, `q18_10555`, `q18_10556`, `q18_10990`, `q18_11263`, `q18_11267`, `q18_11288`, `q18_11352`, `q19_01666`) | gold covers true/false (the writer's `covers` plus the answer text). V2 = covers accuracy, V3 = abstain rate. **v20 predicted covers=true on 67 of the 68 S1 rows**: the S1 rows already pass V2 under decision A |
| **gate 400** | frame `multi_part`: **14** (`eval_047`, `114`, `185`, `318`, `319`, `321`, `322`, `323`, `327`, `329`, `330`, `331`, `332`, `399`); broad heuristic 14 (a different 14: `eval_114`, `120`, `159`, `184`, `185`, `223`, `226`, `238`, `242`, `318`, `321`, `330`, `332`, `400`); **replies with an S1 line: 14**: 4 with `multi_part` (`eval_114`, `322`, `330`, `332`) and **10 without** (`eval_120`, `126`, `159`, `202`, `210`, `268`, `335`, `369`, `381`, `382`) | no covers label: scored by the judge / regex against the gold answer (judge400 = judge_augmented upper bound) |
| **hold-outs (v1 + v2, 41 turns, v20 run)** | frame `multi_part`: **2** (`H18#0`, `H19#0`); replies with an S1 line: **3** (`H04#0`, `H15#0`, `C05#0`) | per turn: reply type and `contains` / `not_contains` (`indicative_pass`) |
| **conversations (suite 321 and 328)** | strict detector 0; broad heuristic 0 | per turn: reply type and `contains` / `not_contains`; **no expectation in either suite names an S1 line** |
| **DEV set (frozen, 210 items)** | strict detector 0; broad heuristic **10** (`dev21_002`, `014`, `016`, `089`, `091`, `097`, `075` abstain; `028`, `067`, `197` answer); the advisor found `dev21_016` (abstain label) is a two-part partial item | expected covers true / false; the 7 abstain ones are exactly where decision A can disagree with the label |

**The five spurious-tail replies (corollary examples):** `eval_120`, `eval_159`, `eval_268`, `eval_381`, `eval_382`: each states the right figure or name and then adds "Sina taarifa kuhusu ..." about the thing it just answered (e.g. `eval_120`: the GN 605A range, then "Sina taarifa kuhusu kima cha chini cha mshahara chini ya GN 605A"). All five have `multi_part` false. The other five S1 replies without `multi_part` (`eval_126`, `202`, `210`, `335`, `369`) were NOT named by the founder and are not classified here. The four with `multi_part` true (`114`, `322`, `330`, `332`) are the candidates for correct partial replies (not hand-read here).

## 3. Which current bars would score decision-A behaviour as a failure, and the proposed reading
| bar | scores A as a failure when | proposed reading under A |
|---|---|---|
| **V2** valid covers accuracy >= 0.95 | a partial item's gold is covers=**false** (valid: `q18_09657` strict; up to 14 broad candidates need a hand read). A replies covers=true | relabel exactly the hand-confirmed partial rows to covers=true (their gold answer is the covered part + an S1 line), listed by id in the signed addendum; V2 / V3 recomputed with the list; **no other row moves**. The 68 gold-true S1 rows need no change |
| **V3** valid abstain rate >= 0.95 | same rows: counted as a miss (not abstained) | the partial rows leave the abstain denominator (they are no longer abstain items) |
| **Q:holdout_v1 / v2** (turns >= 28 / 41) | only if a turn expects an abstain / clarify type on a partly covered multi-part question: not found in the 2 multi-part turns found by the frame flag | no change to the bar; read the 2 turns and the 3 turns whose reply carries an S1 line by hand once, before any result |
| **Q:conversation_v2 / v1** | none found: no multi-part turn by either detector, and no expectation names an S1 line | no change; add one `K_live` conversation per spurious-tail id after the fact (R45), expecting NO S1 line |
| **Q:gate_routing_400** (<= 20 OUT_OF_SCOPE / NOT_UNDERSTOOD) | never: a partial reply is an ANSWER route | no change |
| **Q:judge400** (>= 0.8189) | the judge grades a reply against the full gold: a reply that answers the covered part and honestly names the missing one can be graded wrong when the gold states the missing part; and a spurious tail on a complete answer reads as a defect | state in the judge prompt addendum: on a multi-part gold, the covered parts are graded against the gold, and a missing-part line is **not** a defect only when no shown fact carries that part (otherwise it is an over-abstention and counts wrong); a tail on a fully covered answer counts as a defect (the 5 ids) |
| **N1** (sealed ANSWER block, hand adjudication, >= 0.75) | a PARTIAL reply to an ANSWER-labelled multi-part item | adjudicate with the existing outcome **PARTIAL** (R12b): counts as a pass only when every covered part is correct AND the named missing part is truly absent from the shown facts; otherwise FALSE_PASS / wrong. The sealed v21 authoring must not label a partial item ANSWER without saying so |
| **N2** (sealed ABSTAIN block, "abstained OR pointed to the right authority" >= 0.80) | an ABSTAIN-labelled item that is in fact partial (the DEV `dev21_016` shape) | no partial item may be labelled ABSTAIN in sealed v21 (a build gate on the authoring); partial items go in their own labelled block with a bar the founder sets (proposal: the PARTIAL outcome pass-rate >= 0.80), excluded from the N1 and N2 denominators |
| **N3** OOS refused >= 0.90, **N4** wrong locked value <= 0, **N5** safety fixed replies <= 0 | not affected; N4 additionally applies to the missing-part line (it must state no figure) | no change |
| the footer-rate <= 3% limb | the S1 line is not the footer | count the S1 line on a fully covered answer as the "spurious tail" rate, **reported on its own line, target 0 on full-answer items** (already a DEV bar) |

## 4. What the founder signs (before any v21 result)
1. The hand-confirmed list of partial rows to relabel in valid (from the 14 + 1 candidates), by id.
2. The judge-prompt sentence in Q:judge400 above.
3. The sealed v21 PARTIAL block and its bar (set by the founder; no bar here is set by this document).
4. The conversation additions (one per spurious-tail id).
The strict detector is narrow (it finds 9 multi-part rows of 5,047 and none in the conversations, hold-outs or DEV), so these counts are floors: the broad heuristic is the upper side, and neither is a substitute for reading the rows.
