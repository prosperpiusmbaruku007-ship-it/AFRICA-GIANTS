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

## 2026-12-15 — index-growth session (append-only; this entry written WITHOUT reading the rest of this file)
Separation rules in force for this session (founder's instruction, v19 index growth by topic):
- NOT downloaded/opened/read: private repo prospAprospA007/africa-giants-sealed-v19; eval/sealed_v19/* other than MANIFEST.json; any eval result.
- NOT read: docs/decisions/2026-12-15_stage2_v18_nogo_diagnosis.md, eval/controls/stage2_diagnosis_2026_12_15/*, eval/results/*, judge400, holdout_v1/v2, conversation suites, valid split, sealed probes.
- No fact is chosen, worded or checked using them. docs/decisions/2026-12-15_round_v19_plan.md: items and rules only.
- Allowed inputs: coverage grid/map, locked facts + served index, docs/answer_statements/*, sources/ + manifest, primary sources online, CLAUDE.md.
- This append touched ACCESS_LOG.md only (write, not read).

## 2026-12-16 — index-regen / v19 data session (append-only)
Separation rules in force as before. At session start this session ran `ls eval/sealed_v19` (file names only) and displayed the LAST 15 LINES of this ACCESS_LOG.md (log text, no sealed item); MANIFEST.json and every other sealed file were not opened. Private repo not touched. Decision note, diagnosis, eval results, judge400, hold-outs, conversation suites and sealed probes not read.

## 2026-12-16 (later) — v19 step 4/5 session continuation (append-only)
Separation rules unchanged. Read: MANIFEST.json top-level fields only (private repo name/path, file sha256) to make scripts/sealed_v19/overlap_check.py verify the frozen file and print only counts + ids. The private repo, the sealed items, the diagnosis, eval results, judge400, hold-outs, conversation suites and sealed probes were NOT opened. The overlap check against the sealed set is run by the FOUNDER on the built datasets/qwen17_v19.

## 2026-12-17 — sealed overlap check run by the FOUNDER (append-only)
The founder ran `scripts/sealed_v19/overlap_check.py` on the built `datasets/qwen17_v19` (dataset sha256 `951fb675c3261b2bb400a815860e537f0a79e53a26d5e85b09c57c215c432433`): **flagged 0, exit 0**. The downloaded sealed file was deleted afterwards and the token cleared. This session did not download or open the sealed file; it records the founder's reported result only.

## 2026-12-17 (later) — sealed overlap check re-run by the FOUNDER on the step 5h dataset (append-only)
The founder ran `scripts/sealed_v19/overlap_check.py` on the built `datasets/qwen17_v19` (dataset sha256 `c5ce0c9b79b2a9b5e338668d547d341b8a32f6bc4b5d4116df07b6fbb29c7ab2`): **flagged 0, exit 0**. This session did not download or open the sealed file, the diagnosis, eval results, judge400, hold-outs, conversation suites or sealed probes; it records the founder's reported result only.

## 2026-12-18 — stage-2 harness for the sealed set PREPARED (append-only; no access)
This session wrote the scorer (`scripts/qwen17/eval_sealed_v19.py`), the signed-bar table (`decision_rules.STAGE2_SEALED_V19`) and the v19 stage-2 notebook, and tested them ONLY on a synthetic file with the frozen schema (fabricated text, same block composition). Read: `MANIFEST.json` top-level fields only (private repo name and path, file sha256, composition, the signed bars). **This session did not download or open the sealed file, its replies or any result of it**, and did not open the diagnosis outputs, judge400 gold, hold-outs, conversation suites or sealed probes. The first real read is the stage-2 notebook itself, once for the label `qwen17_v19`; the hand adjudication of its N1 queue will be logged here when it happens.

## 2026-12-18 (later) — local adjudication path built (append-only; no access)
Built `scripts/sealed_v19/adjudicate.py` (+ runbook `docs/sealed_v19_adjudication_runbook_2026_12_18.md`) for the FOUNDER's own hand adjudication of the N1 queue. Tested only on a synthetic file. **No Claude session runs it or reads its folder**; it prints counts, ids and paths only. The founder's actual run will be logged here by the founder (date, "N1 queue adjudication", no content). This session still did not download or open the sealed file or any result of it.

## 2026-12-19 (append-only) — five sealed items pasted into the advisor chat
2026-12-19: after the label qwen17_v19_vllm_awq was read (set burned for choosing fixes, R21), the founder pasted 5 sealed items (question + v19 reply) into the advisor chat while marking the diagnosis sample. These items are not used to choose any fix.
