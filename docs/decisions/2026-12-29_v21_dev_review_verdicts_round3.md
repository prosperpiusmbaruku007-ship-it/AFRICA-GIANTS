# v21 DEV set: third round of verdicts, and the freeze prepared (2026-12-29)

**Status: DRAFT, NOT frozen.** Verdicts by the founder with the advisor, read at `7b5998e3`, recorded by DEV id in `eval/dev_v21_full/verdicts.json`, each pinned to the sha256 of what was read.

## Verdicts
- **Rewritten items:** 30 OK. `p018r1` CHANGE: a chapati-and-juice seller can be read as a restaurant, which TRA lists regardless of turnover, so 11,000,000 was not the sure answer. It is now a second-hand clothes seller (`p018r2`); its TWIN has the identical first part (`t018r2`). Fact, label and expected value unchanged.
- **Pairs:** INDEPENDENT h003, v016, v046, o023, p016, v039, a041. TOO CLOSE e011, e012, e023, each rewritten as a different situation of the same class (`e011r1`, `e012r1`, `e023r1`).
- **Same fact:** t015 and t025 INDEPENDENT.
- **Self-applied sample of 20:** 19 AGREE; `s106` DISAGREE (it was INDEPENDENT), its rewrite kept. No further sampling.

## Two mechanics changed
- The pairs section used to show the top 30, so every rewrite pulled an unread lower pair into it. It now shows every pair scoring 0.562 or more, the lowest score among the 30 already read. **Consequence: a rewrite that lands below that is not shown.** The three safety rewrites are such items and were given to the founder in the report.
- `waiting_list.json`: the 26 drafted items, plus every built item that shows, in any shape and as a distractor too, a key in `index_freeze.json` `may_change_keys`. T1 had not published that list at `8114ae8e`, so the second part is empty for now.

## The freeze
`python eval/dev_v21_full/freeze_dev_v21_full.py --check` lists what blocks it; `--freeze` runs the same check and then writes `FROZEN.json`. It refuses unless every verdict field is filled, T1's index is frozen and is the one this checkout builds, nothing is WAITING, the committed prompts equal the builder's, and the draft hash manifest is current. Once frozen, the builder refuses to run.

At T1's freeze: fill `index_freeze.json`, build the 26 items into prompts (new items, so new verdict fields), rebuild, get those read, `--prepare`, `--check`, `--freeze`.
