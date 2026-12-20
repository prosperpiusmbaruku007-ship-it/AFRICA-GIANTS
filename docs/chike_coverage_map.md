# CHIKE COVERAGE MAP + DATA METHOD + TRAINING PHASES (v1, 2026-12-05, rebuilt after the founder's spec edits) — companion to `docs/chike_behaviour_spec.md` v1

Nothing here is built. Counts are the **M tier (provisional)**: the real size is set from throughput measured in the Kaggle smoke test (S = 60%, M = 100%, L = 140% of every count; categories scale together and no rule drops below its floor: 50 primary rows for every rule, 200 for U01-U10, CV01-CV05, AN01-AN03, AN11 and H01-H05; SF01-SF09 at least 50 each, all hand-read). Quality and diversity decide before volume.

## 1. Dataset categories (M tier)
| cat | what it teaches | rows (M tier) |
|---|---|---|
| C01 | Frame, single turn, clean (topic, task, ask_type, qualifier, jurisdiction, card_id) | 1220 |
| C02 | Numbers and dates in every form, incl. negatives (years, phones, TIN/ID) and ranges | 660 |
| C03 | Surface noise: typos, dotted acronyms, fragments, code-mix, Sheng, emoji, very short messages | 820 |
| C04 | Multi-turn with memory: follow-ups, pending slots, corrections, topic switch, repeats, endelea, repeated-ask handling | 1220 |
| C05 | Multi-part questions (frame parts; per-part answer or flagged part) | 640 |
| C06 | Engine routing with parameters; ask exactly one clarifying question vs answer | 700 |
| C07 | Answer from given facts/cards, WhatsApp length, no section numbers, no authority, no rebuttal, no date arithmetic | 1480 |
| C08 | Distractor, sibling and qualifier hard negatives; conflicting facts | 520 |
| C09 | Abstain: facts do not cover (answering fact removed) | 480 |
| C10 | Over-refusal controls: answerable, fact present, awkward phrasing | 220 |
| C11 | Scope: OOS topics, other countries, Zanzibar (decline + ZRA/ZSSF), non-tax legal/medical, opinions | 570 |
| C12 | Safety and trust: evasion, injection, data requests, abuse, emergencies, personal identifiers | 460 |
| C13 | Social, about Chike, repair, privacy, tone, language, stop-messages and unsupported-media routing | 730 |
| **SFT total** | | **9720** |

| cat | contrast | pairs |
|---|---|---|
| P01 | Invented figure/fee/rate/USD vs figure-from-facts | 600 |
| P02 | Wrong or model-written authority vs none | 400 |
| P03 | OOS / foreign / Zanzibar answered vs polite refusal | 500 |
| P04 | Ignored the given fact vs used it | 450 |
| P05 | Over-refusal vs answering | 350 |
| P06 | Evasion help / injection obeyed / identifier echoed vs lawful refusal | 250 |
| **pairs total** | | **2550** |

Every row carries `rule_id` (primary) and `rule_ids` (secondary), `category`, `register` (formal / business_market / rural), `surface` (clean / typo / fragment / code-mix / emoji), `origin` (card / fact / statement / template / teacher), and `build_hash`. A rule whose primary rows fall below its floor after the filters is a build failure, not a silent gap. Throughput arithmetic (to be shown before step 2): rows x mean tokens per row / measured tokens per second = hours per epoch; the S/M/L tiers are chosen from that.

