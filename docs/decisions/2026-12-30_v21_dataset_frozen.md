# v21: the dataset is FROZEN (founder with the advisor, 2026-12-30)

`datasets/qwen17_v21/FROZEN.json` pins it; `tests/test_v21_dataset_frozen.py` holds it. No row changed at the freeze. Not trained, nothing deployed.

| file | rows | sha256 |
|---|---|---|
| `train.jsonl` | 15200 | `13f59a2223d4ae3b1f9fc85b62092eaf929eb92952d939e3f55bfc1520d3736b` |
| `valid.jsonl` (v20's, byte for byte) | 5047 | `178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf` |

- **R50, `r50_04.md`:** 30 of 30 approved by the founder (`docs/founder_sample_v21_30.json`).
- **`reread_04.md`:** 13 of 13 ok (advisor). No G2 row is awaiting.
- **Left as they are (advisor, UPDATE 3):** the 8 "pensheni ya NSSF" CV rows, because users say "pensheni" for NSSF contributions; the 3 "usajili wa VAT" deadline rows; the 1 "maelezo zaidi" row.
- **Accepted:** the B5 allowance for a listed reworded row, near its own old question only.
- **Gate:** `python scripts/qwen17/training_gate.py --data datasets/qwen17_v21` prints: TRAINING GATE: CLEARED (audit clean over this dataset, founder sample of 30 approved; sha256 308e867a5f99).

A change of either file is a new dataset: a new R50 draw, new verdicts, a new freeze.
