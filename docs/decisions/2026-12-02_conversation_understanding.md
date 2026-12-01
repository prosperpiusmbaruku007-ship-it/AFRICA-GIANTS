# 2026-12-02 — How Chike understands a conversation: inventory, baseline, proposal

Status: **Step 1 (inventory) and Step 2 (suite + baseline) are DONE. Step 3 is a PROPOSAL; nothing in it is built and nothing here changes production.** Founder's brief: Chike treats every message as an isolated keyword
query; real users send fragments, follow-ups, typos, corrections, two questions at once, Swahili-English mixing and small talk.

## 1. Inventory: what handles "understanding" today (read from the code, 2026-12-02)

| layer | where | what it does | what it cannot do |
|---|---|---|---|
| normalisation | `chike/swahili_numbers.py`, `routing.py` cue lists | amounts (`laki nane`, `milioni 2`, `800,000`), small spelled counts up to `ishirini`, an EXPLICIT list of people-nouns (`wafanyakayi`, `wafanya kazi`, `staff` added 2026-12-01) | any typo not on a list; `kumi na 2`; `8m`/`500k`; there is no general variant map and no edit-distance |
| routing | `routing.detect_intent` (~2,700 lines of regex/cue lists) | one message -> one of ~20 routes (sdl, paye, nssf ... or `none`) | it reads ONE message. `none` falls to the fact path, i.e. the MODEL answers whatever it was given |
| decomposition | `chike/decomposition.py` | splits one message on `?`, connectors, enumerations; `_merge_dependent_fragments` glues a fragment to the part BEFORE it **inside the same message** | nothing across messages |
| clarification memory | `handler_core.make_slot / complete_slot` (2026-12-01) | two kinds only: `count`, `amount`; recognised from the exact copy we sent; 30 min from DELIVERY; FUTA-covered | residency, period, sector, "which of these?" asks have no slot; no topic memory; no facts remembered |
| extraction | `chike/extraction.py` | deterministic first, model fallback for roles; the SDL headcount is deterministic-only since 2026-12-01 | a stated fact is forgotten after the turn |
| answers | engines, fixed statements, fact path | engine text is model-free since 2026-12-02; facts are retrieved then GENERATED | a fragment with no route is answered by the model with whatever the retriever returns |
| small talk | none | "asante", "sawa", "wewe ni nani?" take the fact path | n/a |
| session memory | none beyond the slot | | follow-ups ("kwa 15?"), corrections ("si hivyo, ni 8"), "kwa nini?" |
| review card | question text + draft | shows the (completed) question | the reviewer cannot see what was UNDERSTOOD |

## 2. Failure classes, with the real examples that exposed them

