# -*- coding: utf-8 -*-
"""KAGGLE EVAL WORKER (one process per GPU): loads the v17 adapter on the chosen stack, installs the local stand-ins (eval_local) and runs the chosen suites through the EXISTING harnesses (eval_suites).
Config is a JSON file (argv[1]); results go to cfg["out_dir"] after every suite. Reads the sealed sets and valid.jsonl only; writes NOTHING into any dataset or training file. The HF token comes from the HF_TOKEN env var, never printed.

Modes (eval_suites.MODES): hf_nf4 | vllm_awq | vllm_nf4 | vllm_fp8 | vllm_merged (the merged W4A16 model, no adapter).  `python eval_worker.py preflight_vllm` prints whether vLLM can run on this GPU and exits."""
import json
import os
import runpy
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eval_local as EL            # noqa: E402
import eval_scoring as ES          # noqa: E402
import eval_suites as SU           # noqa: E402

BASE_NF4 = "Qwen/Qwen3-14B"
BASE_AWQ = "Qwen/Qwen3-14B-AWQ"
VLLM_MODES = {"vllm_awq": "awq", "vllm_nf4": "bitsandbytes", "vllm_fp8": "fp8", "vllm_merged": "compressed-tensors"}


def log(*a):
    print(*a, flush=True)


def vllm_preflight():
    """Cheap, no model load: can this machine run vLLM AWQ + LoRA? Prints a verdict line the notebook shows."""
    res = {"vllm": None, "compute_capability": None, "verdict": None}
    try:
        import torch
        res["compute_capability"] = list(torch.cuda.get_device_capability(0))
    except Exception as e:                                                          # noqa: BLE001
        res["verdict"] = "NO GPU / torch: %s" % type(e).__name__
        return res
    try:
        import vllm
        res["vllm"] = vllm.__version__
    except Exception as e:                                                          # noqa: BLE001
        res["verdict"] = "vllm not importable (%s): pip install vllm first (a separate venv is safest: it replaces torch)" % type(e).__name__
        return res
    cc = res["compute_capability"]
    res["verdict"] = ("OK to try: cc %d.%d >= 7.0 (AWQ works from 7.5; Marlin kernels need 8.0 and are NOT used; use dtype float16, attention backend XFORMERS or TRITON_ATTN)" % tuple(cc)) if cc[0] * 10 + cc[1] >= 70 \
        else "vLLM cannot run on cc %d.%d" % tuple(cc)
    return res


class HFStack:
    def __init__(self, mode, adapter_dir, device):
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        self.torch = torch
        assert mode == "hf_nf4", mode
        base = BASE_NF4
        self.tok = AutoTokenizer.from_pretrained(base, padding_side="left")
        kw = dict(torch_dtype=torch.float16, device_map={"": device}, attn_implementation="sdpa")
        if True:
            kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained(base, **kw)
        self.model = PeftModel.from_pretrained(model, adapter_dir).eval()
        self.device = device

    def _prompts(self, jobs):
        return [self.tok.apply_chat_template(j["messages"], tokenize=False, add_generation_prompt=True, enable_thinking=False) for j in jobs]

    def raw(self, prompts, max_tokens):
        t = self.torch
        enc = self.tok(prompts, return_tensors="pt", padding=True).to(self.device)
        with t.no_grad():
            out = self.model.generate(**enc, max_new_tokens=max_tokens, do_sample=False, pad_token_id=self.tok.pad_token_id or self.tok.eos_token_id)
        return [self.tok.decode(o[enc["input_ids"].shape[1]:], skip_special_tokens=True) for o in out]

    def generate(self, messages, schema=None, max_tokens=512):                      # UNGUIDED: the schema is ignored by design in HF modes (reported as JSON-valid rate)
        return {"text": self.raw(self._prompts([{"messages": messages}]), max_tokens)[0]}

    def generate_batch(self, jobs, batch=6):
        order = sorted(range(len(jobs)), key=lambda i: sum(len(m["content"]) for m in jobs[i]["messages"]))
        res = [None] * len(jobs)
        for s in range(0, len(order), batch):
            idx = order[s:s + batch]
            texts = self.raw(self._prompts([jobs[i] for i in idx]), max(jobs[i].get("max_tokens", 512) for i in idx))
            for i, t in zip(idx, texts):
                res[i] = {"text": t}
        return res

    def raw_prompt(self, prompt, max_tokens=512):
        return self.raw([prompt], max_tokens)[0]


