# -*- coding: utf-8 -*-
"""Load a packed W4A16 checkpoint in vLLM on one T4 and generate ONE reply (the same check requant_check2 ran on the tiny model: `requant_tiny.generate`), run in the VLLM venv. Records the peak resident memory of the process tree (the vLLM engine core is a child process)
and the kernel lines vLLM printed.
    python requant_vllm_check.py <model_dir> <out.json> [gpu_memory_utilization] [max_model_len]
Prints `PHASE vllm peak=..` and `VLLM_CHECK_OK tokens=N` on success. A slice of 1-2 layers produces gibberish: the check is that it LOADS and GENERATES, not what it says.
Importing this module does nothing (R40)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def check(model_dir, out_json, gpu_util=0.5, max_len=1024):
    import requant_mem as RM
    ph = RM.Phases(printer=lambda m: print(m, flush=True), every_s=0.5).start()
    ph.begin("vllm")
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_dir, dtype="float16", max_model_len=int(max_len), gpu_memory_utilization=float(gpu_util), enforce_eager=True)
    o = llm.chat([[{"role": "user", "content": "Habari, SDL ni nini?"}]], SamplingParams(temperature=0.0, max_tokens=24), use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
    c = o[0].outputs[0]
    rec = ph.end()
    ph.stop()
    json.dump({"text": c.text, "n_tokens": len(c.token_ids), "phase": rec}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print("VLLM_CHECK_OK tokens=%d" % len(c.token_ids), flush=True)
    return len(c.token_ids)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        sys.exit(2)
    check(a[0], a[1], *(a[2:4]))
