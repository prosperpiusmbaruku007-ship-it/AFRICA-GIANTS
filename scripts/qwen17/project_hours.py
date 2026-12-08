# -*- coding: utf-8 -*-
"""Full-run hour projections (founder 2026-12-08, Part 2 item 9). Inputs are MEASURED: tokens per epoch from datasets/qwen17/token_breakdown_short_prompt.json (current vs short prompts) and the smoke #3 speed
(219.9 s per optimizer step of 16 rows, 2-GPU sequential split, on a 200-row bundle averaging 1,489 tokens/row => 108.4 tokens/s). Hours are token-proportional.
DDP rows are ASSUMPTIONS until smoke #4 measures them: ideal = 2.0x the split throughput (the split runs one GPU at a time), realistic = 85% of ideal. Not counted (all in our favour): the reply-only logits, shorter attention on
short rows. Not counted (against): a short-row batch may use the GPU less efficiently. python scripts/qwen17/project_hours.py -> datasets/qwen17/projection.json"""
import io
import json
import os

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SMOKE_SEC_PER_STEP, SMOKE_ROWS_PER_STEP, SMOKE_AVG_TOKENS = 219.9, 16, 1489.4
SPLIT_TOK_S = SMOKE_ROWS_PER_STEP * SMOKE_AVG_TOKENS / SMOKE_SEC_PER_STEP


def project():
    b = json.load(io.open(os.path.join(REPO, "datasets", "qwen17", "token_breakdown_short_prompt.json"), encoding="utf-8"))
    tokens = {"current_prompt": b["before"]["_total_tokens"], "short_prompt": b["after"]["_total_tokens"]}
    rates = {"split_2gpu_measured": SPLIT_TOK_S, "ddp_2gpu_ideal": 2.0 * SPLIT_TOK_S, "ddp_2gpu_85pct": 1.7 * SPLIT_TOK_S}
    out = {"tokens_per_epoch": tokens, "tokens_per_s": {k: round(v, 1) for k, v in rates.items()}, "hours": {}, "target_hours": 30}
    for pk, t in tokens.items():
        for rk, r in rates.items():
            for ep in (1, 2):
                h = ep * t / r / 3600.0
                out["hours"]["%s | %s | %d epoch(s)" % (pk, rk, ep)] = {"hours": round(h, 1), "within_30h": h <= 30}
    return out


if __name__ == "__main__":
    o = project()
    io.open(os.path.join(REPO, "datasets", "qwen17", "projection.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(o, ensure_ascii=False, indent=1))
    print("split tokens/s %.1f" % SPLIT_TOK_S)
    for k, v in o["hours"].items():
        print("%-62s %6.1f h %s" % (k, v["hours"], "OK" if v["within_30h"] else ""))
