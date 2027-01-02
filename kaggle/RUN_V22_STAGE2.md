# STAGE 2 FOR v22: the smoke can run; the real run waits for the DEV gate

Two notebooks. They are v21's, whose smoke passed on 2026-12-30, with v22's adapter, search index, safety classifier and label. The sealed set, every bar, the judge and the decision code are the same files as for v21.

## A. SMOKE: READY
| | |
|---|---|
| Notebook | import `qwen17_kaggle/eval_vllm_awq_v22_SMOKE_qwen17.ipynb` from branch `v21-t1` |
| Accelerator | GPU T4 x2. Internet: On |
| Secrets | `AFRICA_GIANTS`, `OPENROUTER_API_KEY` |
| Dataset | none |
| Cost | **about 25 minutes of GPU quota** (v21's smoke took 0.41 h in all). Judge: under $0.01 |
| Run | Save Version, then Save & Run All. No edits |

It uses v21's finished adapter and classifier, the v22 index and open practice rows. **It reads nothing sealed and uploads nothing.** Its decision will read CANNOT EVALUATE or NO-GO; that is expected, because most suites are left out.

**When:** after v22's training has finished its sessions, or in a week with quota to spare. It must not take GPU time from the training.

**Send me:** the `exit codes` line (it must be `{0: 0, 1: 0}`), every line that starts with `RELAY |`, and the block that starts `STAGE 2 v22`. If a cell fails, send its last 20 lines.

## B. The real run, ONCE: NOT WRITTEN YET
The generator refuses to write it until all of these are there. `python scripts/qwen17/make_v22_notebook.py --missing` lists them.
1. The safety classifier: tau, artifact hash and commit (`kaggle/RUN_V22_W5_CLASSIFIER.md`).
2. The final adapter: revision and weights hash, from the training's `FINISHED` line.
3. The DEV gate with **PREDICTS GO**. Any other word refuses.

**Cost:** about 7.5 GPU hours (an estimate from v19's 6.46 h and the larger sealed set). The notebook stops itself at 10.5 h. Judge: about $0.31. Nothing on Modal.

What to send and what to do about withheld files is as in `kaggle/RUN_V21_STAGE2.md`, section B. **If `J:sealed` is not ok, do not run stage 2 again:** the replies are stored, and I prepare a CPU cell that grades them again.
