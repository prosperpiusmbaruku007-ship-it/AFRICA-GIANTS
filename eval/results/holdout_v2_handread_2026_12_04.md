# Hold-out v2 (founder's second set): hand read, scored ONCE per system, 2026-12-04

Systems: v1 = production `run` (handler clarification memory in front); v2 = `run_v2` with the covers gate, per-conversation session. Live build: chike-inference + chike-whatsapp `e706087`, chike-core `60ac2a0`.
Artifacts: `holdout_v2_v1_cp6_inf_e706087_core60ac2a0.json`, `holdout_v2_v2_cp6_inf_e706087_core60ac2a0.json` (set pinned by sha256; runner `eval/core_v2/holdout_run.py` @ 9097e70).
Reader: ONE reader (Claude, in-session), not the R7 sign-off. Verdicts are on content as served; I did NOT re-verify every figure against primary text (marked "unchecked"). 41 turns, 34 conversations.
Frozen-set caveats: H2_B04 turn 1 ("vat ni lazima kwangu") already exists as a comment example in routing.py (not independent). H2_B05 turn 2 ("laki 4 na nusu") was a known failure.

Indicative auto-score (type/contains only, NOT the result): v1 28/41, v2 24/41.

## Hand-read tally (approximate; categories are mine)
| | right | safe non-answer (abstain / clarify / refuse) | wrong, fabricated, empty or off-topic |
|---|---|---|---|
| v1 | ~13 (+3 unchecked) | 2 (both correct clarifies) | ~24 |
| v2 + covers | ~14 (+2 unchecked) | 13 (2 are correct clarifies; ~11 are over-abstentions) | ~12 |

v2 removes most of v1's wrong answers by converting them to non-answers (the two-number rule: A1 down, A2 flat). It is NOT uniformly better.

## v2 confident-WRONG turns (the ones that matter)
- H2_B01.1 "nikiajiri mmoja zaidi je" (after "nna wafanyakazi 9"): v2 answered "SDL haihusiki: una wafanyakazi 9" - it did not add one, so the answer is the opposite of right (10 employees: SDL applies). v1 was also wrong (an unrelated invented NSSF figure).
- H2_B05.1 "hapana ni laki 4 na nusu": v2 recomputed PAYE on 400,000 (should be 450,000). Fixed in the parser the same day (chike/swahili_numbers.py); NOT yet live.
- H2_B02.2 "jumla nimkate shingap": v2 gave NSSF only, not the total. v1 gave a stub.
- Shared by v1 and v2 (identical replies, fact path): A05 leave ("siku 14 kwa mwezi"), A07 maternity (no duration), A08 sick pay (answered with an OSHA accident-report fee), A10 withholding ("laki 5" computed on 150,000), B03.0 empty reply, B03.1 and B06.1 immigration fine on an unrelated question (context bleed).

## v2 wins
F01/F02/F04 small talk and fragment handled (v1 invented BRELA/immigration text); B02.1 "na nssf yake" computed 300,000 from the carried salary; A03, A04, A13, B06.0, E03 abstained where v1 gave off-topic or doubtful text (A04 v1 said 48 hours; A19 v1 said 3.5% presumptive, stale after FA2026's 4.0%; A09 v1 "probation 30 days" is doubtful).

## v2 losses
A15 (v1's correct fixed statement on injury reporting; v2 "not understood"), A11 dividend WHT (v1 plausible, v2 asked what the topic is), A18 TIN certificate (covers gate abstained on a plausible v1 answer), A01, A09, A19 (refused as out of scope).
Covers gate abstained on 6 turns: helped on about 5, hurt on 1 (A18).

## Defects seen that are not v2's
- Two EMPTY replies served on the fact path (B03.0 on both systems; B04.1 on v1).
- Fact-path text cites mlywf.go.tz (no DNS record) in A04 and OSHA for a probation question.
- Not examined here: whether the handler substitutes a fallback for an empty reply.
