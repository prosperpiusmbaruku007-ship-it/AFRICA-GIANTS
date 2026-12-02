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

    @modal.enter()
    def load(self):
        from vllm import LLM
        t0 = time.time()
        kw = dict(model=self.MODEL_ID, max_model_len=self.MAX_LEN, gpu_memory_utilization=0.92, enforce_eager=False, dtype="auto")
        if self.QUANT:
            kw["quantization"] = self.QUANT
        self.llm = LLM(**kw)
        self.load_s = round(time.time() - t0, 1)
        self.loaded_at = time.time()
        try:
            import torch
            self.vram_gb = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
            self.gpu = torch.cuda.get_device_name(0)
        except Exception:
            self.vram_gb, self.gpu = None, None

    def _gen(self, messages, json_schema=None, max_tokens=512, temperature=0.0):
        from vllm import SamplingParams
        kw = {}
        if json_schema:
            try:                                    # newer vLLM
                from vllm.sampling_params import StructuredOutputsParams
                kw["structured_outputs"] = StructuredOutputsParams(json=json_schema)
            except ImportError:                     # older vLLM
                from vllm.sampling_params import GuidedDecodingParams
                kw["guided_decoding"] = GuidedDecodingParams(json=json_schema)
        sp = SamplingParams(temperature=temperature, max_tokens=max_tokens, **kw)
        t0 = time.time()
        out = self.llm.chat(messages, sp, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})[0]
        dt = time.time() - t0
        o = out.outputs[0]
        return {"text": o.text, "finish": o.finish_reason, "latency_s": round(dt, 3),
                "usage": {"prompt": len(out.prompt_token_ids), "completion": len(o.token_ids)}, "model": self.MODEL_ID}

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
                "vllm": vllm.__version__, "gpu": self.gpu, "vram_total_gb": self.vram_gb, "load_s": self.load_s}

    @modal.method()
    def vram(self):
        import torch
        free, total = torch.cuda.mem_get_info()
        return {"used_gb": round((total - free) / 2**30, 2), "total_gb": round(total / 2**30, 2), "gpu": self.gpu}


@app.cls(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=600, timeout=1800, enable_memory_snapshot=False)
class CoreQwen(_Core):
    MODEL_ID = QWEN_ID
    QUANT = "awq_marlin"


@app.cls(image=image, gpu="L4", volumes={WEIGHTS_DIR: weights}, secrets=secrets, scaledown_window=600, timeout=1800)
class CoreGemma(_Core):
    MODEL_ID = GEMMA_ID
    QUANT = "fp8"
    MAX_LEN = 6144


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
