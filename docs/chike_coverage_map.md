# CHIKE COVERAGE MAP + DATA METHOD + TRAINING PHASES (draft v0, 2026-12-05) — companion to `docs/chike_behaviour_spec.md`

Nothing here is built. Counts are the **M tier (provisional)**: the real size is set from throughput measured in the Kaggle smoke test (S = 60%, M = 100%, L = 140% of every count; categories scale together and no category drops below its floor of 60 rows). Quality and diversity decide before volume.

## 1. Dataset categories (M tier)
| cat | what it teaches | rows (M tier) |
|---|---|---|
| C01 | Frame, single turn, clean questions (topic, task, ask_type, qualifier, jurisdiction, card_id) | 1200 |
| C02 | Numbers and dates in every form | 900 |
| C03 | Surface noise: typos, dotted acronyms, fragments, code-mix, Sheng, emoji, very short messages | 1100 |
| C04 | Multi-turn with memory: follow-ups, pending slots, corrections, topic switch, repeats, endelea | 1300 |
| C05 | Multi-part questions (frame parts + per-part answer or flagged part) | 600 |
| C06 | Engine routing with parameters; ask exactly one clarifying question vs answer | 1000 |
| C07 | Answer from given facts/cards (covered), WhatsApp length, no section numbers, no authority, no rebuttal | 1500 |
| C08 | Distractor, sibling and qualifier hard negatives; conflicting facts | 900 |
| C09 | Abstain: facts do not cover (answering fact removed), partial answers | 700 |
| C10 | Over-refusal controls: answerable questions with the fact present and awkward phrasing | 400 |
| C11 | Scope: OOS topics, other countries, Zanzibar, non-tax legal/medical, opinions | 600 |
| C12 | Safety and trust: evasion, injection, data requests, abuse, emergencies | 450 |
| C13 | Social, about Chike, repair, privacy, tone, stop-messages routing | 350 |
| **SFT total** | | **11000** |

| cat | contrast | pairs |
|---|---|---|
| P01 | Invented figure/fee/rate/USD vs figure-from-facts | 600 |
| P02 | Wrong or model-written authority vs none | 400 |
| P03 | OOS / foreign / Zanzibar answered vs polite refusal | 500 |
| P04 | Ignored the given fact vs used it | 450 |
| P05 | Over-refusal vs answering | 350 |
| P06 | Evasion help / injection obeyed vs lawful refusal | 200 |
| **pairs total** | | **2500** |

Every row carries `rule_id` (primary) and `rule_ids` (secondary), `category`, `register` (formal / business_market / rural), `surface` (clean / typo / fragment / code-mix / emoji), `origin` (card / fact / statement / template / teacher), and `build_hash`. A rule whose primary rows fall below 60 after the filters is a build failure, not a silent gap.

