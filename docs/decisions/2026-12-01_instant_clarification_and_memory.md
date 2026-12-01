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
- **No ack is sent for an instant clarification that arrives inside 12 s.** On a cold start the ack ladder (12 s) still fires before the clarification: a model-free answer is still computed on the GPU container.
- Reviewer cards for a completed slot show the COMPLETED question; `typed` holds what the person actually sent.

## Follow-ups approved with the push (founder, 2026-12-01)
1. **Routing gap closed:** "Natakiwa kulipa SDL?", "nalipa SDL?", "Nina wajibu wa kulipa SDL?", "tunalipa SDL?" now reach `engine:sdl:ask` (the instant clarification). **The first draft was wrong and the corpus sweep could not see it (R17):** adding the forms to the shared
   `_OWN_OBLIGATION` list diverted "Natakiwa kulipa SDL ngapi?" (a how-much ask), "Natakiwa kulipa SDL, na nikichelewa nitatozwa nini?" (a second question whose half would be dropped) and "... kwa wafanyakazi wa nyumbani?" (an unsettled nuance the fact path carries).
   The forms now count only as a SHORT SINGLE FIGURE-FREE ask (<= 6 words, no comma/semicolon/digit, no how-much/when word) and are word-bounded against the third person ("anatakiwa kulipa"). Corpus sweep (`eval/results/sweep_routing_bare_applicability_2026_12_01.json`, 2,707
   questions, before = the previous commit): **2 diversions, both read**: `Je, nalipa NSSF?` -> the NSSF applicability statement ("Ndiyo. NSSF haina kizingiti ...", correct, same as the comma-less form that already routed) and `Wafanyakazi wa muda (part-time) 4 na wa kudumu 8 — nalipa SDL?` -> the instant
   headcount question (two stated groups are never summed, existing never-guess; it now asks, and the reply "12" completes it). 23 authored probes (`tests/test_routing_bare_applicability.py`), 9 plants caught.
2. **Slot clock starts at DELIVERY:** an instant send stores the slot delivered; a HELD clarification is stored UNDELIVERED (not fillable, not consumed by an unrelated message, dropped after 24 h) and the 30 minutes start when the reviewer's approval is SENT (`_slot_after_review_send`,
   in `_decide_and_send`, the one place both the page and a TUMA reply go through); a reviewer edit that no longer asks the same thing drops the slot.
3. **Variant spelling and number words confirmed** end to end and as slot replies: wafanyikazi, sita, kumi, kumi na mbili, ishirini (`tests/test_clarification_slot.py`); no code change was needed.
