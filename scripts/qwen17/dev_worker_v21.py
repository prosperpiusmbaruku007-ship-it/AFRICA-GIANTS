# -*- coding: utf-8 -*-
"""One GPU's share of the v21 DEV check, on stage 2's own stack (eval_worker.VllmStack: Qwen3-14B-AWQ + the adapter, guided JSON). `python dev_worker_v21.py cfg.json`, inside the vLLM environment.
Two measurements: the forward pass after the forced prefix `{"covers": ` (the pilots' measure of covers) and the full guided reply. Written after every chunk; a restart continues. It scores nothing and prints no numbers but counts."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNK = 48


def forced(tok, messages):
    """(prefix ids, id of true, id of false): the pilots' frame(), over the same chat template."""
    p = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    t, f = (tok(p + '{"covers": ' + w, add_special_tokens=False)["input_ids"] for w in ("true", "false"))
    d = next(i for i in range(min(len(t), len(f))) if t[i] != f[i])
    return t[:d], t[d], f[d]


def covers_pass(stack, rows, sampling):
    fr = [forced(stack.tok, r["messages"]) for r in rows]
    outs = stack.llm.generate([{"prompt_token_ids": x[0]} for x in fr], sampling, lora_request=stack.lora, use_tqdm=False)
    res = {}
    for r, (_ids, yes, no), o in zip(rows, fr, outs):
        lp = o.outputs[0].logprobs[0]
        res[r["id"]] = {"p_true": math.exp(lp[yes].logprob) if yes in lp else 0.0, "p_false": math.exp(lp[no].logprob) if no in lp else 0.0}
    return res


def run(cfg, stack, sampling, schemas):
    path = cfg["out"]
    out = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"covers": {}, "replies": {}}
    for part in cfg["order"]:                                            # the new DEV first, then DEV r3
        rows = [r for r in cfg["rows"] if r["part"] == part]
        for kind, todo in (("covers", [r for r in rows if r["forced"] and r["id"] not in out["covers"]]), ("replies", [r for r in rows if r["reply"] and r["id"] not in out["replies"]])):
            for s in range(0, len(todo), CHUNK):
                some = todo[s:s + CHUNK]
                if kind == "covers":
                    out["covers"].update(covers_pass(stack, some, sampling))
                else:
                    got = stack.generate_batch([{"messages": r["messages"], "json_schema": schemas[r["reply"]], "max_tokens": 400 if r["reply"] == "understand" else 450} for r in some])
                    out["replies"].update({r["id"]: g["text"] for r, g in zip(some, got)})
                with open(path + ".tmp", "w", encoding="utf-8") as f:
                    json.dump(out, f, ensure_ascii=False)
                os.replace(path + ".tmp", path)
            print("measured %s of %s: %d prompts" % (kind, part, len(todo)), flush=True)
    return out


def main(path):
    cfg = json.load(open(path, encoding="utf-8"))
    sys.path[:0] = [HERE, cfg["repo"]]
    import v21_g0
    v21_g0.require_g0()
    import eval_worker as W
    from chike.core_v2 import frame as F, phrase as P
    from vllm import SamplingParams
    pf = W.vllm_preflight()
    if not str(pf["verdict"]).startswith("OK"):
        raise SystemExit("REFUSED: vLLM cannot run here: %s" % pf["verdict"])
    stack = W.VllmStack(cfg["adapter_dir"], "vllm_awq")
    run(cfg, stack, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), {"understand": F.SCHEMA_V2, "writer": P.PHRASE_SCHEMA})
    print("WORKER DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
