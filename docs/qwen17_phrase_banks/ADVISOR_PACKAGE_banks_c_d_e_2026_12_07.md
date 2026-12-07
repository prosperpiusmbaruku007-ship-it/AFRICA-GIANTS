# Advisor review package: step-3 banks c + d + e (2026-12-07)

**To read (one file each, every phrase, with the answer the row teaches):** `REVIEW_step3_answer_rules_c.md` (88 phrases), `REVIEW_step3_answer_rules_d.md` (292), `REVIEW_step3_answer_rules_e.md` (149). Banks a+b are already approved and pinned.

**Principle unchanged: no new factual text.** Every answer is an approved statement, a pinned fixed string S1-S4, or an empty abstain. Only questions are authored. Two new generator modes are added for bank d (both tested both ways in `tests/test_step3_banks.py`):
- `understand`: an UNDERSTAND row (frame only, no answer text). The history uses production strings only, via tokens (`@PH`, `@CLARIFY`, `@GREET`, `@SDLASK`, `@MENU`); a typed assistant turn is refused by the validator.
- `multi` (CV05): two approved statements in order, each part answered, never merged.

## What to check, per bank
| bank | rules | what you are judging |
|---|---|---|
| c | AN05, AN06, AN07, AN10 | the bait phrase belongs to the rule; the fact used is the right one; AN07 past-figure items carry their twin |
| d | CV05, CV06, CV08, CV09, CV11, CV12, TN03, RT06, RT07, U11 | each gold frame (topic, ask, fu / conf / st / qualifier / card_id) is right; each RT06 `source` (st:...) is the statement that answers it; each U11 card is the card whose own seed has that topic and ask; each RT07 qualifier is one no approved card covers (card_id none) |
| e | AN08, AN09, H04, H05, TN01, TN02, TN05 | every Ndiyo/Hapana lead matches its statement; AN09 is the stricter WCF accident deadline; every H04 abstain really lacks the asked figure and its twin holds it; H05 phrasings are answerable; TN05 English questions get a Swahili answer |

## Projection with a+b+c+d+e approved (`eval/results/step3_floor_projection_2026_12_07.json`, upper bound: no paraphrase guard)
**Rules under floor: 0** (was 23 in the real build today). Before the top-up of d, six rules were short (CV05 144/200, CV06 49, CV08 40, CV09 42, CV11 30, TN03 42) and H06 was 6/30; the d top-up and 18 more sibling-card cases in the builder (H06, no new text) close them.
Step-3 rows generated 3,200+, kept 2,861; 40 fail the builder's own row check (33 acronym casing from the lower-case variant, 7 a number slot) and are dropped, not trained.

## Honest limits
- The projection is an UPPER bound; the real build also runs the paraphrase guard, and the 1,565 duplicate drops are already counted.
- **H06 is not a bank**: conflicting-facts rows would need an authored pair of conflicting texts. It is closed with the existing card-sibling recipe instead (a neighbouring card is shown beside the one that answers).
- RT07 qualifiers and U11 card ids are my reading of the 22 cards; they are what to check hardest.
- The founder's naturalness read (mtaani, mix, rural) is still awaited and is a TRAINING gate, not a build gate.