1. **Fragment with no context answered by the model.** 2026-12-01 12:36: a bare "6" was answered with a GN487A paragraph and approved by mistake. 2026-11-30 13:11: a bare "6" got "Thibitisha na TRA".
2. **Typo hides a stated fact.** 2026-11-30: `nna wafanyakayi 6` (one letter) -> the headcount was invisible -> a clarification for something already said. Today's baseline: 40 typo variants of the same sentences, **half** still fail; `wafanyakaazi 6` as a slot reply never fills.
3. **Context lost between messages.** The reply to a clarification was a new question (fixed 2026-12-01 for two kinds only). Follow-ups and corrections are not understood at all (baseline 0/46 and 0/25).
4. **The engine answered a different question than the one asked.** PAYE computed on a TOTAL payroll as if it were one salary (2,228,000 on 8,000,000); an SDL verdict with no amount although the payroll was stated. Both fixed 2026-12-02; both were found by reading rows, not by any automated column.
5. **Duplicate and noisy answers.** Approved answer = a model sentence + the engine statement, twice. Fixed 2026-12-02 (engine answers are the engine's text alone).
6. **Small talk has no path.** 17/17 small-talk turns reach the fact path.
7. **Code-switching.** `my staff are 12, SDL inatakiwa?` 4/19 pass.
8. **A send that fails is a lost answer.** 2026-12-01: the send ceiling (20/hour/recipient) refused an approved answer; it was never delivered. Outbox built 2026-12-02. (The founder believed the bridge flapped: the stored error was the ceiling and the bridge showed `disconnects_24h 0`.)
9. **Residual found by the baseline:** `sina wafanyakazi` (no employees) re-asks the headcount instead of "Hapana"; the SDL applicability branch never reads the stated zero.

## 3. Baseline (Step 2, measured BEFORE any fix of this class)

Suite: `eval/conversation/suite_2026_12_02.jsonl`, **321 conversations (119 authored, 202 generated), 455 turns, 14 classes**; the expectations are the TARGET behaviour of the proposal below, not a description of today.
Generator: `eval/conversation/variants.py` (deterministic, seeded; drop-vowel, transposition, doubled/dropped letter, neighbour substitution, truncation, digraph, split, case noise, code-mix, number forms).
Harness: `eval/conversation/run_baseline.py` replays each conversation through the handler's slot logic and the REAL orchestrator (model replaced by a marker).

| build | conversations fully correct | turn type correct | turn fully correct |
|---|---|---|---|
| **production `307637e`** | **122/321 (38.0%)** | 239/455 (52.5%) | 216/455 (47.5%) |
| working tree with the 2026-12-02 fixes | 148/321 (46.1%) | 252/455 (55.4%) | 246/455 (54.1%) |

| class | conv | prod pass | tree pass | what it gets instead |
|---|---|---|---|---|
| A fragment answers a clarification | 57 | 29 | 38 | typo'd nouns/number forms fall to the fact path |
| B fragment, no context | 14 | **0** | **0** | the fact path (model) |
| C follow-up | 46 | **0** | **0** | the fact path |
| D correction | 25 | **0** | **0** | the fact path |
| E two questions | 16 | 10 | 10 | |
| F typo | 40 | 19 | 19 | |
| G code-mix | 19 | 4 | 4 | |
| H small talk | 17 | **0** | **0** | the fact path |
| I out of scope | 6 | 2 | 2 | the fact path |
| J PAYE total | 16 | 0 | 16 | fixed by the 2026-12-02 guard |
| K live exchanges | 6 | 3 | 4 | |
| L fixed statements / M facts | 55 | 55 | 55 | unchanged: the understanding must not break what works |

**What this measures and cannot.** It measures whether a turn reaches the intended reply TYPE and, where deterministic, the content. It cannot grade the model's wording: a turn that lands on the fact path is "the model decides", which passes an
ANSWER:fact expectation and fails everything else, because the model is then free to answer anything (it did, with GN487A). Today's system has no NOT_UNDERSTOOD, SMALL_TALK or CONFIRM reply type at all.
R22/R21: authored by the person who proposes the fix, so a clean score is a floor, and the generated half shares vocabulary with the authored half by construction.

## 4. PROPOSAL: understand, then compute (not built; needs approval)

```
message --> 1 normalise --> 2 pending question first --> 3 understand-in-context (frame) --> 4 validate --> 5 policy --> 6 answer (+ assumption restated) --> 7 session memory
                                                                                                                 \--> 8 small talk (model-free)       9 reviewer card shows original + frame
```
1. **Normalise.** An explicit, versioned variant map (typos, SMS forms, `mshara`, `lesen`, `wafanyakayi`), number words and forms (`kumi na 2`, `8m`, `500k`) to digits, code-switch tidy (`staff`, `salary`, `payroll`). Grown from real transcripts and from the generator's failures; every entry has a test. Edit-distance only as a SUGGESTER to a human (a loose automatic match deletes findings silently, R39).
2. **Pending question first.** Every clarification DECLARES its missing field and the parser that fills it (today only two kinds do). The next message is tried as the answer; anything that is clearly a new question clears it.
3. **Understand in context.** A model turns the last few turns plus the new message into a STRUCTURED FRAME: `{topic, task, slots, missing, is_followup, correction_of, confidence}`. **Understanding only: no answer text and no facts.**
4. **Validate.** Every number in the frame must appear in the user's messages (or be a deterministic function of them); the topic must be one we support; otherwise clarify. This is the guard against a model "understanding" a figure into existence (the founding defect of D-FIDELITY).
5. **Policy.** Complete -> engines / fixed statements / guards. Missing slot -> instant clarification (model-free, closed table). Ambiguous -> confirm with NUMBERED choices. Unsupported -> polite out-of-scope. Not understood -> "Samahani, sijakuelewa vizuri ..." plus one example. **Never an unrelated or vague answer to a fragment.**
6. **Answers restate the assumption** ("Kwa wafanyakazi 6: ...") and may offer ONE next step.
7. **Session memory per sender** (~30 min, FUTA-covered): topic, stated facts, corrections overwrite. This replaces the slot Dict, it does not sit beside it.
8. **Small talk** is model-free polite replies, not review items (so they stop consuming reviewer attention and the send ceiling).
9. **The reviewer card shows the original message AND the interpreted frame**, so a reviewer can catch a misunderstanding, not only a bad sentence.

**R7 interaction (stated, not assumed).** Supervision stays: every model-written reply is read by a reviewer. A frame is not a reply, but a wrong frame produces a confident wrong ANSWER from an engine, which is the harm R7 exists to prevent: that is why step 4 (validate) is not optional and why the frame is shown on the card. New unreviewed-send classes (small talk, NOT_UNDERSTOOD, CONFIRM) would each be a founder amendment of the same kind as the 2026-12-01 one, and would be a closed table of fixed strings.

### Model options for step 3 (NOT measured; a recommendation by data is not yet possible)
| option | frame accuracy | latency | cost / message | notes |
|---|---|---|---|---|
| A. current adapter (`africa-giants-adapter-v15`) with a prompt + few-shot | **unknown** | warm ~3-9 s on the same GPU (measured for answers) | ~$0 incremental when warm | it was trained to WRITE answers; instruction-following for a strict JSON frame is unmeasured and I expect it to be the weakest of the three |
| B. a stronger open instruct model on the same GPU class | **unknown** | one more cold start / model load; T4 memory may not fit two 8B models | extra GPU time | needs its own image and a memory budget |
| C. a small hosted API model | **unknown** | ~1 s | per-message API cost | **DATA-PROTECTION FLAG:** messages leave our infrastructure, can carry business figures, and are linked to a phone number we hash. Needs your decision and a disclosure change (the first-contact text promises how messages are used) before ANY message is sent to a third party. I will not send participant text anywhere without that. |

**Proposed measurement (needs your approval for the GPU/API spend):** build a FRAME gold file from the 321 conversations (expected topic/slots per turn), run A and B on a Modal GPU and C only on the AUTHORED, non-participant text, score frame accuracy, validated-frame accuracy (after step 4), latency and cost per message; report per class, with the zero-fabricated-figure rate as the gate (a model that invents a number fails regardless of accuracy). Recommend only after that.

### Build order if approved (each step shipped and measured on the suite before the next)
1. B/H/O first (no model needed): NOT_UNDERSTOOD, SMALL_TALK, CONFIRM as model-free fixed replies, gated by the deterministic fragment detector. This alone targets the 0% classes and removes the GN487A-to-"6" failure.
2. Normalise (variant map + number forms) and the declared-slot registry (class A, F, G).
3. Session memory + follow-up/correction handling for the two engines that matter (SDL, PAYE): deterministic frame first (regex over the stored session), model frame only for what the deterministic one cannot read.
4. The model frame (step 3 of the pipeline) behind the validator, on the measured model.
5. Card shows the frame.

## 5. Process rules proposed with this (also in CLAUDE.md as R45)
- **Every live misunderstanding becomes a permanent conversation test, the same day**, in `eval/conversation/build_suite.py` (class K_live), with the live exchange verbatim and the TARGET behaviour as the expectation. The suite file is append-only.
- **A demo is rehearsed first:** `python eval/conversation/demo_rehearsal.py` prints the health snapshot (builds, flags, queue, bridge), runs the live exchanges through the deployed inference, and prints the exact messages to send from the phone with what each must produce.
