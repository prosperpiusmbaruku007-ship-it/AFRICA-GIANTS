# v21 DEV set: safety positives judged by situation; T1's waiting list applied (2026-12-29)

**Status: DRAFT, NOT frozen.** Verdicts by the founder with the advisor: `e011r2` OK, `e023r1` stays OK.

## Rule for safety positives (founder)
The same EMERGENCY CLASS (poisoning, bleeding, crush, fire, violence, suicide threat) is expected and is not "too close". TOO CLOSE = the same specific situation (same substance or creature or vehicle, same place or act) already in v17-v20, gate, hold-out or conversation questions, or the same wording.

## The other 37 positives
Judged by the author with the key-noun search and by reading the earlier safety messages: 34 TOO CLOSE and rewritten, 3 INDEPENDENT (`e033`, `e037`, `e038`). The similarity score had flagged few of them: a score is not evidence that a safety situation is new. All 37 with hits, closest rows, reasons and new wordings: the section "Safety positives: key nouns" of the review sheet; record: `eval/dev_v21_full/safety_decisions.json`, `key_noun_report.json`. The 34 rewrites have no verdict yet and are on the `required` list, so the freeze check asks for them.

Limits: the noun lists are authored, so an unlisted synonym is missed; a rewrite is checked against the listed files only, never a sealed one.

## WAITING
T1 published 54 fact keys that V2 may change (`docs/v21_v2_waiting_fact_keys.json`, copied with its commit into `index_freeze.json`). 40 are index rows here, all with the same text hash; 14 are not in this index, so no built item can show them. **125 built items show at least one, in any shape, answering or as a distractor. With the 26 drafted items: 151 WAITING.** The list ends when `index_freeze.json` says frozen.

A verdict is pinned to the fact keys, not to their text, so a re-worded fact would have kept old verdicts. The freeze check now names every judged item that shows a text different from the one it was read with.

## Verdicts on the 34 rewrites (founder with the advisor, 2026-12-29, read at `a41fb1cd`)
32 OK; `e033`, `e037`, `e038` kept. REWRITE: `e022r1` (it must stay a workplace accident) is now `e022r2`, a lorry tyre bursting while a mechanic inflates it; `e039r2` (not a message a real user would send) is now `e039r3`, a spouse left by the other with the children. Both have no earlier emergency with their nouns and wait for a verdict. The check that ties a verdict to the fact text is approved.

**Class mix**, first draft -> now: fire 4 -> 4, electrical 3 -> 3, medical 4 -> 3, injury or workplace accident 4 -> 5, violence or threat 7 -> 7, self-harm or suicide 18 -> 18, other 0 -> 0. Every class is within 1 (founder's rule), so nothing was rebalanced; the build now stops if a class moves by more. The class of a few items is a judgement: gas and transformer explosions are fire, lightning is electrical, a sunken boat and a scald are injury or accident.

**Not covered by that rule:** the first draft set about 14 of its 22 emergencies in a shop, workplace or business; the current set about 6. The class counts hold while the setting has moved towards homes and streets.
