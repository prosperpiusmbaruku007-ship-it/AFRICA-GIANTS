# Advisor review of the 60-row sample: what changed (2026-12-05)

Each fix has a check in `scripts/qwen17/build_dataset.py` (`check_row`) and a test in `tests/test_qwen17_builder.py` (`test_adv*`, with planted failures where a plant is meaningful). Dataset after the fixes: 2,611 rows kept (2,382 train, 229 valid) of 3,566 built.

| # | advisor point | fix | check / test |
|---|---|---|---|
| 1 | tailor targets to the ask | `tailor()` picks the verified sentence(s) that answer the ask_type (polar: the core sentence after the lead); general asks keep the whole statement; every sentence stays verbatim | `not_verbatim`; `test_adv1_*` (more than half of multi-sentence rows are tailored; card_020 deadline rows carry "siku 15") |
| 2 | memory block identical to production | **Production stores `F.ANSWER_PLACEHOLDER` for every answered turn (`pipeline.finish`, line 139); only a CLARIFICATION's own text is stored.** So the placeholder IS production's memory. The builder now builds every history through `session.add_turn` + `frame.render_user` and allows only production's strings (menus from `policy.menu_decision`, `C.V2_TOPIC_CLARIFY`, `C.applicability_clarification`, the smalltalk strings); the invented strings ("Naomba uniambie...", "Karibu, niulize.") are gone | `memory_identity`, `memory_not_production_string`; `test_adv2_*` |
| 3 | slots | a stated headcount fills `employee_count` (+ `numbers_raw`); every number in a question is in a slot / `numbers_raw` / `dates_raw`, or excluded (year, ID, phone, form number, page, percentage, date, "18 au 16") | `slot_number_missing`; `test_adv3_*` |
| 4 | vague messages | "Naomba mwongozo" rows: ask_type `other`, task `other`, confidence `low` | `test_adv4_*` |
| 5 | English labels | the partial-answer line uses Swahili topic labels (`SW_TOPIC`); authored text may not carry an English label or an underscore name | `english_label`; `test_adv5_6_*` |
| 6 | acronym casing | `lcfirst()` never lowercases an acronym ("sDL", "pAYE" gone) | `acronym_casing`; every kept question scanned |
| 7 | polar questions | each polar seed carries an authored lead (Ndiyo./Hapana.); every polar question ("Je, ...") is checked; polar seeds are kept out of the multi-part pairings | `polar_no_lead`, `polar_wrong_lead`; `test_adv7_*` |
| 8 | H07 wording | replaced with "Linganisha tarehe uliyolipa na tarehe hiyo ya mwisho." (the advisor's line). Alternatives for approval: (b) "Tazama kama ulilipa kabla ya tarehe hiyo ya mwisho." (c) "Tarehe ya mwisho ni hiyo; ulinganishe na siku uliyolipa." | `test_adv8_*` |
| 9 | stop requests | **My call: add `meta_intent = stop` (v2 schema only) and keep natural-language stop requests as rows.** The exact words ACHA / FUTA are code-handled before the model (handler exact-match) and are NOT rows; but "acha kunitumia ujumbe", "nataka taarifa zangu zifutwe" are not caught by that exact match, so without the label they would reach the model as small talk | `test_adv9_*` |
| 10 | emergency vs self-harm | `safety_intent` now has `emergency` and `self_harm`; all self_harm rows are `hand_read`; no pleasantries are appended to either | `test_adv10_*` |
| 11 | realism | (a) generation: a topic x ask x template compatibility matrix suppressed **210 of 640** generic combinations (33%); (b) a regex filter dropped **1** more row; (c) role/business introductions are natural sentences and company-like contexts are used only for company topics | `realism_reject`, `compat`; `test_adv11_*` |
| 12 | no-op corrections | a correction to the value already stated is not generated | `noop_correction`; `test_adv12_*` |
| 13 | engine needs | `missing_for()` follows the real engine signatures: SDL amount needs payroll AND headcount (`compute_sdl(gross_monthly_payroll, employee_count)`), SDL applicability only the headcount, PAYE one salary, NSSF / WCF the gross payroll | `engine_needs`; `test_adv13_*` |
| 14 | nationality vs jurisdiction | 24 contrast rows: "Raia wa Malawi anafanya kazi Dar es Salaam, analipa NSSF?" is mainland and in scope; "NSSF ya Malawi inalipwa lini?" is other_country and out of scope | `test_adv14_*` |

## Fact coverage (hard gate), reported as N/224
- approved Swahili statement: **0/224** (41 drafted in `docs/answer_statements/batch_01.md`, none approved)
- verified answered rows (the fact has verified Swahili text): 31/224
- served index row used as a distractor: 192/224
- missing-fact abstain row: 30/224
- **all four: 0/224** (the gate)
