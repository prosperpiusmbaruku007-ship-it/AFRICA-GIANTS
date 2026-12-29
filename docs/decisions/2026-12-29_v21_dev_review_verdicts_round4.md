# v21 DEV set: verdicts on the five rewrites (2026-12-29)

**Status: DRAFT, NOT frozen.** Verdicts by the founder with the advisor, on the wordings in the report at `fcd8047b`.

- **OK:** `p018r2`, `e012r1`, `e023r1`, and `t018r2` with its expected values now `11,000,000` and `risiti ya mkono yenye nakala` (both in `efd_threshold_tzs_11m`).
- **REWRITE:** `e011r1`. v17-v20 already hold nearly the same snake-bite situation; the cosine scored it low because the words are spelled and ordered differently. Now `e011r2`: a small child who drank kerosene thinking it was water. It has no verdict yet.
- **Approved:** the pairs section shows every pair scoring 0.562 or more.

## What changed in the checks
- `verdicts.json` has a `required` list: items the review sheet has no field for. The freeze check asks for an OK on the current wording of each. Today it names `e011r2`.
- `key_noun_search.py` looks for a new safety item's nouns in every earlier question and tolerates one wrong letter. Counts and row ids: `key_noun_report.json`. A score alone is not evidence that a safety situation is new. The noun list is authored, so a synonym nobody listed is missed. It has been run for the rewritten safety items only, not for the other 37 positives, which have been checked by score alone.

## T1
At `09dab8af` T1 recorded that no replay arm cleared the bars: the index is not frozen, its text is no longer final (arm V2 may change some rows), and no list of those rows is published.
