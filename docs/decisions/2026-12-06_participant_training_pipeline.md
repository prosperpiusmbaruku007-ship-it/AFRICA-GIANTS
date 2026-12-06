# Participant messages as a training source: PLAN FOR THE FOUNDER'S OK (2026-12-06)

**Status: APPROVED by the founder on 2026-12-06 (plan, R49 and the spec section; the first-contact notice with ONE edit: "Chike iko katika hatua za mwanzo", inanimate, never implying a person; "Kilichokwisha kutumika kufundisha hakiwezi kuondolewa." kept). Extraction SOURCE: a read-only Modal function; nothing persisted except scrubbed candidates. Build order: scrub + planted tests first. Nothing below the "Already built" line exists yet.** Founder decision (2026-12-06): participant messages ARE a training source; this is how Chike grows. The rule it replaces is the working assumption in `docs/about_strings.md` and in my audit that "no pipeline exports participant text" (true today, and now deliberately changed).

## Already built today (so the plan stands on enforced ground, not intent)

| piece | where | tested |
|---|---|---|
| FUTA writes a **permanent, hash-only deletion list** (`chike-futa-deletions-kv`) BEFORE it purges; the list survives the deletion | `chike-whatsapp/modal_whatsapp.py` `futa_confirm` | `tests/test_futa_deletion.py` (order of writes; not in `_futa_stores`) |
| FUTA purges the participant from **every local backup folder** and from **new backups**; counts-only log; manifest re-verified; idempotent; the local list only grows | `scripts/futa_sync.py`, `scripts/futa_deletion.py`, `scripts/backup_dicts_local.py` | planted participants A (deleted, two identity forms) and B (kept), a positive control (an empty list changes nothing), a log with no hash, number or text |
| **Deletion-list check in every training path**: qwen17 builder (before dedupe, drop counted as `futa_deleted`), `generate_sft.py` (on the pairs, before provenance is stripped), and `assert_files_clean` before any upload: a participant row needs `pii_scrubbed: true` AND a hash not on the list; **a missing or unreadable list REFUSES** | `scripts/futa_deletion.py` + wiring | planted rows; the scanner that proves every training/upload path calls the check is itself planted (not inert) and a new script that writes a training JSONL must be registered |
| The FUTA reply promises only: **deleted from our records and from future training data** | `FUTA_DONE_TEXT` | `test_the_futa_reply_promises_only_records_and_future_training` |

**Not deployed.** The Modal change (`FUTA_DELETIONS`, the new reply text) and `futa_sync.py`'s Modal read go live with the next `chike-whatsapp` deploy; until then FUTA does not write the list. Pending code list: `docs/regen_pending.md`.

## 1. The notice (first-contact message): DRAFT FOR YOUR APPROVAL

Today's text says only "Maswali yako hutusaidia kuiboresha Chike" and "majibu mengi husomwa na mtu". It does not say the team reads the messages, that they are kept, or that they train Chike. Proposed replacement of the two bullets (Swahili; the rest of the message is unchanged):

> • Chike yuko katika hatua za mwanzo: timu ya Africa Giants husoma ujumbe wako, na majibu mengi husomwa na mtu kabla ya kukufikia, kwa hiyo jibu linaweza kuchukua muda, wakati mwingine saa kadhaa.
> • Ujumbe wako unahifadhiwa na unatumika kufundisha na kuboresha Chike. Kufuta taarifa zako, tuma FUTA: hazitatumika tena kwenye mafunzo ya baadaye. Kilichokwisha kutumika kufundisha hakiwezi kuondolewa.

**Consistency with `docs/about_strings.md`:** `who_reads` (the team reads the messages) and `retention_use` (kept, used to train and improve Chike, may change, FUTA) say the same things in the same order; the last sentence is the honest limit that no FUTA can un-train a model. I recommend keeping it: you told participants nothing else is promised, and this is the one thing a deletion cannot do. **The sentence "majina na namba binafsi huondolewa kabla ya kufundisha" is deliberately NOT included until the scrub (step 2) exists and is tested: do not tell participants something that is not yet true.** A change to the first-contact text needs the participant-disclosure test (`tests/test_first_contact.py` pins each limb) updated in the same commit.

## 2. PII scrub BEFORE any row leaves our systems (Kaggle and Hugging Face are external)

**Where it runs:** on THIS machine, in an extraction script, on text read from the archive or the hot store. **Raw participant text is never written to anything git-tracked and never uploaded**; the only artifact that may leave is a row marked `pii_scrubbed: true` with the scrubber version, and `assert_files_clean` refuses anything else (built).