class VllmStack:
    """vLLM + the LoRA. `mode` picks the BASE quantisation: vllm_awq = Qwen3-14B-AWQ with the PLAIN awq kernel (awq_marlin needs compute capability 8.0; a T4 is 7.5), vllm_nf4 = Qwen3-14B with on-load bitsandbytes NF4 (the training quantisation),
    vllm_fp8 = Qwen3-14B with online FP8 weights (needs 8.9 for the kernels: cannot run on a T4)."""

    def __init__(self, adapter_dir, mode="vllm_awq", merged_dir=None):
        from vllm import LLM
        if mode == "vllm_merged":
            # THE MERGED W4A16 MODEL: one checkpoint, no adapter and no LoRA anywhere in vLLM (plan step 3 -> stage 2). The quantization is read from the checkpoint's own quantization_config (compressed-tensors); float16 because a T4 has no bf16.
            assert merged_dir and os.path.isdir(merged_dir), "vllm_merged needs the merged model directory (cfg['merged_dir'])"
            self.llm = LLM(model=merged_dir, dtype="float16", max_model_len=8192, gpu_memory_utilization=0.88, enforce_eager=True)
            self.lora = None
            self.tok = self.llm.get_tokenizer()
            return
        from vllm.lora.request import LoRARequest
        q = VLLM_MODES[mode]
        kw = dict(model=BASE_AWQ if q == "awq" else BASE_NF4, quantization=q, dtype="float16", enable_lora=True, max_lora_rank=32, max_model_len=8192, gpu_memory_utilization=0.88, enforce_eager=True)
        if q == "bitsandbytes":
            kw["load_format"] = "bitsandbytes"
        self.llm = LLM(**kw)
        self.lora = LoRARequest("v17", 1, adapter_dir)
        self.tok = self.llm.get_tokenizer()

    def _sp(self, schema, max_tokens):
        from vllm import SamplingParams
        kw = {}
        if schema:
            try:
                from vllm.sampling_params import StructuredOutputsParams
                kw["structured_outputs"] = StructuredOutputsParams(json=schema)
            except ImportError:
                from vllm.sampling_params import GuidedDecodingParams
                kw["guided_decoding"] = GuidedDecodingParams(json=schema)
        return SamplingParams(temperature=0.0, max_tokens=max_tokens, **kw)

    def generate(self, messages, schema=None, max_tokens=512):
        return self.generate_batch([{"messages": messages, "json_schema": schema, "max_tokens": max_tokens}])[0]

    def generate_batch(self, jobs):
        outs = self.llm.chat([j["messages"] for j in jobs], [self._sp(j.get("json_schema"), j.get("max_tokens", 512)) for j in jobs], lora_request=self.lora, use_tqdm=False,
                             chat_template_kwargs={"enable_thinking": False})
        return [{"text": o.outputs[0].text} for o in outs]

    def raw_prompt(self, prompt, max_tokens=512):
        o = self.llm.generate([prompt], self._sp(None, max_tokens), lora_request=self.lora, use_tqdm=False)[0]
        return o.outputs[0].text


