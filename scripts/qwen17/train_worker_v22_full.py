# -*- coding: utf-8 -*-
"""THE v22 WORKER OF THE FULL RUN (one process per GPU, launched by scripts/qwen17/v22_train_run.py). It is the worker the smoke ran (train_worker_v22.train) with the smoke's two extras switched off: no synthetic long rows, no pool to measure.
What is left is v21's training plus the reported loss of each shape; checkpoints and the final adapter go to v22's own private repository."""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch  # noqa: E402
import train_worker_v22 as V  # noqa: E402
import v22_train_run as T  # noqa: E402


def real_rows(items, n=2):
    """in place of W.worst_case: the rows as they are, and the lines the founder relays."""
    size = max(len(x["input_ids"]) for x in items)
    top = V.CFG["smoke_longest"]
    V.say("train rows: %d kept, none added" % len(items))
    V.say("longest row: %d tokens | the smoke proved memory at %d%s" % (size, top, ": THIS DATASET IS LONGER, watch for an out-of-memory stop" if size > top else ""))
    return items


def train(tok, hub, **kw):
    if V.CFG.get("plant_nonfinite_at") or V.CFG["mode"] != "full":
        raise SystemExit("REFUSED: a smoke configuration reached the full run")
    V.W.worst_case, V.measure_pool = real_rows, lambda enc: None
    return V.train(tok, hub, **kw)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    with open(ap.parse_args(argv).config, encoding="utf-8") as f:
        V.CFG.update(json.load(f))
    import v21_g0
    v21_g0.require_g0()
    torch.cuda.set_device(V.B.rank_info()[1])
    torch.manual_seed(V.CFG["seed"])
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(V.CFG["base_model"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    train(tok, T.Hub(token=os.environ.get("HF_TOKEN")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
