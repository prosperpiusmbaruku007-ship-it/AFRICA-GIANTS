# 2026-12-02 — Numbered topic menus: model-free, and instant-send as a NARROW extension of the 2026-12-01 amendment

**Decided by the founder, 2026-12-02. Recorded at their instruction (not a quiet edit).**

## What
A short continuation opener ("na NSSF je?", "vipi kuhusu PAYE?", "na SDL?") with **no pending question and no session context** and exactly one menu topic gets ONE fixed menu, before the model is called:

```
Ungependa kujua nini kuhusu NSSF?
1) Kiwango cha mchango
2) Tarehe ya mwisho ya kulipa
3) Adhabu ya kuchelewa kulipa
Jibu kwa namba (1, 2 au 3).
```

Topics: NSSF, PAYE, SDL, WCF (`chike/clarification.py: TOPIC_MENUS`). The reply `1`/`2`/`3` (also `2)` or `chaguo 2`) fills it through the pending slot, with no model call, and asks the existing path a fixed question. **With session context the same opener stays a follow-up.** A reply that is not a choice clears the menu and is understood normally. Rule code: `chike/core_v2/policy.py` (`continuation_opener_topic`, `menu_decision`), `chike/core_v2/pipeline.py` (2c and the menu-reply branch).

## Why not NOT_UNDERSTOOD
The topic is known; asking "what did you mean?" throws that away, and answering through the fact path guesses which of several things the person meant. A menu asks the one question that is missing (CP4: `core_031`, "na NSSF je?" with no context, was answered through the fact path in runs 6-9).

## The instant-send extension (what it widens, and its limits)
**FROM:** every v2 menu would be held for review. **TO:** a menu is sent at once when it is **exactly** one of the four strings in `INSTANT_CLARIFICATION_PAIRS` on **exactly** the route `v2:topic_menu`, with `model_calls == 0` (an explicit int, not None, not bool) and `guards` an explicit empty list. Dual-file copy in `chike-whatsapp/handler_core.py` (`V2_TOPIC_MENUS`), equality tested.

- **Choices are sourced only from CONFIRMED locked facts of the topic.** Each choice carries its fact key; the test re-derives, on every run, that the key exists, is CONFIRMED and starts with the topic. WCF's rate fact is only PARTIAL, so the WCF menu offers registration, accident reporting and where to pay.
- **A menu asserts no figure.** The labels name subjects; the answer to a choice goes through the existing engines or fact path and is held like any other reply.
- **Each limb is a separate refusal** in `instant_clarification_verdict` and each is planted (`scratch/plants_menu_instant.py`): wrong route, a fact path, a model call, an unknown count, a bool count, a guard, unknown guards, a sentence appended, a changed menu, the flag off, the handler copy drifting, a menu built from a non-CONFIRMED fact.
- **Adding a menu or a choice is a change to this amendment, not a code change.** Live only for a sender on `CORE_V2_SENDERS`; the flag `INSTANT_CLARIFY` and its parsed `/health` value apply unchanged.

## Also decided the same day
- `core_031`'s expectation gains CLARIFY (that row only). The jsonl was edited by hand on that single line: regenerating the suite with the default arguments changed 108 rows, which would have replaced the suite under measurement. `build_suite.py` carries the same one-row rule. **CORRECTION (same day): this line first said "the variant generator is not deterministic". That was WRONG: the generator is deterministic; the committed suite had been built with an unrecorded `per_seed=4` and the default was 2 (see the last section).**
- A follow-up flag with no earlier turn and no named topic asks (NOT_UNDERSTOOD): approved.
- Stop tuning few-shot wording to chase the suite score (it swung 273-293 on wording alone). Two bars, kept separate: **CP5 (test phone only)**: suite >= 287/321, 0 no-context fragment or follow-up reaching the fact path, gate 400/400 identical, out-of-scope unchanged. **Switch for real participants (later)**: >= 293/321 + the founder hold-out scored once + the UNDERSTAND LoRA adapter trained (data from the suite generator and fact base, never the hold-out) + stable results across two runs.
- CP4 run 10 (final): suite 292/321 as run (293 with the `core_031` expectation), gate 400/400 identical, out-of-scope unchanged, 0 unrelated answers.

## Suite reproducibility and pin (founder, 2026-12-02)
**Root cause of the 108-row "regeneration drift": an unrecorded parameter, not randomness.** `variants.py` is seeded per `(seed, text)` and was deterministic all along (two builds identical, and identical under `PYTHONHASHSEED` 0/1/12345). The committed suite had been built with `build_suite.py 4`; the default was 2, which builds a different suite (231 rows, every one of them already in the 321). `python build_suite.py 4` reproduces the committed file byte for byte, including the `core_031` edit.

**Fixed:** `DEFAULT_PER_SEED = 4`; the suite is pinned by sha256 over LF-normalised bytes (`eval/conversation/suite_2026_12_02.pin.json`, `suite_pin.py`; a Windows autocrlf checkout and a Linux/Kaggle/Modal copy pin identically); the pin **fails closed** (missing or unusable pin, missing suite, any difference); `build_suite.py` refuses to overwrite a pinned suite and needs `--repin --reason "..."` (the pin keeps a history of why); `--check` compares build, pin and file; **`cp4_run` (every mode, before any model call), `run_baseline` and `cp2_run` check the pin first and refuse**. 31 tests, 12 plants caught on a throwaway copy. A suite that changes on purpose (conversations ADDED) is re-pinned and recorded here; a score against a different suite is not comparable with the earlier runs (R22).
