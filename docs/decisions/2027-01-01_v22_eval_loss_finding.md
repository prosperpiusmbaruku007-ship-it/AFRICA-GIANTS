# v22 smoke: why `eval_loss` read 0.53210 twice

**2027-01-02, for the founder and the advisor.** The DEV author must not read this file. Smoke record: `eval/results/v22_train_smoke.json`.

## Answer
The eval is most likely sound: the two values are not identical, and the code gives no way for the valid eval to miss the adapter. **But the smoke alone does not prove it,** because it kept only the average. So a short check on the real model comes first (below), and the training gate now requires it.

## What was checked
| question | finding |
|---|---|
| Cached or reused? | **No.** The file holds 0.5321046710 at step 16 and 0.5320976973 at step 32. They differ by 0.000007 and are equal only when rounded to five places. The steps also ran in two processes. |
| Does it run with the adapter on? | **Yes, by the code.** The CLEAN and the nine shape losses use the same call on the same model, right after it, and they moved. Nothing switches the adapter off. |
| Labels masked, or one constant span? | **No.** For each of the 8 rows the whole reply is scored: 12 to 163 tokens, and they decode back to the reply. |
| Then why almost equal? | The smoke measures only **8 rows**: 4 answers, 1 refusal, 3 readings. Some probably rose while others fell, and the average cancelled out. |

**Not proven:** the cancelling itself, because the loss of each row was not kept. A match this close by chance is unlikely (roughly one in several hundred to one in a thousand).

Local test: the real v22 worker with a real LoRA on a tiny model. The loss moved at every eval (6.7328, 6.5852, 6.5111, 6.4886), all 8 rows moved, and switching the adapter off gave 6.9322.

## What changed
- The worker keeps the loss of **every valid row** at each eval. It prints how many went up and down since the last one, and says so loudly if none moved. The full run prints it too.
- The smoke has two more checks: `eval_loss` differs between step 16 and step 32, and more than half of the valid rows changed their own loss.
- Tests: a changed adapter changes the loss on the real valid rows; an eval that ignores the adapter is found.

## The proof on Kaggle: `kaggle/RUN_V22_EVAL_CHECK.md`
Eval only, about 15 to 20 minutes of GPU (estimate), nothing trained or uploaded. It measures the 150 valid rows of the full run and the smoke's 8 rows with v21's final adapter, its epoch-1 adapter, no adapter, and the final one again. It passes only if v21's recorded 0.35953 comes back, the three states differ, most rows move, and the repeat is the same. **It does not replay the smoke's two steps.** Only a full smoke (39 minutes) would.

## v21
**v21's `eval_loss` was not constant:** 0.31764 at step 900 (its lowest), 0.37344 at step 1100, 0.35953 at the end. v21 chose no checkpoint by loss: it took the final adapter, by plan. So nothing changes for v21.

v22 does the same. Only stop rule (ii) reads `eval_loss`: 25% above its lowest at two evals in a row, after step 300.

## Result, 2027-01-02: PASS, and what it proves
`eval/results/v22_eval_check.json`: 9 of 9 checks, 12.5 minutes, nothing trained or uploaded.

| eval_loss with v21's adapters | no adapter | epoch 1 | final | final again |
|---|---|---|---|---|
| 150 valid rows | 0.8084 | 0.3183 | 0.3595 | 0.3595 |
| the smoke's 8 rows | 1.0838 | 0.3970 | 0.5042 | 0.5042 |

- **Proven:** the eval path reads the adapter. All 150 rows, and all 8, moved between epoch 1 and the end.
- **Not reproduced:** the smoke's repeated 0.5321. On the same 8 rows v21's adapters give 0.5042 and 0.3970. So **why the smoke printed the same number twice stays unexplained.** It is harmless: the loss of each row is now kept and watched at every eval.
