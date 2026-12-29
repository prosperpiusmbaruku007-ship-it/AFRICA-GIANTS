# v21: the run apparatus (G4 training, G5 DEV check, G6 stage 2), 2026-12-29

Built before the dataset is frozen, so nothing in it was shaped by a v21 number. **Nothing has been run. Nothing is deployed.** The signed plan and pre-registration are unchanged; this file records only what they leave open.

## 1. Training (G4): `kaggle/RUN_V21_TRAIN.md`
The recipe is master plan section G, and a test compares the code with that section's own sentence. The model, encoding, loss and arguments are the worker that ran v17 to v20, imported and not edited.

**Four faults of the old cells, closed** because this run spans three sessions:
| old behaviour | v21 |
|---|---|
| any hub error read as "no checkpoint": a network fault at the start of session 2 would restart at step 0 and overwrite the good checkpoint | an error stops the cell |
| any hub error read as "no stop marker" | an error stops the cell |
| transformers replaces a NaN in its log by an average, so a rule that reads the log cannot see it | the loss itself is checked on every micro-batch |
| a stopped run's checkpoint replaced the last healthy one | it goes to its own folder |

**Readings of the signed stop rules, fixed now:**
- (ii) "at two consecutive evals after step 300": both evals are after step 300, so the earliest stop is step 500. "Above by more than 25%" excludes exactly 25%. The minimum covers the whole run, across sessions.
- (iii) "not below 1.0 by step 100": the logged training loss at step 100 (the mean of its last 5 steps). Exactly 1.0 stops.
- The CLEAN slice is the same 121 rows as before, read from v20's valid file. Its 0.0695 is printed beside each eval and is read by no rule.

**The full run also refuses while the new DEV set is not frozen** in the pinned commit (section D: frozen before any training).

**Limits.** The offline tests run a real Trainer on CPU with a tiny model and a folder as the hub. They do not cover two GPUs, bitsandbytes or the real hub: that is what the smoke is for.
