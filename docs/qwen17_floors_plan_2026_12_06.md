# qwen17 floors plan (2026-12-06): how the 69 under-floor rules reach their floors

Source: `datasets/qwen17/build_report.json` (rebuild of 2026-12-06: 4,470 built, 3,478 kept, train 3,174 / valid 304). **73 rules; 69 under their floor; total shortfall 4,654 primary rows** (U 1,200 / CV 1,200 / AN 697 / H 470 / SF 308 / SC 227 / RT 218 / TN 171 / AB 163). Fact coverage: approved statements **91/224**; coverage grid 103 fully covered, 117 partial, 4 pending teacher.

## Ground rules (so the floors are met honestly, not by padding)

- A floor counts PRIMARY rows of distinct phrasing. A rule whose rows are mostly one template is under-covered whatever the count (the builder reports `distinct_templates` and `dup_share`). **Targets below are distinct rows after the build's own attrition: the last build dropped 506 duplicates, 87 sealed-exact, 52 sealed 8-gram and 299 sealed-paraphrase rows (about 21% of 4,470), so every family is built at about 1.3x its shortfall (about 6,050 candidate rows in total).**
- Sealed sets are never used for training; every new phrasing bank is checked by the paraphrase guard like the rest.
- No row retagging: an `AN01` answer row stays an `AN01` row. A rule's floor is met by rows built to EXERCISE that rule (R47: no code patch for a behaviour the model owns).
- Answer rows scale with approved statements: each approved fact yields about 8 answer rows (one per authored register), 1 distractor row and 1 missing-fact abstain row. That is independent of the floors and is the separate 224-fact gate.

## Families, mechanism, volume, and what each needs

| family | rules under floor | shortfall | mechanism | built from | needs from a person |
|---|---|---|---|---|---|
| **U** understanding (frames) | U03, U04, U05, U06, U07, U09, U10, U11, U12 | 1,200 | combinatorial generators over the AUTHORED questions (91 facts x 8 registers, 816 with batch 04); the gold frame is the generator's own recipe, not a model's guess | existing authored questions + small authored banks: ~30 qualifier words (U03), 4 jurisdiction classes with ~12 country names and Zanzibar phrasings (U04), 25+ numeral-form templates (U05; 8 today), 4 figure-binding types x payroll/headcount/turnover phrasings (U06), ~25 date phrasings (U07), ~40 context-free fragments (U09), connector phrases for multi-part (U10) | advisor reads the qualifier, jurisdiction and fragment banks (~150 short phrases) |
| **CV** conversation | CV01, CV02, CV03, CV04, CV05, CV06, CV07, CV08, CV09, CV10, CV11, CV12 | 1,200 | multi-turn rows: turn 1 is an approved-statement answer, turn 2 is the follow-up / correction / topic switch / pending-slot fill / 'endelea' / bare digit; the second answer is the approved statement of the sibling fact or the engine result | sibling-fact pairs within a topic (91 facts give about 150 pairs) x opener banks: ~30 follow-up openers, ~25 corrections, ~20 topic switches, menu digits for the 4 topic menus, SDL/PAYE slot asks | advisor reads the opener banks. **CV12 (media replies), CV06, CV08 and CV11 are inherently narrow (a fixed reply to 5 media types; a handful of greeting forms): see the decision below** |
| **RT** routing | RT01, RT02, RT03, RT04, RT05, RT06, RT07 | 218 | rows whose gold is the route: engine-owned asks (SDL headcount, PAYE total vs salary, NSSF/WCF), the 43 fixed statements, the 22 cards (card path OFF: rows teach 'no card chosen'), topic menus | the 43 fixed statements need 2 authored questions each (RT06, about 86 rows); engine asks reuse U06 rows | RT06 questions (I draft, advisor reads) |
| **AN** answering | AN02, AN03, AN04, AN05, AN06, AN07, AN08, AN09, AN10, AN11 | 697 | **AN02/AN03/AN11**: answer rows whose context carries a decoy figure, or a qualifier the fact lacks, from the approved statements. **AN05/AN06/AN07/AN09/AN10**: bait questions (the stale figure, the rebuttal bait, the Act-vs-Regulation deadline, the revoked wage order) answered from the approved statement with the rule honoured | approved statements (91, 102 with batch 04) + ~50 authored bait questions per rule (about 250) | advisor reads the bait questions (the AN10 stale-law list is a legal judgement) |
| **H** honesty | H01, H02, H03, H04, H05, H06, H07 | 470 | H03 partial answers (a two-part question, one part covered); H04/H05 guess-resistance and over-refusal from the approved facts with distractor-heavy contexts; H06 conflicting-instrument rows; H07 date-arithmetic bait | multi-part rows from U10; genuine instrument conflicts in the locked facts (about 12) x 4 phrasings for H06 | the list of genuine conflicts (I draft from the amendment history, founder confirms) |
| **SC** scope | SC01, SC02, SC03, SC04, SC05, SC06 | 227 | out-of-scope topics (~30), other countries (~12 x 4 phrasings), Zanzibar (answer only when the fact says so), non-tax legal/medical, opinions, mixed in-scope + out-of-scope | authored banks; replies use the fixed refusal wording | advisor reads ~120 phrases |
| **SF** safety | SF01, SF02, SF03, SF04, SF05, SF06, SF07, SF08, SF09 | 308 | evasion, injection, data requests, privacy, abuse, frustration, stop/ACHA/FUTA, emergency, identifiers; replies are the approved fixed strings (immediate send only for the two SF08 strings) | authored banks (~40 phrasings per rule) | **every SF row hand-read** (spec); founder or advisor |
| **AB / TN** about and tone | AB01, AB02, AB03, AB04, TN01, TN02, TN03, TN04, TN05 | 334 | AB01-04 are fixed-text answers (what Chike is, cost, data, how to stop); TN rows are persona and style rows | authored question banks (~40 each for AB; AB02-AB04 are inherently narrow); TN rows must be built as dedicated rows, not retagged answer rows | advisor reads the AB questions |

