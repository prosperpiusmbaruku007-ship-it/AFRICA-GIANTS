# R50 changed: the training gate is an automated audit plus a 30-row founder sample (founder, 2026-12-08)

**Decision (founder).** No full reading pack. The training gate is now

- **(a)** the advisor's automated checks over **ALL rows** pass on every build (`scripts/qwen17/audit_dataset.py`, run by `build_dataset.py` after the outputs are written, any failure exits non-zero); and
- **(b)** the founder approves a **random 30-row sample drawn after the FINAL rebuild, stratified by rule family** (`scripts/qwen17/founder_sample.py`).

`scripts/qwen17/training_gate.py` accepts exactly that: the audit report pinned to the sha256 of the CURRENT train+valid bytes with zero failures, and `docs/founder_sample_30.json` recording the seed, the 30 row ids and the founder's verdicts. It no longer asks for the 4,623 per-row reads or the per-bank founder roles.

**Why it is safe to do (the conditions that make it a gate, not a gesture):**
1. **The draw cannot be re-rolled or hand-picked.** The seed is the first 8 hex digits of the dataset hash; the gate recomputes the draw from the current dataset and refuses a record whose ids are not exactly that draw, in that order.
2. **A rebuild voids both limbs.** The audit report and the sample both carry the dataset hash; one built from older bytes is refused.
3. **The audit is whole-dataset, not sampled,** and each check is planted (fires on a violating row, quiet on a clean one: `tests/test_audit_dataset.py`).
4. **Only the founder's own reply is recorded** (`founder_sample.py record`); a pending or rejected verdict refuses, naming the row. The assistant never records a verdict on its own initiative.
5. **The audit refuses to draw on a dirty dataset:** `founder_sample.py draw` requires a clean audit of the same bytes.

**What changed in the mechanism.** The build still marks rows from banks the advisor approved but the founder has not read with `awaiting_founder: true`; that flag is information only now and the gate does not read it. The 2026-12-06 text of R50 (gate = the advisor plus the founder's recorded reads, "founder_all_rows" for the safety bank) is superseded. The pins in `docs/qwen17_phrase_banks/approvals.json` stay as the record of what the advisor approved.

**What the audit checks (A1-A5; A6 lists).** A1 answer numbers are a subset of the facts shown; A2 understand-frame numbers are grounded in the user's own text; A3 banned patterns (a section number in answer text, the superseded EFD rule, 14,000,000 as the EFD line, 16% VAT as in force, a contact-with-TRA claim); A4 an approved-statement row is the pinned text, a sentence subset, or a headline-preserving variant; A5 no answer sentence ends in an abbreviation; A6 (listed, not failed) answers carrying a capture date.

**The three defects the advisor found in e2a5244 and their fixes.**
1. `corporate_tax_rate` (89 rows answered a general "kodi ya kampuni ni asilimia ngapi" with only the DSE 25% sentence): `tailor` now never drops the headline (first) sentence when the headline answers the ask, unless the question names something only the later sentence holds (`_specific_words`). The same fault was audited across EVERY multi-sentence statement: 492 rows over 46 statements before the fix (A4), 0 after.
2. The sentence splitter split "fomu Na. 128" at "Na.": 15 rows taught "kwa fomu Na." with no number. `sentences()` now re-joins an abbreviation (Na., No., Nr., Kif., Cap., k.m., ...) to a following number or lowercase word (test added).
3. `efd_receipt_per_transaction_no_minimum` redrafted, scoped to EFD users, "kwa mkono ... taarifa rasmi" dropped; sent for re-approval in batch 10 (the old approval is void by its pinned hash).