**What it replaces, with placeholders:** phone numbers (all Tanzanian forms: `255...`, `+255...`, `0...`, with spaces/dashes), TIN (`ddd-ddd-ddd` and bare 9 digits), NIDA (20 digits), account / card / IMEI-length digit runs (9+ digits), emails, URLs, vehicle plates, TRA / BRELA / NSSF numbers, and any long digit run; **names** (a person's name, a business name that identifies a person) and **addresses** (street, plot, neighbourhood + town); each becomes a typed placeholder (`[SIMU]`, `[TIN]`, `[NIDA]`, `[AKAUNTI]`, `[BARUA_PEPE]`, `[JINA]`, `[ANWANI]`). Figures that ARE the question (a salary, a headcount, a turnover) are NOT identifiers and stay: they are the content the model must learn to read.

**The honest limit, stated up front:** digit-shaped identifiers can be scrubbed deterministically and I will prove it. **Names and addresses in free Swahili/English/Sheng text cannot be guaranteed by any automatic scrub.** So the automatic scrub is the FIRST filter and the human step (4) is the guarantee: a row never becomes training data without the founder reading its scrubbed text. The scrub therefore errs toward rejecting: any capitalised token that is not a known word, topic term, town in a closed list of non-identifying places, or institution (TRA, NSSF, BRELA, ...) makes the row `NEEDS_REVIEW` (placeholder inserted AND the row flagged), never silently kept.

**Test with planted identifiers** (`tests/test_pii_scrub.py`, written first): a planted set of every identifier type in every form above, in questions of every register (formal, mtaani, code-mix, typo, fragment) AND mixed into figures that must survive; assertions: no planted identifier substring survives in the output; every planted figure survives; a positive control (an empty-input / no-identifier message is returned unchanged); the scrubber is idempotent; the output of the scrub contains no digit run of 9 or more; a deliberately leaked name makes the row `NEEDS_REVIEW`.

## 3. The deletion list at extraction time (built; the extraction script will call it first)

Extraction reads rows keyed by `sender_hash` (the salted hash already on every transcript and review row). **Step zero of extraction is `futa_sync` then `filter_rows`**: a row whose hash is on the list is dropped before it is read, scrubbed or written, and the drop is counted. The list is checked AGAIN at the builder, at `generate_sft`, and at upload (built). A participant who sends FUTA after extraction but before training is removed at the next build; one who sends it after a training run cannot be removed from that run's weights (the notice says so).

## 4. Human labelling: real questions become rows only after you approve the target

1. **Extraction** produces candidate questions: scrubbed text, topic/ask suggested by the frame, register, the nearest approved statements. The model's own reply is NEVER a target.
2. **Review file** (like the statement batches) lists each candidate with its scrubbed text and the proposed target: an approved statement (the answer exists), `abstain` (no fact covers it: the fixed "Sina uhakika..." route), or a route (engine, fixed statement, refusal, menu). **A target is a founder-approved record pinned to the exact scrubbed text and target by sha256** (same mechanism as `approvals.json` for statements and `phrase_banks.py` for banks): an edit voids it, a row with no current approval does not exist.
3. **Questions the corpus cannot answer are the most valuable ones:** they become abstain rows and, via the R28 queue, new facts and statements (the loop that grows the corpus).
4. **Sealed-set overlap checks apply unchanged:** the exact, 8-gram and paraphrase (cosine >= 0.95) guards run on the SCRUBBED question against every sealed set; a real question that overlaps a sealed question is dropped from training (it may serve eval).
5. **Eval or training, never both for the same question:** each approved real question is assigned by `sha256(normalised scrubbed text) mod 10`: 0 goes to a NEW eval set (`eval/participant/`, frozen in git once built, never read for training), 1-9 to training. The assignment is a pure function of the text, so it cannot drift between builds, and the paraphrase guard is run BETWEEN the two partitions so a near-duplicate of an eval question cannot sit in training.
6. **Provenance on every row:** `participant_hash` (so FUTA can reach it), `pii_scrubbed: true`, `scrubber_version`, `approved_by`, `approved_sha256`. No phone number, no name, no raw text.

## 5. Recording it

On your OK: the spec gets a PARTICIPANT DATA section (the rules above as testable statements) and CLAUDE.md gets a rule (R49) replacing the working assumption that participant text never trains Chike. **Both are drafted below and ALREADY recorded as PROPOSED in CLAUDE.md, marked pending your OK; they do not change what any code does until the pipeline is built and approved.**

## What I need from you

1. **Approve or edit the two first-contact bullets** (section 1), including whether to keep the sentence "Kilichokwisha kutumika kufundisha hakiwezi kuondolewa".
2. **Approve the plan** (sections 2-4), or say what to change; I then build in this order, each step with its planted tests first: scrub (+ `tests/test_pii_scrub.py`) -> extraction (deletion list first) -> candidate review file -> approval records -> row builder -> eval/training split.
3. **One decision I cannot make for you:** extraction needs a SOURCE. Two choices: (a) read the live Dicts and archive through Modal each time (always current, includes anyone's text the moment they send it), or (b) read only from the local backups (a copy of participant text already sits on this PC; FUTA now purges it). I recommend (a) with a read-only function and nothing persisted but the scrubbed candidates, so there is exactly ONE place raw text lives besides the stores.
