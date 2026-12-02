# -*- coding: utf-8 -*-
"""chike-core: self-hosted conversational core for CHIKE v2 (2026-12-02).

The model here does CONVERSATION (understand a message into a JSON frame; phrase a reply from supplied facts). It is never a source of facts or numbers.
Self-hosted only: weights come from Hugging Face ONCE into a Volume; no message text leaves Modal.

Classes (one image, one L4 each, scale-to-zero, 10-minute idle):
  CoreQwen   Qwen/Qwen3-14B-AWQ (Apache-2.0), vLLM, guided JSON
  CoreGemma  google/gemma-3-12b-it (Gemma licence, gated), vLLM online fp8  -- comparison only (CP2)

Callable: generate(messages, json_schema=None, max_tokens=512) -> {text, usage, latency_s, model}; health(); warm().
NOTE: `.env()` must come before every add_local_* (R16).
"""
import os
import time

import modal

APP_NAME = os.environ.get("CHIKE_CORE_APP_NAME", "chike-core")
BUILD = os.environ.get("CHIKE_BUILD", "dev")
QWEN_ID = "Qwen/Qwen3-14B-AWQ"
GEMMA_ID = "google/gemma-3-12b-it"
VLLM_VERSION = "0.10.1.1"

app = modal.App(APP_NAME)
weights = modal.Volume.from_name("chike-core-weights", create_if_missing=True)
WEIGHTS_DIR = "/weights"

# Official vLLM image: vLLM and transformers ship as a tested pair (founder, 2026-12-02: no hand-pinned transformers).
# Tag v0.33.0 published 2026-11-02 (Docker Hub vllm/vllm-openai); the image entrypoint is the API server, so it is cleared.
VLLM_IMAGE = os.environ.get("CHIKE_VLLM_IMAGE", "vllm/vllm-openai:v0.33.0")
image = (
    modal.Image.from_registry(VLLM_IMAGE)
    .run_commands("ln -sf $(which python3) /usr/local/bin/python && python --version")
    .entrypoint([])
    .env({"HF_HOME": f"{WEIGHTS_DIR}/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1", "CHIKE_BUILD": BUILD})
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
                "usage": {"prompt": len(out.prompt_token_ids), "completion": len(o.token_ids)}, "model": self.MODEL_ID}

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
                "vllm": vllm.__version__, "gpu": self.gpu, "vram_total_gb": self.vram_gb, "load_s": self.load_s, "wake_s": getattr(self, "wake_s", None), "eager": self.EAGER, "compile_cache": self.COMPILE_CACHE}

    @modal.method()
    def vram(self):
        import torch
        free, total = torch.cuda.mem_get_info()
        return {"used_gb": round((total - free) / 2**30, 2), "total_gb": round(total / 2**30, 2), "gpu": self.gpu}


@app.cls(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=600, timeout=1800, enable_memory_snapshot=False)
class CoreQwen(_Core):
    MODEL_ID = QWEN_ID
    QUANT = "awq_marlin"

    @modal.enter()
    def load(self):
        self._load()


@app.cls(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=600, timeout=1800)
class CoreGemma(_Core):
    MODEL_ID = GEMMA_ID
    QUANT = "fp8"
    MAX_LEN = 6144

    @modal.enter()
    def load(self):
        self._load()


# ---- cold-start experiment variants (2026-12-03, founder item 3). Same model; short scaledown so each call is a REAL cold start. Not used in production. ----
_EXP_SCALEDOWN = int(os.environ.get("CHIKE_CORE_EXP_SCALEDOWN", "5"))
_EXP = dict(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=_EXP_SCALEDOWN, timeout=1800)


@app.cls(**_EXP)
class ExpCompileCache(_Core):
    MODEL_ID, QUANT, COMPILE_CACHE = QWEN_ID, "awq_marlin", True

    @modal.enter()
    def load(self):
        self._load()


@app.cls(**_EXP)
class ExpEager(_Core):
    MODEL_ID, QUANT, EAGER = QWEN_ID, "awq_marlin", True

    @modal.enter()
    def load(self):
        self._load()


@app.cls(**_EXP, enable_memory_snapshot=True, experimental_options={"enable_gpu_snapshot": True})
class ExpGpuSnapshot(_Core):
    """Snapshot phase: load, run one guided request (warm), put vLLM to sleep (level 1). After restore: wake it. The snapshot is taken ONCE per image version."""
    MODEL_ID, QUANT, SLEEP, COMPILE_CACHE = QWEN_ID, "awq_marlin", True, True

    @modal.enter(snap=True)
    def load(self):
        self._load()
        self._gen([{"role": "user", "content": "ping"}], {"type": "object", "properties": {"a": {"type": "integer"}}, "required": ["a"]}, 16)
        self.llm.sleep(level=1)

    @modal.enter(snap=False)
    def wake(self):
        t0 = time.time()
        self.llm.wake_up()
        self.wake_s = round(time.time() - t0, 2)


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
