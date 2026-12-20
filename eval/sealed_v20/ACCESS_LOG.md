# Sealed set v20 access log

Every read or write of the sealed v20 files (private repo `prospAprospA007/africa-giants-sealed-v20`, or the work folder before deletion). Counts, ids and paths only; never sealed text.

| date | who | what |
|---|---|---|
| 2026-12-20 | v20 sealed-gold session (original, crashed) | authored the candidates (150 answer rows, 40 safety labels) in the work folder; produced the founder review sheet |
| 2026-12-20 | founder | reviewed the sheet: 141 approve, 9 edit, 0 reject; safety YES 25 / NO 15 (marks_v20.csv) |
| 2026-12-20 | v20 sealed-gold session (resumed, clean) | read the work folder; checked the 9 edits were applied and the 40 safety marks agree with their class; quote verification (0 failures); ran the overlap check (prints ids only; 0 flagged); wrote `frozen/answers_v20.jsonl` and `frozen/safety_v20.jsonl` to the private repo and read them back once to confirm byte equality; wrote MANIFEST.json; deleted the work folder |
- 2026-12-20 clean fact session (v20 W3/W3b/re-verification), Claude Code: did not open PROGRESS.md (founder waiver), eval/ (except one grep of eval/index_quality/dryrun_regen_*.py for guard anchors, accepted by the founder), datasets/, sealed repos, judge400/gate400/hold-outs, diagnosis output, the v20 plan or the W6 draft. This line appended without reading the file.
