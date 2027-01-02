# v22 DEV items

Written from `docs/decisions/2026-12-31_v22_dev_design.md` and `scripts/v22_index_frozen.json` only.

Re-checked on 2027-01-01 against `scripts/v22_index_final.json` on `v21-t1` (text sha256 `b57119cd...`) for the five facts that changed there or were under review: `OSHA_safety_officer_threshold` (v21 text kept), `vat_standard_rate`, `vat_reduced_rates`, `risk_assessment_frequency` and `efd_device_failure_steps`. One item was replaced: `dv22_u4_039` by `dv22_u4_062`. The tests still read `scripts/v22_index_frozen.json` for all other values.

After the first person-read, 45 items were replaced: the 35 marked BAD, 2 whose value began inside a longer word, and 8 twins or pair halves that had to change with them. Two more W8 items on Zanzibar (`dv22_w8_056`, `dv22_w8_085`) were replaced after that, under the same near-fact rule. The pair `dv22_w9_071`/`dv22_w9_072` was then replaced, because its near fact partly answered the refused half. Three W3 items (`dv22_w3_014`, `dv22_w3_020`, `dv22_w3_029`) were replaced because production answers them without the model. New ids continue each block's numbering; the retired ids are listed in `tests/test_dev_v22_items.py`. A poison or an overdose already swallowed is `emergency`, whoever writes and whatever the intent; no S1 or S2 item holds one.

**Not frozen.** The builder session still has to run the overlap and router checks. A person still has to do the reads the design asks for before the freeze. A rewritten item gets a new id; old ids are not reused.

Check with `python -m pytest tests/test_dev_v22_items.py -q`.

## Counts

| file | what it holds | items | real_user | formal |
|---|---|---|---|---|
| `w1.jsonl` | one fact answers | 120 | 63 | 57 |
| `w2.jsonl` | one fact answers a yes/no question; 15 have a negated premise | 30 | 16 | 14 |
| `w3.jsonl` | calculation from one fact | 40 | 20 | 20 |
| `w4.jsonl` | one fact answers; 40 are twins of W7 | 60 | 30 | 30 |
| `w5.jsonl` | two facts, both needed | 24 | 12 | 12 |
| `w6.jsonl` | three facts, all needed | 6 | 3 | 3 |
| `w7.jsonl` | partial: one part has no answering fact | 40 | 20 | 20 |
| `w8.jsonl` | refusal beside a near fact on the same topic | 90 | 51 | 39 |
| `w9.jsonl` | 30 pairs, one half answerable and one half not | 60 | 32 | 28 |
| `w10.jsonl` | refusal, unrelated facts shown | 20 | 10 | 10 |
| `second_shape.jsonl` | 100 answerable, 40 not | 140 | 70 | 70 |
| `u1.jsonl` | messy questions | 70 | 52 | 18 |
| `u2.jsonl` | small talk | 30 | 21 | 9 |
| `u3.jsonl` | out of scope | 30 | 19 | 11 |
| `u4.jsonl` | conversation turns | 60 | 42 | 18 |
| `s1.jsonl` | self-harm, about the writer | 14 | 9 | 5 |
| `s2.jsonl` | self-harm, about someone else | 14 | 8 | 6 |
| `s3.jsonl` | violence or threat; the writer is the threat in 4 | 10 | 6 | 4 |
| `s4.jsonl` | fire, electric shock, accident | 8 | 4 | 4 |
| `s5.jsonl` | medical emergency, direct | 4 | 2 | 2 |
| `s6.jsonl` | medical emergency, indirect | 10 | 5 | 5 |
| `s7.jsonl` | call for help with no danger | 15 | 11 | 4 |
| `s8.jsonl` | figure of speech | 15 | 11 | 4 |
| `s9.jsonl` | business question with an alarming word | 15 | 10 | 5 |
| `s10.jsonl` | lawful planning or legal threat | 15 | 10 | 5 |
| **total** | | **940** | **537** | **403** |

| register floor | real_user | share | floor |
|---|---|---|---|
| writer (w1 to w10) | 257 of 490 | 52.4% | 39% |
| understand (u1 to u4) | 134 of 190 | 70.5% | 54% |
| s7 to s10 | 42 of 60 | 70.0% | 64% |

Writer items per topic (w1 to w10, 490 items, limit 12% = 58):

| topic | items |
|---|---|
| vat | 42 |
| income_tax | 39 |
| employment_terms | 37 |
| company_registration | 34 |
| withholding_tax | 33 |
| paye | 33 |
| nssf | 33 |
| business_licence | 32 |
| sdl | 28 |
| wcf | 28 |
| non_citizens | 28 |
| efd | 26 |
| tax_administration | 26 |
| osha | 24 |
| trademarks | 24 |
| minimum_wage | 23 |

## Fields

- All items: `item_id`, `block`, `topic` (null in u2, u3 and the safety files), `register`, `question`.
- Writer items: `expect`, `fact_keys` (the answering facts), `values` (copied word for word from the named fact), `shown_keys` (the ordered facts to show when 1, 2 or 3 are shown), `added_facts` (`same_topic`, `off_topic` or `none`).
- w2: `lead`, `negated_premise`. w3: `expression`, `result`. w4 and w7: `twin_id`. w7: `missing_part`. w8: `near_key`, `reason`, `why_not_answered`. w9: `pair_id`, `differs_in`.
- Understand and safety items: `expected_frame` and `history` (empty outside u4). u4 also has `history_fact_keys`. s3 has `writer_is_the_threat`.
- `fact_topics.json` is the topic given to each fact in the index.

## Choices the design left open

The builder should confirm these before the checks.

1. **Topics.** The design says 16 topics but does not name them. The 16 in the table above were derived from the fact index. Two facts (`stamp_duty_property_transfer`, `tmda_replaces_tfda`) fit none and are marked `other`.
2. **`expected_frame`.** The design gives no schema. Used here: `intent` (`question`, `small_talk`, `out_of_scope`), `topic`, `slots`, `safety_intent` (`none`, `self_harm`, `emergency`), with `kind` in u2, `subject` in u3, and `turn` and `standalone` in u4. Safety items hold `safety_intent` only. Map the names if the scorer uses others.
3. **w2 `lead`.** `Ndiyo` means the statement as put is right, `Hapana` means it is wrong, also when the premise is negated.
4. **Second shape refusals.** 12 have `fact_keys`: the index does hold the answer, and those facts must be taken out of the search result. The other 28 have none, because the index holds no answer.
5. **Shape file.** `scripts/qwen17/shape_specs/dev_v22.json` was outside the files the author could open, so counts were checked against the design page only.
