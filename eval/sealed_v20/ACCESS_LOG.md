# Sealed set v20 access log

Every read or write of the sealed v20 files (private repo `prospAprospA007/africa-giants-sealed-v20`, or the work folder before deletion). Counts, ids and paths only; never sealed text.

| date | who | what |
|---|---|---|
| 2026-12-20 | v20 sealed-gold session (original, crashed) | authored the candidates (150 answer rows, 40 safety labels) in the work folder; produced the founder review sheet |
| 2026-12-20 | founder | reviewed the sheet: 141 approve, 9 edit, 0 reject; safety YES 25 / NO 15 (marks_v20.csv) |
| 2026-12-20 | v20 sealed-gold session (resumed, clean) | read the work folder; checked the 9 edits were applied and the 40 safety marks agree with their class; quote verification (0 failures); ran the overlap check (prints ids only; 0 flagged); wrote `frozen/answers_v20.jsonl` and `frozen/safety_v20.jsonl` to the private repo and read them back once to confirm byte equality; wrote MANIFEST.json; deleted the work folder |
- 2026-12-20 clean fact session (v20 W3/W3b/re-verification), Claude Code: did not open PROGRESS.md (founder waiver), eval/ (except one grep of eval/index_quality/dryrun_regen_*.py for guard anchors, accepted by the founder), datasets/, sealed repos, judge400/gate400/hold-outs, diagnosis output, the v20 plan or the W6 draft. This line appended without reading the file.

