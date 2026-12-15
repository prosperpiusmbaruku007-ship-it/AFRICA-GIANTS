# Sealed answer set v19: access log (plan section 8, founder amendment 1)

The plaintext of the sealed set lives ONLY in the private Hugging Face repo `prospAprospA007/africa-giants-sealed-v19`. Every download, read or edit is recorded here: date, who, purpose. No content. **No fact-authoring or data-authoring session may download or read it.** The stage-2 harness reads it once per label.

| date (UTC) | who | what | purpose |
|---|---|---|---|
| 2026-12-15 | Claude Code session (the one that drafted the set) | WROTE `claude120/answers_claude120.jsonl` (120 items), local scratch copy deleted-after-freeze rule applies | drafting, quote verification, overlap check |
| 2026-12-15 | Claude Code session (same) | READ its own 120 items locally to verify quotes / overlap / spread | drafting |

**Separation note.** That same session had also read the v18 stage-2 diagnosis earlier the same day (it wrote it). The 120 items were drafted from the cached primary sources with the served index, `locked_facts.json`, the diagnosis outputs and every eval row closed, and an automated rejection check (exact / 8-gram / 5-gram Jaccard against train, valid, judge400, hold-outs, probe and suites) flagged and forced the rewording of 5 items. The session still cannot be called blind to the diagnosis; **it must not author index facts or round data**, which a fresh session must do.
| 2026-12-15 | Claude Code session (same) | DOWNLOADED `founder/founder_30.txt` (founder-uploaded) | wrote the 30 golds from cached primary sources (quote-verified); question text was loaded programmatically and not copied into any file outside the private repo and local scratch |
| 2026-12-15 | Claude Code session (same) | WROTE `candidate/answers_candidate150.jsonl`, `review/skim_all_150.md`, `review/gold_sample_30.md` | founder review files; sample draw seeded by sha256 of the candidate (b32709e8...) |
| 2026-12-15 | Claude Code session (same) | WROTE `frozen/answers_v19.jsonl` (same bytes as the approved candidate, sha256 b32709e8...); re-ran quote verifier (150 items, 0 failures) and overlap check (0 flagged) | FREEZE |
| 2026-12-15 | Claude Code session (same) | deleted the local scratch copies of the set, the founder file, the review files and the drafting scripts | post-freeze cleanup |

**Freeze rule.** From this freeze the file is read only by the stage-2 harness (once per label). The next step, the index fact batches, runs in a FRESH Claude Code session that never opens the sealed set.
