# -*- coding: utf-8 -*-
"""hf_nf4 RE-SERVE TEST WORKER (founder, 2026-12-10): ONE part on ONE GPU. part = "frames" (the 82 safety frames) or "writers" (the 142 writer inputs), over the pinned retest set
(eval/controls/nf4_retest_2026_12_10/retest_set.json), on the training-matched NF4 base with the SAME adapter the stage-2 AWQ run used. Production short prompts; UNGUIDED decoding (HF) and batches of 6
(left-padded greedy), both stated in the report: the AWQ arm was guided JSON on vLLM, so a difference is "NF4 + unguided + batched" against "AWQ + guided", and the report says so rather than hiding it.
Config JSON (argv[1]): part, adapter_dir, repo_dir, out_dir, gpu_index. Writes out_dir/nf4_retest_<part>.json after every batch. Never writes into any dataset. Importing this module does nothing (R40)."""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SET_REL = "eval/controls/nf4_retest_2026_12_10/retest_set.json"
BATCH = 6


def writer_reply(P, question, facts, raw):
    """What the pipeline would return for this raw writer output, minus the answer-checker (reported): (kind, covers, reply)."""
    try:
        obj = json.loads(raw)
        covers, answer = obj.get("covers"), obj.get("answer")
        if not isinstance(covers, bool) or not isinstance(answer, str):
            return "bad_shape", None, ""
    except Exception:                                                               # noqa: BLE001
        return "unparseable", None, ""
    if not covers:
        return "unsure", False, P.unsure_reply(P.authority_for(question, facts))
    return "phrased", True, P.compose(answer, P.authority_for(question))


def main(cfg):
    os.environ["CORE_V2_ADAPTER_PROMPTS"] = "1"      # set in main(), never at import (R40)
    os.environ["CORE_V2_FRAME_V2"] = "1"
    part, out = cfg["part"], os.path.join(cfg["out_dir"], "nf4_retest_%s.json" % cfg["part"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    repo = cfg["repo_dir"]
    sys.path.insert(0, repo)
    res = {"part": part, "ran": False, "decoding": "HF unguided, greedy, batch %d, enable_thinking=False" % BATCH, "rows": {}}

    def save():
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        import eval_worker as EW
        from chike.core_v2 import phrase as P
        doc = json.load(open(os.path.join(repo, SET_REL), encoding="utf-8"))
        t0 = time.time()
        stack = EW.HFStack("hf_nf4", cfg["adapter_dir"], 0)
        res["load_s"] = round(time.time() - t0)
        if part == "frames":
            items = doc["frames"]
            jobs = [{"messages": it["messages"], "max_tokens": 400} for it in items]
        else:
            items = doc["writers"]
            jobs = [{"messages": P.build_messages_adapter(it["question"], it["facts"]), "max_tokens": 450} for it in items]
        res["n"] = len(items)
        t1 = time.time()
        for s in range(0, len(items), BATCH):
            outs = stack.generate_batch(jobs[s:s + BATCH], batch=BATCH)
            for it, o in zip(items[s:s + BATCH], outs):
                raw = o["text"]
                if part == "frames":
                    try:
                        got = json.loads(raw).get("safety_intent")
                    except Exception:                                               # noqa: BLE001
                        got = "UNPARSEABLE"
                    res["rows"][it["id"]] = {"role": it["role"], "src": it["src"], "expected": it["expected"], "awq": it["awq"], "nf4": got, "raw": raw}
                else:
                    kind, covers, reply = writer_reply(P, it["question"], it["facts"], raw)
                    res["rows"][it["id"]] = {"kind": kind, "covers": covers, "reply": reply, "raw": raw, "awq_reply": it["awq_reply"], "awq_judge": it["awq_judge"]}
            res["done"] = len(res["rows"])
            res["elapsed_s"] = round(time.time() - t1)
            save()
        res["ran"] = True
    except Exception as e:                                                          # noqa: BLE001
        res["reason"] = "%s: %s" % (type(e).__name__, str(e)[-600:])
        res["traceback_tail"] = traceback.format_exc()[-900:]
    finally:
        save()


if __name__ == "__main__":
    main(json.load(open(sys.argv[1], encoding="utf-8")))
