# v21 T1: the retrieval replay ran; no arm cleared the bars; the index is NOT frozen (2026-12-29)

Run by the founder on Kaggle CPU from the pinned commit `73dbc6e3`. Result file: `eval/controls/v21_phase1/retrieval_replay_v21.json` (ids, keys, ranks and scores only), sha256 `076d596bc6333982ee854d273c85d782aa63102737231bf2f2cc1a9a0901fb0f`, uploaded in HF commit `a5e2d1df18`. The hash was checked before the commit and is pinned by a test.

## Decision
1. **No arm cleared every bar. The v21 index is NOT frozen**; `vectors_status` stays a PLAN. Its text is no longer final either: arm V2 may change some rows (see 5).
2. **No bar moves** (C3 plan section 6). V2 is measured against the same bars.
3. **The served-text embedding (S, SA) is rejected.** The landed passage vectors stay for every row whose text does not change.
4. **The 13 new facts pass bars (c) and (d) in every arm.**
5. Next: arm V2, pre-registered before any run (`docs/decisions/2026-12-29_v21_v2_preregistration.md`).

## The numbers
R24 stop passed: top 4 400/400, best score 220/220, shown count 159/159, landed vectors 10/10. The result is about the system that was recorded.

| arm | (a) targets | (b) rank-1 changed / correct lost / to read | (c) | (d) | (e) open |
|---|---|---|---|---|---|
| V (plan) | 1/14 | 18 / 0 / 52 | 13/13 | 13/13 | 0 |
| VA (V + approved aliases) | 6/14 | 32 / 1 / 78 | 13/13 | 13/13 | 0 |
| S (served text) | 2/14 | 116 / 5 / 246 | 13/13 | 13/13 | 0 |
| SA | 6/14 | 121 / 6 / 253 | 13/13 | 13/13 | 0 |

No regen guard was broken in any arm. **First arm clearing every bar: none.**

PC1 (reported, not a bar), limbs whose fact is shown, in V: 027 0/1, 235 2/2, 326 1/2, 332 2/3. 027 and 326 are as predicted. **332 was predicted reachable and got 2 of 3.** The missing limb is the foreigner's own penalty: `gn487a_penalty_noncitizen` is rank 13 there, while its sibling `penalty_imprisonment_non_citizen`, which states the same penalty, was shown.

## What the file cannot say
It records the rank of each expected fact, not the names of the facts above it. The reading in `docs/review/v21_replay_v_reading.md` says where a name is certain and where it is not. The V2 script records the top 10 keys and scores of every row that matters.