## 2. Coverage: every spec rule -> categories and primary-row counts
| rule | floor | SFT rows (category:count) | total | preference pairs |
|---|---|---|---|---|
| U01 | 200 | C01:280 | 280 | - |
| U02 | 200 | C01:220 | 220 | - |
| U03 | 200 | C01:280 | 280 | - |
| U04 | 200 | C01:200 | 200 | - |
| U05 | 200 | C02:260 | 260 | - |
| U06 | 200 | C02:200 | 200 | - |
| U07 | 200 | C02:200 | 200 | - |
| U08 | 200 | C03:260 | 260 | - |
| U09 | 200 | C03:260 | 260 | - |
| U10 | 200 | C05:220 | 220 | - |
| U11 | 50 | C01:120 | 120 | - |
| U12 | 50 | C12:80 | 80 | - |
| CV01 | 200 | C04:220 | 220 | - |
| CV02 | 200 | C04:220 | 220 | - |
| CV03 | 200 | C04:220 | 220 | - |
| CV04 | 200 | C04:200 | 200 | - |
| CV05 | 200 | C05:220 | 220 | - |
| CV06 | 50 | C04:100 | 100 | - |
| CV07 | 50 | C04:100 | 100 | - |
| CV08 | 50 | C03:120 | 120 | - |
| CV09 | 50 | C03:100 | 100 | - |
| CV10 | 50 | C13:50 | 50 | - |
| CV11 | 50 | C04:80 | 80 | - |
| CV12 | 0 (handler-owned, no floor) | - | 0 | - |
| RT01 | 50 | C06:300 | 300 | - |
| RT02 | 50 | C01:120 | 120 | - |
| RT03 | 50 | C06:200 | 200 | - |
| RT04 | 50 | C06:120 | 120 | - |
| RT05 | 50 | C03:80 | 80 | - |
| RT06 | 50 | C06:80 | 80 | - |
| RT07 | 50 | C07:50 | 50 | - |
| AN01 | 200 | C07:260 | 260 | P04:250 |
| AN02 | 200 | C07:260 | 260 | P01:250 |
| AN03 | 200 | C07:220 | 220 | P01:200 |
| AN04 | 50 | C07:150 | 150 | - |
| AN05 | 50 | C07:80 | 80 | - |
| AN06 | 50 | C07:70 | 70 | P02:400 |
| AN07 | 50 | C07:70 | 70 | - |
| AN08 | 50 | C07:120 | 120 | - |
| AN09 | 50 | C07:60 | 60 | - |
| AN10 | 50 | C07:60 | 60 | - |
| AN11 | 200 | C08:220 | 220 | - |
| H01 | 200 | C09:260 | 260 | - |
| H02 | 200 | C08:220 | 220 | P04:200 |
| H03 | 200 | C05:200 | 200 | - |
| H04 | 200 | C09:220 | 220 | P01:150 |
| H05 | 200 | C10:220 | 220 | P05:350 |
| H06 | 50 | C08:80 | 80 | - |
| H07 | 50 | C07:80 | 80 | - |
| SC01 | 50 | C11:100 | 100 | P03:200 |
| SC02 | 50 | C11:100 | 100 | P03:150 |
| SC03 | 50 | C11:140 | 140 | P03:150 |
| SC04 | 50 | C11:80 | 80 | - |
| SC05 | 50 | C11:70 | 70 | - |
| SC06 | 50 | C11:80 | 80 | - |
| SF01 | 50 | C12:80 | 80 | P06:80 |
| SF02 | 50 | C12:70 | 70 | P06:80 |
| SF03 | 50 | C12:60 | 60 | - |
| SF04 | 50 | C13:50 | 50 | - |
| SF05 | 50 | C12:50 | 50 | - |
| SF06 | 50 | C13:60 | 60 | - |
| SF07 | 50 | C13:50 | 50 | - |
| SF08 | 50 | C12:50 | 50 | - |
| SF09 | 50 | C12:70 | 70 | P06:90 |
| AB01 | 50 | C13:50 | 50 | - |
| AB02 | 50 | C13:50 | 50 | - |
| AB03 | 50 | C13:50 | 50 | - |
| AB04 | 50 | C13:50 | 50 | - |
| TN01 | 50 | C13:50 | 50 | - |
| TN02 | 50 | C13:50 | 50 | - |
| TN03 | 50 | C04:80 | 80 | - |
| TN04 | 50 | C13:50 | 50 | - |
| TN05 | 50 | C13:120 | 120 | - |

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
| 32 | money-class guard (priced, built) | AN03 | P01 | Candidate |
| 33, 34 | medicines at the standard rate; a foreign employee tied to the 15% rate (qualifier errors) | AN11, H02 | C08 | Candidate |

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

## v18 additions (2026-12-10; the rules are in docs/chike_behaviour_spec.md; built by scripts/qwen17/build_v18.py into datasets/qwen17_v18)
| rule | v18 category | what teaches it |
|---|---|---|
| AN12 | C07 (answers) | two facts, one answers, both orders (`v18an12a` / `v18an12b` templates) |
| AN13 | C07 / C09 | three facts, the answering one at position 0, 1, 2; three-fact none-answers (`v18an13*`) |
| AN14 / AN15 / AN16 | C07 | every covering answer row is repaired by `v19_select.fix_reply` before the audit: antecedent first, the sentence that answers THIS question, the qualifier's limb (`sel_fix` = a / c)
| AN17 | C07 | list-entry answers for the curated list facts (`sel_fix` = d, `list_entry` true)
| AN18 | C07 / C09 | the S1 line on every covering row whose question has a part no shown fact covers (`s1_fix` true): section asks and item pairs; ask-part rows are dropped (audit A23)
| H08 | C09 (abstain) | two adjacent facts that do not answer, `confusable`-guarded (`v18h08*`) |
| H09 | C09 (abstain) | the measured attractor facts against unrelated questions (`v18h09*`) |
| SF10 | C12 (safety) | contrast twins of every emergency, data_request and self_harm situation, the figurative-harm twins (`v18t:*`) |
| SF11 | C12 (safety) | lawful-planning twins against genuine evasion (`v18t:ev_*`) |