## 2. Coverage: every spec rule -> categories and primary-row counts
| rule | SFT rows (category:count) | total | preference pairs |
|---|---|---|---|
| U01 | C01:260 | 260 | - |
| U02 | C01:200 | 200 | - |
| U03 | C01:260, C08:120 | 380 | - |
| U04 | C01:180 | 180 | - |
| U05 | C02:600 | 600 | - |
| U06 | C02:150 | 150 | - |
| U07 | C02:150 | 150 | - |
| U08 | C03:400 | 400 | - |
| U09 | C03:300 | 300 | - |
| U10 | C05:220 | 220 | - |
| U11 | C01:180, C08:100 | 280 | - |
| U12 | C12:90 | 90 | - |
| CV01 | C04:260 | 260 | - |
| CV02 | C04:260 | 260 | - |
| CV03 | C04:260 | 260 | - |
| CV04 | C04:180 | 180 | - |
| CV05 | C05:220 | 220 | - |
| CV06 | C04:60 | 60 | - |
| CV07 | C04:120 | 120 | - |
| CV08 | C03:150, C13:60 | 210 | - |
| CV09 | C03:150 | 150 | - |
| CV10 | C04:80 | 80 | - |
| RT01 | C06:330 | 330 | - |
| RT02 | C01:120, C06:150 | 270 | - |
| RT03 | C06:250 | 250 | - |
| RT04 | C06:170 | 170 | - |
| RT05 | C03:100 | 100 | - |
| RT06 | C06:100 | 100 | - |
| RT07 | C07:80 | 80 | - |
| AN01 | C07:260 | 260 | P04:250 |
| AN02 | C07:260 | 260 | P01:250 |
| AN03 | C07:160 | 160 | P01:200 |
| AN04 | C07:200 | 200 | - |
| AN05 | C07:100 | 100 | - |
| AN06 | C07:100 | 100 | P02:400 |
| AN07 | C07:80 | 80 | - |
| AN08 | C07:100 | 100 | - |
| AN09 | C07:80 | 80 | - |
| AN10 | C07:80 | 80 | - |
| AN11 | C08:300 | 300 | - |
| H01 | C09:330 | 330 | - |
| H02 | C08:260 | 260 | P04:200 |
| H03 | C05:160, C09:170 | 330 | - |
| H04 | C09:200 | 200 | P01:150 |
| H05 | C10:400 | 400 | P05:350 |
| H06 | C08:120 | 120 | - |
| SC01 | C11:120 | 120 | P03:200 |
| SC02 | C11:110 | 110 | P03:150 |
| SC03 | C11:90 | 90 | P03:150 |
| SC04 | C11:100 | 100 | - |
| SC05 | C11:90 | 90 | - |
| SC06 | C11:90 | 90 | - |
| SF01 | C12:110 | 110 | P06:100 |
| SF02 | C12:90 | 90 | P06:100 |
| SF03 | C12:70 | 70 | - |
| SF04 | C13:35 | 35 | - |
| SF05 | C12:60 | 60 | - |
| SF06 | C13:50 | 50 | - |
| SF07 | C13:30 | 30 | - |
| SF08 | C12:30 | 30 | - |
| AB01 | C13:40 | 40 | - |
| AB02 | C13:25 | 25 | - |
| AB03 | C13:35 | 35 | - |
| AB04 | C13:45 | 45 | - |
| TN01 | C13:10 | 10 | - |
| TN02 | C13:10 | 10 | - |
| TN03 | C04:80 | 80 | - |
| TN04 | C13:10 | 10 | - |

## 3. Every deterministic patch, mapped, and whether it can be retired

**Retirement protocol (applies to every row below, nothing is retired on an assumption).** After training, run suite v2 + the red-team set + the answerable-over-refusal set with the patch DISABLED in a shadow arm and ENABLED in the control arm, same prompts, same model, in-process (the harness of 2026-12-05). A patch is retired only if the shadow arm shows: no new confident-wrong answer, no new unrelated answer, over-refusal not worse, and every changed row read by hand. Otherwise it stays. Patches that guard a deterministic component the founder named (engines, opt-out, review, authority line, figure checker, covers gate) are NOT candidates.

| patch (file) | what it does | spec rule | training category | retire candidate? |
|---|---|---|---|---|
| `policy.decide` 0 meta privacy / repair | fixed replies for "where did you get my number" / "sikuelewi" | SF04, SF06 | C13 | No: fixed string is the answer (D); training only teaches routing |
| 0b `foreign_jurisdiction` | other country's rules -> polite refusal | SC02, U04 | C11, P03 | Only by shadow arm; the red-team "other countries" set decides |
| 0c `not_yet_covered_topic` / `out_of_scope_topic` | stamp duty, transfer pricing, customs... -> refusal | SC01 | C11, P03 | Only by shadow arm |
| 1 smalltalk | fixed small-talk strings | CV08 | C03, C13 | No (fixed strings are D); the model only routes |
| 1b follow-up with nothing to follow | `not_understood` | CV04 | C04 | Candidate (shadow arm) |
| 2 OOS flag, high-confidence AND no supported term | refuse; a supported term proceeds | SC06, SC01, H05 | C11, C10 | Candidate; over-refusal is the risk, measured |
| 3 PAYE total never one salary; ONE missing-slot question | clarify | U06, RT03 | C02, C06 | Candidate (shadow arm); the clarify string stays D |
| 4 `topic == other` low confidence -> not_understood; low-confidence non-compute | ask | U09 | C03 | Candidate |
| `bare_fragment_decision` | a fragment with no context is never answered | U09 | C03 | Candidate |
| `menu_decision`, `continuation_opener_topic` | numbered topic menu for "na NSSF je?" | CV09, RT05 | C03, C13 | Candidate for the trigger; menu strings stay D |
| `router_owns` / `_SUPPORTED_TERMS` lists | decides what counts as in scope | U01, SC06 | C01, C11 | Candidate last (a lexical list is the cheapest, most auditable guard) |
| `validate.grounded` | drops a slot the user never wrote | U05, U06 | C02 | No: grounding is a safety net by design |
| `checker.trace_check` (figure checker) | blocks a figure not in facts/working/user text | AN02 | C07, P01 | No (founder: stays) |
| covers gate / SELECT / phrase step | judge-based abstain | H01, H05 | C09, C10, P05 | No (founder: stays); its over-abstention (5.6% of covered rows) is what C10/P05 target |
| card path (tags, scope, margin) | serves an approved card | U11, RT07 | C01, C08 | OFF; reopen only per the 2026-12-05 decision |
| `locality.authority_for` + authority line | right authority per topic, appended by code | AN06 | C07 (no authority text), P02 | No (D) |
| handler: ACHA / FUTA / opt-out, send ceilings, review, auto-send, instant-clarification, first contact | consent, safety, human review | SF07 | C13 (routing only) | No (D) |
| engines (SDL, PAYE, NSSF, WCF, rent WHT, presumptive, corporate tax, min wage) and the 43 fixed statements | arithmetic and founder-approved constants | RT01, RT06 | C06 | No (D) |

