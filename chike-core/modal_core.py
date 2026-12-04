# -*- coding: utf-8 -*-
"""chike-core: self-hosted conversational core for CHIKE v2 (2026-12-02).

The model here does CONVERSATION (understand a message into a JSON frame; phrase a reply from supplied facts). It is never a source of facts or numbers.
Self-hosted only: weights come from Hugging Face ONCE into a Volume; no message text leaves Modal.

Classes (one image, one L4, scale-to-zero, 10-minute idle):
  CoreQwen   Qwen/Qwen3-14B-AWQ (Apache-2.0), vLLM, guided JSON
(CoreGemma, google/gemma-3-12b-it, was the CP2 comparison challenger. Removed 2026-12-02: nothing in production used it. History: 39216ab / the CP2 artifacts keep what it measured.)

Callable: generate(messages, json_schema=None, max_tokens=512) -> {text, usage, latency_s, model}; health(); warm().
NOTE: `.env()` must come before every add_local_* (R16).
"""
import os
import time

import modal

APP_NAME = os.environ.get("CHIKE_CORE_APP_NAME", "chike-core")
BUILD = os.environ.get("CHIKE_BUILD", "dev")
QWEN_ID = "Qwen/Qwen3-14B-AWQ"
VLLM_VERSION = "0.10.1.1"

app = modal.App(APP_NAME)
weights = modal.Volume.from_name("chike-core-weights", create_if_missing=True)
# Operational events (a snapshot restore that fell back). chike-whatsapp's one-minute sweep reads this and raises the existing healthchecks alert; no message text ever goes in it.
ops = modal.Dict.from_name("chike-core-ops-kv", create_if_missing=True)
WEIGHTS_DIR = "/weights"

# Official vLLM image: vLLM and transformers ship as a tested pair (founder, 2026-12-02: no hand-pinned transformers).
# Tag v0.33.0 published 2026-11-02 (Docker Hub vllm/vllm-openai); the image entrypoint is the API server, so it is cleared.
VLLM_IMAGE = os.environ.get("CHIKE_VLLM_IMAGE", "vllm/vllm-openai:v0.33.0")
image = (
    modal.Image.from_registry(VLLM_IMAGE)
    .run_commands("ln -sf $(which python3) /usr/local/bin/python && python --version")
    .entrypoint([])
    .env({"HF_HOME": f"{WEIGHTS_DIR}/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1", "CHIKE_BUILD": BUILD,
          "CHIKE_CORE_FORCE_RESTORE_FAIL": os.environ.get("CHIKE_CORE_FORCE_RESTORE_FAIL", "0")})      # test hook for the fallback proof; "0" in every real deploy
)
secrets = [modal.Secret.from_name("huggingface-secret")]


