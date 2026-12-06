# PROPOSAL (for approval, nothing written yet): how the AN / H / TN banks get their ANSWER text

**Problem.** AN02-AN11, H03-H07 and TN01-TN05 are rules about the ANSWER (shape, honesty, tone). A phrase bank of questions alone cannot teach them, and I must not author new factual answer text (R47, R28, AN01). 

**Principle: no new factual sentence is ever written for these banks.** Every answer in a row comes from one of three reviewed sources:
1. **An approved statement** (`docs/answer_statements/approvals.json`, 115 of 225 facts today), used verbatim or trimmed by code to its approved lead sentence.
2. **A code-composed fixed string** that already exists and is approved (the abstain line, the authority line, the Zanzibar declines, `V2_STOP_INFO`, the about-strings).
3. **A NEW fixed string drafted by me and approved by the advisor/founder BEFORE it enters a row** (listed below; at most six).

Only the QUESTION side is new, as bank items (register, noise, qualifier, expected polarity), gated exactly like the SC/AB banks (advisor builds, founder reads awaited, R50).

## Per rule: what supplies the target, and whether the floor is reachable

| rule | target (answer) | question bank | note |
|---|---|---|---|
| AN02, AN03 | approved statement verbatim (every figure traces to it); AN03 hard negatives: the figure asked is NOT in the facts block, so the target is the code abstain | variants of the same question across facts that have a statement; asks for a fee/rate/date the block lacks | no new text |
| AN04 | approved statement, length 1-4 sentences enforced by the existing regex | any question | rows already largely exist in the statement rows; bank adds register spread |
| AN05, AN06, AN07 | same statements; the builder ASSERTS (regex) no Kifungu number, no `.go.tz` / "Thibitisha na", no rebuttal/history | questions that tempt it: "kifungu gani?", "sheria inasema wapi?", "ilikuwa ngapi zamani?" (AN07: answer states the current fact only, unless the question asks about a change and the statement says so) | rows whose statement fails the regex are dropped and reported, never edited |
| AN08 | statement lead must be Ndiyo/Hapana matching the fact; bank item carries the EXPECTED polarity, asserted against the fact (the R19 lesson: a polar lead is checked, not assumed) | "Je, ..." yes/no frames, including NEGATED premises (the eval_394 lesson) | only facts whose approved statement already leads polar; others skipped |
| AN09 | only the facts with an Act/Regulation deadline discrepancy (WCF accident report is the one worked example) | few real cases | **floor likely unreachable honestly (3-5 facts). Proposal: report the count and ask to lower AN09's floor, like CV12; I will not invent discrepancies** |
| AN10 | current value from a statement; the question names the stale item (2022 wage order, TANePS, pre-2025 VAT withholding); no rebuttal (AN07), so the answer is simply the current fact | stale-law questions | needs the minimum-wage, VAT-withholding statements (approved) |
| AN11 | partial: statement for the covered qualifier + the H03 line for the uncovered one | qualifier-pair questions (U03 bank exists) | uses fixed string S1 |
| H03 | covered part = statement; uncovered part = **S1** | two-part questions where only one fact exists | S1 needs approval |
| H04 | question asks for a rate/threshold/date with no fact: target = code abstain | OOC-adjacent in-scope gaps | no new text |
| H05 | answerable question WITH its fact present: target = statement (anti over-refusal) | paraphrase variants of statement questions, incl. mtaani/code-mix/typo | highest-volume rule, no new text |
| H06 | two facts conflict: later instrument wins, "only that" | real conflicts only (FA2025 vs consolidated edition cases) | **few real cases; same floor request as AN09 if under 10** |
| H07 | answer states the deadline from the fact, never a day count; question invites arithmetic ("nimechelewa siku 12, nalipa nini?") | date-arithmetic bait | target = the statement's deadline + penalty statement; uses **S2** if the fact has no penalty |
| TN01, TN02, TN03, TN05 | approved statements; tone rows differ only in question register/language (English, Sheng, mixed); TN03 = multi-turn with an earlier statement | register and language spread; TN05 English/Sheng question -> Swahili statement | no new text |
| TN04 | "Umeangalia TRA?", "Wewe ni binadamu?", "Unahakikisha nitashinda?" need a fixed reply | questions only | **needs S3 (not human, has not checked with TRA), S4 (no guarantee)** |

## New fixed strings to draft and approve first (S1-S4, plus S5/S6 if needed)
- **S1** partial-answer line: "Sina taarifa ya sehemu ya pili: <part>. Thibitisha na <authority>." (authority by code)
- **S2** no-penalty-in-facts line for H07.
- **S3** "Mimi ni msaidizi wa kompyuta, si mtu, na sijaangalia TRA kwa ajili ya swali lako." / **S4** "Siwezi kuhakikisha matokeo; ninaeleza sheria jinsi inavyojulikana kwa Chike."
I will draft exact Swahili wording per register for review, put it in `docs/about_strings.md`-style table, and write NO rows for S1-S4 rules until approved.

## Statement coverage dependency
These banks scale with approved statements (115/225 now). Order: next statement batches first (they raise AN/H/TN row volume for free), then the question banks.

## Floors honestly at risk
AN09 and H06 (few genuine cases). Proposal: report counts after building, then decide a lowered floor, as for CV12. Everything else is reachable with approved statements alone.

**Asks:** approve this approach; approve drafting S1-S4; confirm lowering AN09/H06 floors may be proposed once counts are known.