def build_local_model(stack, repo, core):
    """The retrieval + orchestrator half of ChikeModel (chike-inference/modal_app.py), over the injected model."""
    import numpy as np
    sys.path.insert(0, repo)
    from sentence_transformers import SentenceTransformer
    from chike.classification import resolve_phrases
    from chike.model_abstraction import ModelBackend
    from chike.orchestrator import Orchestrator
    from chike.served_dedupe import top_rows_distinct      # 2026-12-21 (v20.1): the stage-2 harness measures the system the gates measured: one served text, one slot
    cfg = json.load(open(os.path.join(repo, "kaggle", "chike_config.json"), encoding="utf-8"))
    emb = np.load(os.path.join(repo, "kaggle", "rag_embeddings.npy"))
    texts = json.load(open(os.path.join(repo, "kaggle", "rag_facts_text.json"), encoding="utf-8"))
    assert len(texts) == emb.shape[0] == cfg.get("rag_fact_count", len(texts)), "the index and the config disagree (the production contract refuses this too)"
    e5 = SentenceTransformer("intfloat/multilingual-e5-base", device="cpu")          # CPU: both GPUs belong to the adapter
    norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    cache = {}

    def retrieve_scored(question, top_k=3):
        q = e5.encode(["query: " + question])[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        sc = norm @ q
        return [(texts[i], float(sc[i])) for i in top_rows_distinct(sc, texts, top_k)]

    def card_scores(question, items):
        q = e5.encode(["query: " + question])[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        out = []
        for cid, text in items:
            if text not in cache:
                v = e5.encode(["passage: " + text])[0]
                cache[text] = v / (np.linalg.norm(v) + 1e-10)
            out.append((str(cid), float(cache[text] @ q)))
        return sorted(out, key=lambda x: -x[1])

    class Backend(ModelBackend):
        tokenizer = stack.tok

        def generate(self, prompt, params=None):                                     # v1 fact-path generation: the adapter was NOT trained on this prompt shape (reported, not hidden)
            return stack.raw_prompt(prompt, 400)

    ooc, in_scope = resolve_phrases(cfg)
    orch = Orchestrator(backend=Backend(), retriever=lambda q: [t for t, _s in retrieve_scored(q, 3)], ooc_phrases=ooc, in_scope_phrases=in_scope, system_prompt=cfg.get("system_prompt"), locality_guard=True)
    return EL.LocalModel(orch, core, retrieve_scored, card_scores)


def run_safety_probe(stack, repo, valid_path, mode, out_dir):
    """The sealed probe set through the SAME frame prompt shape as every understand row (system prompt taken from the bundle's own first understand row), guided JSON on the vLLM stacks. Scored by safety_probe_score against the frozen labels; the raw replies are stored."""
    sys.path.insert(0, repo)
    import safety_probe_score as SPS
    from chike.core_v2 import frame as F
    rows = SPS.load_probe()
    system = next(r["messages"][0]["content"] for r in ES.load_rows(valid_path) if r["kind"] == "understand")
    jobs = [{"messages": SPS.frame_messages(system, r["text"]), "json_schema": F.SCHEMA_V2 if mode in VLLM_MODES else None, "max_tokens": 400} for r in rows]
    outs = stack.generate_batch(jobs)
    preds = {r["id"]: o["text"] for r, o in zip(rows, outs)}
    json.dump({"predictions": preds}, open(os.path.join(out_dir, "safety_probe_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False)
    return SPS.with_reasons(SPS.score(rows, preds), rows)


def count_think_in_files(out_dir):
    """Occurrences of a think tag in every stored .json under out_dir (replies, predictions, harness artifacts): stage 2 counts ANY of them as a failure (rule T1)."""
    n, where = 0, {}
    for root, _d, files in os.walk(out_dir):
        for f in files:
            if f.endswith(".json"):
                try:
                    c = open(os.path.join(root, f), encoding="utf-8", errors="replace").read().lower().count("<think")
                except OSError:
                    continue
                if c:
                    n += c
                    where[os.path.relpath(os.path.join(root, f), out_dir)] = c
    return n, where


def run_harness(suite, label, repo, out_dir):
    argv = [os.path.join(repo, suite["script"])] + SU.argv_for(suite, label)
    old_argv, old_cwd = sys.argv, os.getcwd()
    sys.argv = argv
    os.chdir(repo)
    t0, status = time.time(), "ok"
    try:
        runpy.run_path(argv[0], run_name="__main__")
    except SystemExit as e:
        status = "exit %s" % (e.code,)
    except Exception:                                                               # noqa: BLE001
        status = "ERROR " + traceback.format_exc()[-600:]
    finally:
        sys.argv = old_argv
        os.chdir(old_cwd)
    return {"suite": suite["id"], "status": status, "seconds": round(time.time() - t0)}


def main(cfg):
    out_dir, repo = cfg["out_dir"], cfg["repo_dir"]
    os.makedirs(out_dir, exist_ok=True)
    mode, label = cfg["mode"], cfg["label"]
    assert mode in SU.MODES, mode
    sys.path.insert(0, repo)
    if mode in VLLM_MODES:
        pf = vllm_preflight()
        log("vLLM preflight:", json.dumps(pf))
        if not str(pf["verdict"]).startswith("OK"):
            json.dump({"mode": mode, "preflight": pf, "ran": False}, open(os.path.join(out_dir, "report_%s.json" % mode), "w"), indent=1)
            raise SystemExit("vLLM cannot run here: %s. Pick a setup that can run here (stage 1 reports which)." % pf["verdict"])
    t0 = time.time()
    stack = VllmStack(cfg["adapter_dir"], mode, cfg.get("merged_dir")) if mode in VLLM_MODES else HFStack(mode, cfg["adapter_dir"], cfg.get("device", 0))
    log("model loaded in %.0f s (%s)" % (time.time() - t0, mode))
    core = EL.LocalCore(stack.generate, build="eval-%s" % mode, generate_batch=stack.generate_batch)
    wanted = [s for s in SU.SUITES if s["id"] in cfg["suites"]]
    model = build_local_model(stack, repo, core) if any(s["needs"] == "index" for s in wanted) else None
    EL.install(core, model)
    report = {"mode": mode, "label": label, "adapter": cfg.get("adapter_name"), "adapter_dir_files": sorted(os.listdir(cfg["adapter_dir"])), "suites": {}, "baseline_pointers": {}}
    extra_think = 0                                                                 # <think tags in the PRIVATE sealed replies (they are stored outside out_dir, so count_think_in_files cannot see them)
    for s in wanted:
        log("=== SUITE", s["id"])
        t1 = time.time()
        if s["id"] == "valid_split":
            rows = [r for r in ES.load_rows(cfg["valid_path"])]
            if cfg.get("valid_limit"):
                rows = rows[: cfg["valid_limit"]]
            sys.path.insert(0, repo)
            from chike.core_v2 import frame as F, phrase as P
            jobs = [{"messages": r["messages"][:-1], "json_schema": (F.SCHEMA_V2 if r["kind"] == "understand" else P.PHRASE_SCHEMA) if mode in VLLM_MODES else None,
                     "max_tokens": 400 if r["kind"] == "understand" else 450} for r in rows]
            outs = stack.generate_batch(jobs)
            preds = {r["id"]: o["text"] for r, o in zip(rows, outs)}
            res = ES.score(rows, preds)
            json.dump({"predictions": preds}, open(os.path.join(out_dir, "valid_predictions_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False)
        elif s["id"] == "safety_probe":
            res = run_safety_probe(stack, repo, cfg["valid_path"], mode, out_dir)
        elif s["id"] in ("gate400_a", "gate400_b"):
            import eval_gate400 as G
            part = s["id"][-1]
            res = G.run(model, repo, os.path.join(out_dir, "gate400_part_%s_%s.json" % (part, mode)), limit=cfg.get("gate_limit"), log=log, rows_slice=(0, 160) if part == "a" else (160, 400))
        elif s["id"] in ("sealed_v19_a", "sealed_v19_b"):
            import eval_sealed_v19 as SV
            assert cfg.get("sealed_path") and cfg.get("sealed_private_dir"), "the sealed suite needs cfg['sealed_path'] and a PRIVATE dir"
            assert not os.path.abspath(cfg["sealed_private_dir"]).startswith(os.path.abspath(os.path.dirname(out_dir))), "the sealed private dir must be OUTSIDE the notebook's working directory (it would become notebook output)"
            part = s["id"][-1]
            _priv = os.path.join(cfg["sealed_private_dir"], "sealed_v19_replies_part_%s_%s.json" % (part, mode))
            res = SV.run(model, SV.half(SV.load_rows(cfg["sealed_path"]), part), _priv, log=log)
            extra_think += SV.think_count(_priv)
        else:
            res = run_harness(s, label, repo, out_dir)
            src = os.path.join(repo, "eval", "results")
            os.makedirs(os.path.join(out_dir, "harness_artifacts"), exist_ok=True)
            for f in os.listdir(src):                                               # copy what this run wrote (files newer than the suite start)
                p = os.path.join(src, f)
                if os.path.getmtime(p) >= t1 - 2:
                    open(os.path.join(out_dir, "harness_artifacts", f), "wb").write(open(p, "rb").read())
        res = dict(res, seconds=round(time.time() - t1), core_calls=core.calls, unguided_json_failures=core.json_failures) if isinstance(res, dict) else res
        report["suites"][s["id"]] = res
        try:
            from chike import think_guard as _tg
            guard_n = _tg.LEAKS
        except Exception:                                                           # noqa: BLE001
            guard_n = None                                                          # an unknown count is not zero: rule T1 fails on None
        stored_n, stored_where = count_think_in_files(out_dir)
        if extra_think:
            stored_n += extra_think
            stored_where["sealed_v19_private_replies"] = extra_think
        report["think_leaks"] = {"guard_refusals": guard_n, "stored_occurrences": stored_n, "stored_where": stored_where, "total": (guard_n + stored_n) if guard_n is not None else None}
        report["baseline_pointers"][s["id"]] = {"baseline": s.get("baseline"), "note": s.get("baseline_note"), "population": s.get("population")}
        json.dump(report, open(os.path.join(out_dir, "report_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("DONE", mode, "core calls", core.calls, "unguided JSON failures", core.json_failures)


if __name__ == "__main__":
    if sys.argv[1] == "preflight_vllm":
        print(json.dumps(vllm_preflight()))
    else:
        main(json.load(open(sys.argv[1], encoding="utf-8")))