class _Core:
    MODEL_ID = ""
    QUANT = None
    MAX_LEN = 8192
    EAGER = False            # True: skip torch.compile and CUDA-graph capture (faster start, slower decode)
    COMPILE_CACHE = False    # True: keep vLLM's torch.compile cache on the Volume so later cold starts skip compilation
    SLEEP = False            # True: vLLM sleep mode (needed for GPU snapshots)

    def _load(self):
        if self.COMPILE_CACHE:
            os.environ["VLLM_CACHE_ROOT"] = f"{WEIGHTS_DIR}/vllm-cache"
        from vllm import LLM
        t0 = time.time()
        kw = dict(model=self.MODEL_ID, max_model_len=self.MAX_LEN, gpu_memory_utilization=0.92, enforce_eager=self.EAGER, dtype="auto")
        if self.QUANT:
            kw["quantization"] = self.QUANT
        if self.SLEEP:
            kw["enable_sleep_mode"] = True
        self.llm = LLM(**kw)
        self.load_s = round(time.time() - t0, 1)
        self.loaded_at = time.time()
        try:
            import torch
            self.vram_gb = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
            self.gpu = torch.cuda.get_device_name(0)
        except Exception:
            self.vram_gb, self.gpu = None, None
        if self.COMPILE_CACHE:
            try:
                weights.commit()
            except Exception as e:                       # noqa: BLE001
                print(f"[core] compile-cache commit failed: {type(e).__name__}")

    def _sp(self, json_schema=None, max_tokens=512, temperature=0.0):
        from vllm import SamplingParams
        kw = {}
        if json_schema:
            try:                                    # newer vLLM
                from vllm.sampling_params import StructuredOutputsParams
                kw["structured_outputs"] = StructuredOutputsParams(json=json_schema)
            except ImportError:                     # older vLLM
                from vllm.sampling_params import GuidedDecodingParams
                kw["guided_decoding"] = GuidedDecodingParams(json=json_schema)
        return SamplingParams(temperature=temperature, max_tokens=max_tokens, **kw)

    def _gen(self, messages, json_schema=None, max_tokens=512, temperature=0.0):
        sp = self._sp(json_schema, max_tokens, temperature)
        t0 = time.time()
        out = self.llm.chat(messages, sp, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})[0]
        dt = time.time() - t0
        o = out.outputs[0]
        return {"text": o.text, "finish": o.finish_reason, "latency_s": round(dt, 3),
                "usage": {"prompt": len(out.prompt_token_ids), "completion": len(o.token_ids)}, "model": self.MODEL_ID,
                "build": os.environ.get("CHIKE_BUILD")}      # which code answered (founder, 2026-12-04): stamped on every result, kept on the stored row

    @modal.method()
    def generate_batch(self, jobs):
        """Continuous batching over many independent requests (evaluation harnesses). jobs: [{messages, json_schema, max_tokens}]. latency_s is the WHOLE batch's wall time, not a per-request latency."""
        t0 = time.time()
        sps = [self._sp(j.get("json_schema"), j.get("max_tokens", 512)) for j in jobs]
        outs = self.llm.chat([j["messages"] for j in jobs], sps, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
        dt = round(time.time() - t0, 3)
        return [{"text": o.outputs[0].text, "finish": o.outputs[0].finish_reason, "latency_s": dt, "batch": len(jobs),
                 "usage": {"prompt": len(o.prompt_token_ids), "completion": len(o.outputs[0].token_ids)}, "model": self.MODEL_ID} for o in outs]

    @modal.method()
    def generate(self, messages, json_schema=None, max_tokens=512):
        return self._gen(messages, json_schema, max_tokens)

    @modal.method()
    def generate_many(self, jobs):
        """jobs: [{messages, json_schema, max_tokens}] -> list of results (sequential: honest per-request latency)."""
        return [self._gen(j["messages"], j.get("json_schema"), j.get("max_tokens", 512)) for j in jobs]

    @modal.method()
    def health(self):
        import vllm, transformers
        return {"transformers": transformers.__version__, "image": VLLM_IMAGE, "app": APP_NAME, "build": os.environ.get("CHIKE_BUILD"), "model": self.MODEL_ID, "quant": self.QUANT or "none",
                "vllm": vllm.__version__, "gpu": self.gpu, "vram_total_gb": self.vram_gb, "load_s": self.load_s, "wake_s": getattr(self, "wake_s", None), "eager": self.EAGER, "compile_cache": self.COMPILE_CACHE,
                "restore": getattr(self, "restore", "cold_load"), "fallback_reason": getattr(self, "fallback_reason", None)}

    @modal.method()
    def vram(self):
        import torch
        free, total = torch.cuda.mem_get_info()
        return {"used_gb": round((total - free) / 2**30, 2), "total_gb": round(total / 2**30, 2), "gpu": self.gpu}


_PING = [{"role": "user", "content": "ping"}]
_PING_SCHEMA = {"type": "object", "properties": {"a": {"type": "integer"}}, "required": ["a"], "additionalProperties": False}


# Memory REQUEST kept from the 2026-12-03 experiment (founder: keep it if harmless). It was added for the snapshot restore (13 of 16 restores failed with exit 137 while no memory was set); the snapshot is parked
# (below), so this is now just a request with no hard limit (the tuple form is what OOM-kills). It did NOT fix restores: 0 of 3 verifiable restores after it (eval/results/natural_cold_start_after_memory_request_2026_12_03.json).
CORE_MEMORY_MIB = 24576


# max_containers=1 (founder, 2026-12-04, for the PILOT): the parallel warm-up (webhook) and the real request each looked like a pending input while the first container was still starting, and Modal started a SECOND
# container (measured 16:04-16:06: two EngineCore inits, the second never used, ~10 idle L4 minutes per cold start). One container: the warm-up and the request queue on it. Revisit when the cohort outgrows one GPU.
@app.cls(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=600, timeout=1800, memory=CORE_MEMORY_MIB, max_containers=1)
class CoreQwen(_Core):
    """PRODUCTION. Founder's decision 2026-12-03 (decision 4): the snapshot investigation is PARKED and this is the plain compile-cache start, NO snapshot attempt, scale to zero, NO keep-warm.
    Evidence: 16 restore attempts over 5 hours, 13 failed (each ~130 s, the same as this path's measured ~128 s); 0 of 3 verifiable restores after the memory request; a failed restore costs the same as none.
    The retired snapshot class (sleep mode, enable_memory_snapshot, a restore phase with a fallback) is in git history before this commit. `health()` reports restore "cold_load"."""
    MODEL_ID, QUANT, SLEEP, COMPILE_CACHE = QWEN_ID, "awq_marlin", False, True

    @modal.enter()
    def load(self):
        self._load()
        self._gen(_PING, _PING_SCHEMA, 16)           # one guided request: warms the guided-decoding path before the first user


@app.function(image=image, volumes={WEIGHTS_DIR: weights}, secrets=secrets, timeout=3600)
def download(model_id: str):
    """Fetch weights into the Volume once (no GPU)."""
    from huggingface_hub import snapshot_download
    t0 = time.time()
    p = snapshot_download(model_id, token=os.environ.get("HF_TOKEN"))
    weights.commit()
    return {"model": model_id, "path": p, "seconds": round(time.time() - t0, 1)}


web_image = modal.Image.debian_slim(python_version="3.11").pip_install("fastapi[standard]")  # web tier only; no model here


@app.function(image=web_image)
@modal.fastapi_endpoint(method="GET")
def warm():
    """Spin the Qwen container up (first call after idle pays the cold start)."""
    t0 = time.time()
    h = CoreQwen().health.remote()
    h["warm_call_s"] = round(time.time() - t0, 2)
    return h