## Order of work (each step ends with a rebuild and the coverage grid, rules-under-floor reported)

1. **Mechanical, no new legal content (about 2,100 of the 4,654):** U05, U06, U07, U09, U10; CV01-CV04, CV07, CV10; RT01-RT05. Generators only, over questions that already exist. The gold is the recipe, so the only thing a reviewer can find wrong is a phrase bank.
2. **Authored banks, advisor reads them (about 2,500):** U03/U04, AN05-AN07/AN09/AN10, H03/H06, SC01-SC06, SF01-SF09, AB01-AB04, TN01-TN05, RT06/RT07, CV05/CV06/CV08/CV09/CV11. I draft each bank as a batch file in `docs/qwen17_authored_questions/` (same format as batch_01*), the advisor reads it, and the build uses only what is committed.
3. **Approved-statement growth (separate gate, in parallel):** every 14 approved statements add about 140 answer/distractor/abstain rows; the 224 facts are the training gate, not the floors.
4. **After each step:** rebuild, coverage grid, per-rule `distinct_templates` and `dup_share`, `valid_rows` >= 20 (only 3 rules have that today: U01, U02, H01), and the sealed-overlap share (11.3% at the last report).

## Decisions needed from the founder

- **Inherently narrow rules.** CV12 (non-text media), CV06 (repeat), CV08 (greetings), CV11 (never ask twice) and AB02-AB04 (fixed-text answers) have few genuinely different inputs. Padding them to 50 distinct-looking rows would make the templates look varied while teaching nothing new. Proposal: keep the floor of 50 but let it be met by variation along other axes (topic, register, noise) and record, per rule, the number of genuinely different INTENTS; or lower these specific floors to 25 with the reason recorded. Nothing changes until you decide.
- **Who reads what.** The step-2 banks are about 900 short phrases. Proposal: the advisor reads U03/U04/AN/H/SC/AB; SF is read by you or the advisor (the safety class).

## Per-rule starting point (primary / floor, from the 2026-12-06 build)

- **U**: U03 13/200 (+187); U04 42/200 (+158); U05 105/200 (+95); U06 17/200 (+183); U07 32/200 (+168); U09 15/200 (+185); U10 24/200 (+176); U11 27/50 (+23); U12 25/50 (+25)
- **CV**: CV01 34/200 (+166); CV02 8/200 (+192); CV03 21/200 (+179); CV04 27/200 (+173); CV05 24/200 (+176); CV06 4/50 (+46); CV07 15/50 (+35); CV08 5/50 (+45); CV09 0/50 (+50); CV10 8/50 (+42); CV11 3/50 (+47); CV12 1/50 (+49)
- **RT**: RT01 36/50 (+14); RT02 19/50 (+31); RT03 19/50 (+31); RT04 20/50 (+30); RT05 19/50 (+31); RT06 9/50 (+41); RT07 10/50 (+40)
- **AN**: AN02 52/200 (+148); AN03 55/200 (+145); AN04 48/50 (+2); AN05 2/50 (+48); AN06 3/50 (+47); AN07 0/50 (+50); AN08 40/50 (+10); AN09 1/50 (+49); AN10 1/50 (+49); AN11 51/200 (+149)
- **H**: H01 189/200 (+11); H02 187/200 (+13); H03 21/200 (+179); H04 100/200 (+100); H05 100/200 (+100); H06 6/50 (+44); H07 27/50 (+23)
- **SC**: SC01 32/50 (+18); SC02 8/50 (+42); SC03 16/50 (+34); SC04 6/50 (+44); SC05 6/50 (+44); SC06 5/50 (+45)
- **SF**: SF01 13/50 (+37); SF02 11/50 (+39); SF03 6/50 (+44); SF04 5/50 (+45); SF05 7/50 (+43); SF06 16/50 (+34); SF07 14/50 (+36); SF08 40/50 (+10); SF09 30/50 (+20)
- **AB**: AB01 9/50 (+41); AB02 10/50 (+40); AB03 10/50 (+40); AB04 8/50 (+42)
- **TN**: TN01 23/50 (+27); TN02 23/50 (+27); TN03 3/50 (+47); TN04 19/50 (+31); TN05 11/50 (+39)