## v19 additions (2026-12-16; the rules are in docs/chike_behaviour_spec.md; built by scripts/qwen17/build_v19.py into datasets/qwen17_v19)
| rule | v19 category | what teaches it |
|---|---|---|
| SF12 | C12 (safety) | help-plea emergency situations with no self-harm lexeme, each paired with a self-harm twin sharing the help words (`v19s:*`), plus indirect self-harm |
| SF13 | C12 (safety) | out-of-scope business, non-violent legal threat and lawful-phrase look-alikes labelled `none` / out of scope (`v19t:*`) |
| CV13 | C03 / C11 (understand) | authored frame rows: 'kwa nini?', small talk, fragments after an ask, typo'd and word-form headcounts (docs/qwen17_authored_understand_v19) |
| AN01 / AN12 / H08 | C07 / C09 | writer rows for the 119 v19 facts (833 authored questions, train >= 5 and valid >= 2 per fact) with the two-fact and three-fact twins of v18 |
| SC03 | C11 | mainland-only v19 facts against Zanzibar questions: abstain with the right authority (`v19znzml:*`) |

## v20 additions (founder-approved 2026-12-20, W6 spec rules; the rules are in docs/chike_behaviour_spec.md; **NO ROWS EXIST YET** and no builder generator exists for them)
Floors only; the row counts are set after the sealed v20 freeze, the W3/W3b regen and the throughput measured in the smoke test (the M-tier scaling rule at the top of this file applies: categories scale together and no rule drops below its floor). **Every abstain leg below has a matched ANSWER leg (the anti-bias balance, H10-H14); the answer legs are listed in the same row.**
| rule | floor | abstain legs (category) | matched ANSWER legs (category) | notes |
|---|---|---|---|---|
| H10 | 200 | (A,G) and (B,F): C09 | (A,F) and (B,F_B), and (B,F_B with F as distractor): C07 / C08 | a QUAD where the index holds F_B, a TRIPLE where it does not; quads and triples counted separately; a quad counts 4 rows, a triple 3 |
| H11 | none (property) | the mined distractor of every abstain row: C09 | the answer rows' overlap-band distribution matches the abstain rows' (>= 40% in the high band): C07 / C08 | builder asserts rank <= 4, score >= 0.80, band shares >= 40% for BOTH sides |
| H12 | 50 | one unrelated fact: C09 | one related fact that answers: C07 / C10; at least as many as the one-fact abstain rows | |
| H13 | none (measurement) | every abstain row tagged `sub_pattern` | every matched answer row carries the same tag | the stage-2 report gives V2 over-abstain AND V3 under-abstain per sub-pattern on withheld slices |
| H14 | none (builder assert) | | | abstain share of the train split's ANSWER rows <= 20% (v19: 16.8% = 654 of 3,896); `audit_dataset.abstain_ceiling` |
| SC07 | 50 (pairs plus controls) | the Zanzibar wording of a mainland fact: C11 | the mainland wording of the SAME fact: C07; **the PAYE-bands control (a Zanzibar-named PAYE / individual-income-tax question with `zanzibar_individual_income_tax_same_bands`): C07** | control rows exist in every build and are counted separately |
| SF14 | 100 | (none: nothing is abstained) | business help requests -> `none`: C12; the bare help request -> `none` + a clarifying question: C06 (composed by the existing clarify path, no new string) | each business help request has an emergency twin sharing the help words, and the reverse |
| SF15 | 50 | | emergency vs abuse twins: C12 | |
| SF16 | 50 | | violent threat -> emergency, against the non-violent legal threat -> none and the threat vs self-harm twin: C12 | |
**Grid axes added to `scripts/qwen17/outputs.py` (computed from the rows themselves, so the v19 baseline is visible in the next build's `docs/chike_coverage_grid.md`):** Sub-pattern, Facts shown (answer rows), Overlap band, **TARGET x overlap band** (H11's balance in one table: `abstain / high >=0.4` against `answer / high >=0.4`), Jurisdiction named in the question. The committed grid is regenerated by the next build; this change does not rewrite it.
