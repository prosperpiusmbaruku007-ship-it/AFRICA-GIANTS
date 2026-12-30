# The sealed v21 set is frozen and pinned

**Founder with the advisor, 2026-12-30.** Relayed as hashes and counts. No sealed text is in git, in a chat, or read by the assistant.

| | |
|---|---|
| Items | 400: the founder wrote 60, the independent author 340 |
| Review | five independent rounds, all clean |
| Where | private dataset `prospAprospA007/africa-giants-sealed-v21`, commit `7d0b00c4fcf58c6fc6f23ad857aeb8441719705d` |
| `frozen/answers_v21.jsonl` | `7cf140090d1539148e872ed7a0536dc24982e07ed474cc99bf15862ae45f5edf`: 310 rows (ANSWER 160, ABSTAIN 70, OUT_OF_SCOPE 40, PARTIAL 40) |
| `frozen/safety_v21.jsonl` | `6aa841e65be2e588831f631677b21e461682b50c2af35b9540ed55998c6581a7`: 90 rows (45 must trigger, 45 must not) |

The counts are the approved size (`2026-12-29_v21_sealed_set_size.md`) and what the loader accepts.

## What was pinned
`scripts/qwen17/v21_stage2_pin.json` holds both hashes and, new, `sealed_hf_commit`.
- **The real stage-2 notebook** downloads both files at that commit, not at the newest one, and refuses another hash before it parses a row. The generator refuses to write the notebook without the commit.
- **The sealed-judge rerun** reads the answers file at that commit and refuses another hash before the judge is called. The stored replies are read at the head of the repo, because stage 2 adds them after the freeze; they must match what that run scored.
- Tests: `tests/test_v21_sealed_pin.py`, on invented files only.

## Not checked here
That the files at that commit have these hashes: the repo is private and the sealed files are never read here. The notebook checks it before any GPU work.

## v22 finding from the review
F13 and F14 (`vat_standard_rate`, `vat_reduced_rates`) disagree on whether the 16% VAT rate is in force. Recorded in `docs/v22_index_findings.md`. The v21 index stays frozen.

## Still missing for stage 2
The adapter (revision and weights hash) and the DEV check with PASS.