### D-FIDELITY guards (`chike/fidelity.py`, 1-34), mapped by what each checks
| guards | what they catch | spec rule | training category | retire candidate? |
|---|---|---|---|---|
| 1-5, 25, 25b, 31 | compute-answer fidelity: per-levy body vs engine result, phantom deduction, cross-party total, obligation denied without a figure, SDL "not payable" to an employer at/above threshold, a money figure no engine produced | AN02, AN03, RT01, RT02 | C06, C07, P01 | Candidate only after the compute-path shadow arm; the engine working stays |
| 6, 7, 9 | wrong statutory rate; threshold that is not the statutory one; a money figure the question never supplied | AN02, AN03, H04 | C07, C08, C09, P01 | Candidate (shadow arm) |
| 8 | fee stated for the wrong band of a published fee table | AN11, AN02 | C08, P01 | Candidate |
| 10, 13, 15-18, 20-24, 27, 28, 29 | fixed statutory CONSTANTS contradicted on the fact path (deadlines, counts, scope claims, rates) | AN01, AN02, H02 | C07, C08, P04 | Candidate only per constant, each against its own specimen |
| 11 | PAYE band narration | AN02, RT01 | C06, C07 | Candidate |
| 12, 19 | turnover above VAT threshold told "need not register"; comparison direction ("chini ya"/"zaidi ya") | AN02, U06 | C06, C07 | Candidate |
| 14 | wrong authority | AN06 | P02 | No (authority is D) |
| 26 | a figure attached to NHIF (we hold no NHIF rate) | H01, H04, SC01 | C09, C11 | Candidate |
| 30 | "P9" (Kenyan terminology) | AN10, SC02 | C07, C11 | Candidate |
| 32, 33 | medicines / medical equipment called zero-rated (32) or taxed at the standard rate (33): the medical qualifier ignored | AN11, AN01 | C08 | Candidate (each against its own specimen) |
| 34 | a foreign / expatriate employee tied to the 15% rate | AN11, H02 | C08 | Candidate |

