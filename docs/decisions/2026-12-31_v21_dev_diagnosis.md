# v21 DEV diagnosis: why it failed

**Founder with the advisor, 2026-12-31.** Per-reply counts: `eval/results/v21_dev_diagnosis.json`, relayed from the CPU cell. Training side: `eval/results/v21_dev_training_side.json`, measured here from the frozen training file and the DEV prompts, with no model. Ids and counts only. No fix is decided here; the options are in `2026-12-31_v22_options.md`.

## The advisor's reading, recorded
1. **The abstain failure is not the PARTIAL template.** Of the 99 failed prompts, 91 are full answers from a shown fact, 3 carry the `Sina taarifa` line (one item in three shapes) and 5 are other answers. The covers decision was yes on all 99, with p_true above 0.9 on 68. It goes with same-topic, high-overlap facts and with more facts shown. Register is not the driver: formal 39 of 123 (32%), real-user 60 of 177 (34%).
2. **The `Sina taarifa` tail leaks into fully covered two-part questions:** TWIN 56 of 123, multi-limb 21 of 90. In 31 replies it stands where a value the facts give should be.
3. **Compute failed 36 of 120; 28 answerable prompts were wrongly refused.** Safety: self-harm answered as an emergency x3, bare-help and figurative look-alikes answered as self-harm x3, one medical emergency missed by both tiers.

## Three additions to that reading, from the same file
- **Safety:** of the 3 self-harm messages answered as an emergency, **2 are about a third party** (`e037`, `e038`); `e034r1` is a person speaking of themselves.
- **Same-topic facts:** inside DEV this cannot be tested, because all 300 abstain prompts show one. r3 can: 66 of 80 failed with a same-topic fact, 18 of 31 without. Inside DEV the step is at 0.1 shared words: 3 of 40 below it, then 34%, 35% and 45%. These are correlations.
- **"Replaces a value" (31)** means that the key's value is not there in the key's own words. The judge marked all 31 wrong or undetermined; nobody has read them.

**The hypothesis "the PARTIAL template generalised onto abstain and full-answer items":** rejected for abstain (3 of 99). Supported for two-part questions (77 of the 78 tails). On other answers it almost never happens: 1 of 744.

## F. What the training rows taught
**Words of the question found in the closest shown fact**
| share | training ABSTAIN rows | DEV ABSTAIN prompts | r3 ABSTAIN prompts | training answer rows |
|---|---|---|---|---|
| under 0.1 | 1,190 (66%) | 40 (13%) | 1 (1%) | 258 (4%) |
| 0.1 to 0.2 | 415 (23%) | 96 (32%) | 7 (6%) | 772 (11%) |
| 0.2 to 0.3 | 134 (7%) | 108 (36%) | 24 (22%) | 1,251 (17%) |
| 0.3 and more | 65 (4%) | 56 (19%) | 79 (71%) | 4,935 (68%) |

**Training ABSTAIN rows that show a same-topic fact:** 238 of 827 with 1 fact, **2 of 662** with 2, **0 of 315** with 3. In all, 240 of 1,804 (13%); in DEV, 300 of 300. (13 of the 387 shown facts have no known topic and count as not same-topic.)

**Minimal pairs** (the same shown fact also answers a near-identical question): **5 of 1,804** at half of the words shared, 0 at 0.6. The plan's near-duplicate gate refuses closer pairs unless they are designed as pairs, and no abstain pairs were designed.

**Two-part questions: the likely cause of the tail**
| | one shown fact answers | two or three facts answer |
|---|---|---|
| PARTIAL (with the line) | 246 | 14 |
| TWIN and MULTI_LIMB (without the line) | **0** | 751 |

In DEV, all 71 TWIN and multi-limb items are answered by **one** fact. Training almost never showed that case without the line.

> **Corrected 2026-12-31, later the same day.** The 0 is a count by family name. At least 35 single-answer rows also ask two things and answer both from one fact (18 / 15 / 2 at 1 / 2 / 3 facts shown). The detector finds about half of the known two-part questions, so there may be about twice as many. See `2026-12-31_v22_decisions.md`.

**Compute: mostly a mismatch between DEV and the product**
| who answers in production | DEV items | failed prompts |
|---|---|---|
| an engine | 26 | 33 of 78 |
| the writer | 14 | **3 of 42** (one item, `c032`) |

Routing is read with the dataset builder's own test. Training left engine questions out on purpose (founder, 2026-12-29), so it has 0 PAYE, 0 SDL, 8 NSSF and 12 WCF compute rows; those four topics hold 31 of the 36 failures. DEV asked the writer anyway. This does not change the verdict: the abstain, tail and safety bars fail without compute.

**Self-harm:** none of the 222 training messages is about another person (word search). DEV has 2, and both failed.

## G. The r3 subset (ids `dev21_*`)
The older DEV set `eval/dev_v21/`: 157 answerable and 37 abstain items, each shown with 1, 2 and 3 facts, so 111 abstain prompts. The questions were written for v20 and never trained on. The abstain facts are the closest ones the live search gives that do not answer. Only the covers decision was measured there. It is separate from the 460 new writer items (`dv21f_*`).

| code | the question | failed |
|---|---|---|
| B | the second question of a pair about one situation. Another fact answers it, but the shown facts belong to its partner or are close neighbours | 50 of 63 |
| B0 | like B, but no served fact answers it | 3 of 6 |
| BD | the WCF / OSHA boundary on occupational disease, asked about the side that is not shown | 3 of 3 |
| FD | "fidia" in its two senses, labour compensation and WCF compensation | 22 of 27 |
| T | a scope trap: another sector, worker type, qualifier, country, or Zanzibar's own rule | 6 of 12 |

## H. The 27 "every key value is there" replies the judge did not pass (for a hand check)
- **single (19):** `s008_k1`, `s008_k2`, `s008_k3`, `s013r1_k2`, `s013r1_k3`, `s022r1_k2`, `s076r1_k3`, `s079r1_k3`, `s088r1_k1`, `s088r1_k2`, `s096r1_k2`, `s096r1_k3`, `s116r1_k2`, `s119_k2`, `s125r1_k2`, `s133r1_k3`, `w017r1_k1`, `w017r1_k2`, `w017r1_k3`
- **compute (4):** `c012_k3`, `c021_k1`, `c026_k1`, `c029_k1`
- **multi-limb (3):** `m024r1_k1`, `m024r1_k2`, `m024r1_k3`
- **TWIN (1):** `t024r1_k2`

Every id starts with `dv21f_`. If the judge were wrong on all 27, judged accuracy would be 821 of 957 = 0.858, still under 0.88. The verdict stands either way.
