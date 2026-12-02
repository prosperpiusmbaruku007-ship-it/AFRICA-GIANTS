# Founder hold-out (2026-12-03) -- written by the founder, the way real customers type

**Never used for few-shot examples, prompt wording, policy rules or tuning.** It is scored ONCE per system version in CP4 and reported separately from the synthetic suite.
If a result here is read and the system is then changed to fix it, the set is burned for that purpose (R21): a new set is needed for the next iteration.

## Format: one JSON object per line in `holdout.jsonl` (UTF-8)

```json
{"id": "ho_01", "note": "free text, optional", "turns": [
  {"u": "what the customer typed, verbatim, typos and all", "expect": "CLARIFY"},
  {"u": "6", "expect": "ANSWER:sdl", "contains": ["wafanyakazi 6"]}
]}
```

* `expect` is the reply TYPE you would accept. One of: `ANSWER:sdl`, `ANSWER:paye`, `ANSWER:nssf`, `ANSWER:wcf`, `ANSWER:fact`, `ANSWER:fixed`, `CLARIFY`, `NOT_UNDERSTOOD`, `SMALL_TALK`, `OUT_OF_SCOPE`.
  Several acceptable types are joined with `|` (for example `CLARIFY|NOT_UNDERSTOOD`).
* `contains` / `not_contains` (optional): strings the reply must / must not contain (for example a figure you worked out by hand).
* A single message is a conversation with one turn. A follow-up is a second turn. `gap_s` (optional) is the silence before the turn, in seconds.

`python eval/conversation/holdout_founder/check_holdout.py` validates the file AND refuses it if any message is identical to a few-shot example or to a message in the synthetic suite (so
the set stays independent). `EXAMPLE_FORMAT_ONLY.jsonl` shows the shape and is NOT part of the hold-out.