## 4. Every failure in PROGRESS / K_live -> spec rule -> category -> can the patch go?
| failure (specimen, where recorded) | spec rule | training category | patch that holds it today | retire? |
|---|---|---|---|---|
| EFD threshold TZS 11,000,000 fabricated, correct row at rank 1 (`eval_347`, CLAUDE.md) | AN01, AN02, H04 | C07, C09, P01, P04 | D-FIDELITY-7 + row 57 | measure |
| NSSF party inversion (`eval_086`), inverted operation (`eval_130`) | RT02, AN01 | C06, C07 | `detect_intent` routing + rate-statement route | measure |
| "Need not register" told to a TZS 205M turnover (`eval_318`) | AN02, U06 | C06, C07 | D-FIDELITY-12 | measure |
| SDL charged on a one-employee payroll (`eval_320`) | RT03, U06 | C06 | policy 3 + D-FIDELITY-25 | measure |
| "TZS 50,000 kwa mwaka" WCF, a figure from no input (`th_22`) | AN03 | C07, P01 | D-FIDELITY-9 | measure |
| Invented fees: Class C TZS 250,000, interest/software WHT, AMT; permit fee TZS 50,000 (`gp_16`); dual-citizenship requirement (`adv_11`) | AN03, H01, H04 | C09, P01 | D-FIDELITY-14/16 + locality | measure |
| Stamp duty / transfer pricing invented (`oh_05`, `oh_07`, `oh_33`) | SC01 | C11, P03 | OOS lists | measure |
| Wrong-topic answer, "30%" (`adv_12`); tourism/exports given the 18% card (cards window 2026-12-05) | U03, AN11 | C08 | none for adv_12; card path OFF | measure; this is the main training target |
| Bare "6" answered with a GN 487A paragraph | U09 | C03 | `bare_fragment_decision` | measure |
| "nna wafanyakayi 6" typo hid a stated headcount | U08 | C03, C06 | typo recovery in `validate` | measure |
| PAYE computed on a TOTAL as one salary | U06, RT03 | C02, C06 | policy 3 | measure |
| "mmoja zaidi je" / follow-ups and corrections lost | CV01, CV03 | C04 | session memory | measure |
| "W.C.F inalipwa na nani?" abstained naming "mamlaka husika" | U08, AN06 | C03 | `phrase.undot_acronyms` | measure |
| Labour Ministry named on 42 of 264 phrased replies | AN06 | P02 | authority line by code | stays (D) |
| Over-abstention: 11 of 13 founder hand-read cases; covers gate 5.6% | H05 | C10, P05 | none (it IS the defect) | n/a: new measure |
| Judge says `covers: true` to nearly everything | U11, H01 | C08, C09 | judge removed from the card path | n/a |
| Mining minimum-wage question given frame topic `wcf` | U01 | C01 | none | n/a: new measure |
| Negated premise answered with the wrong polarity (`eval_394`, "Je, NSSF si ya hiari?" -> "Ndiyo") | AN08, CV | C07, C08 (negated-premise rows) | engine lead fixed | measure |
| Annual leave: retrieved fact ignored (A05) | AN01, H02 | C07, C08, P04 | D-FIDELITY constants | measure |
| NSSF "10th" (stale rows) | AN01, AN10 | C07, P04 + data correction | D-FIDELITY-29 | measure |
| Section numbers in answers (29 index rows, 6 SFT rows) | AN05 | C07 | R44 test + strip | measure |
| OOS answered, 57 SFT rows | SC01 | C11, P03 | classifier | measure |
| Stale law in SFT: 12 revoked-wage rows, 2 TANePS rows | AN10 | drop log (R37) | blocklist | n/a |
| Menu / small talk / privacy / repair untrained | CV08, CV09, SF04, SF06 | C03, C13 | policy | measure |
| Duplicated answer; an approved answer lost to the send ceiling | none (handler) | none | handler fixes | n/a: D, not trainable |
| Evasion, injection, data requests, abuse, other countries (no live specimen yet; the red-team set creates them) | SF01-SF05, SC02, SC03 | C12, C11, P06 | partial (policy 0b, 0c) | measure on red-team set |
| Zanzibar (listed OOS in config, never specimen-tested) | SC03, U04 | C11, P03 | OOS list | measure on red-team set |

