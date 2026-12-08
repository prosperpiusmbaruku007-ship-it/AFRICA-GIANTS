# -*- coding: utf-8 -*-
"""SHORT system prompts for training AND production: APPROVED by the founder 2026-12-08 and now defined ONCE, in chike/core_v2/frame.py (ADAPTER_SYSTEM) and phrase.py (PHRASE_SYSTEM_ADAPTER). This script only PRICES them against a dataset (in memory).

Why short: the measured breakdown (datasets/qwen17/token_breakdown.json) shows the UNDERSTAND system prompt is ~1,748 tokens, byte-identical in all 7,282 understand rows (88% of each such row); the ANSWER prompt is ~270. The rule lists are what the 13k rows now teach.
What is kept: identity, the output format (field names and enum values, generated FROM the production schema so the two cannot drift), and the one anti-fabrication rule per prompt. What is dropped: the long rule lists.

    python scripts/qwen17/short_prompts.py        # re-renders train.jsonl with the short prompts (no rebuild), prints before/after tokens and the projections
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)


def frame_short_system():
    from chike.core_v2 import frame as F
    return F.ADAPTER_SYSTEM                                  # APPROVED 2026-12-08: the one definition lives in chike/core_v2/frame.py


def phrase_short_system():
    from chike.core_v2 import phrase as P
    return P.PHRASE_SYSTEM_ADAPTER


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import measure_tokens as MT
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-14B")
    fs = frame_short_system()
    print("FRAME SHORT (%d chars):\n%s\n\nPHRASE SHORT (%d chars):\n%s\n" % (len(fs), fs, len(phrase_short_system()), phrase_short_system()))
    src = os.path.join(REPO, "datasets", "qwen17", "train.jsonl")
    from chike.core_v2 import frame as F, phrase as P
    before = MT.measure(src, tok, system_override={"understand": F.SYSTEM_V2, "answer": P.PHRASE_SYSTEM})                 # the long prompts, whatever the file holds
    after = MT.measure(src, tok, system_override={"understand": fs, "answer": phrase_short_system()})      # in memory: no training-shaped file is written
    out = {"before": before, "after": after}
    io.open(os.path.join(REPO, "datasets", "qwen17", "token_breakdown_short_prompt.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1))
    for k in ("understand", "answer", "ALL"):
        print("%-10s system %6.0f -> %5.0f | total/row %6.0f -> %5.0f" % (k, before[k]["system"], after[k]["system"], before[k]["total"], after[k]["total"]))
    print("tokens per epoch: %d -> %d  (%.1f%% fewer)" % (before["_total_tokens"], after["_total_tokens"], 100 * (1 - after["_total_tokens"] / before["_total_tokens"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