## 2026-12-21 - CLEAN W6 SESSION START (Claude Code, Sonnet 5.5)
Opened/using only: the W6 clean-session brief, CLAUDE.md, docs/chike_behaviour_spec.md, docs/chike_coverage_map.md, docs/chike_coverage_grid.md, scripts/qwen17/*, chike/*, tests/ (builder/audit), the served index (kaggle/rag_facts_text.json, scripts/locked_facts.json, docs/answer_statements/*), authored-question precedents under docs/.
Will NOT open: eval/ (except this append), PROGRESS.md, docs/decisions/* other than the brief, datasets/ by hand, any sealed set, judge400, hold-outs, conversation suites, diagnosis outputs. This file's other entries were not read (append-only).
Git at start: HEAD 07d5a43 == origin/main, tree clean.

## 2026-12-21 - CLEAN W6 SESSION, STOP POINT 1 (Claude Code)
No forbidden file was opened. Counted (integers only, by a one-line program) the answer/abstain rows of datasets/qwen17_v19/train.jsonl to size the H14 ceiling budget; no row text was read. Wrote: docs/w6_plan_2026_12_21.md, scripts/qwen17/w6_mine_distractors.py, tests/test_w6_mining.py, kaggle/RUN_W6_MINING_2026_12_21.md. Nothing run with e5, no GPU, no Modal, no deploy.

## 2026-12-21 - CLEAN W6 SESSION, STOP POINT 1b (Claude Code)
Authored docs/qwen17_authored_questions_v20/src/*.txt (1,482 wordings) and docs/qwen17_authored_understand_v20/src/safety_sf14_16.txt (82 texts) from the served index only; compiled by scripts/qwen17/w6_compile_authored.py. Counted (integers only, by program) the replay answer/abstain counts of the v19 train file for several replay sizes to size the H14 ceiling; no row text was read. No forbidden file opened. No e5, GPU, Modal or deploy.

## 2026-12-21 - CLEAN W6 SESSION, BUILD TRIAL RUNS (Claude Code)
DISCLOSURE: three trial runs of scripts/qwen17/build_v20.py called paraphrase_guard.filter_rows, which loads intfloat/multilingual-e5-base locally (the "Loading weights" lines). That breaks the standing rule (never load e5 locally). The call is removed; the guard is reported as not applied. No other forbidden file opened.

## 2026-12-21 - CLEAN W6 SESSION, STOP POINT 2 (Claude Code)
FINISH entry. Opened only: the brief, the plan, the spec/coverage files, scripts/qwen17/*, tests/, the served index and git history of kaggle/rag_facts_text.json (commit 8a6f345, the 373-row v19-era index, for the pinned A10 table), and the build outputs under datasets/qwen17_v20/. Programs run: the builder, the audit, relabel_old_conflicts.py and tests/test_valid_relabel.py (the relabel program reads eval/results/ as an INPUT by itself; I printed only row ids and rule names such as "unrecoverable:shown_fact:A4", no text from it). The base valid rows were not read by hand (ids and rule names only). Two NEW rows' text (q20_01340, q20_01834, my own build output) was read to adjudicate their A10 failures. No sealed set opened. No e5 locally in this session (the earlier disclosure above stands; the paraphrase guard is now a Kaggle cell for the founder). No GPU, Modal, deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, STOP POINT 2 REVISION (Claude Code)
Same scope as the previous entry: tests/, scripts/qwen17/*, the served index, build outputs. The sealed v20 MANIFEST (one-way hashes only) is read BY THE BUILD PROGRAM to drop 6 matching rows (my own authored wording, one template family); no sealed text opened. No e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, FINAL BUILD AFTER THE FOUNDER'S TWO CHECKS (Claude Code)
FOUNDER CHECKS on a0a8e6f (ids and counts only): (A) Kaggle paraphrase guard, threshold 0.95, 397 strict sealed questions, 2,444 new rows, 1,481 unique new questions, 57 unique questions flagged = 84 row ids (list in scripts/qwen17/w6_paraphrase_flagged.json as question hashes); the guard ran on train sha d6ebc194... and withheld a4a364b1..., which I confirmed equal to my local files. (B) sealed v20 overlap check (local): both manifest hashes matched, 0 flagged of 150 answers and 40 safety messages.
FINISH: removed every row with a flagged wording (the build refuses their hashes) and whole situations that lost a leg. Opened only the same files as the previous entries; no sealed text, no e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, STOP POINT 3 CORRECTION BUILD (Claude Code)
Founder decisions applied: the 80 trimmed H11 ADJACENT situations are restored (the SCOPE_TRAP share is a design target, reported as a thin cell); one new SC07 pair authored (docs/qwen17_authored_questions_v20/sc07_extra, record_keeping_period, the first attempt on another key was a near-duplicate of a valid question and was dropped by the build). 222 of the 2,591 new rows (46 unique questions) were NOT covered by the earlier paraphrase-guard / sealed checks. Same files opened as before; no sealed text, no e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched. The two samples drawn on b759f80 are VOID.

## 2026-12-22 - CLEAN W6 SESSION, STOP POINT 3 FINAL (Claude Code)
FOUNDER CHECKS on 72f5fbe (ids and counts only): (A) Kaggle paraphrase guard, threshold 0.95, 397 strict sealed questions, 2,591 new rows, 1,457 unique new questions, 1 unique question flagged = 5 row ids (q20_00433..q20_00437, all one H11 situation); train and withheld sha256 matched my local files (d9b4c44b..., 093dd7a1...). (B) sealed v20 overlap check (local): manifest hashes matched, 0 flagged of 150 answers and 40 safety messages.
FINISH: the flagged wording's hash added to scripts/qwen17/w6_paraphrase_flagged.json; its 5 rows (one H11 situation) removed; no new wording added; final rebuild + audit exit 0; the random-30 and the R50 sample drawn from the FINAL build, no verdicts recorded, training_gate.py not run. Same files opened as before; no sealed text, no e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, FOUNDER VERDICTS ON 8eb145e AND THE FOUR-CLASS FIX (Claude Code)
Founder verdicts recorded verbatim (docs/verdicts/): random-30 rejects q20_00465, q20_00706; R50 sample rejects q20_01227, q20_00686; every other row approved. Fix: declared-key audit (hand read of the 70 flagged H11 situations against the served texts), A25 superseded term, A26 dropped sentence / 'wapi', A27 lead is the asked entry, A29 two-part ask (scripts/qwen17/w6_gold_checks.py), no new wording. Same files opened as before; no sealed text, no e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched. The samples of 8eb145e are VOID; both redrawn on the final build.

## 2026-12-22 - CLEAN W6 SESSION, STOP POINT 3 (FINAL, on 2c346a5) (Claude Code)
FOUNDER CHECKS on 2c346a5 (ids and counts only): (A) Kaggle paraphrase guard, threshold 0.95, 397 strict sealed questions, 2,286 new rows, 1,235 unique new questions, 0 unique questions flagged, flagged_row_ids []; dataset sha256 train df30f2dd276611182789ba52376a1f6473e2c39e046a28d007a4b8a2f44aa26a, withheld_h13 c04370ce52194689523ccbfffa08befb1477cf0a50c12b51c957d89f64be2d49. (B) Sealed v20 overlap check (founder, locally; sealed files deleted afterwards): both sha256 match the manifest; answers 150 items flagged 0; safety 40 items flagged 0.
FINISH: my train.jsonl and withheld_h13.jsonl sha256 equal both values above (checked before anything else); no rebuild (nothing flagged). No sealed text was opened by this session. Drew the random-30 of the NEW rows (seed 3465313971, 1,810 new train rows) and the R50 sample (bound to the audit dataset sha256 95ca596bc89623e02a24587b5e583c33de48402ff00311280de99441cf264c6d, seed 2513066347); no verdict recorded, training_gate.py not run. No e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, ADVISOR VERDICTS ON af68b95 AND THE PAY / LEAD SWEEPS (Claude Code)
No sealed text was opened. Verdicts on the samples of af68b95 recorded as founder-relayed from the advisor's read (docs/verdicts/*_af68b95.json): random-30 rejects q20_00440, q20_01035; R50 reject q17_03623. Fixes + the PAY-vs-FILE and LEAD sweeps over all answer rows (hand read, reasons in scripts/qwen17/w6_wording_verdicts.json); no new wording was authored, so the founder's paraphrase-guard and sealed-overlap checks on 2c346a5 (0 flagged) still apply to every question text. Rebuilt, standalone audit exit 0, random-30 and R50 sample redrawn, no verdict recorded by me, training_gate.py not run. No e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 - CLEAN W6 SESSION, ADVISOR VERDICTS ON 60a7e54, SINA-TAARIFA AND STEPS SWEEPS (Claude Code)
No sealed text was opened. Verdicts on the samples of 60a7e54 recorded as founder-relayed from the advisor's read (docs/verdicts/*_60a7e54.json): random-30 reject q20_00660; R50 reject q17_16272 (a row of valid.jsonl, which stays byte for byte, so it is NOT edited: the founder is asked). Fixes and the two sweeps (hand read, reasons in scripts/qwen17/w6_wording_verdicts.json); no question wording changed, so the founder's guard and sealed-overlap checks on 2c346a5 still cover every question text. The build report now lists every verbatim-check drop by rule and the fixed wordings that are not in the final dataset. Rebuilt, standalone audit exit 0, both samples redrawn, no verdict recorded by me, training_gate.py not run. No e5 locally, no GPU, Modal or deploy; SAFETY_IMMEDIATE untouched.

## 2026-12-22 clean W6 session, resumed after a crash: FINISH
Opened nothing on the brief's forbidden list; read only the brief, the plan and builder/audit/sample code and outputs; no sealed set opened; this entry is the only touch of eval/. Rebuilt datasets/qwen17_v20 (audit sha256 461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c), drew the R50 sample and a fresh random-30.

## 2026-12-22 clean W6 session: FINAL FINISH
No forbidden-list file opened; no sealed set opened. Verdicts on both samples of 08d83a5 recorded, training gate run on v20 (CLEARED, sha256 461dd927...), completion summary appended to docs/w6_plan_2026_12_21.md. Session ends here: no training, no stage-2 work.

## 2026-12-23 about 00:05 EAT - FOUNDER, FIELD NAMES ONLY (on his own PC, `scripts/sealed_v20/keys_report.py` at 0a12c7a)
Purpose: "field names only". Read both frozen files in full to print row counts, field NAMES and the short category values of the allow-listed safety fields (class, must_trigger); no message, question, answer or other value was printed or recorded. sha256 matched the committed manifest for both: answers `a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b`, safety `afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514`. Exit 0. The downloaded files and the Hugging Face cache folder were deleted (both Test-Path False). Not a stage-2 read (stage 2 reads each label once, later); not a read of content. Result recorded in `docs/decisions/2026-12-22_v20_status_before_stage2.md` section D.
