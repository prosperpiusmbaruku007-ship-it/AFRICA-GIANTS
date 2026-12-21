# H03_partial_two_parts item #19: a PROPOSED replacement (2026-12-21). PROPOSAL ONLY: the bank, its review pin and the xfail marker are NOT edited.

## What is wrong with item #19
`docs/qwen17_phrase_banks/step3_answer_rules_ab.json`, bank `H03_partial_two_parts`, item **#19** (list index 18): the question asks about the penalty for a non-citizen who breaks GN 487A AND about the citizen who helps; the shown fact is `gn487a_penalty_noncitizen`, `lack` = `anayemsaidia`, and the twin shows `gn487a_penalty_citizen_facilitator` (`has` = `5,000,000`). **Under the landed served text the shown fact is no longer a partial:** the 10,000,000 row now ends with the founder-mandated sentence "TZS 5,000,000 ni faini ya raia anayemsaidia mgeni", so it states the second part too. The validator reports exactly this one problem on the committed bank: `a fact shown contains 'anayemsaidia'`. Because the bank is pinned to the advisor's review (an edit voids it), nothing was edited; `tests/test_step3_banks.py::test_the_committed_banks_have_no_problems` stays an xfail (owner: the founder, deadline: the v20 dataset build, W6).

## The proposed replacement (same bank, same slot, same GN 487A topic: it is the only GN 487A item the bank has)
```json
{
 "t": "GN 487A ilianza kutumika lini, na faini ya chini kwa mgeni anayeivunja ni kiasi gani?",
 "reg": "everyday",
 "fact": "gn487a_effective_date",
 "ask": "D",
 "miss": "faini ya chini kwa mgeni anayevunja GN 487A",
 "lack": "faini|adhabu|kifungo|TZS",
 "twin": {"same": true, "facts": ["gn487a_effective_date", "gn487a_penalty_noncitizen"], "has": "10,000,000"}
}
```
**Why it qualifies (checked against the LANDED served text, not assumed):**
- **Two genuinely SEPARATE parts, each held by a different fact.** Part 1 (when it started) is answered by `gn487a_effective_date`, whose approved statement is only "GN 487A ilianza kutumika tarehe 28 Julai 2025." and whose served row is "GN 487A ilianza kutumika lini? Ilianza kutumika tarehe 28 Julai 2025." Part 2 (the minimum fine for a non-citizen) is held ONLY by `gn487a_penalty_noncitizen` ("faini isiyopungua TZS 10,000,000 AU kifungo ...").
- **The shown fact really answers only one of the two parts.** Neither text of `gn487a_effective_date` (the approved statement and the served row) matches the `lack` pattern `faini|adhabu|kifungo|TZS`: the validator's own test (`a fact shown contains <lack>`) passes. The twin's `has` token `10,000,000` is absent from the shown fact and present in the twin fact.
- **The question does not copy either answer** (the validator's `copies_answer` check passes) and it is a question a person asks (a date and a penalty, in one breath).
- **A strict twin exists:** the SAME question with both facts shown is answered in full from the two served statements.

**Verified (nothing committed to the bank):**
1. `gen_floors_step3.validate` on a COPY of the bank with item #19 replaced: **no problems** (the committed bank has the one problem above).
2. A sandboxed generation (the same `_sandbox` / `_approve` / `_generate` harness `tests/test_step3_banks.py` uses) with the replacement: **4 base rows and 4 twin rows**, every one passing the builder's own `check_row`; the base rows answer the date and abstain on the fine ("GN 487A ilianza kutumika tarehe 28 Julai 2025. Sina taarifa kuhusu faini ya chini kwa mgeni anayevunja GN 487A."); the twin rows answer both parts in full from the two served statements and contain no "Sina taarifa".
(Harness: `scratch/test_h03_candidate.py`, a throwaway; the result is reproduced above.)

**A second candidate, held in reserve** (validates the same way; the same bank pool): `GN 487A inazuia shughuli ngapi kwa wageni, na ilianza kutumika lini?` with fact `gn487a_nature` (`lack` `tarehe|ilianza|Julai`, twin `gn487a_nature` + `gn487a_effective_date`, `has` `28 Julai 2025`). It is weaker (both parts are about the Order's basics and the served row of `gn487a_nature` is long), so the first is proposed.

## What the founder does if they approve
1. Replace item #19 of `H03_partial_two_parts` in `step3_answer_rules_ab.json` with the item above; 2. re-pin the advisor review of that bank (`docs/qwen17_phrase_banks/approvals.json`, the sha256 of the edited file) as for every earlier bank edit; 3. delete the xfail marker on `test_the_committed_banks_have_no_problems` and run `tests/test_step3_banks.py`. **Until then the item, the pin and the marker are exactly as they were.**
