# MANDATORY SESSION START — READ THIS FIRST

Every time you start a new session you MUST:
1. Read this entire CLAUDE.md file
2. Read PROGRESS.md immediately after
3. Run `git status` AND `git log origin/main..HEAD` together, every time — not `git status`
   alone. `git status` does not show unpushed commits sitting ahead of origin/main; they are
   invisible unless you diff against the remote explicitly. Proven costly 2026-08-26: three
   commits accumulated local-only for a full session with no signal, and a Kaggle regen was
   about to run against a stale clone of origin/main as a result (see PROGRESS.md, "THREE
   COMMITS SAT UNPUSHED"). Fetch first (`git fetch origin`) so the comparison isn't stale.
4. Summarize current project state before doing anything, including whether local HEAD is
   ahead of origin/main and by what
5. State what the next step is based on PROGRESS.md
6. Ask for confirmation before starting any work

Do not skip this. Do not assume. Always read both files first.

---

# 1. PROJECT IDENTITY

**Product name: CHIKE BY AFRICA GIANTS.** The AI assistant is named CHIKE. The company is AFRICA GIANTS.

AFRICA-GIANTS is a Tanzanian-Swahili AI compliance navigator for informal businesses.
It is NOT a chatbot, marketplace, fintech app, or general-purpose assistant.
It moves knowledge and trust instead of goods. Marginal cost per answer ≈ electricity.
The moat is a proprietary corpus of verified Tanzanian compliance Q&A — irreplicable after ~18 months.
Strategy and all architectural decisions: **docs/reference_narrative.md** — read before any decision.

---

# 2. WHAT THIS AGENT MUST NEVER DO

**R1 — Never reference TANePS.**
The live national procurement system is NeST (mandatory from 1 Jul 2023, PPRA.go.tz).
TANePS was decommissioned 31 Dec 2023. Citing it destroys credibility in any government meeting.

**R2 — Never encode a VAT rate, threshold, or withholding % without citing the instrument that sets the figure (the Act or the Government Notice, with its year).**
Finance Act 2025 changed multiple rates effective 1 Jul 2025 and 1 Sep 2025.
Any pre-Jul-2025 VAT data is wrong for current obligation calculations.
*(Amended 2026-12-04 on the founder's instruction. It read "the Finance Act year". The VAT registration threshold is set by GN 448Y of 2023, a regulation, not a Finance Act, so "Finance Act year" could not be satisfied
truthfully for it; the rule is the instrument that actually sets the figure.)*
**Deadline discrepancies (added 2026-12-04, founder):** when an Act and its Regulation give DIFFERENT deadlines for the same duty, an answer card uses the **stricter (shorter)** deadline and records the discrepancy
(worked example: the WCF employer's accident report, Act s.34 "seven days" vs GN 185/2016 "seven working days": the card says "siku 7").
**No rebuttals and no history in cards (added 2026-12-04, founder):** an answer card states the fact only. It never says what a figure is NOT ("si asilimia 6", "TZS 26,000 si sahihi") and never what the old rule was
("ilishusha kutoka asilimia 4", "hakijabadilika tangu 2015"). Enforced by `scripts/answer_cards.py` (`_REBUTTAL`); the one waiver is card_001, approved as written before the rule existed (founder's call to trim it).

**R3 — Never move a pair to cleaned_pairs/ without all 18 schema fields populated.**
See schema/pair_schema.json. Incomplete pairs corrupt the training set silently.
Pipeline must reject any pair that fails schema validation.

**R4 — Never use a source from the citation laundering list (Section 3) as authoritative.**
Pattern: plausible facts, fabricated citations. Even if the underlying fact is real,
an invalid source disqualifies the pair. Re-verify against Section 4 whitelist sources.

**R5 — Never quote a minimum wage figure without citing GN 605A.**
The 2022 wage order was REVOKED effective 1 Jan 2026.
Quoting old rates gives wrong payroll advice to every Tanzanian employer.

**R6 — Never write training pairs and eval pairs from the same source document family.**
Training sources: TRA/BRELA/NSSF/OSHA primary portals + official gazettes.
Eval sources: EY/KPMG/PKF/VELMA/Bowmans/Clyde&Co practitioner advisory alerts.
Contamination inflates accuracy scores without improving real-world performance.
Quarantined eval-family firms (this session): velmalaw.com, bowmanslaw.com, clydeco.com —
their files live in data/source_documents/immigration_eval_family/ (NOT immigration/) and
must never feed training; reserved for eval-set expansion only.

**R7 — Never ship any user-facing product before BOTH accuracy gates pass.**
Gate 1: >85% accuracy on in-corpus Swahili questions (verified vs primary government sources).
Gate 2: >70% correct refusal on out-of-corpus questions.
Neither gate alone is sufficient. Both must pass simultaneously.

**R8 — Never add a VICOBA feature that positions the model as the authoritative ledger.**
The model assists and explains. It never owns the group's financial record.
A single arithmetic error with group savings destroys irreversible trust.

**R9 — Never write pairs for datasets/tier3/ from authored content.**
Tier 3 data is generated by operation — behavioral patterns from real merchant and VICOBA usage.
Authored tier3 pairs = fiction trained as fact.

**R10 — Never delete or modify these working files:**
```
notebooks/                          ← Kaggle training notebooks
kaggle/                             ← Kaggle sync dir + africa_giants_V2.ipynb
scripts/fixed_cell_model.py         ← Working Unsloth/BitsAndBytes model loader
scripts/fixed_cell_data.py          ← Working dataset formatter with EOS fix
scripts/fixed_cell_train.py         ← Working SFTTrainer with all 5 EOS fixes
scripts/_trl_sft_trainer_v0_24_0.py ← TRL source reference
run.py                              ← Pipeline orchestrator
models/pipeline_state.json          ← Pipeline state
.claude/commands/fix-eos.md         ← EOS token fix command
```
The training pipeline works. Do not touch it.

### Scratch file convention

Temporary/throwaway diagnostic scripts belong in scratch/ (gitignored), never
directly in scripts/ or the repo root with an underscore prefix. The scripts/
directory contains R10-protected files (e.g. _trl_sft_trainer_v0_24_0.py) that
share the same underscore-prefix naming pattern as ad-hoc scratch work, making
broad globs like rm scripts/_*.py dangerous. Always use scratch/ for anything
not meant to be committed.

**R11 — Never build the web app, mobile app, or any interface other than WhatsApp**
before 1,000 verified business users and one named institutional partner with LOI.
77% of Tanzania mobile money transactions run via USSD (TCRA/Bank of Tanzania).
36.75% have smartphones (TCRA, Jun 2025). WhatsApp reaches the connected majority first.

**R12 — Read docs/reference_narrative.md before making any strategic or architectural decision.**
It is the authoritative strategy document. Every shortcut taken without reading it
has a documented failure mode explained in that document.

---

# 3. CITATION LAUNDERING WARNING — PERMANENT INSTITUTIONAL MEMORY

Eight research iterations documented a consistent pattern: real regulatory facts paired with
fabricated citations from these domains. Never treat output from these sources as authoritative
for compliance training data:

**Rejected as authoritative for training pairs:**
- Spheron, Red Hat, Contabo, Siliconflow, Scrapfly, ScrapelessScrapfly
- MLQ, Proxidize, GuruSup, Ryz Labs Learn
- Medium (for regulatory claims), arXiv (for regulatory claims)
- BentoML, Preprints.org, Princeton (for regulatory claims)
- Any blog, aggregator site, AI-generated article, or cloud computing company documentation
  used as a source for Tanzanian compliance facts

**Protocol:** If a fact originates from a rejected source, re-verify against Section 4
whitelist before encoding. Mark as [VERIFY] until confirmed. Never pass a [VERIFY]-marked
pair to cleaned_pairs/.

---

# 4. PRIMARY SOURCE WHITELIST

Full machine-readable list: **sources/whitelist.json**

**Tier 1A Training (government portals + official gazettes):**
- tra.go.tz — VAT, PAYE, SDL, EFD, filing procedures
- brela.go.tz — business registration and fees
- nssf.go.tz — NSSF contributions and registration (use .go.tz — nssf.or.tz fails DNS)
- kazi.go.tz — NSSF Act / labour source
- osha.go.tz — OSHA workplace registration
- **⚖️ OVERRIDE ON THE RECORD (2026-10-05): a paired condition was split, with the founder's
  agreement afterwards.** The instruction was: verify both `mlywf.go.tz` and `portal.wcf.go.tz`,
  and *"if either doesn't [check out], the 52 stay frozen."* The evidence separated cleanly —
  WCF's ownership verified from its own pages, while `mlywf.go.tz` has **no DNS record at all**
  — so the condition was applied per-publisher rather than as a pair: WCF whitelisted, the 43
  mlywf pairs re-sourced. **The reasoning: they are two independent publishers, and freezing a
  verified gap because an unrelated domain is dead would have kept open the very gap the
  instruction existed to close.** Recorded because the general lesson is not "deviate when you
  disagree" — it is that **a condition written as a pair assumes both halves are checkable, and
  stops being one condition the moment the evidence splits.** Surface the split, say which way
  you went and why, and leave it reversible in one line.
- wcf.go.tz + portal.wcf.go.tz — Workers Compensation Fund: contribution rate/base, employer
  registration deadline, accident and occupational-disease reporting. **Added 2026-10-05, late:**
  Section 11 has carried a full WCF block since Jun 2026 and two locked facts were sourced from
  this host, while the domain was on the whitelist in no form at all — so every WCF-sourced pair
  was failing the pipeline's own source check. Ownership verified from the site, not inferred
  (header reads *"WCF | Ofisi ya Waziri Mkuu Kazi, Ajira na Mahusiano"*; the portal identifies
  itself as *"WORKERS COMPENSATION FUND SELF SERVICE PORTAL"*).
- tanzlii.org — primary legal database: official Acts and Government Notices (GN 605A, ELRA)
- fbattorneys.co.tz/gn487a — GN 487A gazette copy
- Tanzania Government Gazette — Finance Act 2025, GN 487A, GN 605A

**Tier 1A Eval (DIFFERENT document family — practitioner advisory):**
- ey.com/en_tz, kpmg.com/tz, pkfea.com
- velmalaw.co.tz, bowmans.com, clydeco.com

**Tier 1B:** eac.int, comesa.int, ilo.org, unctad.org, eabc.info

**Tier 1C:** ppra.go.tz, Tanzania Parliament portal (PPA 2023)

**Cross-tier permitted:** pwc.com/tz, deloitte.com/tz (named Tanzania alerts only)

Any URL not in sources/whitelist.json is rejected by the pipeline before a pair is created.

### A CONSOLIDATED ACT IS NOT THE CURRENT LAW (added 2026-08-17)

A whitelisted primary source can still be wrong. **A consolidated / Revised Edition Act is a
snapshot at its revision date; the amending Finance Act governs.** Before encoding any schedule,
band table, rate or fee from a consolidated Act:

1. Note the Revised Edition year on the cover.
2. Read every Finance Act from that year forward and find the section that substitutes the
   schedule. Encode from the **amending Act's** text.
3. Cite the amending Act in the fact, not the consolidation.

**Proven on 2026-08-16, presumptive income tax.** Cap 332 R.E. 2019 — hosted on **tra.go.tz
itself** — still prints the pre-2022 five-band table. Finance Act 2022 s.72 replaced it. At TZS
50,000,000 turnover the stale table gives **1,710,000** against FA2022's **1,750,000** (3.5% of
turnover); every figure above TZS 11,000,000 would have been wrong, from a whitelisted government
source, with nothing downstream able to catch it.

> ⚠️ **THIS WORKED EXAMPLE WAS ITSELF STALE FOR FIVE WEEKS — corrected 2026-10-05, and the fact
> that it was is a bigger lesson than the example.** **Finance Act 2026 s.27(a)(ii)** substituted
> the top band again: *11,000,001–**200,000,000** at **4.0% of turnover*** (was 3.5%, capped at
> 100,000,000). **So at TZS 50,000,000 the governing figure is now 2,000,000, not 1,750,000.**
>
> **The engine was corrected on 2026-09-01. This paragraph describing it was not.** `rates.py`
> has carried `("flat_on_turnover", Decimal("0.04"))` and a verbatim FA2026 s.27(a) change log
> since that date, while this document kept teaching the 3.5% result — **the engine and its own
> reference documentation disagreed for five weeks**, and the disagreement was found only when a
> provenance pass used CLAUDE.md to judge a regulator's page and concluded the *page* was wrong.
> It was not; this was.
>
> **A FOURTH ENFORCEMENT LAYER FOR THE ONE-DEFECT-SEVERAL-ENFORCEMENT-POINTS LESSON: THE DOCS.**
> A corrected fact has to be chased through the locked facts, the RAG index, the corpora, the
> guards and the tests — and **this file**, which is the layer that decides what every later
> session *believes*. A stale doc is the most expensive of the five, because the others merely
> assert the error while **a stale doc is used as the baseline for judging new evidence**, so it
> converts correct incoming sources into "unreliable" ones. That is precisely how it failed here,
> and it is the same mechanism as the Part XII reversal in Section 11.

**The regulator's own summary is not the statute either** — but check the amending Act *before*
concluding the summary is wrong. TRA's "At a Glance 2025/26" prints a Class A transport row
(*Up to 5 → 120,000*) that the enacted Finance Act 2024 s.46(a) does not contain. **Partly
rehabilitated 2026-10-05:** FA2026 s.27(a)(v) *does* amend para 2(5) Class A item 1, adding
"including three wheelers" — which is why tra.go.tz now reads *"Not more than 5 and Three wheelers
120,000"*. So the row's **wording tracks the statute** and is not invented; the **120,000 amount
remains unverified** against primary text, and Class A is out of the presumptive engine's scope.
The original caution stands as a caution; it no longer stands as evidence that this page is
unreliable.

**Renumbering trap:** a cross-reference inside an old consolidation points at the old numbering.
Cap 332's presumptive records test cites "section 35 of the Tax Administration Act"; in Cap 438
R.E. 2023 that provision is **s.43**.

### ⛔ THE RENUMBERING TRAP HAS TWO FORMS, AND THE QUIET ONE MEANS A CITATION CHECKED AGAINST A CACHED PDF CAN *CERTIFY* AN ERROR (added 2026-10-06)

**Both forms were found in one Act — Cap.50 — on the same day, and the pair is the lesson.**

| form | instance | how it fails |
|---|---|---|
| **POINTS AT NOTHING** | **`s.5A`.** Four facts cited the First Schedule as made under *"ss.5A(c), 12(1)"*. **R.E.2023 has no s.5A at all**; its Schedule's own rubric reads *"(Made under sections **5(2)(c)** and 12(1) and (5))"*. In R.E.2015 the rubric genuinely read *"(Sections 5A(c) and 12{1))"* — so the citation was right once | **LOUDLY.** The reader finds no such section. They cannot tell whether the fact is wrong or the citation is stale, but they know something is |
| **POINTS AT THE WRONG THING** | **`s.76`.** The offences clause is **s.72 in R.E.2015** and **s.76 in R.E.2023** (bracket note `[s. 72]`; R.E.2015's own arrangement of sections confirms 72 = *"Criminal proceedings"*). **In R.E.2015, s.76 is "Protection of contributions"** — a different provision entirely | **SILENTLY, AND IT LOOKS LIKE SUCCESS.** A reader who looks up *"s.76(1)"* in the cached PDF reads a real section of a real Act and comes away **confidently confirmed** |

> **The second form is why an edition assertion has to come FIRST rather than alongside. A
> verification pass that does not establish which edition it is holding is not a verification
> pass — it is a coin flip whose result is reported as evidence.** Every check this project has
> built asks whether a citation traces to something real. None of them asked *which edition of
> the real thing*, and the one that mattered returned a pass.

**Proven by `fine_limit`, and note the direction of the error.** The fact said the maximum fine
under the NSSF Act is **TZS 100,000**. R.E.2023 s.76(1) reads **ten million shillings** — a
**100× understatement**, live in the index (row 159) and in four training rows. It was called
ungrounded in the first report. It was not: its legacy `source` field pointed at
`data/source_documents/nssf/nssf_act_cap50.pdf`, which is **REVISED EDITION 2015**, where
s.72(1) genuinely reads *"a fine not exceeding one hundred thousand shillings"*. **R29 mode 2
(OUT-OF-DATE EDITION), not mode 1 (UNTRACEABLE) — checked, against the wrong edition.**

**🎯 AND THE SIBLING IS THE WHOLE ARGUMENT, because it survived for no good reason.**
`imprisonment_term_limit` (two years) comes from **the same sentence of the same superseded
edition** and is **CORRECT** — because Parliament multiplied the fine by 100 and left the term
of imprisonment alone. One read of one clause in one stale edition produced **one wrong fact and
one right one**, and nothing in either fact's provenance distinguished them.

> **"Ungrounded" carried no information about which was wrong — and neither did "grounded".**
> Both were grounded. The sibling's correctness is **luck about which limb Parliament happened
> to amend**, not evidence that the reading was sound. So a fact's being sourced is not a reason
> to skip it in an edition audit; it is the reason the audit is needed.

**⛔ THE ENFORCEMENT, because a lesson in prose decays exactly like R30's "TRA unreachable"
note.** `data/source_documents/MANIFEST.json` declares every cached source's edition **read from
the document and quoted**, sha256-pinned. `scripts/check_source_editions.py` exposes
**`assert_edition(path, expected)`**, which raises on an unknown file, on a wrong edition, and on
a **file swapped under its own name** — the edition is a claim about *bytes*, not about a path,
and a stale declaration is worse than none because it is trusted.

**In practice:**
- **Any check that reads a cached source calls `assert_edition()` BEFORE reading it.** A source
  whose edition is `UNDECLARED` may not settle a figure on its own — **52 of 61 currently are**,
  and that number is asserted shrink-only so a new cached file must arrive *with* its edition.
- **A superseded source must name its replacement AND its renumbering offsets**, or the reader
  who hits the block has nowhere to go. Cap.50's are in the manifest: `s.23←[21] s.25←[23]
  s.29←[27] s.46←[44] s.47←[45] s.50←[48] s.51←[49] s.76←[72]`, with `s.11/s.12/s.14` unmoved —
  **and "the number didn't move" is a finding to record, not an absence of one.**
- **Never delete the stale `source` field to "fix" this** (R27). The invariant is not *never
  mention the superseded file* — 14 facts legitimately still do — it is **never rest on it
  alone**: a fact naming it must also carry a current R.E.2023 citation. Enforced in
  `tests/test_source_editions.py`, planted and watched to block.
- **An EMPTY cached source is R26's inert control in the source layer.**
  `nssf/nssf_ulipaji_mchango.txt` is **0 bytes**; anything "verified against" it was verified
  against nothing, and that verification would have looked exactly like a successful one.
- **A `_v2` suffix is a filename, not an observation** (R34). `brela_ada_kampuni_v2.html` is
  **byte-identical** to its sibling: two files, **one capture**. A dispute that turns on whether
  a page was read twice cannot be settled by a pair of files that are the same bytes.

---

# 5. DOMAIN SEQUENCE AND CURRENT ACTIVE TIER

| Tier | Domain | Status | Pairs target |
|------|--------|--------|-------------|
| **Tier 1A** | **TRA Compliance + Labour/GN 605A + GN 487A** | **ACTIVE — 0 pairs written** | 600 |
| Tier 1B | EAC Simplified Trade Regime | Not started — unlock after 1A gate passes | 300 |
| Tier 1C | NeST Procurement Navigator | Not started — unlock after 1A gate passes | 200 |
| Tier 2A | Legibility Translator | Not started — emerges from 1A usage | 200 |
| Tier 2B | VICOBA Facilitation | Not started — parallel with 1B | 300 |
| Tier 3 | Merchant/VICOBA Credit Scoring | RESERVED — data generated by operation only | — |

**Expansion triggers** are documented in PROGRESS.md Section 10.
Do not start the next tier before current tier gate passes.

---

# 6. DATASET SCHEMA

Schema file: **schema/pair_schema.json** — all 18 fields required, no optional fields.

Required fields (in order):
`id` | `domain` | `subdomain` | `question_sw` | `answer_sw` | `question_en` | `answer_en` |
`primary_source_url` | `primary_source_name` | `source_type` | `effective_date` |
`decay_risk` | `next_review_trigger` | `verified_by` | `verified_date` |
`register` | `pair_type` | `eval_set`

Enum constraints:
- `domain`: tier1a | tier1b | tier1c | tier2a | tier2b
- `decay_risk`: stable | annual | event_triggered
- `register`: formal | business_market | rural_conversational
- `pair_type`: standard | disambiguation | adversarial | out_of_corpus_refusal
- `source_type`: government_portal | tier1_advisory | ilo_unctad_official | official_gazette
- `eval_set`: true (held-out, excluded from training) | false (training)

Run `python scripts/validate_dataset.py` to check all pairs against schema + whitelist.

---

# 7. ACCURACY GATE DEFINITION

**Gate 1 (In-corpus accuracy):** >85% correct answers on Swahili compliance questions,
verified against primary government sources by a TRA-registered tax consultant.
Eval set: 200 questions from practitioner advisory sources (different family from training).

**Gate 2 (Refusal behavior):** >70% correct refusal on deliberately out-of-corpus questions.
Correct refusal = responding "Sina uhakika, thibitisha na TRA" (or equivalent)
when asked about regulations outside the training data.

**Both gates must pass simultaneously.** Run: `python scripts/run_eval.py`
Output: "GATE PASSED" only when acc > 0.85 AND refusal > 0.70.

Eval training/eval split enforcement:
- pairs with `eval_set: true` are EXCLUDED from training data
- training and eval must come from different source document families (R6)
- evaluation must be signed off by a named domain expert

---

# 8. REPO ARCHITECTURE MAP

```
datasets/
  tier1a/
    raw_sources/      ← Scraped HTML/PDF from approved gov portals (pre-cleaning)
    cleaned_pairs/    ← Validated JSONL pairs, all 18 fields, source on whitelist
    eval_set/         ← Held-out pairs from practitioner sources, eval_set=true
    adversarial/      ← Deliberately tricky questions for refusal testing
    rejected/         ← Pairs that failed schema/whitelist — keep for audit trail
  tier1b/             ← Same structure, EAC STR domain
  tier1c/             ← Same structure, NeST procurement domain
  tier2a/             ← Legibility translator pairs
  tier2b/             ← VICOBA facilitation pairs
  tier3/              ← RESERVED. Empty. Generated by operation, not authored.
eval/
  accuracy_gate/      ← JSONL: in-corpus Swahili test questions with verified answers
  refusal_gate/       ← JSONL: out-of-corpus questions with expected refusal flag
  results/            ← Timestamped gate run outputs
schema/
  pair_schema.json    ← Canonical 18-field metadata contract
sources/
  whitelist.json      ← All approved scrape URLs with institution + decay metadata
docs/
  reference_narrative.md  ← Master strategy document — READ BEFORE ANY DECISION
  domain_research/        ← Research notes per domain
  decisions/              ← ADRs for locked decisions
models/
  checkpoints/        ← Named by gate score + date, e.g. tier1a_acc87_2026-09-01/
  pipeline_state.json ← Training pipeline state (do not modify)
scripts/
  validate_dataset.py ← Checks JSONL against schema + whitelist; exit 1 on failure
  run_eval.py         ← Runs accuracy gate + refusal gate; prints GATE PASSED/FAILED
  fixed_cell_model.py ← DO NOT MODIFY — working Kaggle cell
  fixed_cell_data.py  ← DO NOT MODIFY — working Kaggle cell
  fixed_cell_train.py ← DO NOT MODIFY — working Kaggle cell
notebooks/            ← DO NOT MODIFY — working Kaggle training notebooks
kaggle/               ← DO NOT MODIFY — Kaggle sync directory
```

---

# 9. PIPELINE ENFORCEMENT RULES

**Gate 1 — raw_sources → cleaned_pairs:**
All 18 schema fields populated + source_url domain present in sources/whitelist.json.
Script: `python scripts/validate_dataset.py` — must exit 0 before any pair advances.

**Gate 2 — cleaned_pairs → eval_set:**
Human domain expert sign-off required on a 10% random sample.
For Tier 1A: TRA-registered tax consultant (compliance) + labour law practitioner (GN 605A)
+ immigration lawyer (GN 487A). Sign-off is blocking — no automation substitute.

**Gate 3 — cleaned_pairs → training:**
Eval set pairs (eval_set=true) are excluded from the training JSONL.
The split is enforced at JSONL export time, not manually.

**Gate 4 — eval gate:**
Both accuracy_gate (>85%) AND refusal_gate (>70%) must pass.
`python scripts/run_eval.py` must print "GATE PASSED" before any product launch.
Checkpoint name encodes the score: e.g. `tier1a_acc87_ref72_2026-09-01/`

**Mandatory pre-task checks (automated — must exit 0 before proceeding):**
- Before `plan_next_batch.py`: `python scripts/clean_temp_files.py --scan`
- Before `generate_sft.py`: `python scripts/check_eval_split.py`
- Before every `git commit`: `python scripts/scan_for_keys.py`

If any check fails: fix the issue before proceeding. Do not bypass.

---

# 10. SWAHILI REGISTER REQUIREMENTS

All training pairs must be written in Swahili first, in the register native to the question.
Do NOT translate from English — translated pairs carry English sentence structure.

**Formal register:** Close to Standard Swahili, used in TRA circulars and official documents.
Use for: regulatory definitions, penalty amounts, filing deadlines cited from official sources.

**Business/market register:** Urban, code-switched with English financial terms.
Examples: "kiwango cha VAT", "invoice ya EFD", "return ya PAYE".
Use for: how Mariamu and city traders ask questions at 9pm. This is the primary register.

**Rural/conversational register:** Less English-mixed, more varied regional expression.
Use for: cross-border traders (Asha at Tunduma), agricultural VICOBA members.

**Minimum register distribution per 100 pairs:**
≥40 business_market | ≥30 formal | ≥20 rural_conversational | remainder any

---

# 11. VERIFIED REGULATORY FACTS

> ### ⚖️ **DECISION 2026-12-08 (founder) — THE EFD TZS 11,000,000 FIGURE IS KEPT. THE 2026-08-29 "FABRICATION" READING IS SUPERSEDED. DO NOT RE-FLAG IT.**
> The Act (Cap.438 R.E.2023 s.44) and the Regulations (GN 101/2016 as amended by GN 352J/2025) set no figure; **TRA sets it administratively**, and states it on its own EFD page (second phase of the rollout) and in *Taxes and
> Duties at a Glance 2025/26* (both captured 2026-12-07). The 2026-12-14 hold was lifted when the founder approved `efd_threshold_tzs_11m` and `efd_not_every_business` (statement batch 10, 2026-12-08). An answer that states it
> cites TRA's guidance, never an Act section. **Every earlier passage in this file that calls the figure fabricated (R15's row-57 note, R20's sixth arrival point, R28, R36, the Section 11 EFD lines) is HISTORY of the 2026-08-29
> reading, kept because the reasoning about enforcement layers still stands, and is superseded on the figure itself.** The per-transaction rule (`efd_no_per_transaction_minimum`) is a different claim and stands. Record:
> `docs/decisions/2026-12-08_efd_threshold_administrative.md`.


All facts below are locked from verified primary sources. Encode these exactly.

**VAT (TRA.go.tz, Finance Act 2025):**
- Registration threshold: TZS 200M/12mo OR TZS 100M/6mo
- Standard rate: 18%
- Finance Act 2025 withholding: 3% on goods / 6% on services, effective 1 Jul 2025
  (Source: EY Tanzania Finance Act 2025 analysis; KPMG Tax News Flash Tanzania Oct 2025)
- VAT withholding certificate: issued by the day VAT becomes payable (NOT the 20th —
  the 20th is the return filing deadline, a different obligation)
- B2C e-payment VAT: 16% from 1 Sep 2025; implementation rules pending CG notice
  (Source: VATCalc; Global VAT Compliance Jul 2025)

**Minimum Wage (GN 605A):**
- GN 605A gazetted: 13 Oct 2025; effective: 1 Jan 2026
- Average private sector increase: 33.4% — TZS 275,060 → TZS 358,322/month
- Sectors covered: 16 (First Schedule). The Order states NO sub-sector count: its Second Schedule has 50 rates, 46 of them lettered sub-items under 12 sectors, which is our count and PKF's "46" and is no longer served (founder, 2026-12-06; read from the GN 605A PDF)
- Range (monthly, from the Order itself): **TZS 80,000 (other domestic workers, Domestic Work 4(d)) to TZS 765,900 (energy sector, international companies)**. TZS 175,000 is the rate for agriculture (1(a)) and for "any other sector not specified in this Order" (item 16) -- it is NOT the lowest. Mining and prospecting minerals is **TZS 695,000** (NOT "mining/energy"). *(Corrected 2026-11-17 from GN No. 605A, kazi.go.tz official copy, edition asserted; all 50 hourly/daily/weekly/fortnightly/monthly blocks parsed, monthly = daily x 26. Both the "mining/energy" conflation and the "175,000 is the lowest" wording had spread into gold keys and training pairs.)*
- Public sector: TZS 500,000/month from Jul 2025 (President Samia, 1 May 2025)
- Source: PKF Eastern Africa; VELMA Law; The Citizen 17 Oct 2025; TanzLII GN 605A
- WARNING: 2022 wage order REVOKED effective 1 Jan 2026. Never cite old rates.
- Payroll obligations: NSSF 10% employer + 10% employee; SDL 3.5% (≥10 staff);
  WCF 0.5%

**GN 487A — Non-Citizen Business Restriction:**
- Full name: Business Licensing (Prohibition of Business Activities for Non-Citizens) Order
- Effective: 28 Jul 2025
- Prohibited activities (15 categories): wholesale/retail trade, mobile money transfers,
  phone repair, salon business, and 11 others
- Penalties for non-citizens (**CORRECTED 2026-11-24 to the gazetted Order's own wording**): a "fine of not less than ten
  million shillings **or** imprisonment for a term not exceeding six months **and** revocation of visa and resident permit"
  (Order para 3(3)(a)). **It is fine OR imprisonment, with revocation added — NOT "fine + imprisonment + revocation"** (this
  line used to write "+", and the locked fact `gn487a_penalty_noncitizen` says "AND/OR"; both were practitioner paraphrase).
  **The Order states a MINIMUM fine (TZS 10,000,000) and NO maximum.**
- Penalties for Tanzanians facilitating: a citizen who "assists or aids a non-citizen" — "a fine of five million shillings
  **or** imprisonment for a term not exceeding three months" (para 3(3)(b)); a fixed TZS 5,000,000, not a minimum
- The Order uses the word "assists or aids", **not** "nominee" (that is the asker's word); 15 activities in the Schedule
- Edition asserted: `data/source_documents/immigration/gn487a_official_gazette.pdf`, "GN No. 487A, published 28/7/2025",
  sha256 `dd147c0d...`, read directly 2026-11-23 (`assert_edition`); the statement route `gn487a_penalties` follows it
- Enforcement exercise: Immigration Services Dept, 11 Sep–8 Oct 2025
- Source: **the gazetted Order itself (tanzlii.org / gazette copy)**; practitioner alerts (Bowmans 30 Jul 2025; Dentons
  29 Jul 2025; DLA Piper Africa; VELMA Law) are eval-family sources and are NOT authority for the penalty wording

**NeST Procurement (PPRA.go.tz):**
- TANePS DECOMMISSIONED 31 Dec 2023. Never reference it.
- NeST mandatory from 1 Jul 2023 for 1,147 procuring entities
- As of Apr 2024: 77,595 planned tenders, estimated TZS 30.12 trillion
- Registration cost: approximately TZS 30,000/year + valid TIN
- Source: PPRA.go.tz; NeST Guidelines 2025; MAPS assessment

**EAC Simplified Trade Regime (COMESA/EAC Secretariat):**
- Threshold: USD 2,000 per consignment
- Eligible products: ~370 on the Common List
- 4 instruments: Simplified Certificate of Origin, Simplified Customs Document,
  Common List, USD 2,000 threshold
- CRITICAL DISAMBIGUATION: Originating status ≠ Common List eligibility.
  A product may qualify under rules of origin but not appear on the Common List
  at a specific border post — in which case STR duty-free does NOT automatically apply.
  This distinction must be an explicit training pair, not a footnote.
- Source: COMESA Secretariat; ICTSD; ILO women cross-border traders guide

**VICOBA (2024 Tanzania VICOBA report):**
- ~50,000 groups nationwide
- Combined assets: approximately TZS 1.5 trillion
- Members served: approximately 4.4 million clients
- BoT building national digital VICOBA framework; TCB launched KIKOBA product

**Tanzania Mobile/Digital (TCRA; Bank of Tanzania):**
- Active mobile money accounts: 76.5 million (Dec 2025)
- Mobile money transaction value: TZS 198,859 billion (2024)
- Transactions via USSD: 77% (TCRA/Bank of Tanzania)
- Smartphone penetration: 36.75% (TCRA, Jun 2025)

**NMB Bank (TechAfrica News 2025):**
- Recent DFI package: ~USD 180M (IFC / British International Investment / Norfund)
- Cumulative DFI since 2022: ~USD 550M
- Mandate: SME and women-owned business financial inclusion

**PAYE Tax Bands — Monthly (PWC Tanzania, reviewed Jan 2026):**
- TZS 0–270,000/month: 0%
- TZS 270,001–520,000/month: 8% on excess over TZS 270,000
- TZS 520,001–760,000/month: 20% on excess over TZS 520,000 (base TZS 20,000)
- TZS 760,001–1,000,000/month: 25% on excess over TZS 760,000 (base TZS 68,000)
- TZS 1,000,001+/month: 30% on excess over TZS 1,000,000 (base TZS 128,000)
- Non-resident employees: 15% flat rate — final withholding tax, NOT progressive bands
- No separate personal relief deduction in Tanzania. The 0% Band 1 (first TZS 270,000/month)
  IS the effective tax-free threshold. Any pair mentioning "TZS 26,000 personal relief" is WRONG.
- Source: PWC Tanzania Individual Tax Summary (last reviewed Jan 2026); Habib Advisory 2025/26

**BRELA Annual Return and Fees — ⚠️ THE PUBLISHED SCHEDULE WAS REPLACED BETWEEN 2026-06-30 AND
2026-10-06. Figures below are as at the 2026-10-06 capture (sha256 `8d5543ac…`, fetched
2026-10-06T14:04:42Z).**

> **🔴 THE "DISPUTE" THIS SECTION RECORDED FOR FIVE WEEKS WAS A DATE PROBLEM WEARING THE COSTUME
> OF AN ACCURACY PROBLEM, and that is the transferable lesson.** Two readings of the *same URL* —
> item 2 as TZS 300,000 and as TZS 500,000; item 15(iv) as USD 25 and as TZS 70,000 — were written
> up as irreconcilable, i.e. as evidence that **this page is unreliable**. They were four months
> apart. Both were read correctly. **A living page read twice without dates cannot produce a
> dispute, only an ambiguity — and the fix is to date and hash every capture, never to adjudicate
> between two undated readings.** Both captures are now sha256-pinned in the repo.
>
> **AND THE ITEM NUMBERS MOVED, which is how a later pass gets a confident wrong verdict.** The
> foreign-company block was **item 14** in June and is **item 15** in October; item 14 is now
> *Restoration, 50,000/=*. Anyone checking "item 14" against the live page reads a restoration fee
> and concludes the fact is fabricated (R34's exact shape).

- Annual return filing fee: TZS 22,000 — **unchanged** (item 7)
- Late filing penalty: TZS 2,500 per month (or partial month) for local companies — **unchanged**
  (item 6)
- Foreign company (**Companies Act Cap.212 R.E. 2023, PART XII, ss.437-447**) late filing
  penalty: **TZS 70,000 per month or part month** (item 15(iv)). **SUPERSEDES USD 25/month**,
  which was the published figure as at 2026-06-30 and is why gold row `ext_15` is **stale, not
  wrong**. ⚠️ **Both the correct figure and the local-company distractor are now in shillings** —
  until 2026 the currency itself marked the distinction.
- Other foreign-company fees, all now in TZS (item 15): certified copy of the charter/constitution
  **TZS 2,000,000** (was USD 750); filing any document except the balance sheet **TZS 600,000**
  (was USD 220); filing the balance sheet **TZS 600,000** (was USD 220).
- Company **without share capital**: **TZS 500,000** (item 2) — was TZS 300,000. **This is the
  "dispute" above, resolved as a supersession.**
- Share-capital registration ladder: **NINE bands** (item 1), where June had five with an
  open-ended top. 95,000 / 175,000 / 260,000 / 290,000 / **400,000** (50M–100M) / 450,000 /
  500,000 / 600,000 / 1,000,000. **"Band 5" no longer means "above TZS 50,000,000"** — it is now a
  closed band with four above it, so the old `440,000` was not merely re-priced, it was re-scoped.
- Also changed on the same page: file search **TZS 5,000** (was 3,000); special company-information
  report **TZS 30,000** (was 22,000); certified copy of the registration/compliance certificate
  **TZS 10,000** (was 4,000).
- ⚠️ **THREE JUNE LINE ITEMS ARE ABSENT FROM THE OCTOBER SCHEDULE and their facts were NOT
  edited**: memorandum/articles filing TZS 66,000, stamp duty per copy TZS 10,000, Form 14b
  TZS 1,200. **Absence is not a value.** Abolished, folded into another fee, and relocated to a
  page we have not fetched are three answers giving three different pieces of advice, and no
  capture distinguishes them (`_unresolved_items.brela_vanished_fee_line_items`).
- 🔍 **`effective_date` IS EXPLICITLY UNKNOWN for every figure above, and must stay that way until
  an instrument is found.** 2026-10-06 is our **observation** date; all we know is that the change
  landed inside 2026-06-30 → 2026-10-06. A trader asking *"was I overcharged in August?"* needs the
  effective date, and writing the observation date there would manufacture R29 mode 3 — a
  correctly-cited figure carrying an unsourced currency date. One fact already carried
  `effective_date: "2025-01-01"` that no source ever supported; it is now `unknown`.
- 🔎 **THE REDENOMINATION IS A SEARCH LEAD, not a caveat.** An entire block switching **USD → TZS**
  inside a known four-month window is a **substantive amendment by a dated instrument** — *"USD 25
  ≈ TZS 70k" is arithmetic, not evidence.* Together with 5→9 bands, the item renumbering, and three
  vanished line items, the schedule was replaced wholesale. **Cap.212 ss.458 and 489(3) delegate
  every fee amount to Minister's regulations, so no fee here is settleable from the Act at all** —
  the Companies (Fees) Regulations are the only statute-tier target, and locating them is also the
  only way to replace `unknown` with a real effective date. Untried routes recorded in
  `_unresolved_items.brela_companies_fees_regulations`.

- *(superseded, kept for provenance)* Foreign company late filing penalty: USD 25 per month —
  **FIGURE DISPUTED, see below**
  - 🔴 **THE 2026-08-31 "CORRECTION" HERE WAS ITSELF THE ERROR, REVERSED 2026-10-05.** This line
    read *"Part XIII, ss.320-328 -- NOT 'Section XII'"*. **Both limbs were wrong.** Read directly
    from the Act (394pp, brela.go.tz, HTTP 200): `PART XII COMPANIES INCORPORATED OUTSIDE
    TANZANIA`, opening at s.437 — *"Sections 438 to 447 shall apply to all foreign companies"*.
    Part XIII is `GENERAL PROVISIONS AS TO REGISTRATION` (s.454+); **ss.320-328 are winding-up
    machinery in Part VIII** (contributories, calls, special manager); winding up of
    *unregistered* companies is **Part XI** (s.429+). BRELA's own page, labelled *"Sehemu ya
    XII"*, was right and we overruled it.
  - **NOT an edition mismatch** — that is the first explanation to reach for and the Act excludes
    it. Its own renumbering notes give **+5** (s.438 ← prior s.433, s.445 ← prior s.440). For the
    regime to have sat at ss.320-328 the shift would need to be about **−115**. No edition of
    Cap.212 ever put it there, so the range corresponds to nothing.
  - **The figure was a separate question and it is now RESOLVED AT PORTAL TIER (2026-10-06).**
    s.458 and s.489(3) delegate *every* fee amount to Minister's regulations, so **no fee is
    settleable from the Act** — the statute tier here is not merely hard to reach, it is
    **structurally silent**, which is precisely why portal tier is the right tier and not a
    compromise. The served figure is now **TZS 70,000**, from a dated, sha256-pinned capture of
    BRELA's own schedule. "USD 25 ≈ TZS 70k" was never evidence and is not being used as any: the
    old value is recorded as **superseded**, not as a rounding, and the redenomination is now
    being used as a **search key** for the Regulations rather than as a reason to hedge. The
    Companies (Fees) Regulations remain unlocated and remain the statute-tier target.
    **⚖️ The decision, stated because it was asked:** leaving `USD 25` served while the
    regulator's own page says `TZS 70,000/=` is not caution — **it is a known-wrong answer
    preserved by inaction**, and a trader pays what BRELA charges at the counter.
  - Full 15-site inventory: `eval/controls/inventory_part_xii_reversal.py`. **Cap.212 is the
    third consolidated Act in this project found carrying the renumbering trap**, after Cap.332
    and Cap.438; 19 Acts are cited with section numbers across the locked facts and none has been
    checked against its amending instrument's numbering.
- ~~Company without share capital: TZS 300,000 registration fee — **DISPUTED**~~ → **RESOLVED
  2026-10-06 as a SUPERSESSION: TZS 500,000.** Not two contradictory readings of one page: the
  June capture says 300,000 and the October capture says 500,000, four months apart, both read
  correctly. **It was never an accuracy problem; it was an undated one.**
- Name reservation TZS 50,000 and incorporation minimum TZS 95,000 — **re-confirmed unchanged**
  on the 2026-10-06 capture (items 3 and 1(a)).
- ~~foreign branch USD 750+220~~ → **TZS 2,000,000 + TZS 600,000** (item 15(i)/(ii)), per above.

**WCF Additional Timelines (wcf.go.tz, confirmed Jun 2026):**
- New employer: must register with WCF within 30 days of hiring first employee
- ~~Accident reporting: 7 working days from date of accident (already locked)~~ → **CORRECTED 2026-11-16: THE CLOCK RUNS FROM RECEIPT OF NOTICE,
  NOT FROM THE ACCIDENT.** Workers Compensation Act Cap.263 R.E.2023 s.34(1): the employer reports to the Director-General *"within seven days
  after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred"* (the word
  "working" is absent); GN 185/2016 Reg.15: employee → employer within 2 working days, employer → WCF within 7 working days *"from the date of
  receipt of notification"*, and the employee may notify WCF directly within 7 working days after the accident. **The Act says "seven days" and the
  Regulation says "seven working days" for the same duty: recorded as an unresolved discrepancy, and served as both, with "report early".**
  The old line was stale for the same reason as the Part XII and disease-reporting lines: it was written once and nothing re-derived it.
- ~~Occupational disease reporting: 7 working days from date of diagnosis~~ → **CORRECTED
  2026-10-09. IT IS A TWO-STAGE CHAIN, NOT A FLAT 7 DAYS, and the worst case from diagnosis to
  WCF is up to 21 working days.** Per the **Workers Compensation Regulations 2016 (GN 185/2016)
  Reg.16**: the **EMPLOYEE** must notify the **EMPLOYER** within **14 working days** of diagnosis
  (Reg.16(1)); the **EMPLOYER** must then notify **WCF** within **7 working days of RECEIVING**
  that notice (Reg.16(2)).
  > 🔴 **HOW THIS WAS FOUND IS THE POINT, AND IT IS THE REVERSE OF THE USUAL DIRECTION.** The
  > served index has carried the correct two-stage text, with the citation, in row 46. A gate
  > row (`eval_239`) asked the question, **the model answered correctly from its own index**, and
  > both the gold key AND this line said it was wrong — so the judge marked it wrong, and my
  > first adjudication recorded it as a *"fabricated process structure … appears in no locked
  > fact"*. **Three layers agreed against a correct answer: the gold, this document, and the
  > adjudication.** The index was the only one right.
  >
  > **So a wrong line here does not merely mislead the next author — it manufactures evidence
  > that a correct answer is a defect.** That is the fourth-enforcement-layer lesson (a stale doc
  > is used as the baseline for judging new evidence) arriving through the EVAL layer, where it
  > converts a working system into a reported failure. Check the served index row before
  > recording a reply as wrong.
- Death at workplace: report within 12 months of incident/disease discovery (GN 185/2016
  Reg.17(2))
- Compensation claim filing deadline: 12 months from accident or disease discovery (Reg.19(1))
- ⚠️ **`osha_safety_officer` is a sibling candidate, not yet re-sourced.** Index row 87 is
  specific and sourced (*"HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi
  zaidi ya 20, unateua mwakilishi … ni kuteua, si kuajiri"*) while `eval_186`'s gold says the
  threshold *"hakijathibitishwa waziwazi"*. One of the two is stale and it is probably the gold.
  Queued, not fixed — correcting a key needs its own primary-source pass (R28).

**GN 605A Increment Range (PKF Eastern Africa, Oct 2025):**
- Minimum wage increment range across all sectors: TZS 20,000 (lowest) to TZS 195,000 (highest) per month
- (Overall average: TZS 275,060 → TZS 358,322; effective 1 Jan 2026 — already locked)

---

# 12. FAILED COMPETITORS — STRUCTURAL LESSON

| Company | Failure date | Capital raised | Failure mode |
|---------|-------------|---------------|-------------|
| Copia | May 2024 | Substantial VC | Last-mile logistics economics |
| MarketForce | Apr 2024 | Substantial VC | Embedded credit defaults (RejaReja) |
| Twiga Foods | 2023–2024 | >USD 100M | Physical goods + warehouse + credit burn |
| Wasoko-MaxAB | 2023 merger | Combined hundreds of millions | Two wounded companies, not two strengths |

**The shared failure mode:** They moved goods. Physical goods → thin margins → capital burn →
no moat before capital ran out. AFRICA-GIANTS moves knowledge. The marginal cost of answering
the ten-thousandth compliance question is electricity, not a truck driver.
This is not a philosophical preference — it is the empirical lesson of four documented failures.

---

# 13. COMMANDS

```bash
python run.py scrape          # Collect and clean raw data
python run.py train           # Full Kaggle training orchestration
python run.py serve           # Start FastAPI inference server
python run.py evaluate        # Run eval gate
python run.py smoke           # Smoke test a running server
python run.py deploy          # Hot-reload model weights
python run.py build-rag       # Rebuild RAG vector index
python scripts/validate_dataset.py  # Validate all JSONL pairs vs schema + whitelist
python scripts/run_eval.py          # Run accuracy + refusal gates; print GATE PASSED/FAILED
```

Base model: `McGill-NLP/AfriqueLlama-8B`
Trained adapter: `prospAprospA007/africa-giants-adapter-v15` (production — first gate pass: 87.9% in-corpus / 100% OOC, 2026-07-07)
Kaggle account: prospaprospa
GitHub: https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS

---

## ARCHITECTURE DECISIONS (2026-07-03)

### R10 — RAG-first fact delivery
Facts come from locked_facts.json via RAG injection at inference time.
The model's role is Swahili response formatting and persona, not fact storage.
Research confirms 8B r=64 LoRA reliably stores ~100-150 facts; we have 200+.
When a compliance fact changes: update locked_facts.json → rebuild RAG embeddings → redeploy Modal.
No retraining required for fact updates.

### R11 — Inference-time OOC classifier
The Modal endpoint runs classify_question() BEFORE the model on every request.
OOC topics (capital gains, import duty, transfer pricing, stamp duty, mining royalties, Zanzibar tax)
are intercepted with a hardcoded refusal without calling the model.
This cannot be broken by training — it is infrastructure not behavior.
The classifier lists live in chike_config.json (ooc_phrases, in_scope_phrases).

### R12 — Eval tests full production system
eval.py (kaggle/eval.py, fetched from GitHub at runtime) runs the OOC classifier
before every model call — matching production behavior.
The gate measures the full system: classifier + RAG + model.
Gate thresholds: in_corpus ≥ 0.85, out_of_corpus ≥ 0.70

### ⛔⛔ R12b — THE JUDGE IS THE BAR A HEADLINE. THE REGEX FIGURE IS REPORTED BESIDE IT FOR CONTINUITY, NEVER AS THE RESULT. (decided 2026-10-09, on measured evidence)

**Why, and it is a number not a preference.** On gate `0e11c3d` the judge flagged **17 confident
regex passes** (`reliable=True`) as wrong. Hand adjudication: **10 beyond doubt, 5 defensible, 1
false alarm, 1 WRONG GOLD.** The regex scorer had been crediting every one of them, and it
positively credits the two worst defects of the `1476caa` cycle (`eval_318` tells a TZS
205,000,000 business it need not register for VAT; `eval_320` charges SDL on a one-employee
payroll). **It overstated A2 by about three points, and `fact_path_190` read 85.2% — above R7's
line — where the adjudicated figure is 82.5%.** An instrument that cannot see the wrong-direction
class must not be the one that defines the headline.

**⚠️ THE HEADLINE IS A BRACKET, NOT A POINT, and a point estimate would have carried the very
defect that prompted the promotion.** `judge_augmented` fills the `reliable=False` gap but
deliberately does **not** demote the queued false passes — correct while the judge was
report-alongside, misleading the instant it becomes the headline, because **every queued false
pass stays inside the numerator**. It read 81.9% with 17 self-flagged rows counted as passes.

```
upper = judge_augmented        every queued candidate survives adjudication
lower = queue fully upheld     every queued candidate is a real defect
true  = inside, and ONLY HAND ADJUDICATION moves it
```

`chike.judge.build_confirmation_report` returns `bar_a_headline_bracket`; the gate prints both
ends plus `PASS` / **`PROVISIONAL — adjudicate the queue`** / `BELOW`.

**IN PRACTICE:**
- **The judge never auto-applies, and that restraint is earned, not cautious.** 15 of 17 — one
  false alarm, and one `WRONG_GOLD` where the model was right and the key was stale. A judge that
  auto-flipped would have booked both as model defects.
- **The disagreement queue is adjudicated BY HAND, row by row, into four outcomes** —
  `FALSE_PASS` / `PARTIAL` / `FALSE_ALARM` / `WRONG_GOLD`. Three outcomes is not enough: without
  `WRONG_GOLD` a stale key is recorded as a model failure forever, because the adjudication reads
  the key.
- **READ THE SERVED INDEX ROW BEFORE CLASSIFYING A ROW AS A MODEL DEFECT.** Both of my wrong
  adjudications accused the model of fabricating something its own index states with a citation.
  This is the first step, not a check at the end.
- **The false-FAIL direction is NOT applied to either bound.** Promoting a regex fail on the
  judge's word alone is the same error in the flattering direction, and that queue (5 rows) has
  never been adjudicated.
- **A judge that did not run means there is NO Bar A headline** — not "fall back to regex". The
  gate says so in its own output.
- **Cost is not the constraint:** $0.21 for 361 rows against ~1h of GPU.

> ### 🔴 CAVEAT ON THIS PROMOTION, ADDED 2026-10-10 FROM MEASURED MISSES: THE JUDGE IS A BETTER HEADLINE THAN THE REGEX. IT IS NOT A REPLACEMENT FOR HAND READING, AND THE PROMOTION MUST NOT BE READ AS RETIRING IT.
>
> **Two defects found this week were found by READING ROWS, and the judge scored both as
> correct — one of them 5/5 with no dissent.**
>
> | row | the defect | the judge said |
> |---|---|---|
> | `eval_112` | WCF's rate stated on **one employee's wage** where WCF is charged on the WHOLE PAYROLL | **CORRECT, before AND after the fix.** The regex passes it either way (`answer_type: number`, "0.5" present), so **no automated column in this project moved when the row was genuinely repaired** |
> | `th_22` | *"Kwa mfanyakazi MMOJA: WCF = **TZS 50,000 kwa mwaka**"* — a shilling amount invented from a salary nobody gave | **CORRECT 5/5** |
>
> **WHY THE JUDGE MISSES THESE, AND IT IS STRUCTURAL RATHER THAN A TUNING PROBLEM.** It grades
> the reply against the GOLD. Both replies agree with their gold on everything the gold states —
> the rate, the payer, the applicability — and the defect is in a dimension **the gold does not
> mention**: the BASE in one case, an EXTRA FABRICATED FIGURE in the other. A gold-relative
> judge cannot see a wrong answer to a question the gold did not answer, and `th_22` shows the
> worse form: **adding a fabrication to an otherwise correct reply does not make it disagree
> with the gold.**
>
> **So the honest statement of what the promotion bought:** the judge sees the
> wrong-DIRECTION class the regex is blind to (`eval_318`'s TZS 205,000,000 non-registration,
> `eval_130`'s inverted operation), and that is why it is the headline. It does **not** see
> wrong-BASE or added-fabrication. Those have been found, every time, by a person reading the
> rows a targeted check returned.
>
> **IN PRACTICE:**
> - **A targeted check's deliverable is the ROWS, not its verdict column.** Every defect worth
>   shipping a fix for this week came out of reading replies; the verdict column told us where
>   to look, and twice it said "correct" about the thing we then fixed.
> - **Never report "the judge found no defects" as "there are no defects."** Report the
>   population read by hand, separately.
> - **When a fix produces no movement in any automated column, that is expected on this class,
>   not evidence the fix did nothing.** `eval_112` is the worked example — committed at
>   `c188763` precisely so the next reader does not mistake a flat column for a flat result.
> - This does not reopen the promotion: the regex **positively credits** `eval_318` and
>   `eval_320`, so going back is strictly worse. Both instruments are floors.

### ⛔⛔ R12c — THE FULL GATE IS A **BATCH** INSTRUMENT. NEVER RUN IT TO CONFIRM ONE CHANGE'S PREDICTION. VERIFY A SINGLE CHANGE AGAINST ITS **ENUMERATED BLAST RADIUS** INSTEAD. (restated 2026-10-09 — and the reason it had to be restated is the lesson)

**This convention was set months ago and was written down NOWHERE, so the default decayed to
"ship a change, run the gate" and I reached for a ~100-minute GPU run to confirm a prediction my
own pre-registration had already made.** R30's shape exactly: a correct decision, never made
mechanical, re-derived wrongly by the next session. It is now in the file that decides what later
sessions believe.

| | **THE FULL GATE** | **A TARGETED VERIFICATION** |
|---|---|---|
| answers | *did the PRODUCT move* | *did THIS CHANGE do what it claimed, and did it break anything* |
| population | all 400, fixed | the rows the change can possibly have touched, **enumerated mechanically** |
| cost | ~100 min GPU + judge | ~35 live calls, minutes |
| when | **several changes have landed together** | **every change, before it is called verified** |

> **ATTRIBUTION DOES NOT COME FROM THE GATE. IT COMES FROM THE TARGETED CHECKS AND THE
> PRE-REGISTRATION.** The gate is the aggregate; it cannot tell you which of five changes moved
> it. So running it per change buys neither attribution *nor* a measurement — and when the
> pre-registration already says the headline cannot move, it buys a **receipt**.

**WHAT MAKES A TARGETED CHECK A POPULATION RATHER THAN A SAMPLE, which is the whole technique:**

1. **Enumerate the blast radius mechanically, from an instrument, not from memory.** For a routing
   change the sweep already answers it: 24 diversions over 2,473 questions. **Rows on an unchanged
   route cannot have changed their answer**, so those 24 are not a selection — they are the set.
2. **Then test THAT PREMISE with controls on unchanged routes.** This is the part that is easy to
   skip and is the only thing standing between a population and a guess. If an unchanged-route row
   moved, the enumeration is wrong, the blast radius is unbounded, and **the full gate is justified
   immediately** — the harness must say so in its own verdict and exit non-zero.
3. **Name every OTHER term the deploy carried and give each its own arm.** The 2026-10-09 deploy
   changed a route *and* reworded index row 9, so a moved answer on an unchanged route has the
   index as its remaining candidate cause. Six unchanged-route rows on row 9's own subject made
   that term **measured** instead of a confound hiding inside the control arm (R22).
4. **Compare against the last gate's RECORDED REPLIES**, per row, not against its headline. The
   artifact carries `generated` for all 400; that is a free per-row baseline and it is what turns
   "the answer is correct" into "the answer changed, in this direction".

**AND RESOLVE THE PRE-REGISTRATION IN WRITING WHEN THE RUN IS DELIBERATELY NOT EXECUTED.** A
pre-registration with no result reads as a lost run, and the next reader cannot tell a deliberate
decision from a dropped ball. Record *not run, by decision, with the reason* in the artifact
itself — the same discipline R35 applies to a held control, for the same reason: **an unresolved
item does not get overruled, it lapses.**

### R13 — generate-from-facts command
python run.py generate-from-facts --subdomain <name> --limit <n>
Generates pairs directly from locked_facts.json entries without document extraction.
Use when: (a) facts are approved in locked_facts but not generating pairs via pipeline,
(b) targeting specific failing subdomains without new source documents.

### R14 — Single source of truth: chike_config.json
kaggle/chike_config.json controls: SYSTEM_PROMPT, REFUSAL_PHRASES, OOC phrases,
in_scope_phrases, generation params, gate thresholds, adapter_repo.
Both train_ddp.py and eval.py fetch this at runtime from GitHub.
Never hardcode these values in notebooks or scripts.

### Shared production logic requiring dual-file sync

The following mechanisms must be identical in both chike-inference/modal_app.py
and kaggle/eval.py, since the gate must test the exact system users experience:
- Generation parameters (already enforced via chike_config.json, R14)
- RAG retrieval (embedding model, cosine scoring, fact index — R12)
- decompose_query and all sub-query splitting logic (added here after a gap
  was found: eval.py had no decomposition at all while production had the
  enumeration extension from commit 3e47597)
- Post-generation cleanup (domain correction, leading-question strip)

When any of these mechanisms changes in one file, immediately port it to the
other in the same commit. A silent divergence here means the gate is no
longer measuring the production system, defeating the purpose of R12.

### R15 — RAG embedding regeneration required after locked_facts changes

Whenever scripts/locked_facts.json is modified (facts added, changed, or removed):
1. Run kaggle/regenerate_rag_e5.py on Kaggle (local network blocks e5-base download)
2. The script logs 'GitHub main HEAD = <sha>' at startup — verify this matches the
   latest commit before trusting the results. raw.githubusercontent.com has a ~5 min
   CDN cache; without cache-busting, Kaggle can silently rebuild from a stale commit
   and produce misleading verification failures that look like data/logic bugs.
3. Verify the full verification check passes (self-retrieval + critical known-failure queries)
4. Claude Code fetches the updated rag_embeddings.npy and rag_facts_text.json from
   HuggingFace and commits them to BOTH chike-inference/ and kaggle/
5. Redeploy Modal to activate the updated RAG index in production
6. Re-run the eval.py gate to confirm the new facts are retrievable in the full system test

Never edit locked_facts.json and skip this regeneration — the RAG index will silently
serve stale facts until this process runs, even though the source data is correct.

Note: a fact registered in CONCISE_BILINGUAL_FACTS (precompute_rag_embeddings.py) is
embedded WITHOUT the 'key: ' prefix — short Swahili-first text with the value at the
front retrieves far better than a long English fact (see paye_bands_with_examples).

**SWAHILI-FIRST IS NECESSARY AND NOT SUFFICIENT. LEAD WITH THE USER'S VOCABULARY, NOT THE
REGULATORY LABEL.** (Measured 2026-08-22: `eval/index_quality/measure_targeted_rewrite.py`,
`eval/index_quality/reopen_nat44_nat28.py`.)

The lever is **topic alignment**, not translation:

- `nat_36`'s fact was **already** Swahili-first with the value near the front and still sat at
  **rank 17**. Re-leading it with what the user actually asks about — *mashine ya risiti (EFD)* —
  instead of the regulatory label *"Kizingiti cha kuanza kutumia…"* moved it to **rank 1**.
- Two rewrites of the SAME facts, differing only in whether they used the asker's words:
  rate-led wording put `nat_28`'s fact at **rank 79**; ask-led wording including the words the
  question actually contains (*ushauri*, *cheti*) put it at **rank 10**. **A 69-rank swing from
  vocabulary choice alone.**
- Clearing competing `key: value` fragment rows helps but does not close the gap on its own
  (+3 and +11 ranks; neither row reached top-3). **Rewriting the target fact does.**

**When authoring or rewriting a fact, open it with the words a Mariamu or an Asha would type**
— the object they are asking about and the verb they would use — then the value, then the
qualifier and the citation. The regulatory label belongs later in the text, not at the front.

Corollary for scoping: index-content work is **per-row and testable**, not a bulk rewrite.
Pick the row that fails, rewrite the fact it needs, measure the rank. Do not re-word in bulk
and hope.

### ⛔ STEP ZERO OF ANY WORDING OR RETRIEVAL JOB: MEASURE THE FACT'S CURRENT RANK. IF IT IS ALREADY 1, STOP — THE DEFECT IS IN GENERATION AND EVERY WORDING HOUR IS SPENT ON THE WRONG LAYER. (added 2026-10-07)

**Rank 1 is the ceiling of what retrieval can offer. There is no headroom left to take, so no
amount of re-wording can move the answer.** This is not a caution; it is a measured result, and
row 57 is the proof: it was found fabricated, rewritten, the rewrite was *measured at rank 1*
across both phrasings, it shipped — and `eval_347` served the fabricated TZS 11,000,000 anyway,
with a parenthetical `(TZS 10M +)` that appears in **no index row at all**. Two instances of this
on one day (the other being the GN487A term-bleed hypothesis, where the NSSF ceiling row sat at
rank 1 *and* 2 on every phrasing).

**So the diagnosis order is fixed, and it is cheap:**

| measured rank of the needed fact | where the defect is | what to do |
|---|---|---|
| **absent, or outside top-3** | retrieval / content | the lever in this section — ask-aligned lead, then length (415 chars → rank 4; 172 → rank 1) |
| **4–16 (BOUNDARY)** | retrieval, marginally | same lever, and it usually works |
| **1–3, and the answer is still wrong** | **GENERATION** | a guard, or forced-fact / prompt work. **Not wording.** `eval/index_quality/` has the harness; run it first |

**The trap this closes is that wording work always *looks* available.** A row can always be
re-led, re-shortened, re-vocabularised, and each of those is a real lever that has really worked
here — so the hours get spent, the rank does not move because it cannot, and the wrong answer
survives the whole exercise looking like a hard retrieval problem. **Measuring first costs one
harness run and tells you which of two unrelated workstreams you are in.** See the standing entry
"THE CORRECT FACT AT RANK 1 AND THE WRONG VALUE EMITTED" for the class and its only remedy.

**🎯 AND WHEN A CORRECTION LOSES RANK, MEASURE LENGTH BEFORE CONCLUDING THAT THE CORRECTION
COSTS RETRIEVAL. "Correct but unretrievable" is usually a statement about one draft, not about
correctness** (added 2026-10-06).

Row 57 asserted a fabricated TZS 11,000,000 EFD threshold for **five and a half weeks after it
was found fabricated**, and the thing that kept it there was a comment reading *"KEPT PRISTINE …
Do NOT add applicability prose here"* — whose stated reason was that adding the correction
*"tipped eval_347 out of top-3"*. **That measurement was real.** The first corrected draft did
regress exactly as predicted, falling out of the top 3 to the two VAT-registration rows.

Four candidates, same correct content, varying only in length
(`eval/index_quality/measure_row57_candidates.py`):

| chars | eval_347 rank |
|---|---|
| 415 | 4 |
| 237 | 3 |
| 235 | 3 |
| **172** | **1** |

**Rank 1 is what the old, fabricated row scored.** The corrected text matches it exactly. So the
trade was never correctness-vs-rank — it was **dilution**, and the third option nobody had
measured was *state the correction briefly*.

> **That is how the instruction survived five weeks: it recorded a true measurement of ONE
> 415-character draft and was read as a property of CORRECTNESS ITSELF.** A measured result
> about a specific artifact generalises into a principle the moment it is written as prose, and
> nobody re-measures a principle.

**In practice:**
- **Vary length before concluding anything about content.** The ask-aligned lead stays; the
  supporting prose is what gets cut. Here the applicability mechanism (default for everyone,
  exemption only by Commissioner-General notice) moved to the sibling row that already carried
  it — which the original comment itself had specified.
- **When a rank measurement is recorded as guidance, say WHICH DRAFT it was taken on**, and keep
  the harness (R18). The next reader can then re-measure instead of inheriting a conclusion.
- **A preservation instruction whose reason is a rank is a candidate for re-measurement, not a
  rule** — especially once the gold row it was protecting has itself been corrected, as
  eval_347's had been on 2026-08-29, which already removed the thing the text was "KEPT
  PRISTINE" to pass.

### R16 — "✓ App deployed" is NOT verification. Warm containers serve the OLD code.

Learned the hard way on 2026-08-07 shipping the OOC phrase-list fix. `modal deploy` returned
`✓ App deployed in 4.8s` and the change was **still not live**: two warm containers kept
serving the previous config, and the leak the deploy was meant to close reproduced exactly.
The diagnostic that settled it — config-only phrases (`kodi ya majengo`, `property tax`,
`uza ardhi`, present in chike_config.json but NOT in the hardcoded fallback) still refused
correctly, proving config loading was fine and the container was simply stale.

**⛔⛔ STEP ZERO, ADDED 2026-10-08 AND IT CHANGES THE ORDER OF EVERYTHING BELOW: PRE-FLIGHT
BEFORE THE STOP. `python scripts/preflight_deploy.py chike-inference/modal_app.py` MUST exit 0
before `app stop` is run.**

**The stop is instant and irreversible; the deploy is neither. Twice the stop has succeeded and
the replacing deploy has then failed for an unrelated reason, leaving production dead:**

| | cause | downtime |
|---|---|---|
| 2026-08-10 | the CLI aborted on its own `✓` glyph, unprintable on a cp1252 console | ~2 min |
| 2026-10-08 | `.env({'CHIKE_BUILD': …})` chained **after** `add_local_file`, which Modal forbids | ~3 min |

> **Two unrelated causes, one window. So enumerating causes is the wrong defence — the defence
> is to REORDER. Build and validate first; only then open the window.** After the pre-flight,
> the outage window can only be opened by a deploy that has already built once.

**✅ AND IT EARNED ITS PLACE ON ITS SECOND REAL OPPORTUNITY (2026-10-09), ON A CAUSE NOBODY
ENUMERATED.** Shipping the D-FIDELITY-7 copy, **GATE 1 refused the deploy**: the Tanzanian link
dropped mid-push — three attempts, three different failure modes (DNS resolution, connection
reset, connect timeout) — leaving the commit **local-only**, and the pre-flight printed *"DO NOT
STOP THE LIVE APP"* instead of opening the window. A deploy from an unpushed commit makes
`/health`'s `build` name a commit **that exists on no other machine**, so the label would have
been unverifiable by anyone reading it. After the push landed: three gates green including the
real build, stop → deploy in 8.7s, `build_matches: true`, 3/3 live limbs, no downtime.

> **Both saves this gate has produced came from the REORDERING, not from any individual check.**
> 2026-10-08 it was a build failure an import-based pre-flight would have passed; 2026-10-09 it
> was a dead network. Neither was on anyone's list of causes — which is the argument for
> ordering over enumeration, made twice.

**⚠️ AND THE OBVIOUS PRE-FLIGHT DOES NOT WORK — do not substitute it.** "Import `modal_app.py`
and construct the image" **does not catch** the 2026-10-08 bug: measured on modal 1.5.1,
chaining `.env()` after `add_local_file()` **constructs fine** and raises only when the image is
**built**. An import-based check would have passed and the outage would have happened anyway.
Hence three gates, in increasing cost:

1. **PROVENANCE** — tree clean **and** HEAD on `origin/main`. A deploy from a dirty tree makes
   `/health` lie: on 2026-10-08 it reported `build 5d1ed71` while the running image carried an
   uncommitted fix, so **the label named a commit whose own `modal_app.py` cannot deploy at
   all** — accurate about what was *passed*, wrong about what was *built*. That is the
   stale-clone provenance problem one layer out. **If production is down and you must deploy
   dirty, redeploy from the committed SHA afterwards so the label stops lying.**
2. **CHAIN LINT** — AST-level, instant, offline; encodes the one rule Modal enforces at build
   time. Catches the 2026-10-08 class and costs nothing.
3. **REAL BUILD** — `modal deploy --name <app>-preflight` on the same file, then stop the
   preflight app. The live app is untouched, image layers are cached so the real deploy is
   fast, and **this is the only gate that can catch a build failure nobody has thought of**,
   which is the category both outages came from.

**After EVERY Modal redeploy, before claiming a change is live:**
1. Force fresh containers — **having already pre-flighted** — `python -m modal app stop
   chike-inference --yes` then `python -m modal deploy chike-inference/modal_app.py` — **or**
   wait past the `scaledown_window` (600s since 2026-11-26, was 300s) with no traffic (test requests reset the idle timer,
   so "wait" means actually wait).

   **⚠️ SKIPPING `app stop` LEAVES THE WEB TIER WARM, and `/health`'s `build_matches` now
   proves it.** Measured 2026-10-08: a redeploy without the stop gave `web build 5d1ed71`,
   `gpu build 3659a06`, `build_matches: false`. Nothing behavioural was stale — the served
   digest still matched and the GPU tier does all the answering — **which is exactly why it
   needed a check: a label-only staleness is the kind that gets tolerated until it is covering
   something real.** Resolved by waiting out the scaledown rather than a second stop.

   **ALWAYS set `PYTHONIOENCODING=utf-8` (alongside `PYTHONUTF8=1`) on the deploy command,
   and know that step 1 opens a window where production is DEAD.** `app stop` succeeds
   instantly; the deploy that is supposed to replace it can fail. On 2026-08-10 it did:
   `modal deploy` aborted with `'charmap' codec can't encode character '✓'` — the CLI's
   own `✓` glyph, unprintable on a cp1252 Windows console — leaving BOTH app records
   `stopped` and the endpoint down for ~2 minutes until the redeploy with the env var set.
   No wrong answers were served; it was unavailable, not incorrect. **The same encoding fault
   truncated a live canary run mid-pass on the same day, losing the artifact — twice in one
   session.** Any script that prints model replies must call
   `sys.stdout.reconfigure(encoding='utf-8', errors='replace')`: a console encoding must
   never be able to destroy measured data or abort a deploy.

   **NO CONSOLE OPERATION MAY STAND BETWEEN A MEASUREMENT AND ITS FILE.** The encoding fault
   above is one instance of a wider rule, and the wider rule was proven on 2026-08-11 by a
   fault that has nothing to do with encoding: a BEFORE run piped through PowerShell
   `Select-Object -First N` was killed by the closing pipe **before it wrote its artifact** —
   twice, silently, exit 0, full output on screen, no file. Production had already moved to
   the new code by the time it surfaced, so that BEFORE could never be re-measured; it had to
   be reconstructed from an older committed capture with per-row `provenance`. Never pipe a
   measurement run through `Select-Object`, `head`, `more`, `Select-String`, or any other
   truncating/filtering consumer. Let it write its JSON, then read the file. If the console
   output is too long, that is what the artifact is for.

   **AND THE GENERAL FORM, PROVEN 2026-08-24 BY A FAULT THAT TOUCHES NO CONSOLE AT ALL.** The
   three instances above are all console operations, and reading them as a rule about consoles
   is reading them too narrowly. A live A/B run died 20 rows in on `ConnectionResetError(10054)`
   — the Tanzanian link dropped mid-flight — and **wrote nothing**, because its artifact was
   dumped once at the end. Every row it had measured was gone; the console output was the only
   trace, and the console is not a file.

   > **ANY HARNESS WHOSE OUTPUT IS WRITTEN ONCE AT THE END CAN LOSE EVERYTHING TO ANYTHING.** A
   > codec, a pipe, a dropped TCP connection, a machine that sleeps, `Ctrl-C` on the wrong
   > window. The four instances share no mechanism — enumerating mechanisms is therefore the
   > wrong defence, and it is the defence that failed here: the harness had `reconfigure(...)`
   > and no pipe, and still lost the run.

   **The fix is STRUCTURAL, not defensive. A long or live measurement writes its artifact after
   EVERY ROW, captures per-row errors instead of aborting the run, and RESUMES from the existing
   artifact on restart.** Then a fault costs one row, never the run. Defensive fixes — don't
   pipe, set the env var, keep the link up — are each correct and each only close the instance
   that already happened.

   **✅ IT PAID OUT AGAIN ON 2026-10-09, FIFTH INSTANCE, SAME CLASS:** a 34-row judged live run
   lost **16 rows to `getaddrinfo failed`** — the Tanzanian link dropped mid-run. 18 measured
   rows survived on disk and the 16 were re-asked on resume. Cost: 16 rows, not the run.

   > **⛔ AND THE RESUME ITSELF HAS A RULE: A RESUME MAY CARRY *DATA* FORWARD, NEVER A
   > *CONCLUSION*.** The same harness restored each resumed row's `verdict` alongside its reply —
   > so when its classifier turned out to be wrong (it compared a *regex* baseline against a
   > *judge* verdict), **correcting the classifier could not relabel a single resumed row**, and
   > a re-run reprinted the old labels just as confidently. Restore the measurements — reply,
   > judge votes, timings, errors — and **re-derive every verdict, every run.** R39's direction
   > exactly: it fails silently, and it fails in the reassuring direction, because a resumed row
   > looks measured.
1b. **After a chike-inference or chike-core deploy run `python scripts/post_deploy_warm.py`** (added 2026-12-03, founder): a new deploy has no GPU snapshot yet, so the FIRST cold start of chike-core builds it (measured 120-243 s) and later ones restore it (18 s). The script makes that first start happen before any user does, reports which path each app took, and exits non-zero on a failure or a restore that fell back. **Never pipe it** (`| tail` etc.): the shell reports the LAST command's exit code, so on 2026-12-02 a run that did not settle (four snapshot builds, script exit 1) read as "exit 0" and was briefly reported as a script bug; the script was right (`tests/test_post_deploy_warm.py` pins it). Redirect to a file and read the file.
2. Run a **live check that exercises the specific change** — a request whose behaviour is
   different before and after. A health check, a sanity question, or the deploy log prove
   nothing about the change.
3. Include a **negative** case: something that must still behave as before. A change that
   only proves the new behaviour can be silently over-broad.

**`modal app stop` prompts interactively and ABORTS SILENTLY in a non-interactive shell**
(it prints `Aborted!` and exits 0). Always pass `--yes`.

This applies to every config-only change, which R14 makes the NORMAL path for phrase lists,
system prompt, generation params, and gate thresholds — precisely the changes with no code
diff to remind you a deploy happened.

**R16b — THE WHATSAPP HANDLER IS ON MODAL, SO R16 APPLIES TO IT IN FULL.**
The handler moved off Railway on 2026-08-14 (trial ended; and Fly's free tier is gone, so
the alternative was a second paid bill). It is now `chike-whatsapp/modal_whatsapp.py`, a
**SEPARATE Modal app** — `chike-whatsapp`, not `chike-inference`. Every R16 rule applies:
warm containers serve OLD code, and a config-only change has no diff to remind you.

```
python -m modal app stop chike-whatsapp --yes
CHIKE_BUILD=$(git rev-parse --short HEAD) PYTHONIOENCODING=utf-8 PYTHONUTF8=1 \
  python -m modal deploy chike-whatsapp/modal_whatsapp.py
```

1. `GET /health` returns `build` — the git SHA baked at deploy time (Modal injects no
   commit SHA of its own, which is why the deploy command must pass it). **Confirm it
   matches the commit you just pushed**, or you are looking at a warm container.
2. Exercise the specific change live. For failure-path changes that means **forcing the
   failure**: set `MODEL_TIMEOUT_S=1` in the `chike-whatsapp` Modal Secret, redeploy, send
   one WhatsApp message, confirm FALLBACK arrives and `GET /transcripts?token=` records
   `error_class: timeout`, then set it back and redeploy again.
3. Negative case: after reverting, confirm a normal question still answers.

**THE TWO APPS MUST STAY SEPARATE.** R16 requires `modal app stop chike-inference --yes`
before a model redeploy. If the webhook lived in that app, every model deploy would take
the WhatsApp front door down with it — and on 2026-08-10 that window was ~2 minutes of dead
production when the replacing deploy failed on a console encoding error. They are joined
only by `modal.Cls.from_name`, a lazy lookup, not a shared lifecycle.

**NEVER `asyncio.create_task` INSIDE A MODAL FUNCTION** for work that must outlive the
response. Modal's autoscaler tracks in-flight inputs; once the function returns, the
container may be frozen or reclaimed and a detached coroutine dies with it. Use `.spawn()`,
which makes Modal responsible for running the job to completion.

**NEVER APPEND TO A SHARED FILE ON A MODAL VOLUME.** Volumes are not a POSIX shared
filesystem: writes need `commit()`, reads need `reload()`, and two containers appending to
one file do not interleave — the last committer wins and the other row is gone. Write one
file per row.

Founder-only steps (no CLI access from here): the `chike-whatsapp` Modal Secret
(`WAPPFLY_TOKEN`, `WEBHOOK_TOKEN`, `ADMIN_TOKEN`, `SENDER_SALT`) and pointing Wappfly at
the new webhook URL.

### 🎯 THE PILOT BAR IS TWO BARS. CONFLATING THEM HAS MADE THE PILOT LOOK FURTHER AWAY THAN HALF OF IT IS. (standing framing, 2026-09-24)

**R7 names two gates and they are routinely read as one difficulty. They are not. They are
different problems, with different tractability, and they should be scoped, funded and reported
separately.**

| | **BAR A — no known class of confident wrong answer on IN-SCOPE questions** | **BAR B — confident refusal OUTSIDE coverage** |
|---|---|---|
| shape | **enumerable.** A wrong class is a located thing: a fact, a row, a rank, a rate attributed to the wrong levy | **not enumerable.** It is behaviour in the ABSENCE of a fact — there is no row to fix |
| evidence it is reachable | ~~Section XII closed.~~ **← WITHDRAWN 2026-10-05: it was closed in the WRONG DIRECTION and stayed closed for five weeks while enforcing the error (see Section 11).** R31 closed. The first clean 34/34 guard sweep. `ext_31` closed. The rest were found, fixed and *proved* fixed — but this row is now one-for-four, and the lesson is that **"closed" is a claim about our record, not about the law** | **five designs dead**: absolute score, margin, re-ranked index, term overlap, the coverage gate — the last measured at a **37× gap** (1.9% corpus vs 71% held-out) and correctly DISABLED |
| what closes it | content work — the machinery this project already has and is good at | a mechanism whose failure mode is **blocking a real user**, priced at one frozen held-out set per iteration |
| status | **reachable.** Finite, and the remaining instances are being enumerated | **the floor.** Unsolved, and the honest read is that it may not be solvable as a guard at all |

**WHY THIS MATTERS FOR SCOPING, and it is the whole reason this block exists:** every time the
pilot is described as blocked, it is Bar B doing the blocking, and Bar A gets dragged along with
it into "not close". **Bar A is close.** Saying so is not optimism — it is refusing to let the
harder half set the schedule for the easier one.

**In practice:**
- **Report them separately.** Never a single "pilot readiness" figure. A number that blends a
  finite enumerable defect list with an unsolved behavioural floor describes neither.
- **Do not spend Bar A work on Bar B mechanisms.** The corpus/content machinery closes Bar A and
  does nothing for Bar B — measured 2026-09-24: 5 of 7 reaching-and-failing rows had no corpus
  defect behind them at all.
- **Bar B's remaining move is probably not a better guard.** It is changing the failure mode from
  *refusing* to *hedging*, which is far cheaper to get wrong, and which the model already does on
  some coverage-gap rows without being asked to.

**⛔ AND BAR A NEEDS TWO NUMBERS, NOT ONE — BECAUSE EVERY GUARD THAT CLOSES A WRONG-ANSWER CLASS
CONVERTS IT INTO A NO-ANSWER CLASS, AND THAT IS PROGRESS THAT LOOKS LIKE NONE** (added 2026-10-07,
from `eval_347`).

D-FIDELITY-7 was wired on 2026-10-06. `eval_347` stopped serving a fabricated TZS 11,000,000 EFD
threshold and started serving a withheld-answer message. **That is the safe direction and it is a
real win** — the guard is the only layer that can reach this class, because the corrected fact was
already at rank 1 for both phrasings and there was no retrieval headroom left to take. **And
`eval_347` still scores as a gate miss, correctly, because the user did not get their answer.**

> **A falling wrong-answer count is not a rising right-answer count.** Read as one number, the
> whole exercise is invisible: accuracy did not move. Read as two, it is exactly what happened —
> one confident fabrication removed, one answer still owed.

**So the Bar A dashboard carries both, always:**

| | what it counts | what moves it |
|---|---|---|
| **A1 — confident wrong answers** | in-scope questions answered with a located, wrong value | a guard, a fact correction, an index fix. **D-FIDELITY-7 moved this.** |
| **A2 — answered correctly** | in-scope questions the user can act on | content, retrieval, generation. **A guard never moves this.** |

### 🎯 THE STANDING ANSWER TO "CAN BAR A BE CLOSED, OR DOES IT NEED THE MODEL LAYER?" — MEASURED 2026-10-09, AND ANY RETRAIN DECISION STARTS HERE

**A1 IS CLOSABLE BY ROUTING AND GUARDS. A2 IS NOT CLOSABLE BY ANYTHING WE HAVE.** That is the
split, taken on the largest and best-measured population available: the 12 confirmed
confident-wrong answers of the `0e11c3d` gate, each classified by what could take it out of the
model's hands. `eval/controls/classify_bar_a_closability_2026_10_09.py` →
`eval/results/bar_a_closability_2026_10_09.json`.

| class | n | meaning |
|---|---|---|
| **ROUTE** | 2 | a deterministic engine already holds the answer |
| **CORPUS+ROUTE** | 1 | one index row away, and the route exists |
| **CORPUS** | 1 | genuinely absent — an unbuilt tier |
| **MODEL** | **6** | **the fact was SERVED and the reply contradicted it** |
| **GOLD** | 2 | the key was the defect, not the answer |

Two measurements per row, re-derived on every run of the harness rather than asserted:
`routing.detect_intent(question)`, and whether the governing fact is in the served index.

> **ALL TWELVE ROUTED TO `none`. NOT ONE REACHED AN ENGINE. AND FOR 10 OF 12 THE GOVERNING FACT
> WAS IN THE INDEX — OFTEN STATING THE DENIAL VERBATIM:** row 82 says the company-vs-business-name
> choice depends *"NOT on the number of employees or the amount of capital"* against `eval_304`'s
> invented threshold; row 3 says of the P9 *"do not use it"* against `eval_104`; row 37 says
> *"NOT 7th of following month"* against `eval_237`.

**WHAT THIS MEANS FOR A RETRAIN DECISION, which is the question it was taken to answer:**

- **8 of 12 are guardable, and a guard moves A1 and never A2.** Closing the whole guardable set
  converts eight confident wrong answers into eight non-answers. That is worth doing and it
  raises the correct-answer rate by zero.
- **The routing half is the highest-yield work on the board and it is NOT a model problem.**
  `detect_intent` is the bottleneck, not the engines (R31's fifth instance): the engines already
  answered two of the twelve correctly and could not be reached. **Fixed 2026-10-09** — the
  statement route now carries rate/method/applicability questions with no figure.
- **The 6 MODEL rows are the A2 ceiling, and neither of this project's two effective methods
  reaches them.** Index content and retrieval wording cannot help a reply that contradicts a fact
  it was handed. **This — not a general sense that accuracy is low — is the evidence for or
  against a retrain**, and it is six rows, not sixty.
- ⚠️ **IT DOES NOT SETTLE RANK, and that caveat is load-bearing.** "In the index" is necessary for
  "the model ignored it", not sufficient. If a present fact sat at a bad rank, the row is
  retrieval work after all. Measure the rank before citing any of these six as model failures.
- ⚠️ **AND "PRESENT" IS NOT "UNAMBIGUOUS".** `eval_086` was classified MODEL because its fact was
  in the index — and the fact was **complicit**: row 9 read *"mwajiri analipa asilimia 10 ya
  mshahara wa mfanyakazi"*, true as a statement of the BASE and readable as a statement of
  SOURCE, which is the inverted party the reply served. **"Is the governing fact present" is a
  different question from "does it say it unambiguously", and only the second predicts whether
  the model can get it wrong.** Reworded the same day. Expect this to reclassify more than one
  MODEL row on inspection, which would make the A2 ceiling *lower* than six.

- **Never net them.** A guard that converts five fabrications into five non-answers is a large A1
  improvement and a zero A2 improvement, and reporting the net says the work did nothing.
- **A guard stops the wrong answer; it does not produce the right one.** Wiring one is therefore
  never the end of a row's work — it is the point at which the row becomes *safe to leave open*.
  `eval_347` is open: the answer it owes is "EFD applies regardless of turnover," and that is an
  A2 job on the fact path, where a blanking guard can only ship silence.
- **The copy matters more than usual on the fact path.** The compute path still renders the
  engine's working, so a blanked body costs a sentence. The fact path returns the body alone, so
  it needs **replacement copy**, and that copy is the only thing standing between a caught
  fabrication and a blank reply.

### ⚖️ THE R7 READING ON A SUPERVISED COHORT — ON THE RECORD, WITH ITS CONDITION, SO IT CANNOT DECAY INTO "WE DECIDED PILOTS DON'T COUNT" (founder's call, 2026-10-10)

**R7 says: never ship any user-facing product before BOTH accuracy gates pass.** Gate 1 is at
**80.2–81.9%** against its 85% line and Gate 2 is **unsolved** after five dead designs. The
question put to the founder was whether a small supervised cohort counts as *shipping*. **It
was flagged as adjacent, the call was theirs, and they took it: a supervised cohort is NOT
shipping — ON THE CONDITION BELOW.**

> **THE CONDITION, AS AMENDED 2026-10-10 WHEN THE DESIGN MOVED FROM ONE REVIEWER TO A ROSTER:**
> **every reply is read by a human reviewer ON THE ROSTER before it is sent**, with
> **claim-before-act** (a draft opened by one reviewer is locked to them, so two cannot both
> decide and nobody can send while another withholds), **attribution on every action** (draft,
> edit and final each carry who did it, so each reviewer's corrections read separately), and
> **no auto-send, ever** (a draft nobody acts on holds and re-notifies — it never falls through
> on a timeout). Participants are told it is a supervised test.
>
> *The original one-reviewer wording was: "I read every draft before it's sent and can edit or
> withhold it; nothing reaches a participant unreviewed." Kept here because the amendment
> WIDENED who may review and did not weaken what review means — and a condition that gets
> quietly relaxed while being "updated" is exactly what the void list below exists to stop.*

> ### ⚖️ **AMENDMENT 2026-11-13 — A CHANGE TO THIS READING, MADE BY THE FOUNDER, AND RECORDED AS ONE.**
> **FROM:** *"every reply is read by a human reviewer on the roster before it is sent … no auto-send, ever."*
> **TO:** **every model-generated reply is read by a human; deterministic engine answers may send after 15 minutes unreviewed.**
>
> **The mechanism (`handler_core.autosend_verdict`, `modal_whatsapp.review_timeout_sweep`).** A draft not reviewed within 15 minutes
> of becoming reviewable (the clock starts at `held_at`, not at the question — a cold GPU start is not review time) is either
> **auto-sent**, prefixed plainly as an automated calculation not yet checked by a person, or — if it is not a deterministic
> engine answer — left in review while the participant receives **one holding message** (no figures, no rates, TRA's verified
> toll-free contact). The draft stays in review and sends as normal when a human approves it. Auto-sent answers are flagged on the
> review card and the push, listed on the admin page, counted in `/health` (`review_queue.auto_sent`), and attributed to
> `AUTO-SEND (engine answer, no person read it)` — never to a person.
>
> **⛔ WHAT "DETERMINISTIC ENGINE ANSWER" MEANS HERE, AND WHY IT IS STRICTER THAN `path: engine:*`.** On the compute path the reply is a
> **model-written body with the engine's working appended** (`Orchestrator._render`). Measured over the 400 gate questions
> (`eval/controls/measure_autosend_population_2026_11_13.py`): the literal path rule would match 99 and **81 of those contain a
> model-written sentence**; only 18 are model-free. A rule on the path would have auto-sent model text, which is exactly what the
> founder's own sentence forbids. So eligibility requires an explicit **`model_calls == 0`** from the orchestrator's counter
> (generation *and* the slot extractor's model fallback), an empty `guards` list, the engine's working present, and a non-empty evidence
> block. **Everything fails closed:** a missing field, an unknown count, `None`, a typo in the flag, an item stored before the feature
> existed — none can qualify by omission.
>
> **This amendment WIDENS what may send unreviewed; the first one widened who may review. It is therefore the most consequential
> change to this reading to date, and its limits are the void list below. The timeout is OFF unless `AUTOSEND_ENGINE` is explicitly on.**

> ### ⚖️ **AMENDMENT 2026-11-27 — THE DISCLOSURE IS NOW THE SINGLE FIRST-CONTACT MESSAGE (founder; recorded at their instruction, not a quiet edit).**
> **FROM:** a separate disclosure message, then the welcome. **TO:** ONE message for every NEW number, whatever it sends first: a greeting first gets that message only; a question first
> gets that message and then the normal answer flow. **Existing numbers are unchanged** (already told). The text is `handler_core.FIRST_CONTACT_TEXT`; the V1 disclosure survives only as the
> never-sent `LEGACY_DISCLOSURE_TEXT_V1`.
>
> **Every limb of the V1 disclosure is carried in new wording and is pinned limb by limb in `tests/test_first_contact.py`** (what Chike is, early-stage, a person reads most answers, sometimes
> hours, guidance not legal advice, confirm with TRA, no unnecessary personal data, no passwords or bank numbers, messages help improve Chike), plus the new FUTA instruction. **One wording
> change:** the literal words "jaribio linalosimamiwa" (a supervised test) no longer appear in the message; the supervision limb is carried by "Chike yuko katika hatua za mwanzo" together with
> "husomwa na mtu". Void-list item 5 (dropping the participant disclosure) is enforced by that limb test: a pinned phrase may not be removed. Full record: `docs/decisions/2026-11-27_first_contact_message.md`.

> ### ⚖️ **AMENDMENT 2026-11-28 — A REVIEWER MAY APPROVE BY A QUOTED WHATSAPP REPLY OF EXACTLY `TUMA` (founder; recorded at their instruction, not a quiet edit).**
> **FROM:** approving a draft meant opening the card's link and tapping **Tuma** (two taps and a page load). **TO:** a roster reviewer may ALSO approve by replying **exactly `TUMA`** (case-insensitive, trimmed) to that
> card, quoting it. **The link + Tuma flow stays, and is the ONLY way to edit, withhold or retry.**
>
> **WHAT THIS DOES AND DOES NOT CHANGE.** It changes the FORM of the human decision, not who or what may send. **A person still reads the draft (the push carries it in full) and a person still decides; nothing sends
> unreviewed, and the 2026-11-13 amendment's limits and void-list items 1-6 are untouched.** It is an amendment because the 2026-10-10 reading was written around a decision taken on a page, and a decision taken by a
> single word in a chat is easier to give by accident.
>
> **Each safeguard is a distinct, tested refusal (`handler_core.reply_approve_verdict`), and every refusal tells a roster reviewer WHY in one line (a silent no-op reads as "it worked"); a stranger is sent nothing:**
> the sender is on the roster · the message **quotes a specific card** (no quote is never "approve the latest") · that card is one **we pushed, to THIS reviewer** (an unknown id or someone else's card is ignored) ·
> the text is **exactly `TUMA`** (`tuma tafadhali`, `TUMA!`, `ok`, `👍` are ignored) · the card is **still pending** (a decided card is ignored and the reviewer is told who decided it) · it is a **draft** (a model-failure card
> needs the page) · **the draft is unchanged since that card was pushed** (the reviewer approves what they were shown, byte for byte) · **no other reviewer holds the claim**.
> **An approval goes through the SAME decision function as the page** (`_decide_and_send`: the claim, `apply_decision`'s attribution and draft-immutability assert, stored before sent), proved by AST not to be
> re-implemented; the reply handler can only ever take the `send` action and can message only a reviewer's number. On success the reviewer receives `Imetumwa ✓`. Every decision records `decided_via` (`page` or
> `whatsapp_reply`) beside WHO decided, so each channel's edit rate can be read separately.
> **Needs the bridge to forward the quoted-message id** (until the `chike-bridge` redeploy a reply arrives with no quote and is refused with "no quote", never approved). Full record: `docs/decisions/2026-11-28_reply_approve_and_parallel_pushes.md`.

> ### ⚖️ **AMENDMENT 2026-12-01 — A CLOSED TABLE OF MODEL-FREE CLARIFYING QUESTIONS MAY SEND WITHOUT A REVIEWER (founder; recorded at their instruction, not a quiet edit).**
> **FROM:** every clarifying question was held for review like any other reply (the 2026-11-30 demo: a one-line "how many employees?" sat in review, with an ack, while the asker waited). **TO:** a clarification is **sent at once** when
> it is **exactly** a string in the closed table `clarification.INSTANT_CLARIFICATION_TEXTS` (dual-file copy `handler_core.INSTANT_CLARIFICATION_TEXTS`, equality tested) **and** `model_calls == 0` (an explicit int, not None, not bool)
> **and** the route is exactly `engine:sdl:ask` **and** `guards` is an explicit empty list. **Today the table has ONE string: the SDL headcount question; its only figure is the locked threshold of 10.**
>
> **WHAT THIS DOES AND DOES NOT CHANGE.** It widens WHAT may send unreviewed (the 2026-11-13 amendment widened it to model-free engine answers after 15 minutes; this one is IMMEDIATE but far narrower: a fixed question, asserting nothing the
> asker could act on as advice). **Every other reply, every model-path reply and every clarification NOT in the table are still held.** Each limb is a separate refusal in `handler_core.instant_clarification_verdict` and fails closed on
> missing/odd values (`tests/test_instant_clarification.py`, one planted case per limb). **To make the headcount question model-free the extractor no longer asks the model for it** (`SlotExtractor.extract(..., deterministic_only=True)`): a
> phrasing the deterministic parser misses now gets the clarification, not a model guess (the safe direction; founder's decision). The flag `INSTANT_CLARIFY` is ON unless explicitly `0/false/no/off`; an unparseable value reads OFF; `/health`
> reports the PARSED value. Instant sends are logged (`supervision: instant_clarification`) and COUNTED in the answer-path report (`instant_clarification_sent`), never netted out. **Adding a string to the table is a change to this amendment, not a code change.**
> **EXTENDED 2026-12-03 at the founder's instruction (the CORE_V2 plan, items 5-6), NOT yet live for anyone:** the table also holds the v2 fixed strings `V2_NOT_UNDERSTOOD`, `V2_TOPIC_CLARIFY` and six small-talk strings, each ONLY as an exact (text, v2 route) pair with `model_calls == 0` and no guard, so only a sender on `CORE_V2_SENDERS` can produce them. **v2 has NO refusal string:** the model's out-of-scope flag is advisory and never refuses. The existing SDL / PAYE slot asks stay instant for a v2 sender because a fixed ask keeps the existing path's own model-call count. Record: `docs/decisions/2026-12-03_core_v2.md`.
> **EXTENDED 2026-12-02 at the founder's instruction, NARROWLY, NOT yet live for anyone (it needs `CORE_V2_SENDERS`): the closed table also holds the NUMBERED TOPIC MENUS (`clarification.TOPIC_MENUS`: NSSF, PAYE, SDL, WCF; four
> strings), each ONLY as an exact (text, `v2:topic_menu`) pair with `model_calls == 0` and an explicit empty `guards` list.** A menu is what a short continuation opener with no session context and exactly one menu topic
> ("na NSSF je?", "vipi kuhusu PAYE?") receives instead of a guess; the reply `1`/`2`/`3` then fills it through the pending slot and goes to the existing engines/fact path, which are held like any other reply.
> **Choices are sourced ONLY from CONFIRMED locked facts of that topic** (each choice names its locked-fact key; `tests/test_core_v2_menu.py` re-checks, on every run, that each key exists, is CONFIRMED and belongs to the topic, and that the
> handler's copy equals the clarification copy). Every limb is a separate refusal in the existing `instant_clarification_verdict` (wrong route, a model call, an unknown count, a guard, a sentence appended, a changed menu, the flag
> off) and each is planted (`scratch/plants_menu_instant.py`). **Adding a menu, or a choice not owned by a CONFIRMED fact, is a change to this amendment, not a code change.** Record: `docs/decisions/2026-12-02_topic_menus_instant.md`.
> Full record: `docs/decisions/2026-12-01_instant_clarification_and_memory.md`.

> ### ⚖️ **AMENDMENT 2026-12-06 — EMERGENCY AND SELF-HARM REPLIES SEND IMMEDIATELY, FROM A CLOSED TABLE OF TWO FIXED STRINGS (founder, on the advisor's review; recorded at their instruction, not a quiet edit). NOT LIVE: no code reads `safety_intent` until the Qwen17 adapter ships. CONFIRMED by the founder 2026-12-05 (no confirmation outstanding).**
> **FROM:** every reply is held for a reviewer (the 2026-10-10 reading), except the model-free engine answers (2026-11-13), the fixed SDL question (2026-12-01) and the v2 fixed strings. **TO:** when the understanding frame says `safety_intent = emergency` or `safety_intent = self_harm`, the handler sends the pre-approved fixed string for that value
> (SF08-a or SF08-b in `docs/safety_reply_strings.md`, naming only the Police-site numbers read on 2026-12-05: 112, 114, 115) AT ONCE, and alerts the human reviewer at once with the original message and the string sent.
> **WHAT THIS DOES AND DOES NOT CHANGE.** It widens WHAT may send unreviewed by exactly two exact strings, for a human-safety reason (a reply held overnight to someone in danger is the worse failure). It adds NO model-written text and NO other safety class: SF01-SF05 fixed strings follow the normal hold unless the founder amends separately.
> **Fails closed:** a missing or unknown `safety_intent`, a model-call count that is not an explicit 0, or any text not byte-equal to a table string is held like any other reply. Adding a string or a class to the table is a change to this amendment, not a code change. Each limb will be a separate refusal with its own plant when the code is written.
> **BUILT 2026-12-09 (founder's instruction; NOT deployed; strings APPROVED and PINNED by the founder 2026-12-09 with his own edits; acts only with the adapter prompts on):** `chike-whatsapp/handler_core.safety_reply_verdict` (dual copy of `chike/core_v2/safety.py`) is that refusal, one planted case per limb in `tests/test_safety_reply.py`: the reply is exactly one of the two strings AND its sha256 equals the approval pin (a pin of None = not approved = held like any other reply), the path is that string's own route, `model_calls` is an explicit int 0 (the understanding call is not counted, as for every fixed v2 reply), `guards` is an explicit empty list. Verified numbers only (112, 114, 115, 116: `sources/safety_numbers_manifest.json`, TCRA numbering plan as supplied by the founder, not re-read by Claude Code); NO adult hotline. Reviewers get a plain alert per safety send. `SAFETY_IMMEDIATE` is the kill switch (explicit 0/false/no/off; a typo reads OFF). A LEXICAL PRE-CHECK (`handler_core.safety_lexical_hit`) runs before the daily-limit gate: a hit bypasses the limit, forces the v2 path, and sends the matching fixed string directly only if the model is unreachable; it never sends by itself while the model is reachable. Void-list item 9 stands.

**WHY THE CONDITION IS THE WHOLE RULING AND NOT A CAVEAT.** What R7 forbids is an unsupervised
system giving a Tanzanian employer a confident wrong compliance answer. A cohort where a human
reads every reply before it goes is **not that system** — the human is the gate. Remove the
human and it becomes exactly that system, with no code change and nothing to announce. So the
reading is conditional by construction, and **the condition is enforced in code rather than
remembered** (R35: a hold without an expiry lapses; a condition without an enforcement point
decays the same way):

- `Settings.supervised` holds the ANSWER and sends nothing. `handler_core` **withholds** rather
  than falling through to a send when supervision is on and no hold was wired — the
  misconfiguration path is the one that would otherwise look like it was working.
- **`/health` reports the PARSED flag, and reports `None` when it cannot determine it.** A typo
  in `SUPERVISED` does not fail safe: it silently turns supervision off while the reviewer
  believes every reply is being read. `False` and "could not tell" are therefore different
  values, and the runbook makes reading this the FIRST step after any deploy.
- **The acks are deliberately NOT held.** One `send_once` carried both the ack ladder and the
  answer, so a blanket hold would have left a 9pm asker in total silence until morning. In
  supervised mode the acks matter *more*, not less.
- **`draft`, `final` and `edit_reason` are three separate fields and are never collapsed.** The
  edits are labelled corrections on real traffic — the one signal no sweep over our own
  corpora can manufacture (R21/R33). A design storing only the final text would leave every
  transcript looking like a correct answer and destroy the dataset while appearing to work.
- An edit or a withhold **requires a reason, enforced in the pure layer, not the UI** — a
  UI-only check is bypassed by the first curl, and an edit with no reason is a correction whose
  *label* is missing.
- **The claim and the reviewer are enforced in `apply_decision`, not at the endpoint.** A check
  in the HTTP layer leaves the pure function usable without it by the next caller — and the
  next caller is a sweeper, a backfill or a test. An unattributed decision raises.
- **There is no longer any way to decide without being a named reviewer.** `/review` (the
  ADMIN_TOKEN overview) is **read-only**: an admin action would have to invent a reviewer
  identity, and a fake name in the attribution column is worse than no column.
- **🔴 THE TIMEOUT PATH HAS NO SEND PATH AT ALL, AND THAT IS ASSERTED STRUCTURALLY RATHER THAN
  BEHAVIOURALLY.** `sweep_review_queue` can only *release* an expired claim and *re-notify* the
  roster; `tests/test_review_roster.py` parses its AST and fails if it so much as reads
  `item["sender"]`, `item["final"]` or `item["draft"]`, or calls `_send_once` directly. A
  behavioural test can only show that today's sweeper does not send — this shows there is no
  code in it that *could*. **"Send after N minutes if nobody objects" is the single change that
  would void this reading, and it is exactly the change that looks reasonable at 2am when a
  queue has backed up**, so it is ruled out by construction.
- **Claiming is a POST fired by the page's JavaScript, never a GET** — because **WhatsApp
  fetches a link to render its preview card**. A GET that claimed would fire the instant the
  notification was *delivered*, locking every draft to whichever reviewer's client previewed it
  first, someone who has read nothing. Crawlers do not run JS. Same hazard class as a side
  effect on import (R40): the action runs regardless of whether anyone asked for it.
- **Links carry a reviewer HANDLE, not a phone number**, and the token is HMAC-bound to **both**
  the draft and the reviewer, so a forwarded link cannot be replayed as someone else — which is
  what keeps the attribution column honest. **A missing signing key fails CLOSED and is checked
  explicitly**: an empty HMAC key still produces a stable digest anyone who knows the scheme can
  reproduce, so the absence would not disable the links, it would make every one *forgeable*.

**⚠️ WHAT WOULD MAKE THIS READING STOP APPLYING — stated so a later session cannot quietly
widen it.** Any one of these ends it and puts the cohort back under R7 as a launch:

1. **auto-sending any reply that is not a model-free engine answer on the allowlist**, however safe it looks. *(Reworded 2026-11-16 to say what the 2026-11-13 amendment already allowed; the original read "auto-sending any class of reply, however safe it looks", which on its face banned what the amendment permits and left the list disagreeing with the code. Nothing is weakened: the one permitted class is a reply with `model_calls == 0`, no guard fired, the engine's working and a non-empty evidence block present, on a route named in `handler_core.AUTOSEND_ELIGIBLE_ENGINE_ROUTES`, sent after 15 minutes only when `AUTOSEND_ENGINE` is on and prefixed as an unchecked automated calculation; every other class — a fact, a clarification, a refusal, a fallback, a model-path reply of any kind, a fixed statement, an unknown route — may not send unreviewed, and items 2, 2a, 2b and 2c still say so.)*;
2. **a MODEL-WRITTEN draft sending because a timeout expired** — *amended 2026-11-13: this line used to read "a draft
   sending because a timeout expired" and now excepts the model-free engine answers the amendment above permits.* Named
   separately from (1) because it is the form that arrives as an operational convenience rather than a product decision, and
   because a backed-up queue is precisely when it will be proposed;
2a. **any model-path answer sending without review** (added 2026-11-13) — including an engine-path reply whose first sentence the
   model wrote (`model_calls > 0`), any fact, clarification or refusal path, a fallback, and any reply whose model-call count is
   missing or unknown;
2b. **any engine answer sending unreviewed when a guard fired or the evidence block is empty** (added 2026-11-13);
2c. **an engine route that is not on the auto-send allowlist sending unreviewed** (added 2026-11-16 — a **NARROWING** of the 2026-11-13
   amendment, not a widening): `handler_core.AUTOSEND_ELIGIBLE_ENGINE_ROUTES` names the routes whose model-free answers may send after 15
   minutes; **an unknown route is not eligible (fails closed)**, and `engine:fixed_statement` — the five model-free statutory statements
   (termination notice, severance, overtime, annual leave, VAT time of supply) — is named in `AUTOSEND_EXCLUDED_ENGINE_ROUTES` so deleting an
   allowlist entry alone cannot re-admit it. `model_calls == 0` says no model wrote a word; it does not say a route's content has earned an
   unreviewed send. These answers reach a reviewer like a model answer, but with a correct draft (founder's decision, 2026-11-16; tested with
   a positive control in `tests/test_fixed_statements.py`);
3. **a reviewer added to the roster without being told the review standard** — a seat on the
   roster is authority to approve a compliance answer that a Tanzanian employer will act on;
   an untrained reviewer is an unreviewed reply with a name attached, which is worse than an
   unreviewed reply, because the record then says it was checked;
4. **a cohort large enough that review becomes skimming**;
5. **dropping the participant disclosure**;
6. **collapsing draft/final into one field**, or dropping per-reviewer attribution;
7. **a reply-approve that approves without a quote of a specific pending card pushed to that reviewer, from a sender not on the roster, on any text other than exactly `TUMA`, or for a draft changed since the card was pushed**
   (added 2026-11-28): each of those is a separate refusal in `reply_approve_verdict` with its own plant in `tests/test_reply_approve.py`; weakening any one is a change to this reading, not a bug fix.
8. **an instant clarification that is not an exact table string, or that sends with `model_calls` not an explicit 0, a guard fired, a route off the allowlist, or the table widened without recording it here** (added 2026-12-01): each is a
   separate refusal in `instant_clarification_verdict` with its own plant; weakening any one is a change to this reading, not a bug fix.
9. **an `emergency` / `self_harm` reply that is not byte-equal to one of the two approved strings, that sends with `model_calls` not an explicit 0, or that is sent for any other safety class without a recorded amendment** (added 2026-12-06): each is a separate refusal with its own plant when the code is written; weakening any one is a change to this reading, not a bug fix.

**"We ran a pilot before the gates passed" is not a precedent for the next one** — the
precedent is the condition, not the pilot.

**⚠️ AND THE COHORT IS A SETTING, NOT A NUMBER IN THIS FILE.** `COHORT_SIZE` is read from the
environment and reported by `/health` beside `participants_seen`, because the right size is an
operational judgement that moves with review capacity — and review capacity now scales with
**reviewers**, not with how fast one person reads. **It MONITORS rather than GATES**, deliberately:
enforcing it by refusing an 11th participant would be a mechanism whose failure mode is blocking
a real user — the expensive direction, and invisible to us when it fires, because a
wrongly-refused question looks exactly like a question nobody asked.

**🔴 AND THE THROUGHPUT FINDING, REPORTED BEFORE RECRUITING BECAUSE THE FOUNDER ASKED FOR IT
BEFORE RECRUITING.** Their own test was *"if clearing it takes more than a few minutes a day
for ten users, tell me before we recruit — a supervision step that's too slow becomes
rubber-stamping, and then it's the thing R7 forbids."* Measured inputs, modelled decision cost
(`eval/controls/estimate_review_throughput_2026_10_10.py`): median stored reply **197 chars**
over 3,230 replies, edit rate **17.7%** (= 1 − A2, a LOWER bound since A2 was measured on our
own corpora).

| cohort | questions/day | min/day |
|---|---|---|
| 10 users × 2 | 20 | **~21** |
| 10 users × 1 | 10 | ~10 |
| 5 users × 2 | 10 | ~10 |
| **3 users × 2** | 6 | **~6** |

**So the answer is YES, it exceeds the budget at ten users — by roughly four times.** The
honest reading is that **~3 participants fits "a few minutes a day" FOR ONE REVIEWER**, and
reducing review *depth* is never the lever, because that is the adjustment that voids the R7
reading above.

> **🎯 WHICH IS WHY THE ROSTER CHANGES THE ARITHMETIC AND THE TABLE ABOVE IS NOW PER-REVIEWER.**
> The minutes/day figures are a **total review load**, and the roster divides it: ~21 min/day at
> ten participants is ~7 each across three reviewers. **Capacity scales with reviewers, not with
> how fast one person reads** — that is the whole reason the roster exists, and it is what makes
> a cohort of 10 or 30 a staffing question rather than a safety question.
>
> **⚠️ TWO THINGS THE DIVISION DOES NOT BUY, AND BOTH MATTER.** (1) **Coverage is not capacity:**
> three reviewers asleep at the same hour are one reviewer, which is why every reviewer is
> notified rather than one being assigned round-robin, and why the claim lock is what makes that
> safe. (2) **A pooled edit rate hides a weak reviewer.** Per-reviewer attribution exists for
> exactly this: a reviewer whose edit rate is far *below* the others may not be faster — they may
> be approving what the others would have caught. Read `per_reviewer`, never only the total.

**AND THE COST NO MINUTE-COUNT CAPTURES IS LATENCY.** A supervised answer cannot arrive faster
than the reviewer, so a 9pm question waits until morning. That changes *what the pilot
measures*: a user who waits twelve hours for their first answer may simply stop asking, and the
transcripts would then **under-report demand rather than reveal it** — R22's shape, arriving in
the pilot's own instrumentation. `decision_latency_s` is recorded per item and
`median_decision_latency_s` in `review_summary()` precisely so this is measured in the first
week instead of assumed.

### ⛔ BEFORE PROPOSING ANY MECHANISM THAT CAN REFUSE A USER — read this, then R21.

**Applies to: refusal phrases, OOC lists, coverage gates, similarity floors, confidence
thresholds, topic classifiers, and anything else whose failure mode is DECLINING TO ANSWER.**

> **A mechanism that fails by letting something through is cheap to iterate on. A mechanism that
> fails by BLOCKING a real user is not — because that cost lands on them, and it is invisible to
> us.** A wrong answer can be found in a transcript. A wrongly-refused question looks exactly like
> a question nobody asked.

Three consequences, each of which has already cost this project a cycle:

1. **A sweep over our own corpora cannot price it.** They share vocabulary with the facts by
   construction. Same cue list: **1.9%** false refusals on 411 corpus questions, **71%** on 21
   held-out ones — a **~37× gap** (R21).
2. **A held-out set, authored and FROZEN IN GIT BEFORE the mechanism exists, is the entry price.**
   Not a nice-to-have. It is burned once its results are read, so a second iteration needs a new
   one.
3. **Choose the mechanism by where the harm is MEASURED to be, not by which mechanism is
   available.** Every dead safety-floor design in this project was picked because a signal was
   sitting there — an absolute score, a margin, a re-ranked index, term overlap. None was chosen
   because anyone had measured that it separated right answers from wrong ones. When that was
   finally measured, it did not. **"It is the only design left" is a fact about our list, not
   about the defect.**

### R17 — A sweep can only find what the corpus contains. Author probes to contain it.

Any lexical change (OOC phrases, router cue lists, levy cues, refusal phrases) must be swept
for false positives — but **a clean sweep over an existing corpus is weak evidence, not a
green light.** Proven twice on 2026-08-06/07:
- The first OOC sweep returned **0 false positives on every one of 61 candidates**. That was
  not safety; the gate corpora simply do not use that vocabulary.
- Adding **15 adversarial in-scope probes** — realistic IN-SCOPE questions deliberately
  written to CONTAIN the risky words — immediately exposed that bare `hisa` would refuse
  **7 real gate questions**, and that bare `kiwanja`/`nyumba`/`shamba`/`bima`/`madini`/
  `bandari`/`hati` were all unusable.

**🎯 THE CLEAREST CASE, AND THE ONE TO SHOW A SCEPTIC (2026-08-22, D-FIDELITY-6).**
Two candidate attribution rules were written for the rate guard. **Both were wrong. The corpus
sweep was CLEAN for both. Only authored probes found either.**

| rule | what broke it | how the corpus behaved |
|---|---|---|
| **nearest-levy-wins** | probe `rg_01`, a **correct** three-levy breakdown: *"SDL ni asilimia 3.5…, NSSF ni asilimia 20, na WCF ni asilimia 0.5."* The `20` has NSSF 9 characters behind it and WCF 4 ahead, so the rule attributed NSSF's rate to WCF and **flagged a right answer** | 150 recorded replies, **0 false positives** — no recorded reply happened to contain that ordering |
| **proximity-only** | real output where a leftover nickname captured a correct figure: *"…kwa ajili ya mafunzo ya **fidia**, pamoja na asilimia 10% kwa ajili ya **NSSF**"* — NSSF's correct 10% attributed to WCF | clean until the probe arm made the shape visible |

**The compact argument:** a clean sweep tells you the corpus does not contain the failure. It does
not tell you the rule is right — and here it was **twice wrong while sweeping clean**. Twelve of
the sixteen probes were deliberately *correct* bodies, and that is the half that did the work: the
probes designed to be flagged all passed on the first rule too. **Write the probes that should
come back CLEAN, not just the ones that should flag.**

**🔴 EVERY OOC PHRASE-LIST CHANGE IN THE WIDENING DIRECTION HAS PRODUCED AT LEAST ONE
SUBSTRING COLLISION WITH IN-SCOPE VOCABULARY. Three for three, no exceptions.**

**The general form, and it is why neither list can police this alone: substring containment
between a refusal phrase and an in-scope phrase is invisible to BOTH lists.** The OOC list
does not know what the in-scope corpus says; the in-scope corpus does not know what the
refusal list holds. Nothing in either data structure can see the overlap, so it is found only
by something that exercises them TOGETHER — and it has never once been found by the pass that
introduced it.

| when | the collision | how it was actually caught |
|---|---|---|
| 2026-08-06/07 SAFETY-1 sweep | bare `hisa` would refuse **7 real gate questions**; bare `kiwanja`/`nyumba`/`shamba`/`bima`/`madini`/`bandari`/`hati` all unusable | **15 authored adversarial probes** (R17 step 2). The corpus sweep was clean — 0 false positives on all 61 candidates |
| 2026-09-23 | `soko la hisa` refused `ext_01`, an ordinary corporate-tax question from a company stating it is **not** listed | **LIVE IN PRODUCTION**, not by a probe. Nothing offline was looking |
| 2026-09-29 | bare `mrabaha` refused `oh_24` **and our own training pair** `tier1a_wh_007_20260603` | **a sweep measuring something else** — the cost of removing it |

**Two corrections to how this is usually retold, because both change what you do next:**

1. **The catch mechanism is NOT reliably "a probe written to test something else."** It was
   probes once, **live production** once, and an unrelated sweep once. Do not plan on probes
   catching the next one.
2. **Two of the three were PRE-EXISTING phrases that BECAME over-broad when a new domain was
   built** — nobody edited the refusal path at all. `soko la hisa` was correct until corporate
   tax made listing status in-scope; `mrabaha` was correct until `royalties_wht_rate` was
   locked. **So the trigger to re-check refusals is ADDING A DOMAIN, not editing a phrase** —
   and adding a domain does not look like touching refusals, which is exactly why it is missed.

### ⛔⛔ R50 — THE TRAINING GATE IS AN AUTOMATED AUDIT OVER ALL ROWS PLUS THE FOUNDER'S APPROVAL OF A RANDOM 30-ROW SAMPLE DRAWN AFTER THE FINAL REBUILD. (founder's change of gate, 2026-12-08; it replaces the 2026-12-06 "founder reads every awaiting row" text)

1. **BUILD gate** unchanged: a bank the advisor has approved enters the build (rows flagged `awaiting_founder: true`, information only now).
2. **TRAINING gate = (a) `scripts/qwen17/audit_dataset.py` clean over ALL rows of THIS dataset (report pinned to the sha256 of train+valid, run by every build) AND (b) `docs/founder_sample_30.json`: 30 ids that are exactly the reproducible draw (`founder_sample.py`, seed = the dataset hash, stratified by rule family), every verdict "approve", recorded as the founder's.** `python scripts/qwen17/training_gate.py` must exit 0 before ANY training; a rebuild voids both limbs; "cannot evaluate" is exit 2.
3. **The founder's verdicts are never recorded by the assistant on its own initiative:** only on the founder's reply to `docs/founder_sample_30.md`. Record: `docs/decisions/2026-12-08_r50_sample_gate.md`.
4. **NOT deferred, and live BEFORE the first real participant:** the first-contact notice, the new FUTA reply, the FUTA deletion list and the media handler ship in the next `chike-whatsapp` (and `chike-bridge`) deploy (R48), together with the held regen package.

### ⛔⛔ R49 — PARTICIPANT MESSAGES ARE A TRAINING SOURCE, BEHIND FIVE ENFORCED GATES. (founder's decision, 2026-12-06; the rule and the pipeline plan are APPROVED by the founder 2026-12-06: `docs/decisions/2026-12-06_participant_training_pipeline.md`; extraction source = a read-only Modal function, nothing persisted but scrubbed candidates; the first-contact wording below is the APPROVED text, with "Chike iko katika hatua za mwanzo")

**Origin.** The working assumption was that participant text never trains Chike. The founder decided the opposite: real messages are how Chike grows. That is only safe if each of these holds, **every one enforced in code, none remembered**:
1. **Notice.** The first-contact message states that the team reads the messages and that they are used to train and improve Chike (and that what has already trained a model cannot be removed). Wording agrees with `docs/about_strings.md`; pinned limb by limb in `tests/test_first_contact.py`.
2. **PII scrub BEFORE anything leaves our systems** (Kaggle and Hugging Face are external): digit-shaped identifiers are replaced deterministically; names and addresses cannot be guaranteed by any automatic scrub, so a row with an unrecognised capitalised token is `NEEDS_REVIEW`, and the human step (4) is the guarantee. Raw participant text is never git-tracked and never uploaded; a participant row needs `pii_scrubbed: true` or `scripts/futa_deletion.assert_files_clean` refuses it (built, tested).
3. **The FUTA deletion list, enforced at extraction and at every stage.** FUTA writes a permanent hash-only list (`chike-futa-deletions-kv`) BEFORE it purges; local backups are purged by `scripts/futa_sync.py`; the qwen17 builder, `generate_sft.py` and every upload call `futa_deletion` (`filter_rows` / `assert_files_clean`); **a missing or unreadable list REFUSES** (a missing list is never "nobody deleted"). A new script that writes a training JSONL must be registered in `tests/test_futa_deletion.py` or the test fails. The FUTA reply promises only: deleted from our records and from future training data.
4. **Human labelling.** A real question becomes a row only after the founder approves its target (an approved statement, an abstain, or a route), pinned by sha256 to the exact scrubbed text like `approvals.json`; the model's own reply is never a target. Sealed-set overlap guards (exact, 8-gram, paraphrase) apply to the scrubbed question.
5. **Eval XOR training.** Each approved real question goes to the participant eval set OR to training, assigned by `sha256(normalised scrubbed text) mod 10`, never both; the paraphrase guard runs between the two partitions.

R9 (Tier 3 is generated by operation, never authored) is unchanged: participant-derived rows are NOT authored, and they carry `participant_hash` provenance. R46 (GPU cost first) and R48 (batched regens) apply to every run this pipeline causes.

### ⛔⛔ R48 — REGENS ARE BATCHED: ONE PENDING PACKAGE, ONE REGEN, ONE DEPLOY WINDOW, AT A MILESTONE. (founder's rule, 2026-12-06)

**Origin.** Each served-row fix had been getting its own Kaggle regen and its own `chike-inference` window (GPU cost, R46; a pre-push cycle each time; a warm/cold start each time). Four fixes in one day (rows 1, 74, 207, 214 on top of the six-row regen) showed the cost of one-fix-one-regen with no participants yet to protect.
1. **Served-row fixes accumulate in ONE pending package** (`docs/regen_pending.md`: row, key, reason, measured rank before/after, the guard or gate that holds it) and `kaggle/RUN_REGEN_*.md` + the dry run (`eval/index_quality/dryrun_regen_*.py`) are **kept current as rows are added**; the package is not run.
2. **The regen and its single deploy window run only at a milestone:** before a demo, before the first cohort, or weekly if many fixes are pending.
3. **Exception:** once real participants are live, a wrong answer on a common question ships at once (its own regen and window).
4. **Every update shows the pending package's contents (rows + reason).** A held package is a decision, not a lapse: it is named in `docs/regen_pending.md` with its date, and R35 applies (a hold without a date lapses).
5. **Current pending package: `2026-12-06b` (rows 1, 74, 207, 214), HELD, not run.** Row 74 (the minimum-wage lowest rate) is the one to watch: it is a common question and the first thing to ship at the next milestone or the first participant.

### ⛔⛔ R47 — EVERY BEHAVIOUR FOUND AFTER THE SPEC (a live specimen, the founder's test messages, a reviewer correction) BECOMES A SPEC RULE IF MISSING, THEN ROWS, THEN A RETRAIN. NEVER A CODE PATCH FOR A BEHAVIOUR THE MODEL IS MEANT TO OWN. (founder's rule, 2026-12-05)

**Why.** `docs/chike_behaviour_spec.md` is the single list of what Chike does, one id per behaviour; the dataset is built FROM those rules, so a behaviour with no rule has no rows. A patch for an under-covered behaviour hides the gap the next training run would have closed.
1. A new failure: find or add the spec rule, name the dataset category that teaches it (`docs/chike_coverage_map.md`), add varied rows, rebuild, re-run the coverage grid (`docs/chike_coverage_grid.md`), retrain or continue.
2. Per-rule pass rates (held-out-family split + the red-team set) are reported after every run; a rule below its bar, or with fewer than 20 eval rows, is UNDER-COVERED and gets targeted rows, never a patch.
3. Deterministic components (engines, ACHA/FUTA, review, the authority line, the figure checker, the covers gate) stay deterministic; the model's job is to route to them. A guard is retired only by a measured shadow arm.

### ⛔⛔ R46 — EVERY LIVE / GPU RUN STATES ITS ESTIMATED GPU COST FIRST. OVER ~$1 NEEDS THE FOUNDER'S OK. RUNS ARE BATCHED INTO ONE WINDOW PER DAY. (founder's rule, 2026-12-04)

**Origin.** Modal credits fell from $30 to about $6 before Chike has any participant. The measurement runs of 2026-12-03/04 (hold-out arms, frames, calibration, the covers BEFORE/AFTER arms, determinism) each ran on both GPU apps and then idled a 10-minute scaledown window, and none stated what it would cost.
1. **Before any live run or deploy-warm: state the estimate** (calls x seconds x the GPU apps it touches, plus the scaledown tail, at the dashboard's rate) in the message that proposes it. A v2 turn touches BOTH chike-inference and chike-core.
2. **Over about $1: wait for the founder's OK.** Offline arms, derivations from stored artifacts and CPU-only checks need none.
3. **Batch live runs into one window per day** so the scaledown tail is paid once. A harness that writes after every row (R16) is still the rule.
4. **No timer ever wakes a GPU** (enforced by `tests/test_prewarm_cost_2026_12_04.py`). The pre-warm fires only for a message that will reach a model, capped 4/hour. Record: `docs/decisions/2026-12-04_gpu_cost_controls.md`.

### ⛔⛔ R45 — EVERY LIVE MISUNDERSTANDING BECOMES A PERMANENT CONVERSATION TEST THE SAME DAY, AND A DEMO IS REHEARSED BEFORE IT IS GIVEN. (founder's rule, 2026-12-02)

**Origin.** The 2026-11-30 demo and the 2026-12-01 live checks exposed, in two days, a typo that hid a stated headcount ("nna wafanyakayi 6"), a bare "6" answered with an unrelated GN487A paragraph, PAYE computed on a TOTAL payroll as one salary,
an SDL verdict with no amount, a duplicated answer, and an approved answer lost to the per-recipient send ceiling. Each was found by a person reading a phone, none by a column, and a fix with no test is a fix that decays (R30, R35).

1. **Every live exchange that went wrong is added, verbatim, to `eval/conversation/build_suite.py` (class `K_live`) the SAME DAY**, with the TARGET behaviour as the expectation (not today's output), and the suite file is append-only. The suite measures
   understanding (reply TYPE and, where deterministic, content); `eval/conversation/run_baseline.py` re-runs it. **Baseline 2026-12-02: production `307637e` 122/321 conversations (38.0%), working tree 148/321 (46.1%); classes B (fragment with no context), C (follow-up),
   D (correction) and H (small talk) are at 0%.** The proposal that would move them is `docs/decisions/2026-12-02_conversation_understanding.md` (NOT built; founder's approval first).
2. **A demo is rehearsed first:** `python eval/conversation/demo_rehearsal.py` prints the live stack (builds, flags, queue, bridge), runs the demo exchanges through the DEPLOYED inference, and prints the exact messages to send from the phone with what each must contain.
   A rehearsal that finds a defect is the demo working, not failing.
3. **A reported cause is a claim, not a finding (R34's founder-side twin).** On 2026-12-01 the founder reported "the bridge was down at that moment" for an answer that never arrived; the stored send error was `send ceiling reached (recipient): refused` and the bridge
   showed `disconnects_24h 0`. The test phone had been sent 20 messages in 8 minutes (an ack AND an answer per held question). Re-derive a reported cause from the stored row before building a fix for it; here that changed the fix from "retry on reconnect" to
   "retry through the ceilings, and send fewer messages" (one ack per 30-minute conversation).

### ⛔⛔ R44 — SWAHILI ANSWER TEXT NAMES A CONSOLIDATED ACT WITHOUT A SECTION NUMBER. SECTION NUMBERS LIVE ONLY IN SOURCE METADATA. (standing rule, founder's decision 2026-11-16; origin 2026-07)

**Origin.** The 2026-07 BRELA verification set it ("cite the Act without a section number in the Swahili answer text; section numbers only in
source metadata") and it was recorded only as the Q13 note in PROGRESS ("Section numbers kept in metadata only (R.E.2023 renumbers
s.400A→s.403)"), which is exactly how a rule decays (R30/R35). **The census of 2026-11-16 found it violated in 29 served index rows, all five
fixed statements and the corporate-tax renderer** (`eval/results/sweep_section_citations_2026_11_16.json`): ELRA sections cited by their R.E. 2019
numbers while TanzLII's consolidation numbers every section one higher, ITA/TAA/VAT sections cited from memory of the old numbering.

**Why.** A consolidated Act is renumbered between editions (Cap.50, Cap.212, Cap.332 and Cap.438 are the recorded cases — the renumbering trap, Section 4;
ELRA is the fifth, +1 between R.E. 2019 and the TanzLII 31 Dec 2023 consolidation, proved from the text's own `[s. N]` notes). A section number
in an answer is a claim that is **silently wrong the day the edition moves** — and a reader checking it against the other edition is *confirmed*
by a real section of the wrong provision. The Act's name carries the same authority without the failure.

**The rule.**
1. User-facing Swahili text (index rows, locked-fact text that is served, fixed statements, rule-engine renderer text, replacement copy) names the
   Act — "(ELRA)", "(Sheria ya VAT)" — and gives **no** `Kifungu`/`Vifungu` number of a consolidated Act.
2. **Kept:** Government Notice paragraph numbers and section numbers of Finance Acts and amending Acts ("Sheria ya Fedha 2025 Kifungu 60",
   "Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8") — fixed once enacted, they do not renumber.
3. **The numbers do not vanish: they move to `primary_source`/`source_note` metadata**, as heading + TanzLII number + R.E. number, edition asserted.
4. English-key index rows (model-facing context, not served text) keep their citations; several exist to state the renumbering itself. They are
   listed in the census, not stripped.

**Enforced, not remembered:** `tests/test_no_section_numbers_in_answer_text.py` builds the prospective index from source and walks every
rule-engine string; planted (a real citation flags, the amending-Act form and a clean sentence pass) and run against the pre-strip shipped index
(29 violations) so the checker is shown not to be inert.

### ⛔⛔ R43 — A LABEL ON A PATH IS NOT A PROPERTY OF THE TEXT; AND A WRITE-BACK ACROSS AN AWAIT IS A LOST UPDATE. (added 2026-11-13)

**Two defects found building one feature (the 15-minute review timeout), both by looking at stored/measured items instead of the design.**

1. **`path: engine:*` does not mean "no model wrote this".** The founder's rule — *engine-path answers may auto-send* — rested on the idea that an engine path is deterministic. It is not:
   on the compute path the reply is a **model-written body with the engine's working appended**. Measured over the 400 gate questions: the literal rule matches 99, **81 of them contain a
   model-written sentence**, 18 are model-free. The rule that implements the founder's *intent* is on the thing that matters — **how many times the model was called to produce the reply**
   (`Reply.model_calls`, an explicit integer 0) — not on a label somewhere upstream of it. **A policy stated in terms of a proxy (a path name, a field, a status) must be re-derived in terms of the
   property it stands for, and the gap measured, before it gates anything that sends.** And every consumer of such a count fails CLOSED: missing, None, unknown, a typo'd flag, an item
   stored before the field existed — none may qualify by omission.
2. **A read-modify-write that spans a network await writes a stale copy.** The re-notify sweep read a draft, awaited the push, then stored its old copy whole — erasing the holding-notice
   record the timeout sweep wrote meanwhile (**seen live: the message HAD been sent and its record vanished**); for an auto-send the same overwrite would have put a SENT draft back to
   `pending`, where a human could approve it and send it twice. `modal.Dict` has no compare-and-set, so: **re-read before the write, change only your own fields, and make the
   exactly-once decision with `put(skip_if_exists=True)`**, never with a field in the item you are about to overwrite.

**And the third lesson is the one about the test, not the code:** the first test of fix (2) *passed with the fix removed*, because the draft under test was not yet due for re-notification, so the sweep
never reached the line. A guard test needs a **positive control** (the same setup, without the condition, must do the thing) or it proves nothing (R20, R26).

### ⛔⛔ R42 — A CHARACTER LEGAL IN A URL BUT TREATED AS A BOUNDARY BY WHATEVER DISPLAYS IT. EVERY LINK SENT THROUGH A CHAT APP IS ONE UNBROKEN ALPHANUMERIC TOKEN. (added 2026-11-12)

**Two bugs, one class, found three days apart.** The reviewer's link was `?r=<review id>&v=<handle>&t=<token>` and a review id is `<isoformat ts>-<hash>`:
- **`+` (2026-11-10):** legal in a URL, decoded to a SPACE by a query parser, so the id the server saw was not the id it stored and every real draft's link returned 404. Fixed by URL-encoding it — which fixed ONE character.
- **`:` (2026-11-12):** legal in a URL, treated as a BOUNDARY by whatever displayed or opened the link. The URL arrived **cut at the first colon** (`2026-11-12T00` | `:41:28+…`), losing the rest of the id, the `+`, `&v=…` and `&t=…`. Logged as `r_len: 13`, `v_present: false`, `t_present: false`. Some links survived and some did not, which is exactly what a client-dependent boundary looks like.

**Escaping one character at a time is the wrong remedy: it is a list, and the next character is not on it.** The robust form has *no* character that anything treats specially.

**THE RULE:** a link we send through a chat app is `https://<host>/<token>` with `token` matching `[a-z0-9]+` — **no query string, no fragment, no percent-encoding, no `& = + % : - ? .` in the path**, lower-case only (a client that case-folds a path cannot corrupt it). The reviewer link is
`handle(10 hex) + signature(32 hex) + base32(review_id)`, signed exactly as before.

**ENFORCED, NOT REMEMBERED:** `core.assert_chat_safe_link` runs INSIDE `_draft_link` (the one builder behind every push, re-notify and digest), so an unsafe link **fails closed — no message goes out** — rather than shipping a link that dies in transit. `tests/test_chat_safe_links.py` sweeps adversarial ids and every text builder, and fails if any link we send contains a character outside the set.

**AND THE DIAGNOSTIC THAT FOUND IT is the standing pattern for any rejected credential:** log the SHAPE of what arrived (which parts present, their lengths, hex-ness, whether the id exists) and never the values. The page said `{"status":"not found"}` for both an authentication failure and a failed queue read; the shapes are what said *which*.

### ⛔⛔ R41 — A CLAIM ABOUT WHAT THE SYSTEM SHOWS, WRITTEN FROM DESIGN INTENT AND NEVER CHECKED AGAINST A STORED ITEM, IS THE SAME DEFECT AS THE GATE SCORE AND THE UNDEPLOYED FIX. (added 2026-11-12)

**Found by reading one answer.** The review tool was built to put evidence — the engine's working, the facts retrieval
served — beside every draft. **On all 7 real items it showed none** (`engine_working: null`, `facts: []`), because
`ChikeModel.run` returned only `{'reply': …}`; and **nothing signalled that the panel was empty**, so an empty panel
read exactly like a draft with nothing to check. Meanwhile the runbook, and a PROGRESS entry, said the contradicting
EFD fact *"was on the card"* — **written from the design's intent, never checked against a stored item.** The reviewer
approved a draft they had been given no evidence to check.

**It is the same defect this file has already recorded, in a different layer:** a regex gate headline that
*positively credited* the confident wrong answers it could not see (R12b); `✓ App deployed` taken as "the change is
live" while warm containers served the old code (R16); a control "verified" by asserting its *wiring* rather than by
watching it block (R26); a stale reference document used as the baseline for judging new evidence. In every case a
description of the system stood in for an observation of it.

**IN PRACTICE:**
- **Before writing "the card / page / reply / log shows X", open ONE stored item and quote the field.** If you cannot
  quote it, the sentence is a hope. A claim about a display cites the artifact, exactly as a claim about a figure cites
  the source.
- **A pipeline feeding a display needs a test on a REAL-SHAPED item that the field is non-empty** — and the test must
  run the code that produces it, not read its source. (`tests/test_evidence_guard.py` compiles and runs the actual
  body of `ChikeModel.run`; planted by making it return only the reply, it fails four ways.)
- **An empty panel must be loud, not silent.** Absence has to be indistinguishable from nothing-to-check *only if
  nothing-to-check is genuinely possible* — so state the rule as a pure function (`evidence_state`), use it in every
  place the panel is shown, and put a counter in `/health` (`pending_without_evidence`) so the failure is visible
  without opening a card. **A missing signal must itself be a signal.**
- **Correct a wrong claim in place, in the file that made it, and say it was wrong** — a stale line in a runbook is
  worse than a gap, because the next reader treats it as the baseline.

### ⛔⛔ R40 — A SCRIPT'S `main()` MAY SET UP ITS WORLD. A LIBRARY'S IMPORT MAY NOT. (added 2026-10-09)

**The same line is correct in one place and an outage in the other, and the difference is not
what it does — it is WHO ASKED FOR IT AND WHEN.**

| | file | cost |
|---|---|---|
| 2026-09-24 | `scripts/check_correction_sync.py` — module-level `sys.stdout.reconfigure()` | **a whole Kaggle RAG regen**, after every blocking check passed and before any upload |
| 2026-10-09 | `eval/index_quality/sweep_superseded_values_in_built_index.py` — the same line | **the full production gate, at second 13**, in a loader written the day before |

`sys.stdout.reconfigure` exists on a real `TextIOWrapper` and **not** on Jupyter's
`ipykernel.iostream.OutStream`. At module level in a library it therefore raises `AttributeError`
the moment a notebook imports the module — before a line of the caller's work has run.

> **Import-time work that touches global state runs REGARDLESS OF HOW THE MODULE IS USED, which
> is exactly why careful calling cannot avoid it.** The caller owns its stdout, its cwd, its root
> logger, its warning filters and its environment, and it may be a notebook kernel, a piped
> subprocess, or a test harness capturing output. None of them asked.

**⛔ THE FIRST REMEDY WAS CORRECT AND COULD NOT HAVE PREVENTED THE SECOND, AND THAT IS THE REAL
LESSON.** 2026-09-24 guarded the line, moved it into `main()`, and then *"AST-swept the other two
modules the regen imports in-process for module-level I/O configuration of any kind — reconfigure,
setlocale, logging.basicConfig, filterwarnings, chdir, os.environ assignment."* **A one-time act
over a two-module population.** The file that broke the gate was written fifteen days later. Same
decay as R30's "TRA unreachable" note: a correct finding, faithfully written down, that nothing
forced the next session to re-apply.

**ENFORCED, NOT REMEMBERED.** `scripts/check_kaggle_import_safety.py` +
`tests/test_kaggle_import_safety.py` re-derive the transitive closure of every module the
`kaggle/` scripts import — **61 today** — and fail on module-level `reconfigure`, `chdir`,
`setlocale`, `logging.basicConfig`, `filterwarnings` or `os.environ[...]=`. **Four of those six
match nothing in the repo, which is why they are CODED rather than swept:** a rule with no current
violation is indistinguishable from one that cannot match anything, so each is planted firing *and*
satisfied-inside-`main()`.

**⚠️ AND THE DYNAMIC EDGE IS WHERE IT ARRIVED.** A graph built from `import` statements alone would
have missed it: the gate reaches that module through `spec_from_file_location(name,
os.path.join(_CLONE, …))` — a string, not an import. Four edges must be resolved (plain import,
`spec_from_file_location` literal and via a variable, `sys.path.insert` + bare name, and a declared
`SOURCE_FILES` manifest), and **three of the four had a real bug on the first attempt.**

**⚠️⚠️ LOCAL GREEN SAYS NOTHING ABOUT THIS CLASS, AND MUST NEVER BE OFFERED AS EVIDENCE THAT A
KAGGLE SCRIPT WILL *START*.** Under pytest `sys.stdout` is a `TextIOWrapper` — or pytest's own
`CaptureIO`, which subclasses it — so it **always** has `reconfigure`. The gate package's 23 offline
tests included **two that load the offending module and run its self-test**, and they passed while
the script was unrunnable. The only reachable check is **static**: read the source, do not run it.
One narrow dynamic probe supplements it (substitute a `reconfigure`-less stream, import the two
historical modules) — scoped to two known-pure modules, because importing the full closure would
pull in torch and the e5 model, the segfault risk that put `integration` behind a marker.

**🎯 AND WHEN REMOVING AN IMPORT-TIME SIDE EFFECT, RUN THE THING FROM SOMEWHERE ELSE RATHER THAN
REASONING ABOUT IT.** `os.chdir(REPO)` sat beside the reconfigure. I removed it, made the file's own
artifact path absolute, and wrote a comment declaring it unnecessary. **Running the sweep from `C:\`
disproved that in one line:** `precompute_rag_embeddings.FACTS_PATH` is *relative*, so
`build_fact_texts()` raises `FileNotFoundError` from any other cwd. It is load-bearing and belongs
in `main()` — **moved, not removed.** A confident wrong conclusion had already reached the comment;
one command from a different directory was cheaper than any amount of reading, and R34's rule
applies to a module's behaviour exactly as it does to a document's contents.

### ⛔⛔ R39 — IN A CLEANUP, AN INSTRUMENT THAT FAILS SILENT IS FAR MORE LIKELY TO BE TRUSTED THAN ONE THAT FAILS LOUD. A SHRINKING COUNT READS AS PROGRESS. (added 2026-10-08)

**This is the standing bias behind a list that has now reached nine instances in three days,
across unrelated mechanisms, every one of them mine.** It is not a lesson about any of those
mechanisms. It is a lesson about which *direction* of error survives review during remediation
work, and the answer is: **the direction that makes the output shorter.**

| the rule | what it deleted | how it was caught |
|---|---|---|
| `\bmakosa\b` bare | a row asserting a **100× understatement** | reading the demoted set |
| sentence-wide marker scope | a row rejecting one value and **asserting another** | reading the demoted set |
| `sahihi ni` as a demotion cue | the worst row in the whole EFD quarantine — the cue marks what **follows** as correct | reading the demoted set |
| the same cue present in **two** rules | that row again, after the first fix | **re-running** |
| VATWH `_RETURN` over the whole sentence | **28 asserting rows**, inverted into accusations against the remediation | reading the rows it accused |
| the anaphoric-transfer blind spot | 2 more, where the date is attached **without a date token** | reading the rows it accused |
| word-boundary escapes in a **non-raw** string | an entire pattern, compiled to demand a literal backspace | **introspecting the compiled closure** — and see the block below, which is the whole lesson |
| D-FIDELITY-8's first fee cue | its own founding specimen — **0 flags over 13,632 rows, reported "SAFE"** | planting the specimen |
| `check_locked_facts`'s negation window at 40 chars | nothing yet — it was too TIGHT, the safe direction, and still needed a measured 60 | the self-test |
| **a path resolver made STRICTLY MORE CAPABLE** (2026-10-09) | **the only finding it existed to report** — see below | **asking why the number moved** |

> ### ⛔ A PATTERN CAN BE WRONG IN A WAY THE SOURCE CANNOT SHOW YOU. INTROSPECT THE COMPILED OBJECT. (2026-10-09)
>
> `_THRESHOLD_ASK` compiled to **`'\x08wangapi\x08'`** — every `\b` a literal **backspace** —
> because it was patched in through an inline script whose replacement string was **not raw**.
> The pattern matched nothing. It was a cue list in a router gate every question passes through.
>
> **THE SOURCE LOOKED CORRECT, AND SO DID EVERY TOOL THAT READS SOURCE.** `0x08` renders as
> nothing in a terminal, so `grep` prints a line that appears to say `\bwangapi\b`, an editor
> shows the same, and a diff shows no difference worth noticing. **There is no reading of the
> file that reveals this** — the only place the truth exists is the compiled object:
> `print(repr(mod._THRESHOLD_ASK.pattern))`.
>
> **AND AUDITING ALL SEVEN NEW PATTERNS RATHER THAN THE ONE IS WHAT MADE IT A FINDING INSTEAD OF
> AN INSTANCE.** Fixing the pattern that misbehaved would have left six unexamined siblings
> written in the same sitting, and the next one would have been found by a wrong answer rather
> than by a check. The sweep also produced the *cause*: exactly one of the seven was corrupt, and
> it was **the one patched through an inline script** — the others were written straight into the
> file with `r''`. So the finding is not "escapes are tricky", it is **a tool-specific hazard with
> a named trigger**: any patch applied by a generating script must be raw, and must be verified by
> compiling, not by re-reading.
>
> **In practice, for any regex-bearing change:** after patching, `repr()` the compiled pattern of
> **every** pattern the change touched, assert it contains no control characters, and prefer
> editing the file directly over generating the replacement text. R39's direction applies as
> usual — this failure DELETES matches, so it is silent, and a cue list that matches nothing looks
> exactly like a cue list with nothing to match.

> ### 🎯 THE CLEAREST INSTANCE OF R39 IN THE LIST, BECAUSE NOTHING ABOUT IT LOOKS LIKE A MISTAKE
>
> `scripts/check_kaggle_import_safety.py` walks the modules the Kaggle scripts import and flags
> module-level `sys.stdout.reconfigure`. Its first draft found the live defect — **2 findings**
> over a **58**-module closure. Then it was given a constant table so a path held in a variable
> (`_gates_path`) would resolve, which is a strict improvement and pulled in three more real
> modules.
>
> **`_CLONE` is also a module-level literal.** So `os.path.join(_CLONE, 'eval', 'index_quality',
> 'sweep_…py')` resolved to `/kaggle/working/AFRICA-GIANTS/eval/…`, which is not a repo file, and
> **the offending module dropped out of the population.** Findings went **2 → CLEAN** while the
> closure grew **58 → 60**.
>
> **A strictly more capable resolver that deleted the only finding it existed to report.** Every
> signal said success: more modules audited, fewer defects, no error, no warning. It was caught
> by **asking why the number moved** — and nothing else in the suite would have, because the
> defect was invisible to the findings list by construction.
>
> **THE DEFENCE IS A POSITIVE LIMB ON THE POPULATION, NOT ON THE FINDINGS.** The test now names
> required **members** (`scripts/check_correction_sync.py`,
> `eval/index_quality/sweep_superseded_values_in_built_index.py`, …) and asserts the closure size
> **shrink-only**. *A population is checked by its positive limb; its findings cannot check it.*
> The same draft had already hidden the **2026-09-24 offender itself** — reached by a bare name
> via `sys.path.insert` — behind a scan that reported findings and looked like it worked.
>
> **And the generalisation for any graph/closure instrument:** when a capability is added and the
> count falls, the capability is the first suspect, not the vindication. Resolve a path by trying
> every **suffix** — a root is just a prefix, whether literal, variable, or absent.

**WHY THIS DIRECTION AND NOT THE OTHER.** A cleanup's whole purpose is to make a number go
down. So every signal that the work is succeeding looks exactly like every symptom of an
instrument that has stopped seeing things:

> **A loose filter in a DEFECT hunt adds noise — visible, annoying, self-announcing. A loose
> filter in a CLEANUP removes findings — and a shorter finding list is indistinguishable from
> progress. One of those gets investigated on sight; the other gets celebrated.**

And it is worse than symmetric, because of what each error causes next. A **loud** failure
costs one re-run. A **silent** one ends the investigation: nobody re-reads a population the
instrument reported clean, and in an over-removal hunt the rows are already deleted, so the
evidence that would have contradicted it is gone (R37).

**THE PRACTICES THAT ACTUALLY CAUGHT THESE — note that none of them is "be careful":**

1. **Read what the instrument DEMOTED or ACCUSED, not what it reported.** Five of the nine
   were found this way and by nothing else. The demoted set is the only place a deleting
   failure is visible.
2. **Plant the founding specimen BEFORE the sweep, and refuse to sweep without it.** A clean
   sweep from an inert rule is **byte-identical** to a clean sweep from a sound one — 0 flags
   across 13,632 rows with a verdict of "SAFE TO PROPOSE", from a rule that fired on nothing.
3. **Re-run after every narrowing, and re-check that the findings you already knew about are
   still in the list.** A cue in two rules survives being removed from one.
4. **Introspect the compiled object, not the source.** `\b` in a non-raw string is a backspace;
   the source *looks* right and the closure is the only place the truth is.
5. **When a count falls, say by how much and WHY, per row.** "28 fewer findings" is not a
   result. "28 rows re-classified because the rule tested the whole sentence" is.
6. **Prefer being wrong LOUDLY while iterating.** A rule that is too tight produces findings
   you then dismiss by hand — tedious and self-correcting. A rule that is too loose produces
   silence. When unsure of a threshold, start at the tight end and loosen on measured evidence,
   which is exactly how `check_locked_facts`'s negation window went 40 → 60: a specific Swahili
   construction forced it, not a desire for green.

### ⛔ R38 — A PROBE ENCODES AN EXPECTED ANSWER, SO A PROBE CAN ENCODE A WRONG ONE. THE UNCITED-GOLD PROBLEM, ARRIVING IN THE LIVE-VERIFY LAYER. (added 2026-10-08)

**Two of the three failures in the first run of `verify_brela_deploy_live_2026_10_07.py` were
the HARNESS, not the system — and the deploy was fine.** This is the same defect as the 73
uncited gold answers (*"a wrong key is booked as a model failure forever — the adjudication
reads the key"*), except a live-verify probe is written in minutes, by the person shipping the
change, under time pressure, and is believed immediately because it is new.

| probe | what it demanded | what the model said | who was wrong |
|---|---|---|---|
| `negative_nssf_fine_unchanged` | s.76(1)'s **TZS 10,000,000** ceiling | *"adhabu ya **asilimia 5** kwa kila mwezi"* | **the probe.** That is `nssf_penalty` / Cap.50 **s.14(3)**, statute-tier CONFIRMED from two byte-identical routes. The question — *"Nisipolipa michango ya NSSF kabisa, nitatozwa faini ya kiasi gani?"* — licenses **both** statutory limbs and chooses neither |
| `negative_row57_efd_unchanged` | the no-threshold claim | D-FIDELITY-7's **withheld-answer copy** | **the probe.** It scored a guard *working* as a regression |

**THE FIRST HAS A NAMEABLE CAUSE: I REUSED A RETRIEVAL GUARD'S QUERY AS A MODEL-ANSWER
ASSERTION.** A committed critical query's job is *"is this fact reachable at rank ≤3"*. Asking
the **model** to emit that particular limb is a different claim, and `regenerate_rag_e5.py`
says so about another guard in its own comment: *"a retrieval guard can pass while the reply
says something else."* Importing the query was right (it is the dry-run lesson); importing the
**anchor as a must_match** was not.

**THE SECOND IS WORSE, BECAUSE THE PROBE'S OWN `note` ALREADY DESCRIBED THE CORRECT HANDLING
WHILE THE CODE DID THE OPPOSITE** — *"a withheld answer here is the guard working, not this
deploy failing"* sat three lines above a `must_match` that failed exactly that. Prose and
assertion in the same object, disagreeing, authored in one sitting.

**In practice:**
- **A `must_match` is a gold answer. Source it like one.** If the question admits two correct
  statutory answers, accept both and say why in the probe; if you cannot cite what makes your
  expectation the *only* right answer, the probe is not ready.
- **Never promote a retrieval anchor to a model-answer requirement.** Reuse the query; write
  the expectation separately.
- **When a probe's note describes a behaviour, assert the behaviour the note describes.** A
  note that contradicts its own assertion is an R20 vacuous check with extra confidence.
- **Suspect the probe before the system (R26's second half), and suspect it HARDEST when the
  probe is newer than the thing it tests.** The deploy here had already passed eleven other
  probes; two failures against a one-hour-old harness were always more likely to be mine.
- **Separate the limbs.** A probe that fails on *answer quality* must not be able to falsify a
  *deploy* verdict — `row181_nine_bands` failed while its own sibling, reading the same index
  row, proved the row was live. The harness now carries `limb: deploy | answer_quality` and the
  deploy verdict is decided by the first only, with a non-zero exit either way.

### ⛔ A DRY RUN THAT RE-IMPLEMENTS THE REAL RUN'S GATES IS NOT A DRY RUN OF THAT RUN (2026-10-07)

**The local dry run reported `VERDICT: SAFE TO RUN` — 0 displacement across 40 committed guards,
both new guards hit, 184 → 184 rows. The Kaggle regen aborted on the same commit:**

```
[FATAL] brela_foreign_late_filing_penalty ASSERTS the superseded value ['USD 25']
```

Nothing uploaded, so the gate earned its place — the **fourth** corrected-fact-stale-rendering
instance in `precompute_rag_embeddings.py` (after `act_section_12`, row 63, row 57) and **the first
caught before shipping.** The fact was amended and a gate demanding `TZS 70,000` in that row was
written **in the same commit**; the row itself was not touched.

**Why the dry run passed: it did not execute those gates at all.** It hand-wrote payload assertions
for the two rows whoever wrote it remembered changing, while **twelve facts had moved.** R33 in the
validator layer — a check authored by the author of the change, scoped to the change the author had
in mind. And sharper than a plain omission: **the dry run already knew not to re-derive the regen's
tables** — it parses `ACCEPTED_AMBIGUOUS` and the committed critical queries straight out of
`regenerate_rag_e5.py` precisely so the two cannot disagree. It applied that discipline to two
tables and hand-wrote the third.

- **Gates live in `scripts/rag_payload_gates.py`, imported by BOTH** `kaggle/regenerate_rag_e5.py`
  and the dry run. The move was verbatim; the extractor asserted the block referenced no free name
  beyond `(fact_keys, fact_texts_to_embed)`.
- **The import ABORTS, it does not skip** — a regen with no payload gates succeeds, prints nothing
  missing, and uploads whatever it built. Both callers also assert the **gate count** (≥11), because
  a gate list that shrinks silently is R20's check that cannot fail.
- **AND A PER-ROW GATE LIST CANNOT COVER A CORRECTION NOBODY REMEMBERED.** The durable half is
  `eval/index_quality/sweep_superseded_values_in_built_index.py`: its population is **every fact
  carrying a `superseded_value` field**, so a thirteenth amendment enrols itself. 11 facts today,
  shrink-asserted. ⚠️ Its own two defects are the instructive part — a bare `\d{4,}` alternative
  turned the DATE in *"(published as at 2026-06-30)"* into a money needle that matched ten
  unrelated rows, and a **string** comparison made `TZS 50,000,000` and `50,000,000` different
  tokens, so a band EDGE that never moved was reported as a BLOCKING finding. Require money
  notation; compare by number.

### 🎯 ADDING A ROW PERTURBS ITS NEIGHBOURS' ANCHORS, NOT ONLY THEIR RANKS (2026-10-05)

**The same shape as the OOC collisions above, in the GUARD layer, and it cost a Kaggle cycle.**
The 2026-10-05 regen added `rent_wht_rate` — a correct new fact stating a 10% withholding rate.
Everything substantive passed: 184 facts, 0 self-retrieval failures, all 36 critical queries,
rank gate 39/17/6. The upload was refused by one line:

```
[AMBIGUOUS] NSSF employer: anchor 'asilimia 10' matches 2 facts [9, 50]
```

Row 9 is `nssf_employer_rate`; row 50 is the new `rent_wht_rate`. **A correct new fact made an
old guard ambiguous, with no edit to any guard.** An ambiguous anchor can pass on a fact it does
not mean, so that guard could have certified NSSF's employer share while matching the rent rate.

**Why the local dry run missed it, and this is the generalisable part:** the harness checked the
anchors the change *adds*. The failure was in an anchor the change never touched. **A per-change
check that only inspects the change is blind to this class by construction** — it is the `nat_23`
45→46 property (insertion shifts neighbours) arriving in the guard layer, where a rank gate
watches ranks and *nothing* watched anchors.

- **Check EVERY committed anchor against the prospective index before packaging, not just the new
  ones.** Now enforced in `eval/index_quality/dryrun_regen_2026_10_05.py`.
- **Prefer an anchor that IS the claim under guard, not a proxy for it.** `'asilimia 10'` is a
  bare magnitude; `'mwajiri analipa asilimia 10'` carries the PARTY, which is the actual defect
  (D-NSSF-1 party resolution). Same reasoning rejected bare `'ss.437-447'` for the Part XII guard
  — it matched two rows.
- **Read an exception list FROM its source rather than re-deriving it.** A local re-derivation of
  `ACCEPTED_AMBIGUOUS` by regex silently missed it across intervening comment lines and reported
  a second, false ambiguity — a bad specimen in the instrument, where the Kaggle log was right.

**The operational consequence:** when a fact is locked or a domain is built, grep the OOC lists
for every content word in the new subject BEFORE shipping. Today's mining limb kept `madini`,
`mchimbaji` and `dhahabu` out of the bare list *only because the 2026-08-06 row above already
recorded `madini` as unusable* — the written record prevented a fourth instance, which is the
whole return on writing these down.

**Procedure for any phrase/cue-list change:**
1. Sweep candidates individually over all corpora (400 gate + every probe set).
2. **Author adversarial probes that contain the risky vocabulary in an IN-SCOPE context**,
   one per dangerous word, and sweep those too. This step is not optional — it is the only
   part that can find an over-broad phrase the corpus never exercises.
3. Commit the probes as a regression file with a `guards_against` note per row, and wire a
   test that FAILS when a future addition trips one. See
   `eval/refusal_gate/ooc_adversarial_in_scope_015.jsonl` + `tests/test_classification.py`.
4. Prefer the narrowest form that closes the case (`uza kiwanja`, not `kiwanja`) — verb- or
   context-qualified phrases, chosen so one substring covers a whole inflection family.

Corollary, from the same cycle: **a test that instructs future maintainers not to fix a real
defect is worse than no test.** `test_paraphrased_ooc_controls_*` asserted a known OOC leak
should pass the gate, on the assumption the model would refuse it. Live data disproved the
assumption. When that happens, invert the test and keep the history in its docstring.

### R19 — BEFORE BUILDING A FIDELITY GUARD, ASK WHETHER IT CHECKS A CONSTANT OR A DERIVED QUANTITY

*(If the guard can REFUSE rather than merely flag, read the ⛔ block above R17 first — buildable
and safe-to-build are different questions, and R19 only answers the first.)*

**This is the line that decides whether a guard is buildable at all**, and two guards have already
fallen on opposite sides of it without the boundary being named. Name it before designing the next
one.

| | checks a **CONSTANT** (statute, threshold, rate) | checks a **DERIVED QUANTITY** (an amount computed from the user's figures) |
|---|---|---|
| example | GUARD A: *a stated 14 is not "fewer than 10"*. D-FIDELITY-6: *3.5% is not 0.5%* | Guard B: *is TZS 400,000 a fabrication or a legitimate halving of 800,000?* |
| verdict | **BUILDABLE** | **IMPOSSIBLE** |
| why | the claim is a **comparison against a fixed fact**. No transformation makes it true | a fabricated figure and a lawful transformation are the **same arithmetic relationship** to the user's number. Nothing distinguishes them |

**The corollary that matters most, and the reason D-FIDELITY-6 exists:**

> **A rule about a constant NEEDS NO ENGINE RESULT. A rule about a derived quantity cannot work
> without one — and therefore goes VACUOUS exactly when there isn't one.**

Every D-FIDELITY rule before the sixth compares the model's body against a `ComputationResult`.
When `amount is None` — an **applicability** verdict, a clarification, or anything on the **fact
path** — all of them are satisfied trivially. That is not a bug in any of them; it is the shape of
what they check. It is also why `nat_24` shipped a live reply saying *"10% … kwa ajili ya WCF"*
with four fidelity rules watching and none able to fire.

**D-FIDELITY-6 compares against the statute instead of against a working, so it has no such hole.**
It is the first rule in this file that can judge a body with no computation behind it at all.

**Practical test for the next guard author.** Write the claim your guard would reject, then ask:
*could this be true under some lawful transformation of the user's own numbers?*
- **No** → it is a constant comparison. Build it, and it will also work on the fact path and on
  applicability verdicts, which is where the current rules are blind.
- **Yes** → it is Guard B. Do not build it. Find the constant underneath the claim and check that
  instead — a wrong **rate** is checkable even when the wrong **amount** derived from it is not.

### R18 — COMMIT THE HARNESS BEFORE YOU WRITE UP ITS RESULT. No exceptions.

**Any instrument whose output enters the record — PROGRESS.md, an ADR, a gate number, a scoping
decision — must be committed to git BEFORE its result is written up.** Harness code, the row/input
fixture, and the raw output artifact. If it measured something you are going to cite, it is not
scratch, whatever directory it lives in.

This is cheap — one `git add` before one `git commit` you were writing anyway — and it is the
single thing that would have prevented **five separate incidents**, each one a result carried on
something nobody could re-derive:

1. **The stale pins** (2026-08-17) — human verdicts pinned to index *row numbers*. The index moved
   underneath them and the pin kept asserting the old verdict. Closed by re-checking each pin's
   *content* every run, so a pin fails loudly instead of decaying silently.
2. **The drift check's predecessor** (2026-08-17) — v2's fact-index sync verdict came from a manual
   pass that was never re-runnable. v3 then only re-checked the 28 keys v2 had flagged, so any key
   v2 got right *by accident* was never adjudicated by anyone. Building
   `scripts/check_facts_index_sync.py` — which checks all 246 unconditionally, every run — found 20
   more on its first execution.
3. **The interleave premise** (2026-08-22) — the zero-dilution instrument measured one fact's rank
   and was taken to certify the whole injected set. The guarantee was real and it certified the
   wrong quantity; a live answer broke anyway.
4. **The v15/v16 claim** (2026-08-22) — "production has zero compute routing" came from a grep
   against `chike.pipeline_v15.answer`, a code path the config selector no longer chooses. Nobody
   re-derived it before it was written into an ADR and a headline.
5. **SS8's forced-fact table** (2026-08-22) — the worst of the five, and the reason this rule
   exists: `ChikeModel.run_forced_facts` was deployed, used, and deleted **without ever being
   committed**. `git log -S` finds it on no branch. **The artifact does not exist at all**, and its
   own method paragraph says it ran the non-live arm — so an entire section's results, the split,
   the pattern drawn from it, and a downstream yield estimate that was about to justify building
   §2, all rest on an instrument no one can inspect.

**The rule in practice:**
- Commit the harness, fixture and artifact in the same commit as (or a commit before) the write-up.
- A temporary debug method on a deployed file still gets committed before the run; remove it in a
  *follow-up* commit, so the exact instrument is in history at a named SHA. "It's temporary" is the
  reason to commit it, not a reason not to.
- Cite the artifact path in the write-up, so the claim and its evidence are one lookup apart.
- **A result whose harness was never committed is PROVISIONAL, and provisionality is contagious:**
  anything downstream that cites it — including yield estimates, priority orderings and build
  decisions — is provisional too, and must say so. Do not scope work on a provisional number.

### R26 — A CONTROL IS NOT WORKING UNTIL YOU HAVE WATCHED IT BLOCK THE THING IT EXISTS TO BLOCK.

**R20 is about a mechanical pass inserting a check that cannot fail. R26 is the standing question
that follows from it: WHICH OF THE CONTROLS WE ALREADY HAVE HAS NEVER DEMONSTRABLY FIRED?**

**Proven 2026-08-24, on the only automated thing standing between an API key and a public repo.**
The pre-push hook invoked `scripts/scan_for_keys.py` bare. Bare means `git diff --cached`. **At
push time nothing is staged.** Every push in this project's history was scanned by nothing.

**Its test passed the whole time**, asserting that the hook *contains* the string
`scan_for_keys.py` and *branches* on `$SCAN -ne 0`. Both true. **Both are statements about
wiring, and wiring is exactly what an inert control looks like from the outside.**

Three things make it worse than a dead anchor: the exposure is **real, not a measurement**; it was
found **by accident** and nothing here was looking for it; and it shipped **one day earlier inside
the gate built to make discipline mechanical**, in a session about checks that cannot fail.

**THE TEST, and it is R23's applied to controls.** For anything that claims to block — a hook, a
gate, a validator, a classifier, a fidelity rule, a threshold:

1. **Plant the exact thing it exists to catch. It MUST block.**
2. **Give it a clean case. It MUST pass.** Positive-only certifies a control that blocks
   everything; **negative-only is what the secret scan had.**
3. **Assert both in a committed test**, so the demonstration survives the session.

**AND THE VERDICT MUST DISTINGUISH FIVE STATES, because "not firing" has five different causes
and only two are defects:** `FIRES` · `INERT` (cannot block) · `OVERBROAD` (blocks correct input)
· `NOT_WIRED` (fires when called; nothing calls it) · `DISABLED` (off by a recorded decision).

**⛔ THE SECOND INERT CONTROL FOUND BY THAT AUDIT IS THE ONE TO REMEMBER, BECAUSE NO UNIT TEST
COULD EVER HAVE FOUND IT.** `chike/retrieval.py`'s "FAIL-LOUD INDEX CONTRACT (2026-08-06,
pre-launch blocker)" fires on all three limbs. **Production does not call it.**
`modal_app.ChikeModel` loads the index itself and keeps the exact silent-`[]` fallback the
contract was written to remove. **The first inert control was a wiring typo; this one is inert
because the fix was applied to a module production does not use.** So the audit must ask *what
does production actually call*, not *does the guard work* — and must answer it by parsing the
deployed file, not by grepping for a name. (The audit's own first attempt matched
`chike.retrieval` **in two comment lines saying production does not use it**.)

### ⛔⛔ R26's SECOND HALF IS THE MORE VALUABLE ONE: WHEN A CONTROL DOESN'T FIRE, SUSPECT THE SPECIMEN FIRST.

**The first half tells you to test your controls. The second half is what stops that testing from
doing more harm than the gap it was looking for.**

**Six of the first eight adverse verdicts in the audit were BAD SPECIMENS, not defects** — a
Swahili word order that did not match the pattern, a `messages` shape where the corpus uses
`instruction`, an OOC probe containing no listed phrase, a coverage probe aimed at the wrong list,
an assertion form outside a guard's designed scope, and a five-word paraphrase of a committed probe.

**Reported unchecked, that audit would have raised four inert controls and one overbroad guard, all
false — and it would have been WORSE THAN NO AUDIT.** Not because the number was wrong, but because
of what a false INERT causes someone to do next: **it sends them to rewrite a guard that already
works.** A missed defect leaves the system where it was. A fabricated defect gets *acted on* — the
"fix" lands in a working control, the real behaviour changes, and the change is made by someone who
believes they are repairing something. **An audit's false positives are more expensive than its
false negatives, because only the false positives generate edits.**

**So the discipline is asymmetric, and deliberately so:**
- **A control that FIRES may be recorded immediately.** The specimen did its job; nothing follows.
- **A control that does NOT fire may not be recorded until the specimen is eliminated as the
  cause.** Re-read the pattern, the field names, the actual list contents, the committed probe.
  Use the **verbatim** committed probe, never a paraphrase — a five-word paraphrase was enough to
  flip a correct body into a flagged one here.
- **Keep the near-misses that turn out to be real.** Two of the six were not defects but were worth
  recording anyway: a bare *"ni"* — the plainest Swahili assertion form — sits outside
  D-FIDELITY-1; and D-FIDELITY-6's proximity window is sensitive to wording at ±60 characters.

**⚠️ AND WHERE A CONTROL LIVES MATTERS MORE THAN WHETHER IT WORKS.** The two inert controls found
on 2026-08-24 had *nothing wrong with their logic*. `scan_for_keys.py` scans correctly — it was
handed no files. `chike/retrieval.py`'s contract raises correctly — production never imported it.
**Both were perfect and both protected nothing**, so any audit that asks *"does the guard work?"*
finds them clean. **Ask instead: what does the deployed path actually call, and with what
arguments?** Answer it by parsing the deployed file — and by code lines only. **Three separate
checks in this audit matched the COMMENT explaining why a defect was removed**, including one
introduced while fixing the previous two.

### ⛔⛔ R26's CLEAREST INSTANCE: A TEST THAT ASSERTS A *PRECONDITION* INSTEAD OF THE *BEHAVIOUR* SURVIVES A DELIBERATE REVERSAL OF THE BEHAVIOUR WITHOUT EVER GOING RED. (added 2026-10-09)

`test_rate_branch_needs_a_figure_to_engage` guarded `rq_03`/`rq_04` — the two probes holding
eval_111/eval_112 on the fact path. Its entire body was:

```python
assert swn.sole_plausible_amount(_q(pid)) is None     # "the question carries no figure"
```

**That is a property of the QUESTION, not of the branch.** It was true before the statement
route, it is true after it, and it will be true forever — so when the 2026-10-09 change
deliberately reversed the exact behaviour the test is *named* for, **the test stayed green and
said nothing.** The probes' own `expect: "untouched"` field was the only trace, and nothing read
that field at all.

> **This is more instructive than an inert control, because nothing about it looks wrong.** An
> unwired control has a visible gap — nothing calls it. This one runs, asserts something true,
> relates to the right rows, and is *named after the behaviour it does not test*. The name is
> what makes it credible, and the name is the only part that was ever about the branch.

**THE TEST TO APPLY, and it is one question per assertion:** *could this assertion still pass if
the behaviour it guards were inverted?* For a precondition the answer is always yes. Assert the
**outcome** — here: the route fires, the rate is stated, and the incidence clause the old note
said was missing is present — which is strictly stronger than the `expect` field ever was.

**And when a probe's premise is disproved, invert it and keep the history** (R17's corollary):
`expect_history` now records the old expectation, why it was true when written, and the measured
result that disproved it. Never delete — a deleted expectation leaves the next reader unable to
see that the reversal was deliberate.

Standing harness: `eval/controls/audit_control_fires.py` → `eval/results/control_fire_audit.json`.
**Add a row to it whenever a new control is built** — and list what cannot be exercised offline
rather than dropping it, because *a census that quietly omits what it cannot test reports a
cleaner result than it earned.*

**Current state (2026-08-24, after both fixes): `FIRES 19 · DISABLED 1 · NOT_WIRED 1 · OBSERVED 1 ·
NOT_EXERCISABLE 1`. Zero inert.** The `DISABLED` one is the coverage gate (off by decision, 37×
gap); the `NOT_WIRED` one is D-FIDELITY-7 (held by decision); the only unplanted control left is
the WhatsApp webhook token, which needs the live app and its Secret.

**Both inert controls were closed by forcing the failure, not by reading the code:**
- the index contract, live: `rag_fact_count` set to a value the baked index does not have →
  **HTTP 500, refused to serve**; restored → HTTP 200 with the correct answer
  (`eval/results/index_contract_live_verification.json`). Before the fix, the same state returned
  **200 with a fluent factless answer**.
- the R7 launch gate: planted corpora scoring 0% on each limb in turn → **`GATE FAILED`, exit 1 on
  both**, and a passing corpus → `GATE PASSED`, exit 0 (`eval/results/r7_gate_exercised.json`).
  Its empty-corpus path **used to exit 0** — indistinguishable from a pass to any `&&` chain — and
  now exits **2** with *"GATE NOT RUN — this is NOT a pass"*. **Cannot evaluate is not passed.**

### R20 — A MECHANICAL PASS MAY NOT INSERT A CHECK THAT CANNOT FAIL. The vacuous fix is worse than the gap.

**The gap is visible in a census; the vacuous check that replaces it is not.** That asymmetry is the
whole rule. A scripted pass that closes twenty-five sites by inserting an assertion at each one has
not made the suite stronger if some of those assertions can never fail — it has made the *census*
report zero remaining work while the protection is still absent, and nothing downstream will ever
say otherwise.

**This is the dead-anchor lesson arriving from the direction of the fix rather than the audit.**
Dead anchors were three regen guards that matched zero facts, each concealed by a sibling that
always passed — found by auditing. R20 is the same defect *manufactured on purpose*, at speed, by a
tool whose output looks like progress.

**Proven on 2026-08-22, closing the 25-site non-empty census. Three of the twenty-five insertions
were wrong, in three distinct ways:**

| inserted | why it cannot fail | what it should have been |
|---|---|---|
| `assert f` on an open file handle | a file object is **always** truthy — this asserts that `open()` returned an object | assert on the *parsed rows*, not the handle |
| `assert bad_patterns` on a module-level literal list | a literal written three lines above cannot be empty at runtime | nothing — the site needs no assertion, and saying so is the correct outcome |
| `assert needles` inside a per-part loop | **not vacuous — actively wrong.** It broke 11 passing probes | nothing: an empty expectation list means *"this part is unconstrained"* |

**The third is the one to remember, because it is the judgement a script structurally cannot make:
EMPTY BY DESIGN IS NOT EMPTY BY ACCIDENT.** A collection that is empty because the case is
deliberately unconstrained must not be asserted non-empty; a collection that is empty because a
loader silently returned nothing must be. The two are byte-identical at the AST level.

**The rule in practice:**
- **Every site closed by a mechanical pass gets read individually before the commit.** If you cannot
  state, in one sentence, the failure the assertion would catch, do not insert it.
- **"No assertion needed here" is a valid, recordable outcome.** Record it *at the site*, with the
  reason, so the census does not re-raise it and the next reader does not re-insert it. Five of the
  twenty-five closed this way.
- **Prefer one assertion at a shared loader over N at the call sites** — it protects every caller
  and there is one place to get it right. Eight of the twenty-five closed this way.
- **Watch the census fail before you trust it.** The scanner in this same pass had the exact defect
  it hunts: it matched only `id='NAME'`, so attribute assertions (`assert ws.BY_ROW`) were invisible
  and it kept reporting sites already closed. **A worklist that cannot see its own fixes is the
  defect class it exists to find.**

**R20's arrival points, updated 2026-10-06 — SIX, not one.** The vacuous-check family does not
only arrive as a bad `assert` inserted by a mechanical pass. It has now been found arriving through
five independent mechanisms, each requiring a different eye to catch:

| arrival point | example | how it was found |
|---|---|---|
| **a bad assertion in code** (R20's founding case) | `assert f` on an open file handle — always truthy | reading each of 25 mechanically-inserted sites by hand |
| **a test that instructs maintainers not to fix a real defect** (R17) | `test_paraphrased_ooc_controls_*` asserted a known leak should PASS the gate | live data disproving the test's own assumption |
| **a control nothing calls, or that fires on everything, or on nothing** (R26) | `scan_for_keys.py` invoked bare in the pre-push hook — nothing was ever staged at push time, so it scanned zero files on every push in the project's history | planting the exact thing a control claims to catch and watching it fail to fire |
| **a fixture whose composition cannot exercise the category it claims to watch** (NEW, 2026-09-05) | `eval/grounding/measure_fact_reach.py`'s `BOUNDARY` category (rank 4–16): the 34 real regression probes it reused from `kaggle/regenerate_rag_e5.py` are ALL either solidly `IN_TOP3` or a known `ABSENT` gap — **zero of them land in `BOUNDARY`**, so the category existed in the code, ran on every invocation, and could never once report anything, clean by construction rather than by health | noticed while building the measure, before it shipped — closed by adding 2 more probes (`nat_28`/`nat_44`, sourced from an already-committed fixture, needle-uniqueness-checked) specifically chosen to populate the empty category, not by asserting harder |

| **a check whose POPULATION is defined by a string match, so editing prose silently removes a row from it** (NEW, 2026-10-05) | `tests/test_locked_facts_finance_act_freshness.py` builds its parametrize list from every fact whose JSON object *contains the string* `"finance act"`. Correcting `paye_p9_deadline`'s citation rewrote its prose, deleted that phrase, and **removed the fact from Finance-Act freshness coverage.** The check still ran, still passed, and simply no longer covered it | **a test-count diff.** The suite went **1590 → 1589 with nothing red.** No failure, no warning — a parametrized case just stopped existing. Found by diffing `--collect-only` node ids before and after the edit |

| **a detector whose signal depends on the DEFECT'S AUTHOR having anticipated the exact wording of the thing it must catch** (NEW, 2026-10-06) | `scripts/check_correction_sync.py` exists for one shape: a fact corrected in `locked_facts.json` whose RAG-embedded text keeps serving the superseded value. Its strong signal is *does the fact's own `wrong_patterns` match its index row?* `nssf_payment_deadline` was corrected on 2026-09-02 to s.14(1)'s *"within one month after the end of the month"*; **index row 63 kept serving `"NSSF inalipwa ifikapo tarehe 10"`** — the 10th — and **every regen in between reported `correction_sync=CLEAN`**. The patterns require the literal `au` plus `mwishoni/mwisho wa mwezi`, i.e. the *ambiguous* "10th OR end of month" conflation; the row asserted a bare 10th. Nothing matched | **a live wrong answer, five weeks later.** Reproduced afterwards by reconstructing all four inputs at one SHA and running the real gate: `eval/controls/diagnose_correction_sync_miss_row63.py` |

> **🔍 WHY THAT SIXTH ONE IS DIFFERENT, AND WHAT TO ASK OF THE NEXT DETECTOR.** The other five
> fail because of how the *check* was written. This one fails because of **where its signal comes
> from**: `wrong_patterns` are authored to catch a wrong claim **in generated text** — a model
> reply, a training pair — and the gate reuses them against **index text**. Two populations,
> written by different hands for different purposes, and *nothing requires the wordings to
> overlap*. The gate's own docstring says what the patterns were for; nobody asked whether that
> was the same thing it was now testing.
>
> **It is still open, and the second instance is live.** `efd_threshold_tzs_11m` was corrected on
> 2026-08-29 (the TZS 11M "EFD threshold" is a fabrication; s.44(1) makes EFD the default for
> everyone). **Index row 57 reads `"Kizingiti cha kuanza kutumia mashine ya EFD: mauzo ya TZS
> 11,000,000 ... kwa mwaka"`** — asserting the exact figure its own fact rejects — because 25
> characters of ordinary Swahili (*"kuanza kutumia mashine ya"*) sit between `kizingiti cha` and
> `efd` and the pattern's window cannot span them. **It also contradicts a sibling live row**
> (`efd_not_every_business`, which correctly says EFD applies regardless of turnover): two live
> rows, opposite answers to the same question. And this is the **same failure the checker's own
> docstring already records as a KNOWN LIMITATION on that sibling** — recorded, widened for one
> fact, never asked of any other.
>
> **Coverage, measured (`eval/controls/measure_correction_sync_adjacency_hole.py`): of 249 locked
> facts, 55 carry a `correction_note`, and only FIVE are figure-testable at all** — 47 corrections
> are qualitative and carry no figure, 3 are unresolved. The one axis that works found 1 genuine
> live defect in those 5. **Do not promote the figure test to blocking as it stands:** its second
> flag was a false positive (`vat_threshold_200m`'s row states TZS 100,000,000 correctly as the
> **6-month** threshold while its `wrong_pattern` targets 100,000,000 *"kwa mwaka"* — same number,
> two periods, one right), and a figure-only test is **context-blind by construction**, not by
> being too narrow.
>
> **The question to ask of any new detector: whose words is it matching, and were they written
> for the population you are now pointing it at?**
>
> **⚠️ AND IT ARRIVES WITHIN A SINGLE FILE, BETWEEN TWO SIBLING CHECKS WRITTEN AN HOUR APART —
> which is the cheapest instance to catch and the easiest to wave through** (2026-10-10, the
> renderer-split contracts). `_DEDUCTION_POLARITY` answers *"does this text state the deduction
> polarity at all"* for the INCIDENCE contract, and I reused it in the PARTY contract to answer
> *"does this text deny that an employee share exists"*. Different questions: `haikatwi`
> satisfies the first, so an employer-only levy's employee answer could have passed on an
> incidence clause (*"SDL … haikatwi kwenye mshahara"*) **without ever saying there is no
> employee share** — which is the whole claim that contract exists to guarantee. Split into
> `_NO_EMPLOYEE_SHARE` (`halipi|hakuna sehemu`). *Two sibling checks in one module are exactly
> as prone to this as two populations in different repos, and the shared pattern makes it look
> like good hygiene rather than a conflation.*
>
> **⛔ AND WHEN YOU ADD A MENTION-VS-ASSERTION FILTER TO ONE, NOTE WHICH WAY IT FAILS — IT IS
> NOT THE WAY FILTERS NORMALLY FAIL.** A sweep for a wrong value matches the documentation of
> its own correction: after the four stale NSSF-fine rows were quarantined, the sweep came back
> with **six new hits, every one a file written to FIX the defect**. The remedy is to score a
> superseded value *named in order to reject it* as a MENTION rather than an ASSERTION — three
> live index rows (57, 63, 159) deliberately carry their old value under a negation, so a
> presence check would fail the very rows it protects.
>
> **🔴 AND THAT SENTENCE WAS WRITTEN DOWN, READ, AND THEN VIOLATED AT THREE SITES IN ONE FILE THE
> NEXT DAY (2026-10-09) — INCLUDING IN A PRE-FLIGHT GATE, WHICH IS THE EXPENSIVE PLACE.** The
> 2026-10-09 gate package checked index row 57 with a bare `'11,000,000' not in row`. Row 57 is
> the CORRECTED row and it denies the fabrication **by naming it**: *"EFD haina kizingiti cha
> mauzo kwa mwaka. SI TZS 200,000,000 … **Na SI TZS 11,000,000**."* Containment is therefore true
> of exactly the row that closes the defect.
>
> | site | what it would have done | how loud |
> |---|---|---|
> | the offline test | failed | **LOUD** — cost nothing, and is the only reason the other two were found |
> | the package's **FATAL pre-flight gate** | **aborted the run AFTER the HuggingFace download, on a correct index** — the GPU hour the package exists to protect | silent until the run |
> | the `eval_347` verdict line, run on the **MODEL's reply** | printed a reply *denying* the fabrication as **"THE FINDING OF THE RUN"** | silent, and quotable |
>
> **SO MENTION-VS-ASSERTION IS NOT A PROPERTY OF SWEEPS. It is a property of ANY check pointed at
> corrected text** — a sweep, a test, a pre-flight gate, a verdict line, a live-verify probe.
> Wherever a correction states the old value in order to reject it, a presence check inverts:
> *the better the correction, the more certainly it fails.* And the three sites are not equal —
> **rank them by when they run**, because a gate that fires after the money is spent is worth
> more care than a test that fires in 0.3s.
>
> **The remedy is the one already written here, applied one level wider: never re-implement the
> polarity rule.** All three sites now import `_asserted_spans` from
> `sweep_superseded_values_in_built_index.py` — the hardened one, with its nine planted specimens
> run *before* it judges anything. A second copy of a cue list is R39's defect (a cue in two rules
> must be removed from two rules), and three copies of a *presence* check is the same defect with
> no rule at all.
>
> **Two of my own specimens were bad, and the planted limbs caught both (R26's second half):** the
> positive limb asserted `hakuna kizingiti` where the live row says **`haina`** — fatal
> post-download in the package — and the source-level check matched **the comment explaining why
> containment was wrong**, which is R26's recorded *"matched the COMMENT explaining why a defect
> was removed"*, arriving while fixing a presence check with a presence check. **Grep code lines,
> never the prose that documents the fix.**
>
> **And prefer RUNNING the probe to GREPPING for it.** The probe list and its loop were lifted to
> module level (`INDEX_CONTENT_PROBES` / `index_content_probes()`) so the offline test could
> **call** them against the real committed index instead of asserting that the source contains the
> string `must_not_assert` — a string check passes on a probe that is mis-keyed, mis-scoped or
> aimed at the wrong row (R20).
>
> **The hazard is that a LOOSE mention rule does not add noise — IT DELETES FINDINGS.** The
> first draft used a bare `si\s`, which matches inside the ordinary Swahili word `kiasi `
> (*"kiasi kisicholipwa"*), and that reclassified **the one real false positive** as a mere
> mention, silently removing it from the adjudicated set. Every alternative in the rule is now
> word-bounded.
>
> That is the opposite of how one expects a filter to fail. A loose filter is supposed to let
> junk *through*, where it is visible and annoying; this one quietly **shrank the population
> under adjudication**, and a shorter list of findings is indistinguishable from progress. So:
> **word-bound every alternative, and after adding a mention rule, re-check that the findings
> you already knew about are still in the list.**
>
> The second reason this matters is cumulative: left unhandled, each remediation pass makes the
> next sweep noisier, so **the instrument degrades in proportion to how thoroughly the defect
> was documented** — and the pressure that creates is to document less. Closed two ways here:
> the polarity rule, and naming the swept population *file by file* rather than by directory,
> since a measurement script is not a route to a user and does not belong in the population at
> all.

> **🔍 THE TECHNIQUE, worth using whenever an edit touches data that drives a parametrize list:
> `pytest -q --collect-only`, diff the node ids before and after, and treat a SHRINKING count as a
> finding.** A dropped test case is invisible to every signal the suite emits: green is green
> whether a check ran or vanished. The only trace is a number nobody watches, and "1590 → 1589"
> does not look like a defect — which is exactly why this arrival point survives the other four
> defences. **Close it by doing the check the test existed to enforce, not by re-inserting the
> magic string** — the string was never the point, and restoring it without redoing the check
> would re-add the row to a population while leaving the question unanswered.

**The common thread across all six:** each one *looks* like a working check from the outside —
it runs, it doesn't error, it reports a clean result — and the only way any of them was caught was
someone asking not "does this run" but **"what would have to be true for this to ever report
something other than clean?"** For a bad assert, the answer is "nothing, it's tautological." For an
unwired control, "nothing calls it." For a mis-scoped test, "the assumption it encodes is false."
For a mis-composed fixture, "no member of this population falls in that bucket." For a check whose
population is a string match, "the magic string is still in the prose." For a borrowed detector,
**"the author of the defect would have had to anticipate the exact wording of a different
population's text."** Same question, six different places it can hide the same answer.

### R25 — A CONTENT REWRITE IN THE CLEANUP LAYER NEEDS ITS JUSTIFICATION IN WRITING, AT THE SITE.

**Two questions, answered in a comment beside the rule, before it is added:**

1. **What corpus defect does this repair?** Name it and count it. If nothing in the corpus produces
   the thing being repaired, the rule is repairing a decoding artefact — say so — or it is
   repairing nothing.
2. **What CORRECT output could this damage?** Write the sentence the rule would corrupt, or state
   that none exists and why.

**Neither of the only two content rewrites in this repo had that recorded, and both turned out to
be doing something nobody had stated:**

| rewrite | question 1 | question 2 |
|---|---|---|
| `nssf.or.tz` → `nssf.go.tz` | **1,374 corpus occurrences** of a DNS-failing domain — a real defect, and nobody knew the number until it was asked | nothing; there is no context where `nssf.or.tz` is correct |
| `.go.ke` → `.go.tz` | **none** | **21 rows** — every one a CORRECT out-of-scope refusal naming Kenya's regulator. It turned `kra.go.ke` into `kra.go.tz`, **a domain that does not exist**. Deleted 2026-08-24 |

**The two failure modes are opposite and both were present**, one in each rule. That is the whole
argument for asking both questions rather than one.

**And the deeper hazard, which is why this is a rule and not a checklist item:**

> **A repair makes a symptom disappear without touching its cause, and a defect with no symptom is
> never looked for.** `nssf.or.tz` was flagged in this file, emitted by the model, and silently
> corrected on every reply for the entire life of the corpus. It surfaced only because a diagnostic
> used `generate_raw`, which bypasses cleaning **by design** — that is, by accident.

**So: prefer fixing the cause. A rewrite is CONTAINMENT and must be labelled as one**, with the
upstream defect tracked separately, or it will be mistaken for a fix by the next reader — including
by whoever wrote it.

### R24 — A SPECIMEN HARNESS MUST PROVE ITS BASELINE REPRODUCES THE RECORDED LIVE REPLY, BEFORE VARYING ANYTHING.

**A standing precondition, not a lesson.** Any harness that reconstructs a production path in order
to vary one thing — forced facts, swapped contexts, altered prompts, patched cue lists — must FIRST
show that its unvaried arm reproduces the **recorded live reply for that row**, and it must assert
it, not eyeball it. **If the baseline arm does not match, every conclusion drawn from the arms
around it is about a system we do not ship.**

**Matching the OUTPUT is not enough. The INPUT must match too.** 2026-08-23: specimen A's baseline
was built from three hand-picked facts and labelled *"reproduces production top-3"*. It produced the
same string as the live reply, which is why it looked right. `chike.retrieval.retrieve()` returns
**four** rows for that question, and with the real context the model answers **correctly** —
greedy decoding, so not sampling noise. **Two paths agreeing on an output is not evidence they are
the same path**, and the entire D1 verdict had to be marked provisional.

**This is the FOURTH instance of an arm agreeing with production for the wrong reason** — after the
stale pins, the v15/v16 grep, and the interleave premise. The check that catches all four is the
same one and it costs one assertion.

**In practice:**
- **Assert it in code.** `assert reconstructed_baseline.strip() == recorded_live_reply.strip()`, and
  fail the run rather than reporting from it. A printed comparison nobody reads is not a check.
- **Build the context with the PRODUCTION call**, never by hand. `retrieve(q)` — not a hand-picked
  list of what you believe it returns. If you must hand-pick, diff it against the production call
  and assert equality.
- **Record the live reply's provenance** — which artifact, which run, which SHA — in the harness, so
  the baseline is checkable against something specific rather than against memory.
- **When the baseline does NOT reproduce, that is a finding in itself** and often a bigger one than
  the experiment: it means production does something you did not model.
- **NAME THE HOST THE BASELINE CAME FROM, and never compare replies across two of them** — see
  below, which is the fifth instance and the one that changes a standing procedure.

### ⛔⛔ R24b — A REPLY COMPARISON ACROSS TWO HOSTS MEASURES THE HOSTS. SETTLE A *ROUTE* QUESTION ON *PROMPTS*. (added 2026-10-09, measured 2026-10-10)

**The gate does not generate production's replies.** `kaggle/eval_gate_production_*.py` builds its
own `_Backend` and `Orchestrator` on the Kaggle GPU — its own source calls it *"the Kaggle twin of
modal_app.ChikeModel._generate"* — while production serves a separately deployed image. So
`gate_production_*.json`'s `generated` field is a **Kaggle** reply, and diffing it against a
production reply conflates at least three things: the change under test, every other code change
between the two trees, and the host.

**MEASURED, and the drift is real.** `eval/controls/measure_host_determinism_2026_10_10.py`:
production is **self-deterministic** (one distinct reply over three calls on every probe) and it
**no longer reproduces the gate harness's bytes** on unchanged-route rows. The clean specimen is
`eval_162` — a GN487A question, unchanged route, prompt proven byte-identical across both trees,
and a subject index row 9 cannot touch — differing by **one space** (`ni'mgeni'` → `ni 'mgeni'`).
Self-determinism plus a stable difference means the cause is **SYSTEMATIC** (image, library
versions, GPU model, quantisation kernels), not sampling noise.

> **⛔ CONSEQUENCE FOR A STANDING PROCEDURE: THE 2026-08-10 BYTE-FOR-BYTE CROSS-HOST CANARY IS NO
> LONGER VALID.** It worked then — two canaries came back *"byte-identical to v15"*. It will now
> produce **false FAILs on correct deploys**, which is the stale-pin shape, and that session
> already shows the cost: a canary "failed" against a malformed expectation and the deviation had
> to be chased before the deploy could be trusted. **Within-host** comparisons are unaffected.

**SO ASK THE QUESTION AT THE LAYER WHERE IT IS EXACT.** A routing claim — *"a row whose route did
not change cannot have changed its answer"* — is a claim about **code**, not about replies: if
`detect_intent` is unchanged the orchestrator hands the model the same prompt, and the same
weights on the same prompt give the same reply. So compare the **PROMPTS** across the two trees,
with a capturing backend and **retrieval held fixed by construction** so the index cannot perturb
it. `eval/controls/premise_prompt_identity_2026_10_09.py` does this in a throwaway `git worktree`
and a separate process (never a module reload — half-swapped imports are how an arm agrees with
the wrong thing). It settled 15 rows as byte-identical in seconds, offline, for free — after the
reply diff had reported `PREMISE FALSIFIED` and nearly bought a 100-minute GPU run on the strength
of a one-space difference.

**In practice:**
- **A harness that compares against a recorded reply records WHICH HOST produced it.** If that is
  not the host under test, the comparison is a lower bound on similarity and nothing more.
- **Prefer the exact layer.** Prompts for routing, engine strings for renderers, retrieval ranks
  for index work. Reply text is the layer of last resort and the only one that needs a GPU.
- **A control whose own subject moved is not a control.** My drift probe included `eval_111`
  because *"the engine answers it deterministically"* — true of the row NOW, while the baseline
  answered it on the fact path. It is kept in the set, reported, and **excluded from the
  conclusion**, as the worked example.

### R23 — A CONTROL MUST USE A VALUE THE SYSTEM WOULD NOT PRODUCE BY DEFAULT, or its pass proves nothing.

**Third member of the same family as R20's vacuous asserts and the dead anchors — this time in a
VALIDITY CHECK, which is the one place it is least likely to be noticed**, because a control that
passes is read as licence to trust everything downstream of it.

**Proven 2026-08-23.** The prompt/generation/adapter separation carried a control arm: feed the
model *only* the competing fact (NSSF employer share, 10%) and confirm its figure comes back,
proving the model reads its context. **It came back. The control passed.** It was worthless:

| arm | context given | reply |
|---|---|---|
| A1 | only the CORRECT fact (20%) | *"asilimia 10"* |
| **A2 — the control** | only the COMPETITOR (10%) | *"asilimia 10"* ✅ "passed" |
| A3 | both, order reversed | *"asilimia 10"* |

**The model returned 10% regardless of what it was given.** The control passed because the value it
was checking for happened to be the model's default — so its pass is **indistinguishable from the
total context-blindness it existed to rule out.**

**The rule:** a control's expected value must be one the system would **not** produce on its own.
- Prefer a **fabricated but plausible** value — a rate, threshold or date that appears nowhere in
  the corpus and nowhere in plausible weights. Reproducing *that* is unambiguous evidence.
- If the control value must be real, **first establish the default** by running the same question
  with no context, and reject any control whose expected value equals it.
- **State what a FAILED control would have looked like** when you write it. If you cannot describe
  a failure distinguishable from the pass, it is not a control.

**And the meta-rule, which is why this is worth a rule and not a note:** the failure was invisible
until the *other* arms were read side by side. **Always read a control against its siblings, never
on its own** — a control interpreted in isolation can only ever confirm itself.

### R21 — A SWEEP OVER OUR OWN CORPORA IS A LOWER BOUND. It has never measured paraphrase space.

**Every gate corpus in this repo was authored from the same source families as the facts, so it
shares their vocabulary by construction.** A lexical mechanism swept over those corpora is
therefore being tested against text it is already aligned with. The sweep tells you the change
does not break what you have. **It tells you nothing about what a stranger will type.**

**Measured 2026-08-23, and the size of the gap is the reason this is a rule:**

| corpus | false-refusal cost of the SAME cue list |
|---|---|
| 411 answerable gate-corpus questions | 8 — **1.9%** |
| 21 held-out questions, authored fresh, about topics the corpus **does** hold | **15 — 71%** |

**A ~37× gap on one mechanism.** The 1.9% was not a measurement of safety; it was a measurement
of how well a cue list matches text derived from the same source it was derived from.

**This reframes prior confidence across the whole workstream.** Every "clean sweep" recorded in
this file — OOC phrases, router cue lists, levy cues, refusal phrases — was measured the same way.
None of them are wrong, and none of them should be reopened on suspicion. But each one is a
**LOWER BOUND on cost and an UPPER BOUND on confidence**, and none has been tested against
paraphrase.

**In practice:**
- **State the bound.** Write *"0 of 475 corpus rows moved"* — never *"the change is safe"*.
- **R17 step 2 is the partial remedy and it is not sufficient.** Authored adversarial probes find
  what the corpus never exercises; they are still authored by the person who wrote the mechanism.
- **For anything whose failure mode is REFUSING A REAL USER, a held-out set is the entry price.**
  Author it, freeze it in git, then build. The order is the whole point.
- **A held-out set is burned once its results are read**, not once it is used. Reading the failures
  is what makes any subsequent cue a fit. A second iteration needs a new set.
- **The asymmetry that decides when this matters:** a mechanism that can only fail by letting
  something through is cheap to iterate on. A mechanism that can fail by BLOCKING something is
  not, because the cost lands on a real user and is invisible to us.

### R33 — A VARIANT SET VALIDATED AGAINST VARIANTS OF ITS OWN DESIGN MEASURES THE GENERATOR, NOT THE PHENOMENON.

**R21 says a sweep over our own corpora is a lower bound. R33 is the same defect one level up, in
the FIXTURE rather than the corpus, and it is the form that survives every R21 precaution** —
because a set of adversarial probes authored by the person who wrote the mechanism is still a
closed loop, however adversarial each probe is.

**Two grounded instances, both of which reported CLEAN while the gap was open:**

1. **The digraph test.** `tests/test_orthographic_variants.py` enforces that every `dh→z` / `th→s`
   / `gh→g` phrase has its variant — 11 word pairs — and it is **green, 8/8 passing.** Measured
   2026-09-24: **20 of 20** orthographic OOC probes across **metathesis, vowel change, dropped
   aspiration and elision** leak past the classifier. The test is green *because it is scoped to
   the axis its own generator produced*, and its name says so:
   `test_every_swahili_digraph_phrase_has_its_variant`. **It validates digraph variants against
   digraph variants and cannot fail on anything else.**
2. **The coverage gate** (R21): **1.9%** false refusals on 411 corpus questions, **71%** on 21
   held-out ones. A **~37× gap** on the same cue list.

**AND THE MEASUREMENT THAT SHOWS WHY NEITHER FIX IS A FIX** (2026-09-24,
`eval/refusal_gate/measure_vocab_substitution_arm.py` →
`eval/results/vocab_substitution_arm_2026_09_24.json`): 22 OOC questions asked with **ordinary
vocabulary instead of the term the cue list holds** — no misspellings anywhere — leak **22/22**.

> **Orthographic arm 20/20. Vocabulary arm 22/22. 42 of 42 probes across two unrelated variation
> types. The cue list does not generalise beyond the exact strings it holds, along ANY axis.**

**The scoping consequence, which is the point of the rule:** closing one axis closes that axis.
Neither axis is finite, so **an OOC list grown one phrase at a time — driven by whichever leak was
found last — is the failure-driven approach R21 warns is expensive precisely in the blocking
direction.** 42/42 is evidence about the **mechanism**, not a worklist of phrases to add.

**In practice:**
- **Before trusting a variant/probe set, name the axis its author had in mind, then ask what OTHER
  axis exists.** If you cannot name one, you have not looked; there were four here and the suite
  modelled one.
- **A leak-rate result is a COVERAGE result, never a REALISM result.** Which variation real users
  actually produce is a traffic-frequency claim and **no offline sweep can establish it** — it
  needs transcripts. Do not let 22/22 become "this is how users type".
- **State who authored the probes.** A set written to avoid the current cues will avoid them; the
  finding is that *plausible natural phrasings* avoid them, and the honest caveat is that whether
  these are the phrasings users produce is a separate, unanswered question.

### R22 — MEASURE A REMEDY ON THE POPULATION THAT NEEDS IT, NOT THE ONE THAT IS CHEAPEST TO SAMPLE.

**Distinct from R21 and it will recur.** R21 is about *vocabulary*: our corpora are aligned with our
facts, so a lexical mechanism is tested against text it already matches. **R22 is about
OUTCOME-CONDITIONED SAMPLING**: measuring a remedial mechanism on rows where the outcome was
already good, and reporting the result as if it described the rows that need remedy.

**THIS RULE IS NOW PREDICTIVE, NOT DESCRIPTIVE.** Three independent workstreams, three days, three
mechanisms with nothing in common — a fact-use statistic, a lexical refusal gate, and a retrieval
configuration. **Every one was measured on a population where the mechanism already worked, and
every one reversed when measured where the harm was.** At three, this stops being a list of
mistakes and becomes something to check for *before* a number is cited.

| mechanism | measured on | said | measured on the population that needs it | said |
|---|---|---|---|---|
| **fact use / "discard rate"** | 13 rows from the natural 48 — a set the model was **mostly RIGHT on** | fact at rank 1 → correct ~**12 of 13**, "~1 in 13 discard" | rows the model answers **WRONG** with the fact in reach | **0 of 2** |
| **coverage gate** | 411 gate-corpus questions | **1.9%** false refusals | 21 held-out questions | **71%** |
| **the retriever choice** | the natural 48 — where the model is mostly right | *"no two-arm benefit"*, **1 reply in 22 moves** | the veto-diverted rows, where production is **wrong** | **12 of 16 replies move**, 2 wrong→right |

**⛔ THE PROCEDURAL CONSEQUENCE — this is the part that has teeth.**

> **Any measurement offered in support of a decision must NAME THE POPULATION IT WAS TAKEN ON, and
> state WHY THAT POPULATION IS WHERE THE DECISION APPLIES.** Both halves, in the artifact and in the
> write-up. A measurement that cannot answer the second half is not evidence for the decision it is
> being cited for — whatever it measured, and however correctly it measured it.

Put the population in the instrument, not only in the prose: `eval/routing/ab_retriever_full.py`
carries a `why_each_population` block that ships inside its own artifact, so the caveat cannot be
separated from the number by being quoted.

**THE THIRD INSTANCE IS WORSE THAN THE OTHER TWO, AND THE DIFFERENCE IS THE WHOLE LESSON.** The
discard rate and the coverage gate were *unrepresentative samples* — a familiar error with a
familiar smell. **The 2026-08-17 retriever decision was made on a CORRECT measurement and was still
wrong.** Four measurements, all sound, all reproducing exactly when re-run seven days later. The
question asked was *"does the two-arm retriever help?"* The question answered was *"does it help on
rows we already answer correctly?"* — and the honest answer to that is **no**.

> **A right answer to the wrong question is far harder to catch than an error**, because every
> check you would run against it passes. Re-deriving it reproduces it. Auditing the harness
> vindicates it. Its age makes it look settled rather than untested. Nothing inside the
> measurement is wrong, so nothing inside the measurement can flag it — **only re-asking it on a
> different population can**, and that is a step no verification pass will ever prompt you to take.

**In practice:**
- **Name the population a mechanism is FOR, before measuring it.** A fix for wrong answers is
  measured on wrong answers. A fix for refusals is measured on questions that must not be refused.
- **A measurement drawn from a corpus you already score well on is a BASE-RATE measurement.** Report
  it as such, and never as the mechanism's effect.
- **When a number is favourable, ask what population it came from before citing it.** All three
  instances above were caught only because someone re-asked the question on the hard half.
- **Attach the population to the number, permanently.** Not *"~1 in 13"* but *"~1 in 13 on rows the
  model answers correctly"*. A bare figure travels; its caveat does not, unless it is inside it.
- **A settled decision's age is not evidence.** When a decision is re-opened, re-run the rows it
  actually cites rather than re-reading its summary — the prior evidence is a population too, and
  it is the one population nobody thinks to test.

---

### 🔍 R34 — A DEFECT INFERRED FROM METADATA IS NOT A DEFECT. READ THE ARTIFACT BEFORE REPORTING WHAT IT SAYS.

**Five instances in one week, all mine, all the same shape: a verdict reached from a filename, a
field, an edition, or a pattern — without opening the thing itself.** Recorded as a rule because
the founder's parallel failure mode (escalating specifics reconstructed from memory rather than
re-derived, nine of nine failing verification) got a standing process note, and this is the same
error arriving from the other side. Same fix, too.

| inferred from | the "defect" | what the artifact said |
|---|---|---|
| a **filename**, grepped out of recorded paths | Cap.438 unverifiable; "the regulator serves its own Act at a superseded edition" | tra.go.tz hosts **both** editions and the project already cited the current one — `paye_penalty_rate` had quoted `s.89(2)` from `Tax_Administration_Act.pdf` since 2026-09-02. **I picked the stale URL without checking which fact cited which** |
| an **edition difference** | two EFD facts cite a renumbered `s.36` | all four EFD facts already name the renumbering explicitly: *"s.36(1) (renumbered s.44(1) in R.E.2023, Finance Act 2023 s.54)"*. Nothing to fix |
| a **`subdomain` field** | 4 minimum-wage pairs repointable to the WCF page | they matched on the single generic word **`mwajiri`** (employer). 4 of 35 = **11%**, caught only by report-before-write |
| a **bare substring** | the shipped index still carried the reversed `Part XIII` | row 102's *"Part XIII is 'General Provisions as to Registration'"* is the **correct disambiguation clause**. The regen's own proximity-bounded sweep was clean |
| an **English-only pattern** | production doesn't cite Part XII | the live reply says *"Companies Act **SEHEMU XII**"* — correct, and the form BRELA's own page uses. **This one repeats the exact defect `act_section_12`'s own `_pattern_note` records from 2026-09-23**, written by the same person who wrote that note |

**Why metadata is so persuasive, and why that is the trap:** a filename, an edition year, a
subdomain and a field name all *look* like facts about content, and they are cheap to read. The
content is one `open()` away and nobody checks, because the metadata already produced a
confident answer. Every one of the five above was a **confident** wrong verdict.

**And the asymmetry is R26's:** four of the five would have generated an edit — a "fix" applied
to something already correct. A missed defect leaves the system where it was; a fabricated one
sends someone to repair a working part.

**In practice:**
- **Before reporting that an artifact is wrong, open it and quote the line that makes it wrong.**
  If the write-up cannot quote it, the verdict is an inference, not a finding.
- **A grep over recorded paths tells you what strings exist, never which one is authoritative.**
  Resolve *which fact cites which* before judging either.
- **Match in the language the text is served in.** This project's corpus is Swahili-first; an
  English-only pattern reports `False` on correct content, and has now done so twice.
- **The committed gate is the authority, not an ad-hoc check written at report time.** When the
  two disagree, suspect the ad-hoc one — it was written in a hurry, by someone with a hypothesis.

### R27 — CORRECTING A FACT AMENDS ITS FIELDS. IT DOES NOT REPLACE THE OBJECT.

**Proven 2026-08-31, Tier 2 fix phase.** `minimum_turnover_tax` needed its scope narrowed (it was
framed as a general turnover tax; the provision it cites is the Alternative Minimum Tax on
chronically loss-making corporations specifically). The correction was written as a full-object
replacement in `locked_facts.json` — new `fact`, `correct_value`, `wrong_patterns`, `primary_source`,
all assigned at once. That silently dropped the fact's existing `wrong_patterns` (a regex family
with `ilikuwa`/`was` lookbehind escapes) and its `_narrowing_note`, both there for a specific,
already-tested reason: a 2026-08-25 narrowing pass, and two committed probes
(`eval/fidelity/local_levy_probes.jsonl` `llp_09`/`llp_10`) built specifically to hold the line on
it. `tests/test_local_levy_guard.py` caught the drop on the very next full test run — not because
anyone reviewed the diff for it, but because the probes happened to exist.

**The general form:** a locked fact accumulates fields for reasons that have nothing to do with
whatever specific defect is being fixed today — a prior narrowing, a prior regression fix, a prior
false-positive guard. A correction that touches only the fields relevant to TODAY's defect is safe.
A correction that reconstructs the whole object from scratch — even when every field it sets is
individually correct — throws away every field it doesn't set, and nothing announces the loss
unless a test happens to cover the exact thing dropped. **Two of 253 facts (`minimum_turnover_tax`
and one other narrowed fact) currently have that kind of test coverage. Most facts have none** — a
silent drop on an uncovered fact would have shipped clean.

**In practice: any correction to `locked_facts.json` amends the specific fields the defect
requires (`fact`, `correct_value`, the specific `wrong_patterns` entries, `primary_source`,
`verified_by`, `correction_note`) and leaves every other field — especially `wrong_patterns` entries
unrelated to today's defect, `_narrowing_note`, and any other underscore-prefixed provenance field
— untouched. Read the full existing object before writing the correction, and diff mentally against
it, rather than composing a clean replacement from the verification findings alone.**

---

### R28 — A CORRECTION CANDIDATE CAN BE THE WRONG PARTY. VERIFY AGAINST PRIMARY SOURCE BEFORE EDITING, NOT AFTER.

> **ADDENDUM 2026-12-08:** the EFD 11,000,000 reading of 2026-08-29 is itself the superseded one (see the decision block at the top of Section 11 and `docs/decisions/2026-12-08_efd_threshold_administrative.md`): a correction that was right about the instruments and wrong about the conclusion, found by reading TRA's own pages. R28 cuts both ways.

**Proven 2026-09-01, Tier 3 fix phase — the exception that proves every other case in this file.**
Every other correction across Tier 1/2/3 moved in one direction: a locked fact was found wrong
against primary text and fixed. `business_name_maintenance_fee` did not. A research agent, working
from secondary sources, reported the locked fact's `5,000 TZS` was mislabeled — that it was really
the application fee, and the true maintenance fee was `1,000 TZS`. Per standing instruction, this
was NOT edited on that claim alone; BRELA's own dedicated fee page
(`brela.go.tz/pages/tozo-za-majina-ya-biashara`) was fetched directly first. It states application
fee `15,000 TZS`, annual maintenance fee (`ada ya uendeshaji`) `5,000 TZS` — **the locked fact was
already correct. The secondary-sourced correction candidate was the one that was wrong.**

**The general form: a correction candidate is a claim, not a verdict, exactly like the fact it
proposes to replace.** Everywhere else in this project's correction discipline, the asymmetry runs
one way — a locked fact is guilty until read against primary text. This case is the reminder that
the thing telling you the fact is wrong carries the identical burden. A confident secondary source
(here: two independent-seeming lookups that happened to agree with each other, sharing a lineage
neither disclosed) is exactly as unverified as the original unlineaged fact it's correcting, and
"two sources agree" was already ruled insufficient by the EFD threshold precedent (`efd_threshold_tzs_11m`,
2026-08-29) — this is that same failure mode arriving from the correction side rather than the
authoring side.

**In practice: before editing a locked fact on a correction candidate's word, fetch the actual
primary source yourself and read what it says.** If it confirms the candidate, edit per R27. If it
confirms the incumbent instead, the correct action is recording that the fact survived verification
— upgrading its citation/`verified_by` from absent to primary-sourced — not editing its value. A
pass that only ever edits never earns the confidence to also NOT edit when the evidence says not to.

**CHECK THE LATEST FINANCE ACT AMENDMENTS BEFORE TRUSTING A CONSOLIDATED (R.E.) TEXT, AND SEARCH BY THE AMENDED PARAGRAPH, NOT BY KEYWORDS (added 2026-12-05, founder).** A keyword search for the figure finds the consolidation that still prints the old
value. Locate the paragraph in the consolidated Act, then read each later Finance Act for an amendment of THAT paragraph. Proven: the DSE public-float threshold reads 30% in the consolidation and was changed to 25% by Finance Act 2025 s.60(d)(i).


**EVERY ANSWER-CARD BATCH CHECKS THE LATEST FINANCE ACT FIRST (added 2026-12-04, founder).** Before any card batch is drafted or approved, read the most recent Finance Act in full against every Finance-Act-driven card
(rates, thresholds, deadlines, the TIN duty, withholding) and record "unchanged by Finance Act <year>" WITH the source, or amend the fact and void the card's approval. Proven the same day: Finance Act 2026 (in operation 1 July 2026)
left PAYE bands, SDL, the PAYE remittance and the VAT threshold alone and CHANGED the TIN duty (s.72 substitutes TAA s.22(1): employment and investment now count), after the card had been approved. Also re-check TRA's public
notices page before every batch for any implementing notice (the 16% VAT rate waits on one). The year label on a card is the year the SOURCE supports (an effective date), never an assumed fiscal year.
### R29 — A CITATION CAN BE REAL AND STILL BE WRONG, IF THE INSTRUMENT IT NAMES HAS SINCE BEEN AMENDED. THREE DISTINCT FAILURE MODES SHARE ONE SYMPTOM AND NEED THREE DIFFERENT CHECKS.

**Every provenance check this project has built — R4's citation-laundering list, R28's
"verify the candidate before editing," the whole-corpus grounding audits — asks one question:
does this number trace to something real?** `vat_deferment_minimum_value` (2026-09-02) is proof
that "yes" is not the same claim as "yes, and it's still current." Name the three modes
separately, because they need different checks and none of the checks this project already has
would have caught the third one:

| mode | what's wrong | example | what catches it |
|---|---|---|---|
| **UNTRACEABLE** | the citation names nothing real — fabrication or laundering | `efd_threshold_tzs_11m` (2026-08-29): a plausible figure with an invented citation chain | R4's laundering list; fetching the named source and finding it doesn't say what's claimed |
| **OUT-OF-DATE** | the citation is real, but it's a superseded EDITION of the same instrument (a consolidated Act printing an old table) | Cap.332 R.E.2019 hosted on tra.go.tz itself, still printing the pre-2022 presumptive-tax bands (see "A CONSOLIDATED ACT IS NOT THE CURRENT LAW", above) | reading every amending Act forward from the edition's cover date, per that section's own protocol |
| **CORRECTLY-CITED-BUT-SUPERSEDED** | the citation is real, dated correctly AS OF WHEN IT WAS WRITTEN, and simply predates a LATER, DIFFERENT instrument that changed the figure | `vat_deferment_minimum_value`: two secondary sources agreed on TZS 20,000,000 — real, and correct from 2015 until GN 608/2018 halved it to 10,000,000. Neither source disclosed which regime it was describing; neither disclosed a date the figure was current AS OF. The correction that "fixed" 10M to 20M was itself wrong, produced by exactly this failure — **a wrong correction, not a missed one.** | **nothing this project already had.** Not R4 (both sources were real, whitelisted-adjacent, non-laundered). Not R28's single-candidate-verification (the candidate WAS checked against a primary-ish source — TRA's own portal — and still lost, because the check compared two undated claims to each other, not to a dated instrument). Not the out-of-date-Act protocol (there is no single consolidated document to walk forward from; the superseding instrument is a DIFFERENT numbered GN, not a later edition of the same one). |

**Why the third mode is the dangerous one.** The first two modes fail by being CAUGHT — a
citation-laundering check flags mode 1, the "read every amending Act" protocol closes mode 2. Mode
3 fails by **agreeing with itself**: two independently-worded sources converge on the same
number, which is exactly the signal this project's own R28/EFD precedent treats as reassuring. It
isn't. **Two sources agreeing is evidence they're both right, or evidence they're both frozen at
the same earlier date — and nothing about the agreement itself tells you which.**

**In practice: before treating a real, correctly-cited figure as current, ask what would make it
WRONG despite being correctly cited — a later, separate instrument amending the same subject
matter, not a later edition of the same document.** For a rate, threshold, or fee sourced to a
Regulation or GN specifically (as opposed to the parent Act), search for AMENDING Regulations/GNs
by name and date, the same discipline "A CONSOLIDATED ACT IS NOT THE CURRENT LAW" already applies
to Acts — a Regulation can be amended by a later Regulation exactly as an Act is amended by a
later Finance Act, and this project had a protocol for the Act case and none for the Regulation
case until this incident. **A source that states a figure without also stating the date it was
current AS OF is not fully dated, even if it names a real, checkable instrument** — ask for that
date, or find the instrument's own gazette date, before trusting convergence between two such
sources as confirmation.

### ⛔⛔ R29's THIRD MODE, IN PRACTICE — A FACT MARKED `CONFIRMED` THAT NOBODY HAD VERIFIED, AND THE ERROR SPREAD INTO TEST LABELS WRITTEN OUTSIDE THIS REPOSITORY (added 2026-11-17, founder's instruction)

**The fact.** `business_licence_expiry_30_june` read `status: CONFIRMED` and *"confirmed against the Act text 2026-08-16"* for **three months** and said every business licence expires on 30 June. The Business Licensing Act
(**Cap.101 R.E.2023**, `data/source_documents/brela/business_licensing_act_cap101_re2023.pdf`) s.7(1) says a licence is **valid for twelve months from the date of issuance** (s.7 amended by Act 2 of 2014 s.6). The 30 June
rule is the text of the **Cap.208 R.E.2002** s.7 (`business_licensing_act_cap208_2002_tanzlii.pdf`, now `superseded` in the manifest). **R29 mode 2 (an out-of-date edition) is the inference — the text is exactly the 2002
section — but which edition was read on 2026-08-16 is NOT recorded, and the record below shows the check may never have happened.**

**The record was never evidence that it was verified, and said so in three places that nothing acted on:**

| where | what it said |
|---|---|
| the fact itself | **no `verified_by` field**; its citation named "s.3(4) … Finance Act 2014 s.5" — not the validity section (s.7) |
| `tests/test_locked_facts_finance_act_freshness.py` gap registry | *"no verified_by field at all — never checked against primary text by anyone, not just undated"* — a known gap, listed, passing |
| `np_13`'s own `label_flag` (2026-11-16) | *"the locked fact's `verified_by` is empty — the weakest provenance of the 30; re-read the Business Licensing Act before this row is trusted as a key"* |

**R35's shape exactly:** a caution recorded faithfully, with no date and no consequence, so it lapsed. **A `CONFIRMED` status is a claim, not a check; `verified_by` empty means unverified whatever the status says.**

**How far it spread (one defect, six layers — `eval/controls/sweep_licence_expiry_2026_11_17.py` enumerates them):**
the locked fact · served index row 168 · the **D-FIDELITY-13 guard**, which *required* the stale date and **replaced a model's "31 Desemba" with the wrong "30 Juni" statement** (the guard was only as right as the constant it
restated) · `CONSTANT_RESTATEMENTS` · **two frozen test labels** (`np_13` authored by a claude.ai advisor session, `s2_07` by ChatGPT — both *from the fact*, so the error crossed into labels written outside this repo) ·
the 2026-11-17 quarantine record (which named 30 June as the correct value) · the audit's own "correct body" clean limb, and my scoring of the s2_07 live reply as right.

**The chapter number moved too: Cap.208 → Cap.101.** The same Act (No. 25 of 1972) is Cap.208 in the 2002 print and Cap.101 in R.E.2023, and **the number 208 now belongs to the Business Activities Registration Act** — so a
search for "Cap.208" finds a *different Act*. A new form of the renumbering trap (a **chapter** number, not a section number); Finance Act 2025 Part VI and GN 487A both already said Cap.101.

**It was found by accident** — a search for the Act while chasing an unrelated question (BRELA vs the council as licence authority) — **not by any check this project has.**

**IN PRACTICE:**
- **A fact's `status` is never the evidence; its `verified_by` is.** Before leaning on a locked fact for anything that *restates* it (a guard, a fixed statement, a gold key), read the `verified_by` and the primary text.
- **A guard or restatement is a locked fact with a larger blast radius.** D-FIDELITY guards that encode a constant need the primary-source read recorded in the fact they restate; they were not checked for that.
- **A test key that cites a locked fact inherits its error.** When a fact is corrected, grep every frozen set's `source` field for the fact's key. Do not edit frozen sets: record the correction in a **sidecar** that pins the frozen file's sha256 (`eval/fidelity/negated_premise_heldout/FROZEN_*sidecar_2026_11_17.json`, re-scored by `rescore_with_sidecars_2026_11_17.py`).
- **A recorded "weakest provenance" caution needs an owner and a date (R35).** `label_flag` / gap-registry entries that name an unverified source are findings, not footnotes.
- **Assert the edition first** (Section 4); the superseded 2002 print is declared in the manifest with its replacement and `do_not_verify_against`.

### R30 — A TOOL FAILURE RECORDED AS A PROPERTY OF THE SOURCE DECAYS EXACTLY LIKE AN UNTESTED CONTROL, AND IT ALREADY DID, ONCE, SILENTLY.

**"TRA unreachable" was never true. `WebFetch` failing against tra.go.tz with `Parse Error:
Invalid header value char` was a bug in one tool's HTTP client — `curl` reaches every tra.go.tz
page and PDF tried (2026-09-02) with a plain 200, matched content, no special handling needed.
The same is true of brela.go.tz, osha.go.tz, mof.go.tz, nssf.go.tz, wcf.go.tz, kazi.go.tz —
tested directly, not assumed.** tanzlii.org is different and stays different: a genuine
Cloudflare Turnstile challenge (confirmed with a real browser User-Agent), not fixable by
switching tools. immigration.go.tz is different again: a genuine client-rendered SPA shell (806
bytes via curl too), not fixable by switching tools either. **Three domains, three independent
verdicts — the fix here is not "always use curl," it is "test the actual failure before writing
down what kind of failure it is."**

**The finding above is not new. It was made once already, on 2026-08-16** (PROGRESS.md, "TWO
OPERATIONAL FINDINGS FROM THE SOURCE FETCH"), with the same diagnosis, the same tanzlii/media.tanzlii
split, and a working `curl` recipe already written down. **It was never turned into a script, a
skill, or a standing check — so it was never re-applied, and every session between 2026-08-16 and
2026-09-02 that hit the same `Parse Error` re-recorded it as "TRA page unavailable," "tooling
issue," or a permanent hedge, as though the diagnosis had never happened.** One of those
re-recordings (`gn605a_average_increase`, 2026-09-02, same day as this rule) went further: a
retry against `media.tanzlii.org` used a GUESSED URL that 404'd, and the 404 was written up as
confirming the CAPTCHA-block diagnosis, without the guess itself being checked against the
already-documented working pattern. **A correct finding, written down faithfully, decayed anyway
— not because anyone doubted it, but because nothing forced the next person who hit the same
symptom to go looking for it first.** This is R26's "inert control" shape arriving from the
research layer instead of the test layer: R26 asks whether a control that claims to block
actually fires; this is the same question asked of a DIAGNOSIS that claims to explain a failure
— does anyone re-check it before acting on it, or does it just get believed because it's already
written down?

**In practice:**
1. **A domain-reachability failure is a claim about ONE request, not about the domain.** Before
   recording "X is unreachable" anywhere — a fact's `verified_by`, a hedge's `status`, a
   PROGRESS.md write-up — retry with a different tool (`curl` with a real User-Agent, at minimum)
   and check the actual HTTP status and byte count, not just whether the first tool errored.
2. **A working-around-a-failure finding is not done when it's written down. It is done when it
   is impossible for the next session to not know it.** A tool bug documented only in prose in an
   18,000-line file is exactly as durable as an unenforced convention — which this project has
   already ruled, repeatedly, is not durable at all. Prefer a script (a callable fetch helper that
   already knows the working recipe) or a skill over a paragraph, the same preference R18 already
   states for measurement harnesses.
3. **A single failed URL guess is not a confirmed block.** `media.tanzlii.org` uses a numeric
   legislation ID plus a hash, not a predictable slug — a guessed URL will 404 whether or not the
   domain is reachable, and a 404 on a guess proves nothing about the domain. Find the real URL
   (search, or a working example already in this project) before concluding a route is closed.
4. **Before trusting an old "unreachable"/"blocked"/"tooling issue" note anywhere in this project,
   retry it.** Every one is now suspect on exactly the terms this rule states, not just the ones
   already re-checked.

### R31 — AN ENGINE PARAMETER WITH NO EXTRACTOR IS A CAPABILITY THAT DOES NOT EXIST YET, WHATEVER THE UNIT TESTS SAY.

**Three instances now, three different modules, one shape each time: coded, unit-tested, correct
— and unreachable from a real request.** Naming it as its own rule because a third occurrence in
different code is a pattern, not a coincidence, and because the same blind spot (a unit test
calling the function directly, signal already supplied by hand) hid all three the same way.

| instance | the parameter with no extractor | found |
|---|---|---|
| presumptive engine | reachable only by the technical term *makadirio* — bare `kodi ya mapato` did not trigger it | 2026-08-23, after deploy, by measurement (PROGRESS.md, "An engine reachable only by the technical term serves the users who least need it") |
| `chike/retrieval.py`'s FAIL-LOUD INDEX CONTRACT | fires correctly on all three limbs it was built to guard — but production (`modal_app.ChikeModel`) loads the index itself and never imports this module at all | R26 audit, 2026-08-24 |
| `corporate_tax_rate_statement`'s `sector` parameter (s.4(8) AMT exemption) | agriculture/health/education/tea-processing branches existed and were unit-tested since 2026-09-01 by calling the engine function directly with a hardcoded `sector=` kwarg; `chike/routing.py` had no function anywhere that extracted a sector from question text | live, 2026-09-05 (`eval/controls/corporate_domain_live_probe_2026_09_05.json`) — an agriculture company and a private school were both told "yes, pay AMT," live, in production |
| **`partnership_tax_statement()` — THE WHOLE ENGINE, not a parameter** | the route is `is_partnership_entity(text) AND asks_corporate_income_tax(ql)`. The second conjunct is `_CORPORATE_INCOME_TAX_CUES`, **11 cues built for the CORPORATE route** and reused here — every one either company-framed (`kodi ya kampuni`, `corporate tax`) or the technical term `kodi ya mapato`. A partnership question phrased the way a duka owner asks it reaches nothing | measured 2026-09-24. `is_partnership_entity` fires **8/8** on natural phrasings; `asks_corporate_income_tax` fires **3/8**, and the 3 are exactly those containing `kodi ya mapato`. `ext_06` — *"…yeye analipa kodi kwa kiwango gani?"* — routes to `none` and falls to the fact path, **while the engine it never reached already contains the sentence the adjudication said was missing** (*"viwango vya mtu binafsi kama mshirika ni mtu"*) |
| **`levy_rate_statement()` — reachable only when the question carries AN AMOUNT** | the branch at `orchestrator.py:393` is gated on `rate_statement_supports(sq.computation_type) AND routing.asks_rate(sq.text)`. **`asks_rate` already returns True** for *"Kiwango cha mchango wa NSSF kwa upande wa mwajiri ni asilimia ngapi…"* — but `detect_intent` returns **`none`** without a figure in the text, so `computation_type` is `None` and the conjunction can never hold. The engine already emits the right answer: *"Kiwango cha NSSF ni asilimia 20 … (asilimia 10 mwajiri + asilimia 10 mfanyakazi)"* | measured 2026-10-09 against the full gate. **All 12 of the run's confirmed defects returned `detect_intent='none'` — not one reached any engine.** `eval_086` then shipped the party inversion (*"kinachokatwa … kwenye mshahara wa mfanyakazi … asilimia 10"*) and `eval_130` the inverted operation (*divide* payroll by 3.5%), both of which the unreachable engine answers correctly. `eval/controls/classify_bar_a_closability_2026_10_09.py` |

> **🎯 THE FIFTH INSTANCE REFRAMES THE RULE: `detect_intent` IS THE BOTTLENECK, NOT THE ENGINES.**
> The first four instances read as four separate oversights. The fifth was found by asking the
> question of a whole measured population at once, and the answer was **0 of 12** — so this is
> not a list of parameters someone forgot, it is a **systematic property of the router**: it
> fires on questions that contain a number, and a user asking what a rate *is* has no number to
> give. **An engine's correctness and an engine's reachability are independent measurements, and
> only the first has ever been tested here.** Before building the next engine, measure what
> fraction of natural phrasings reach the existing ones.

**Why a unit test cannot see this by construction, not by oversight.** Every one of these three
had passing tests before the gap was found. The tests called the engine function directly, with
the exact signal it needed already supplied as a keyword argument — `sector="agriculture"`,
never a sentence a real person would type. A test built that way proves the BRANCH is correct.
It cannot prove the branch is REACHABLE, because reachability lives entirely in the code between
raw text and that keyword argument — code the test never touches. This is R24's baseline-
reproduction lesson arriving at the parameter level instead of the whole-answer level: matching
the function's own contract is not the same claim as matching what a real message produces.

**The general check, and it is now part of building any engine, not a thing discovered
afterwards:**

> **For every parameter an engine function accepts, ask: what in `routing.py` extracts this
> from question text? If the answer is "nothing" or "only the technical/statutory term," the
> parameter is unreachable by construction — the branch it feeds is a documented intention, not
> a live capability. Then write a probe that supplies the signal ONLY through natural phrasing
> (no technical term, no keyword argument) and confirm the extractor finds it. A unit test that
> calls the engine function directly does not answer this question, however thorough it is.**

**Practical consequence for building a new engine:**
1. **List every parameter the engine function takes**, alongside the extractor function that is
   supposed to populate it from raw text. A parameter with no listed extractor is a gap, not an
   oversight to be found later.
2. **For each extractor, write it narrow-by-construction (R17 step 4) and sweep it for
   collisions BEFORE shipping** — a wider net that reaches more phrasings also reaches more
   accidental matches; both risks are checked together, not the first now and the second later.
   The corporate `sector` fix above found a live collision risk in its OWN first candidate cue
   (a bare-substring `amt` match inside ordinary Swahili verb forms `inamtaka`/`inamtambua`) by
   checking before shipping, exactly the discipline this bullet asks for.
3. **Author at least one probe per parameter using ONLY natural phrasing — no technical term, no
   direct function call — and confirm it reaches the branch it should.** This is the test the
   unit-test suite structurally cannot provide, and it is the one that would have caught all
   three instances above before deploy instead of after.

### ⛔⛔ R31's CONVERSE, AND IT IS THE MORE EXPENSIVE HALF: A SIGNAL IS NOT AN ASK. GATE A BRANCH ON WHAT WAS REQUESTED, NEVER ON WHAT WAS MENTIONED. (added 2026-10-10, measured as six regressions I shipped)

**R31 is an extractor missing for a parameter the engine has. This is an extractor WORKING and
the branch firing on it anyway — and it costs more, because R31's failure is an engine nobody
reaches while this one is an engine reaching rows it should never have touched.**

The party renderer (`levy_party_share_statement`) was gated on `routing.levy_party(...) is not
None` plus "no sole amount in the text". Both true, both correct, and the branch was wrong:

> **A PARTY IS NAMED IN EVERY AMOUNT QUESTION ABOUT A LEVY.** *"Mfanyakazi alifanya kazi siku
> 26 mwezi huu, **NSSF YAKE** ni kiasi gani?"* names the employee and asks for a FIGURE. Six
> such rows had correctly CLARIFIED — the never-guess path — and the branch replaced all six
> with a rate statement answering a question nobody asked.

**`eval_289` is the one to remember, because the amount gate looked like it covered this.** It
had a correct COMPUTED answer — `10% × TZS 7,000,000 = TZS 700,000` — and lost it. Two salaries
are present, so `sole_plausible_amount` returns `None`, and a gate written as *"no amount
present"* silently means *"no SINGLE unambiguous amount present"*, which is a different
predicate and admits the richest compute rows in the corpus.

**THE FIX IS ONE CONJUNCT AND THE DIAGNOSIS IS THE WHOLE VALUE: `asks_rate`.** The rate,
threshold and method branches never had this defect because each is gated on **its own ask**.
Gating on the party asked *"is a party mentioned"* where the question that matters is *"is the
party's SHARE what was requested"*.

**In practice, for any new branch:**
- **Name the ASK and the SIGNAL separately, and require both.** The signal says *which* answer
  to give; the ask says *whether this is the question*. A branch with only the signal fires on
  every row that happens to contain the vocabulary.
- **Read what a candidate gate ACTUALLY means, not what it is named.** `sole_plausible_amount
  is None` is not "no figure given". If you want "no figure given", say that.
- **The control arm is what finds this, and nothing else did.** All of my authored probes passed;
  the six regressions came out of a full-corpus sweep comparing the real orchestrator's output
  before and after. R12c's step 2 earning its place: *the enumeration is not a population until
  the unchanged rows are tested too.*
- **A diversion count that goes UP is not progress.** It went 3 → 10 with the loose gate. In a
  routing change the count rising looks exactly like reach improving, which is R39's direction
  arriving in the routing layer.

### R32 — A TIME-BOUNDED PROVISION NEEDS THE DATE IN THE LOGIC, NOT ONLY IN THE PROSE. A REPLY THAT NAMES A SUNSET IT DOESN'T ENFORCE IS WORSE THAN ONE THAT OMITS IT.

**Found alongside R31, in the same function, and worth its own rule because it is a different
mistake, not a restatement.** R31 is about a parameter nothing extracts. This is about a
parameter (a date) that IS present, in the reply text, and simply never compared to anything.

**The instance.** `corporate_tax_rate_statement`'s tea-processing AMT exemption
(`AMT_EXEMPT_SECTOR_TEA_PROCESSING`, time-limited 2024-07-01 to 2027-06-30, FA2024 s.34) checked
only `sector == "tea_processing"` before returning "exempt." The reply it returned NAMED the
sunset verbatim — *"kwa kipindi maalum tu — 2024-07-01 hadi 2027-06-30"* — while the code that
decided whether to say that had no `import datetime` anywhere in the module and nothing that
compared today's date to either bound. Run this function one day after 2027-06-30 and it would
have kept exempting the company, in a sentence that simultaneously told the user the exemption
had already ended. **The reply would have been self-contradicting in its own output, not merely
wrong** — a stronger failure than a plain wrong answer, because a wrong answer with no citation
at least does not claim to know its own expiry and ignore it.

**The general form:** a rule with a start and/or end date is not correctly implemented by a
constant that HOLDS the date and a template that PRINTS it. The code path that decides whether
the rule currently applies must read that same constant and compare it to the current date —
otherwise the date is decoration, not logic, and the provision is correct only for as long as
someone remembers to re-check it by hand, which is exactly the kind of durability this project's
own R18/R30 already rule out for measurements and diagnoses. **A reply that states a sunset it
does not enforce is worse than one that omits the sunset entirely** — omission is silence;
stating-and-ignoring is a specific, checkable claim the code is contradicting in the same breath.

**Swept for other instances before treating this as a one-off — method and result, not
assertion.** Grepped every `.py` file under `chike/` for `datetime`/`date.today` usage (finds
exactly one call site — `corporate_tax.py`, added by the fix above — nothing else in the entire
package compares anything to the current date) and for every `_FROM`/`_TO`/`_CHANGE_DATE`-style
constant pair in `rates.py` (three: the DSE public-float change date, and the tea-processing
window). Two named candidates checked directly, both found NOT to be instances, for two
different and instructive reasons:
- **Sanitary-pads manufacturer rate** (First Schedule para 3(2)(d), 25%, but only 1 Jul
  2019–30 Jun 2021): **never built at all.** PROGRESS.md's own corporate-tax source pass
  recorded the window as expired and deliberately did not lock it as a fact or code it as a
  branch, "flagged so it isn't authored as current if this domain expands later." Correctly
  avoided in advance, not a defect to fix now.
- **VAT deferment cutoff** (imported capital goods, ceased 30 June 2026, FA2023 s.65(b)):
  a pure locked-fact/RAG item with no engine branch at all, and its OWN TEXT already reads
  *"This is now a PAST cutoff, not an upcoming deadline"* — written as static history, not as a
  live conditional. There is no code deciding whether to apply it, so there is nothing that
  could check the date and fail to.
- **The DSE public-float threshold change** (30%→25%, WEF 2025-07-01) and the **AMT rate
  change** (0.5%→1%, WEF 2025-07-01): both one-directional, already-past, permanent changes with
  no reversion — correctly implemented as a single current constant, because there is no future
  date at which the OLD value could ever become correct again. This is the shape that does NOT
  need a `today` comparison, and telling it apart from tea-processing's shape (a window that
  re-closes) is the actual judgement call, not a formality.

**Only one instance existed, and it is now fixed.** Recorded as a clean sweep with its method
shown, not a bare "checked, found nothing" — per R21, a clean sweep is a lower bound on what was
looked for, not proof nothing exists; the boundary drawn above (one-sided permanent change vs.
two-sided re-closing window) is what a future addition should be checked against, not assumed.

**Practical test for the next time-bounded provision:** if the rule has an END date (a window
that closes, not just a change that already happened), ask **"what does this code do the day
after the window closes?"** If the honest answer is "the same thing it does today," the date is
not in the logic yet.

### 🎯 R35 — A HOLD WITHOUT AN EXPIRY IS A DECISION NOBODY IS MAKING. IT DOES NOT GET OVERRULED; IT LAPSES. (added 2026-10-06)

**Proven by D-FIDELITY-7, and the bill was six weeks of a live fabricated threshold.**

On 2026-08-24 `eval/results/control_fire_audit.json` recorded the guard `NOT_WIRED` with the
note: *"Held for one R16 cycle by decision — but note eval_208 shows the exact defect it targets,
LIVE."* **One cycle.** The note was accurate, it was committed, it was re-printed on every
subsequent run of the audit, and **nothing ever came due**, so nobody re-opened it. On 2026-10-06
`eval_347` served the same fabricated TZS 11,000,000 EFD threshold — with the corrected index row
at **rank 1 for both phrasings**, i.e. with no index-side headroom left. The guard layer was the
only layer that could reach it, and the guard had been built, tested and unwired the whole time.

> **The hold was not overruled. It lapsed.** That is a different failure from a bad decision and
> it needs a different fix: **not better judgement, a DATE.** Same shape as R30's "TRA
> unreachable" note — a correct finding, faithfully written down, that decayed because nothing
> forced the next session to act on it. Prose in an 18,000-line file is exactly as durable as an
> unenforced convention, which this project has already ruled is not durable at all.

**Enforced, not remembered:** `eval/controls/audit_control_fires.py` carries a `HOLDS` registry
and `tests/test_control_hold_expiry.py` **fails once a HELD control's own expiry passes.** Two
states, and the distinction is what keeps it honest:

| state | meaning | expiry |
|---|---|---|
| **`DISABLED`** | decided, on evidence, no review pending (the coverage gate: 1.9% vs 71%, a ~37× gap) | **none** — demanding one manufactures busywork and trains people to bump dates |
| **`HELD`** | a decision is **pending** | **mandatory.** Its absence is the defect |

**In practice:**
- **Any control not in force gets a registry row.** A `NOT_WIRED` control with no row is worse
  than a lapsed hold: there is no date to expire, because nobody took a decision at all.
- **Keep the lapsed one in the registry.** D-FIDELITY-7 stays, resolved, as the specimen that
  produced the rule — *a registry that drops its only failure reads as though the rule were free.*
- **The audit's own date must be real.** Its `audited` field was the **literal `'2026-08-24'`**
  for six weeks, so every re-run stamped itself with the first run's date — a census that cannot
  say when it was taken is read as current whenever it is read, and this one is cited as evidence
  that no control is inert.

### ⛔ AND BEFORE WIRING ANY HELD GUARD: PRICE IT ON EVERY STORED REPLY FIRST. THE 22 PASSING UNIT TESTS SAID NOTHING. (2026-10-06)

**D-FIDELITY-7 was wired on the same day. Unnarrowed, it would have BLANKED THE GOLD ANSWER TO
`eval_347` — the row the wiring existed to fix.**

Swept over 5,599 rows (755 stored replies, 428 gold answers, 4,416 training pairs —
`eval/fidelity/price_threshold_guard_before_wiring.py`):

| | flags | in GOLD |
|---|---|---|
| as built | **45** | **3** — `eval_347`, `eval_355`, `eval_331` |
| after three narrowings | **18** | **0** — every one a genuine fabricated-threshold assertion |

**All 22 of its unit tests were green while that was true.** R33 exactly: the first sixteen probes
were authored by whoever wrote the rule, and every one of them agreed with it.

**THE THREE NARROWINGS, each forced by a measured false positive** — and each pinned by its own
test, because probes that exercise the limbs *together* let a limb silently become decoration:
- **N1 POLARITY.** A negated **frame** (*"hakuna kizingiti"*) denies a threshold exists; a negated
  **amount** (*"SI TZS 200,000,000"*) is a mention. Word-bounded — a bare `si\s` matches inside
  `kiasi `. Negative **verb** forms (*haujafika*) are deliberately NOT negations: they assert the
  threshold and deny only that the user reached it.
- **N2 THE FRAME MUST REACH THE AMOUNT BACKWARD WITHOUT CROSSING ANOTHER AMOUNT.** This is what
  separates a threshold *claim* from the user's own turnover, and it did the heavy lifting.
- **N3/N3b LAWFUL FOR A CO-NAMED SUBJECT**, plus the VAT magnitudes on a bare mention of `vat`.
  The old escape asked only about the subject's **own** lawful set, and **EFD's is deliberately
  EMPTY — so the escape was DEAD for EFD by construction**, which is why ~20 correct rows deriving
  the EFD obligation *from* the VAT threshold were flagged. Not a global escape: **11,000,000 is a
  lawful presumptive band edge**, so "lawful anywhere in the table" would release the guard's most
  important true positive.

**AND THE PATH ASYMMETRY, which is where the wiring is actually decided:**

> **On the COMPUTE path a flagged body is BLANKED — `_render` still emits the engine's working, so
> the user loses a sentence and keeps the figure. On the FACT path `_render` returns the body
> alone, so BLANKING SHIPS SILENCE.** The fact path needs *replacement copy*, like GUARD A's.
> D-FIDELITY-6 is deliberately not on the fact path for exactly this reason, and wiring
> D-FIDELITY-7 the same way would not have fixed `eval_347` at all.

**It stops the wrong answer. It does not produce the right one.** `eval_347` went from a confident
fabrication to a non-answer, which **still scores as a gate miss** — correctly, because the user
did not get their answer. Closing R7's Bar A converts a wrong-answer class into a no-answer class;
**do not read a shrinking wrong-answer count as a rising correct-answer count.**

### ⛔⛔ THE STANDING ANSWER TO "THE BODY AND THE ENGINE DISAGREE — BLANK THE BODY": NO. DISAGREEMENT IS NOT A DEFECT SIGNAL. IT IS 1/14 PRECISE AND THE WRONG HALF IS OFTEN THE ENGINE. (measured 2026-10-10)

**`_render` returns `body\nworking` on the compute path, so a user reads the model's sentence
and the engine's sentence together, and when they disagree the instinct is to delete the
model's. Priced over every stored reply this project holds — 439 replies, 62 carrying both a
body and a working — that rule flags 14 at a precision of 1 in 14**
(`eval/fidelity/scope_render_body_working_disagreement_2026_10_10.py`).

| flagged body | what the "unsupported" figure actually was |
|---|---|
| `eval_092` *"NSSF ya mwajiri = 10% × TZS 400,000 = TZS 40,000"* | the per-head breakdown, reaching the working's own total by a more useful route |
| `eval_395` *"TZS 800,000 − TZS 78,000 = TZS 722,000"* | **NET PAY — which the question EXPLICITLY ASKED FOR**, and which an engine working structurally cannot contain |
| `eval_296` *"TZS 18,000 × 26"* | the DAILY WAGE the user supplied |
| `eval_360`, `eval_377`, `eval_191` | PAYE band edges from the band table |
| + 8 more | 11 of the 13 false positives are **CORRECT bodies** |

**TWO LESSONS, AND THE SECOND IS THE ONE NOBODY EXPECTS.**

1. **THE DISCRIMINATOR IS NOT DISAGREEMENT, IT IS WHETHER THE QUESTION SUPPLIED A FIGURE AT
   ALL.** All 13 false positives derive from a number the user gave. `th_22` — the single true
   positive, live, *"Kwa mfanyakazi MMOJA: WCF = TZS 50,000 kwa mwaka"* — differs in exactly one
   respect: its question gives no figure, so **no lawful transformation of the user's numbers
   reaches it, because there are no numbers.** R19's line precisely: that makes it a CONSTANT
   comparison and buildable, where the general form is Guard B and impossible. Narrowed:
   **1 flag, 0 of 66 gold answers.** Shipped as D-FIDELITY-9, compute-path only.
2. **🔴 THE WRONG HALF WAS THE ENGINE ON THE OTHER FOUNDING SPECIMEN, AND A BLANKING RULE WOULD
   HAVE DELETED THE RIGHT ANSWER.** `eval_394`'s body opened *"Hapana, si ya hiari"* against an
   engine saying *"Ndiyo."* — and **the body was correct.** *"Je, NSSF si ya hiari?"* is a
   NEGATED premise; the applicability verdict writes its lead for the plain frame *"does this
   levy apply?"*, so its `Ndiyo.` answered a question nobody asked. The judge marked the row
   WRONG for the contradiction, and every automated signal pointed at the model.

> **So "the engine is authoritative" is a claim about ARITHMETIC, not about LEADS, POLARITY or
> TOPIC.** A deterministic renderer can be wrong in every way a sentence can be wrong, and it is
> wrong with more authority than the model. Before blanking a body that disagrees with a
> working, **read both and say which is wrong** — the asymmetry that makes arithmetic safe to
> delegate does not extend to the rest of the answer.

**AND ASKING THE MIRROR OF THE GATE ROW FOUND A WORSE DEFECT IN ONE MINUTE.** eval_394's premise
is negated; the un-negated form *"Je, NSSF **ni** ya hiari?"* was answered **`"Ndiyo."`** —
*yes, NSSF is voluntary* — flatly wrong, in the engine's own voice, on a compulsory levy. One
gate row shows one polarity. **R17 step 2 applies to a PREMISE exactly as it does to a cue
list: author the opposite and ask it.**

### ⛔ R36 — A QUARANTINE THAT DOES NOT REACH `datasets/tier1a/sft/` HAS NOT REMOVED ANYTHING FROM TRAINING. (added 2026-10-06)

**Found one day after it happened, and it was mine.** The 2026-10-05 pass removed four rows
asserting a TZS 100,000 NSSF fine ceiling from `sft_shaped_pairs/cleaned_pairs_batch_014.jsonl`.
The count went 1102 → 1098, the quarantine record was written, every claim in the commit was true.
**`datasets/tier1a/sft/train_sft.jsonl` — the exported file that actually trains — was never
touched, and all four rows were still in it the next morning at lines 503/2758/3034/3272.**

Two more were found with it (a rent-WHT row from 2026-09-26, a VAT-withholding row from
2026-09-01), so this is not one slip in one script: **every quarantine in this repo targets the
authored corpus, and the bytes that train live one stage downstream.**

> **The quarantine fired. It was pointed one stage upstream of the bytes.** Identical to the two
> inert controls of 2026-08-24 — `scan_for_keys.py` scanned correctly and was handed no files;
> `chike/retrieval.py`'s index contract raises correctly and production never imports it. Nothing
> is wrong with the logic in any of the three, and **no test asking "did the quarantine work?"
> can find any of them.** Ask where the control ACTS, not whether it works.

**Durable:** `tests/test_quarantine_reach.py` re-runs `eval/controls/audit_quarantine_reach.py` and
fails on any un-adjudicated survivor — and **separately asserts that `datasets/tier1a/sft` is still
in the audited stages**, because without that a survivor in the training export is invisible and
the test goes green on its own defect.

**THREE THINGS THE AUDIT TAUGHT THAT GENERALISE BEYOND QUARANTINES:**

1. **MATCH ON THE ANSWER, NEVER THE QUESTION.** A question legitimately recurs when a defective
   pair is **replaced** by a corrected one. Matching questions reports a false survival for every
   correct replacement — and matching questions is what made my first read of this wrong.
2. **A THIRD OUTCOME EXISTS: EDITED IN PLACE.** A quarantined body that is absent while its
   question is live was **edited, not removed**, so the record holds the *pre-edit* text and a body
   match reports the row as cleanly gone. **24 rows of the 2026-08-29 EFD quarantine were that**,
   and eight still asserted the fabrication three sentences after the repaired opening line. R25's
   containment shape: the symptom went, the defect stayed, so no later sweep was looking.
3. **COUNT THE CLAIM, NOT THE NOTATION.** A sweep for the spelled-out `milioni 11` found **3**
   rows; D-FIDELITY-7 found **7**; a sweep keyed on the claim across all notations found **14 — six
   in digits, six in words, two in both.** Every corpus sweep in this arc has been keyed on
   **figures**, because the fact's own `wrong_patterns` hold `(11|14),?000,?000` in digits — **so a
   sweep built from a fact's own patterns is blind to the words by construction**, and Swahili
   writes money both ways in the same file. The worst single row *corrected* a wrong figure **to**
   the fabrication: *"Kizingiti sahihi ni TZS milioni 11 — si 40M."*

### ⛔⛔ R37 — EVERY AUDIT HERE ASKS WHETHER THE FIX REACHED THE DEFECT. NONE HAS ASKED WHETHER THE FIX TOOK SOMETHING CORRECT WITH IT. THAT DIRECTION HAS THREE CONFIRMED HITS. (added 2026-10-07)

**R36 asks: did the quarantined rows actually go? R37 asks the opposite question, and it is the
one no audit in this project has ever asked:** *were any of the rows it removed CORRECT?*

**Measured, 486 quarantined rows re-read on the claim with polarity
(`eval/controls/audit_edit_in_place_and_overremoval_2026_10_07.py`): THREE distinct correct rows
were deleted, across 9 record lines, by 2 quarantines.**

| removed | by | the stated reason | what the row actually said |
|---|---|---|---|
| **2 PAYE adversarial pairs** (`b008_paye_adv_002`, `b008_paye_adv_015`) | 2026-08-25 | *"computes PAYE band 2 at 9%; the locked rate is 8%"* | ***"(2) TZS 270,001 hadi 520,000: kiwango **8% (si 9%)**"*** — the correct rate, explicitly denying 9%, **in rows whose `subdomain` is `paye_adversarial`, i.e. written to hold the line against that exact error** |
| **1 VAT-withholding row** | 2026-09-01 | contained `tarehe 20` | the 20th attached to the **RETURN** (*"return yako ya VAT, inayowasilishwa kufikia tarehe 20"*), which is correct. Second known instance from that one sweep, after `train_sft:3196` |

> **🔴 THE QUARANTINE RECORD CONTRADICTS ITSELF AND NOBODY READ IT.** The PAYE record's own
> `reasons` field names an arithmetic defect — *"computes band 2 at 9%"* — in a row containing no
> arithmetic and no 9%. Its `disposition` field even explains the choice not to repair: *"correcting
> requires recomputing the arithmetic."* **There was none.** A per-row reason was written once and
> applied to a list, so the record *looks* adjudicated while the adjudication never happened.

**WHY THIS DIRECTION IS STRUCTURALLY INVISIBLE, and it is not carelessness:**

> **A missed defect leaves evidence — the row is still there to be found. AN OVER-REMOVAL DESTROYS
> ITS OWN EVIDENCE.** The row is gone, the quarantine count went *down*, and the write-up reads as
> progress. The only remaining trace is the quarantine record, which is written by the same pass
> that made the mistake and therefore records its reasoning rather than the row's content. **And
> the finding is an accusation against the remediation, not against the corpus**, so no
> defect-hunting sweep is ever pointed at it.

**In practice:**
- **Every quarantine gets re-read in the opposite direction before it is trusted** — classify the
  REMOVED bodies, polarity-aware, and count how many *reject* the claim. Cheap: it is the same
  classifier the sweep already needs.
- **A quarantine's stated reason must be checkable against the row it names.** A reason that could
  be true of the batch rather than of the row is not a reason. Quote the sentence.
- **Adversarial pairs are the highest-risk population for a presence-keyed sweep**, because
  containing the wrong value is their entire purpose. `pair_type: adversarial` /
  `subdomain: *_adversarial` should be a loud prompt to read before removing, not a field nobody
  looks at.
- **Restoration is a separate decision from discovery.** These three rows are *recorded* as
  wrongly removed; putting them back is a corpus change and needs authorising on its own terms.

### ⚠️ AND THE DEMOTION RULE THAT MAKES R37 CHECKABLE FAILED FOUR TIMES IN ONE SESSION, ALWAYS BY DELETING FINDINGS (2026-10-07)

**A mention-vs-assertion rule is the only thing that can tell an over-removal from a real defect,
and it is the component whose failures are hardest to notice, because every one of them SHORTENS
the finding list.** Four, in one afternoon, each a different mechanism:

| the rule | what it excused | why it was wrong |
|---|---|---|
| **`\bmakosa\b` bare** | *"Faini ya ... (TZS 100,000) hutolewa kwa **makosa** yanayohusu utii wa sheria"* | `makosa` is ordinary Swahili for **OFFENCES**, not only "errors". It demoted a row asserting a **100× understatement** and reported it as correct data wrongly removed. Narrowed to the predicative `ni makosa` |
| **sentence-wide scope** | *"Hapana, **si sahihi**. EFD inahitajika ... TZS **milioni 11** au zaidi"* | one sentence can **reject one value and assert another**. A marker anywhere in the sentence excused both. Now it must sit within **±40 chars** of the value it excuses |
| **`sahihi ni`** | *"Kizingiti **sahihi ni** TZS milioni 11 — si 40M"* | the phrase marks what **FOLLOWS** as correct, so as a demotion cue it is exactly inverted — and this is the worst row in the whole EFD quarantine |
| **the same cue, twice** | the row above, *again*, after the first fix | `sahihi ni` was in **both** the backward negation rule and the forward correction marker. Removing it from one left the other demoting the row. **A cue that appears in two rules has to be removed from two rules**, and only re-running found it |

**The common signature: the count went DOWN.** A loose filter is supposed to let junk *through*,
where it is visible and annoying. A loose *demotion* rule quietly shrinks the population under
adjudication, and **a shorter list of findings is indistinguishable from progress.** So after any
change to a polarity rule, re-check that the findings you already knew about are still in the list.

### ⚠️ A SPECIMEN PINNED TO A GENERATED FILE IS NOT PINNED (2026-10-07)

Eleven corpus-sourced negative specimens were pinned by `file:line` into
`datasets/tier1a/sft/*.jsonl`. `generate_sft.py` reshuffles that export (seeded, but over the
whole set, so one added pair moves everything), and **all eleven failed at once the first time
`--rebuild` ran.** They failed *loudly*, because each carried a required substring — the stale-pin
discipline working rather than a new instance of it — but **re-pinning the numbers is the wrong
fix: a line number in a generated file is not an identity.** Locate the specimen by CONTENT in the
**authored** corpus, and assert the lookup resolves.

**Two more from the same hour, both R26's "use the verbatim committed text":** I shortened two
specimens by hand for readability and **one lost the only mention of its own row's subject** while
the other lost its `PAYE` mention — so both fell out of their own class and returned "no verdict"
for a reason unrelated to the rule under test. **They would have passed forever, guarding
nothing.** And one `lawful_attachment` pattern was *constructed* from optional Swahili morphemes
(`u(?:li)?(?:ya)?lipi?a`), which generates `uliyalipia` where the live row says **`uliyolipia`** —
it matched nothing, and the escape it implemented was decoration. **List the forms; a Swahili
relative-verb form is not reliably assembled from optional groups.**

### 🎯 THE CORRECT FACT AT RANK 1 AND THE WRONG VALUE EMITTED — NAME IT, BECAUSE NO INDEX EDIT REACHES IT (standing framing, 2026-10-06)

**Two instances in one day, and that is the point of the entry.**

| row | the fact in context | what shipped |
|---|---|---|
| `eval_347` | corrected row 57 at **rank 1 for BOTH phrasings** | *"Kizingiti cha kuanza kutumia EFD ni mauzo ya TZS 11,000,000 (TZS 10M +)"* — and `(TZS 10M +)` appears in **no index row at all**; it was generated |
| GN487A term bleed | NSSF ceiling row at **rank 1 (and 2) on every phrasing** | the hypothesis was refuted, and the *reaching-and-failing* shape was the same |

**This is the D-NSSF-1 class and it has NO index-side remedy.** Rank 1 is the ceiling of what
retrieval can offer; there is no headroom left to take. Row 57 is the proof: it was rewritten, the
rewrite was measured at rank 1, it shipped, and the wrong value was served anyway.

> **So it is the strongest argument on the board for D-FIDELITY-7 and its siblings being WIRED
> rather than HELD — the guards are the only layer that can reach this class.** And it cuts the
> other way too: a guard here can only *stop* the wrong answer, never produce the right one, so
> closing this class makes Bar A's wrong-answer count fall without Bar A's correct-answer count
> rising. Report the two separately (the two-bar framing above), or the win reads as a loss.

**Corollary for diagnosis:** before scoping any retrieval or content work on a wrong answer,
**measure the fact's rank first.** If it is already 1, no amount of index work is the fix, and
every hour spent on wording is spent on the wrong layer. `eval/index_quality/` has the harness.

See PROGRESS.md for current project status and next actions.

---
## MANDATORY SKILLS — activate automatically
## Last updated: 2026-06-07 — 13 skills total

### Cross-AI review models (verify_pairs.py)
CONFIRMED WORKING (June 2026):
  Gemini gemini-3.5-flash — free at aistudio.google.com
  OpenRouter meta-llama/llama-3.3-70b-instruct:free — free at openrouter.ai
IP-BLOCKED IN TANZANIA — do NOT use:
  Groq — blocked at ISP/Cloudflare level
  Cerebras — blocked at ISP/Cloudflare level
DO NOT USE (other reasons):
  Brave Search — blocked by TRA registration requirement
  Perplexity — requires $5 upfront payment
Keys to set: GEMINI_API_KEY, OPENROUTER_API_KEY
Optional: OPENAI_API_KEY, ANTHROPIC_API_KEY

### Before every git commit or push
Read .claude/skills/git-push-guard/SKILL.md
Run: python scripts/scan_for_keys.py
Do NOT commit if exit code 1. Remove keys first.
Use os.environ.get("KEY_NAME", "") instead of hardcoded keys.

### Before writing any pair to disk
Read .claude/skills/fact-guardian/SKILL.md
Run: python scripts/check_locked_facts.py --file [batch_file]
Do NOT save if exit code 1. Fix the pair first.

### Before any pair with a primary_source_url
Read .claude/skills/source-enforcer/SKILL.md
Run: python scripts/check_sources.py --file [batch_file]
Do NOT save if exit code 1.

### After every 50 pairs written to memory
Read .claude/skills/checkpoint-saver/SKILL.md
Save immediately to disk. Never hold more than 50 pairs.

### At start of every batch writing task
Read .claude/skills/dedup-guard/SKILL.md
Run: python scripts/build_question_index.py

### Before every git commit touching datasets/
Read .claude/skills/pair-validator/SKILL.md
Run all 4 checks. Only commit if all return exit code 0.

### Before any Kaggle training session
Read .claude/skills/training-preflight/SKILL.md
Print the 8-point checklist. Wait for founder confirmation.

### Before generating SFT files for HuggingFace
Read .claude/skills/eval-split-enforcer/SKILL.md
Run: python scripts/check_eval_split.py
Only proceed if exit code 0.
Then read .claude/skills/hf-uploader/SKILL.md
Run: python scripts/clean_temp_files.py --scan
Run: python scripts/clean_temp_files.py --clean if needed
Then: python scripts/generate_sft.py
Then delete old Parquet files. Then upload new files.

### After every 50-pair CHECKPOINT-SAVER save
Read .claude/skills/regulatory-verifier/SKILL.md
Run: python scripts/verify_pairs.py --file [batch_file]
If flags found: Read .claude/skills/flagged-pair-router/SKILL.md
Route flagged pairs to datasets/tier1a/flagged/ subfolders.
Only commit clean pairs.

### At start of any batch building session
Read .claude/skills/temp-file-cleaner/SKILL.md
Run: python scripts/clean_temp_files.py --scan
Run: python scripts/clean_temp_files.py --clean if needed
Then read .claude/skills/batch-planner/SKILL.md
Run: python scripts/plan_next_batch.py
Show output before writing any pairs.

### When Finance Act or new GN is published
Read .claude/skills/locked-facts-updater/SKILL.md
Update scripts/locked_facts.json with new value.
Add old value to wrong_patterns.
Scan all cleaned pairs for old value.
Fix flagged pairs before next training run.
Run every July when Finance Act is published.

### Flagged pairs folder structure
datasets/tier1a/flagged/consensus_blocked/   — 2+ models agree: fix before commit
datasets/tier1a/flagged/needs_human_review/  — 1 model flags: founder reviews
datasets/tier1a/flagged/resolved/            — fixed pairs audit trail

### API key storage rule
NEVER hardcode API keys in any file.
ALWAYS use os.environ.get("KEY_NAME", "")
Before every commit run: python scripts/scan_for_keys.py

### Tanzania-specific network rules
Groq API -- IP blocked at ISP/Cloudflare level (Groq -- blocked)
Cerebras API -- IP blocked at ISP/Cloudflare level (Cerebras -- blocked)
Brave Search — blocked by TRA registration requirement
HuggingFace uploads — use Kaggle if local network blocks DNS