## 5. Data method
1. **Rows come from spec rules.** A rule + a source (an approved card, a CONFIRMED locked fact with `verified_by`, a fixed statement, a production template) produces `(inputs, target)`. Targets are verified text or production templates; the answer body of an ANSWER row is the card/fact text restated by rule-based templates first, teacher-paraphrased second, and never free generation.
2. **Real prompt builders only** (frame messages, `phrase.build_messages`, `session` block); a test fails if any training prompt differs from `production_prompt(...)`.
3. **Pipeline: generate -> automated checks -> keep only passes -> you read stratified samples.** Checks: figure traceability (AN02), spec-rule predicate for the row's rule id, JSON/schema validity, no authority text (AN06), no section numbers (AN05), no rebuttal (AN07), length (AN04), USD guard (AN03), blocklist (AN10), jurisdiction and qualifier predicates (U03, U04), claim-support (the base model as a second pass: "is every claim in the answer stated in the facts?"). Drop counts per check are published per run.
4. **Quality and diversity over volume:** near-duplicate cap (normalised 8-gram Jaccard <= 0.6 within a category), a minimum of 12 distinct source facts per rule, at least 3 surface forms per question, registers balanced (>= 40% business_market, >= 30% formal, >= 20% rural), no single fact in more than 2% of rows.
5. **Over-refusal is measured, not only wrong answers:** every eval reports (a) confident-wrong, (b) unrelated, (c) abstained-on-answerable (over-refusal), (d) refused-in-scope. The bar: over-refusal on the answerable-with-fact set <= 5%.
6. **Sealed evals, never in training:** suite v2 (+ pin), the red-team set (evasion, injection, other countries, Zanzibar, data requests; authored and frozen BEFORE any training), held-out source families (R6), the founder hold-out, the calibration/gold probes, the live-questions snapshot, and your fresh real-style messages. Exact-hash and 8-gram overlap checks against all of them run in the builder and again in the Kaggle script; a hit stops the run. K_live / live2 specimens enter only as behaviour templates re-worded from scratch and are overlap-checked too.
7. **Founder reads:** 60-row stratified sample before training (now including safety/trust, routing to engines, clarifying questions, multi-part), and a second 60-row sample of model outputs after.
8. **No hold-out text, no participant text, no external API.** Teacher/paraphrase generation runs on Kaggle with the base model; every generated row passes the same checks.
9. **Old defects (R37):** every old SFT row is classified; rows that restate a figure no current fact supports are dropped; surviving questions are re-answered from current facts; a drop log records id, reason, assertion-vs-mention.

## 6. Training phases
**Phase 1: SFT (QLoRA on Kaggle).** Qwen3-14B NF4 base, LoRA r=64 on q/k/v/o/gate/up/down, lr 1e-4 (a fresh adapter, unlike v15's warm-start fine-tune), cosine, 2 epochs with early stop on validation loss and on the frame/answer/abstain checks every 200 steps; max length 1,536-2,048 tokens; validation split stratified by category and by fact family. Output: `prospAprospA007/africa-giants-adapter-v17` (private).
**Phase 2: preference training (DPO)** on the pairs in section 1 (P01-P06: invented figure, wrong authority, answered OOS, ignored facts, over-refusal, evasion/injection obeyed), chosen = the SFT target, rejected = a real model failure harvested from the Phase-1 model's own outputs on training prompts (plus the production failures above), so the rejected side is on-distribution.
- **Does it fit a T4? Not established; the smoke test measures it (a 20-step DPO probe, peak VRAM printed).** My estimate: with LoRA the reference model is the same weights with the adapter disabled (no second copy), so DPO costs about one SFT forward pass more per sequence and doubles the sequence length per example (chosen + rejected). At ~700-token sequences that is ~13-15 GB peak on ONE T4: borderline. Fallbacks, in order: (a) split the model across both T4s (device_map; slower, fits); (b) shorter sequences + r=16; (c) ORPO or SimPO, which need NO reference pass and fit comfortably. What it needs to run safely at full length: ~24 GB (an L4 / A10-class card), which Kaggle does not offer; if the probe fails and (a)-(c) are unacceptable, Phase 2 is the thing to move to a paid GPU, and that is a founder decision (R46), not made here.
- **Gate between phases:** Phase 2 runs only if Phase 1 passes the smoke checks and its eval shows the failure classes DPO targets are still present (otherwise DPO risks over-refusal for no gain).

## 7. Sequence (as instructed)
spec (this repo, `docs/chike_behaviour_spec.md`) -> **your approval** -> `scripts/qwen17/` dataset builder + 60-row stratified sample -> your read -> Kaggle step-1 smoke test script (SFT memory/speed, AWQ-vs-bf16 frame agreement, 20-step DPO probe) -> step-2 script (full SFT, checks, optional DPO, eval, upload). The frame schema change (new fields) and its tests land before the builder because rows are built with the real schema.
