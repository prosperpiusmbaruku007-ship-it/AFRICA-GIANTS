# v22 GPU PLAN: in quota weeks, by gates, no dates

Kaggle gives about 30 GPU hours per quota week (the number shown in your account decides). Every time below is an estimate; where it comes from is in the last column.

| step | starts when | GPU hours | judge cost | from |
|---|---|---|---|---|
| Training, sessions 1 to 3 | running now | **23 to 27** | none | v21's steps per hour |
| Second-shape facts (CPU cell) | now | 0 | none | |
| Safety classifier (CPU cell) | now | 0 | none | |
| DEV check, smoke | the scorer is agreed and pinned | 0.25 to 0.4 | under $0.01 | v21's DEV smoke |
| DEV check, real, **once** | training FINISHED, smoke passed, both CPU results pinned | 1 to 1.5 | about $0.55 | reply counts |
| Stage-2 smoke | its page is ready; takes no training time | about 0.4 | under $0.01 | v21's smoke: 0.41 h |
| Stage 2, real, **once** | the DEV gate PREDICTS GO | about 7.5 | about $0.31 | v19's 6.46 h plus the larger sealed set |
| **All** | | **about 32 to 37** | **about $0.90** | |

## By quota week
- **Week A: training only.** 23 to 27 hours leave 3 to 7. Keep them as spare for a stopped session. If training has FINISHED and at least 3 hours are left, both smokes and the DEV check fit here (about 2.3 hours at most).
- **Week B: what is left of the smokes and the DEV check, then stage 2.** About 10 hours at most.
- **Training that needs more than week A** goes on in week B from its last saved point. Stage 2 still fits in that week if the rest of the training takes about 16 hours or less of it. Otherwise stage 2 waits for week C.

## Rules
1. Training comes first. No smoke starts while a training session still needs the quota.
2. Before the real stage 2, at least **11 hours** must be left: its own stop limit is 10.5.
3. Above 30 hours of training, stop and talk.
4. The DEV check and stage 2 run once each. If the DEV gate does not predict GO, stage 2 does not run and the sealed set stays unopened.
5. CPU cells can run at the same time as training.
