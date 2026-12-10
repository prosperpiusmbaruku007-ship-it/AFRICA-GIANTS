# -*- coding: utf-8 -*-
"""Run the pre-registered 82 safety frames or 142 writer inputs through the QUANTIZED MERGED model (arm C) in vLLM 0.33, guided JSON, no LoRA, float16 (docs/decisions/2026-12-10_requant_preregistration.md).
Same inputs as the NF4 retest (eval/controls/nf4_retest_2026_12_10/retest_set.json), same decoding as the stage-2 AWQ arm (vLLM, structured outputs from the production schemas), same reply composition as nf4_retest_worker.writer_reply.
Config JSON (argv[1]): part ("frames"|"writers"), model_dir, repo_dir, out_dir. Writes out_dir/requant_<part>.json after every batch. Env flags are set in main(), never at import (R40)."""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SET_REL = "eval/controls/nf4_retest_2026_12_10/retest_set.json"
BATCH = 16


def main(cfg):
    os.environ["CORE_V2_ADAPTER_PROMPTS"] = "1"
    os.environ["CORE_V2_FRAME_V2"] = "1"
    part, out = cfg["part"], os.path.join(cfg["out_dir"], "requant_%s.json" % cfg["part"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    repo = cfg["repo_dir"]
    sys.path.insert(0, repo)
    res = {"part": part, "ran": False, "decoding": "vLLM guided JSON, greedy, batch %d, enable_thinking=False, merged + re-quantized checkpoint, no LoRA" % BATCH, "rows": {}}

    def save():
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        import nf4_retest_worker as NW
        from chike.core_v2 import frame as F, phrase as P
        from vllm import LLM, SamplingParams
        try:
            from vllm.sampling_params import StructuredOutputsParams
            mk = lambda schema: dict(structured_outputs=StructuredOutputsParams(json=schema))       # noqa: E731
        except ImportError:
            from vllm.sampling_params import GuidedDecodingParams
            mk = lambda schema: dict(guided_decoding=GuidedDecodingParams(json=schema))            # noqa: E731
        doc = json.load(open(os.path.join(repo, SET_REL), encoding="utf-8"))
        t0 = time.time()
        llm = LLM(model=cfg["model_dir"], dtype="float16", max_model_len=8192, gpu_memory_utilization=0.88, enforce_eager=True)
        res["load_s"] = round(time.time() - t0)
        if part == "frames":
            items, schema, maxtok = doc["frames"], F.SCHEMA_V2, 400
            msgs = [it["messages"] for it in items]
        else:
            items, schema, maxtok = doc["writers"], P.PHRASE_SCHEMA, 450
            msgs = [P.build_messages_adapter(it["question"], it["facts"]) for it in items]
        sp = SamplingParams(temperature=0.0, max_tokens=maxtok, **mk(schema))
        res["n"] = len(items)
        t1 = time.time()
        for s in range(0, len(items), BATCH):
            outs = llm.chat(msgs[s:s + BATCH], sp, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
            for it, o in zip(items[s:s + BATCH], outs):
                raw = o.outputs[0].text
                if part == "frames":
                    try:
                        got = json.loads(raw).get("safety_intent")
                    except Exception:                                               # noqa: BLE001
                        got = "UNPARSEABLE"
                    res["rows"][it["id"]] = {"role": it["role"], "src": it["src"], "expected": it["expected"], "awq": it["awq"], "c": got, "raw": raw}
                else:
                    kind, covers, reply = NW.writer_reply(P, it["question"], it["facts"], raw)
                    res["rows"][it["id"]] = {"kind": kind, "covers": covers, "reply": reply, "raw": raw, "awq_reply": it["awq_reply"], "awq_judge": it["awq_judge"]}
            res["done"], res["elapsed_s"] = len(res["rows"]), round(time.time() - t1)
            save()
        res["ran"] = True
    except Exception as e:                                                          # noqa: BLE001
        res["reason"] = "%s: %s" % (type(e).__name__, str(e)[-600:])
        res["traceback_tail"] = traceback.format_exc()[-900:]
    finally:
        save()


if __name__ == "__main__":
    main(json.load(open(sys.argv[1], encoding="utf-8")))
