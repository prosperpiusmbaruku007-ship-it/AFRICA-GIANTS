# 2026-12-01 — instant clarification (C), clarification memory (A), headcount parsing (B), SDL rate line (D)

**Founding specimen (live, 2026-11-30, founder's test phone):** "nna wafanyakayi 6 natakiwa kulipa sdl" -> clarification "how many employees?" (held, acked, `model_calls 1`); the reply "6" -> a new context-free question
("Thibitisha na TRA", fact path, held, acked); a reviewer hand-wrote the answer. Stored rows read read-only from the transcript Dict.

## Diagnosis
- **B:** `wafanyakayi` (a one-letter typo of the noun) was not in `swahili_numbers._PEOPLE_NOUN`; every `parse_count` pattern needs a people-noun beside the number, so the stated count was invisible. Spelled correctly it parses 6 and the
  existing engine answers ("Hapana. SDL haihusiki ...").
- **A:** no per-sender state existed anywhere in the orchestrator or handler; a bare number is `detect_intent == none` -> fact path with no context.
- **C:** the clarification was `engine:sdl:ask` with `model_calls 1`: the extractor's model fallback ran for the headcount. Supervised mode holds every answer; the ack comes from the held-question rule.

## Decisions (founder, 2026-12-01)
1. **C approved, narrow:** closed table of fixed strings; `model_calls == 0`; no guard fired; only figure a locked fact; everything else still held; count fields by the deterministic parser only; instant sends logged and counted. **Recorded as a founder
   amendment in CLAUDE.md (2026-12-01) and void-list item 8.**
2. **D:** the below-threshold SDL answer ends "Ukifikia wafanyakazi 10 au zaidi, SDL ni asilimia <rate> ya jumla ya mishahara." with the rate read from `rates.SDL_RATE` (locked fact `sdl_rate`; the engine cannot read `locked_facts.json` at runtime, so the
   constant is the single source, pinned to the fact by test, and the text follows the constant by test).
3. **A:** completion = the ORIGINAL question wording + the filled value, through the normal path.

## What was built
- `chike/swahili_numbers.py`: noun list gains wafanyakayi, wafanyakaz, `wafanya kazi`, staff, employees, employee (an explicit list, not a fuzzy match).
- `chike/extraction.py` + `orchestrator._answer_applicability`: `deterministic_only` for the SDL headcount.
- `chike/clarification.py`: `INSTANT_CLARIFICATION_TEXTS`. `chike/rules_engine/sdl.py`: the rate line.
- `chike-whatsapp/handler_core.py`: `instant_clarification_verdict`, `parse_instant_clarify`, the slot logic (`make_slot`, `slot_fresh`, `complete_slot`), `deliver` branch, FUTA purge of `clarify_slots`, `instant_clarification_sent` in the answer-path summary.
- `chike-whatsapp/modal_whatsapp.py`: `CLARIFY_SLOTS` Dict, slot read/consume/write around `deliver`, `INSTANT_CLARIFY` setting + `/health`, FUTA store.

## Limits stated plainly
- **Slot kinds are two: `count` and `amount`**, recognised from the EXACT copy of the question we sent. Residency, period ("per day?"), sector and the like get no slot (a bare number does not answer them): the next message is treated normally.
- **A slot is created when the clarification is drafted, not when it is delivered.** The SDL count question is instant, so the two coincide. An `amount` question is held for review; a participant answering after the reviewer's median delay (~12 min) is inside
  the 30-minute window, one answering after the p90 (~84 min) is not. A reviewer who edits the question text does not change the slot kind.
- **Without a figure or an explicit SDL-applicability ask, "natakiwa kulipa sdl" still routes `none` (fact path)** (routing needs a number or an ask); not changed here.
- **No ack is sent for an instant clarification that arrives inside 12 s.** On a cold start the ack ladder (12 s) still fires before the clarification: a model-free answer is still computed on the GPU container.
- Reviewer cards for a completed slot show the COMPLETED question; `typed` holds what the person actually sent.
