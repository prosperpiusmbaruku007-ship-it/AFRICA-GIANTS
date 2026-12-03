# 2026-12-03 — PLAN (not built): ANSWER CARDS

Founder's decision 5 (2026-12-03). **Nothing here is built, drafted or deployed.** It is the plan, with estimates, for approval.

## What a card is
A standalone Swahili answer for ONE confirmed fact, written to be shown to a participant as it stands:
- **question-independent**: it opens with the claim, never with "Ndiyo." / "Hapana." (SELECT's measured defect: a fact's own yes/no lead was carried to a different question and inverted `eval_180`);
- **no internal notes**: no "(si nssf.go.tz)", no key names, no "Thibitisha" sentence (the authority line is appended deterministically), no section numbers of a consolidated Act (R44);
- **one claim, its qualifier and its date/regime** (R2, R5): a rate carries its Finance Act year, a wage its GN 605A;
- **hash-pinned**: each card stores `fact_key`, `sha256(fact text + correct_value + primary_source)` at approval, and `sha256(card text)`. A change to the fact changes the first hash and the card becomes `STALE` (never served) until re-approved; a changed card needs a new approval. A test fails if a served card's pinned fact hash no longer matches `locked_facts.json`.
- written Swahili-first (R, section 10), register stated per card.

## Count (measured from `scripts/locked_facts.json` today)
- 296 entries. **232** carry a CONFIRMED-family status (CONFIRMED, CORRECTED, UPDATED, RE-AUTHORED, RESOLVED, PARTIAL, STRUCTURE, plus 14 `LOCKED`); **8** are HEDGE / NOT SETTLEABLE (no card: the card IS "Sina uhakika, thibitisha na X"); **56** have no status (not eligible until read, R29: status is not evidence, `verified_by` is).
- Founder said "each CONFIRMED fact": **strict CONFIRMED prefix is a subset of the 232**; the exact strict count and which of the `LOCKED`/`PARTIAL` ones qualify is the first thing the batch tool prints, for approval.
- Some facts are sub-facts of one question (e.g. the NSSF party split, VAT thresholds). Estimate **150–200 cards** after merging, **not 232**. The served index has 224 rows, 123 of them English `key: value` rows written for the model; cards replace those rows' served role, so they are what unlocks SELECT's coverage.

## Batches
- **Batch size 20 cards** (one reader can check 20 against their sources in a sitting; the batch review is the R7-style human gate for text a participant will read). ≈ **8–10 batches**.
- Ordered by traffic and risk: payroll levies (NSSF, PAYE, SDL, WCF), VAT, EFD, BRELA fees, GN 487A, GN 605A, OSHA, procurement.
- A batch is: card text + the fact's `correct_value`/`primary_source` side by side + the hash, as one file `docs/answer_cards/batch_NN.md` for **your** approval. Approval is recorded in the file (name, date) and pinned; nothing is served from an unapproved card.
- Drafting is by me from the fact only (never from a model-written answer); each card is checked mechanically before you see it: every figure/date in the card appears in the fact, no `Ndiyo.`/`Hapana.` lead, no key-row syntax, no section number of a consolidated Act, no internal-note markers, length bound.

## How SELECT would use them
- Retrieval keeps embedding the existing rows (ask-aligned leads matter, R15) but the card is what is SENT: the pick is of a card id, so the user-facing text is always an approved card. This removes the English-row limit (19 of 69 SELECT picks touched an English row) and the cross-question lead.
- The covers judgement stays (the covers gate); SELECT's other failure, picking a wrong-topic card, is untouched by cards and needs the second check measured separately before SELECT is ever reconsidered. **Cards do not make SELECT better than v1 on their own; that is measured, not assumed.**

## How LoRA training would use them
- A card is the TARGET output for many paraphrased questions. Questions are authored separately, Swahili-first, in the three registers (≥40 business_market / ≥30 formal / ≥20 rural per 100), never translated; `eval_set` split by source family (R6): cards from TRA/BRELA/NSSF/OSHA/WCF primary sources train; practitioner-advisory-derived questions stay eval.
- ~150–200 cards × 5–8 questions ≈ **1,000–1,600 pairs** of fully hash-traceable data, passing the 18-field schema (R3). A card change re-opens its pairs. This is a plan input to the retrain question only; **`DECIDED 2026-09-24 — DO NOT RETRAIN` still stands** until its stated conditions are met.

## Risks stated
- One reader (me) drafts and mechanical checks run, but **a card is only as right as its fact**; the 56 no-status facts and the 8 hedges are excluded, and R28/R29 passes still apply before any card on a corrected fact.
- A card is a frozen statement: it can go stale like any index row. The pinned fact hash is the only thing that catches it, so the test is part of the build, not a follow-up.
- Cost: ~10 batches of founder review time. Not started until you say so.
