# -*- coding: utf-8 -*-
"""STAGE-1 REPORT LOGIC (pure Python): fit on an L4, the FP8 estimate, and the recommendation rule. The founder approves the stack; this only ranks.

Order of the rule (the founder's): ACCURACY FIRST, then memory, then speed, then cost. Accuracy = the mean of (frame field accuracy, covers accuracy, JSON validity, indicative pipeline pass); setups within 0.01 of the best accuracy are
a tie and are ordered by VRAM then median latency. A setup with MORE safety misses than the best eligible setup is excluded (a safety regression is not traded for speed). A setup that could not run is listed with its reason and never ranked."""
L4_GB = 24.0
UTIL = 0.92                    # chike-core: gpu_memory_utilization=0.92
MAX_LEN = 8192                 # chike-core: MAX_LEN
KV_BYTES_PER_TOKEN = 40 * 2 * 8 * 128 * 2          # Qwen3-14B: 40 layers x (K and V) x 8 KV heads x head dim 128 x 2 bytes (fp16 KV cache)
OVERHEAD_GB = 1.5              # CUDA context, activations, the LoRA slot


def l4_fit(weights_gb, vllm=True):
    """Does a stack with this much weight memory fit chike-core's vLLM settings on an L4? Returns {fits, kv_room_gb, full_length_sequences}."""
    budget = L4_GB * UTIL
    kv_room = budget - weights_gb - OVERHEAD_GB
    seq_gb = MAX_LEN * KV_BYTES_PER_TOKEN / 2 ** 30
    n = int(kv_room // seq_gb) if kv_room > 0 else 0
    return {"fits": bool(kv_room > seq_gb), "kv_room_gb": round(kv_room, 2), "full_length_sequences": n, "assumption": "weights_gb as measured/estimated; 8192-token sequences; fp16 KV cache; %.1f GB overhead" % OVERHEAD_GB}


FP8_ESTIMATE = {"setup": "vllm_fp8", "ran": False, "untested": True, "reason": "FP8 weight kernels need compute capability 8.9 (L4 yes, Kaggle T4 7.5 no): cannot run on Kaggle",
                "estimate": {"weights_gb": 15.0, "fit": l4_fit(15.0), "expected_accuracy": "closest to the bf16 base of the three quantisations, so the NF4-trained adapter should shift least; NOT measured",
                             "speed": "FP8 weight-only is memory-bound like AWQ but moves about 1.6x the bytes of 4-bit: expect slower decode than AWQ-Marlin on the same L4, faster than NF4-bnb"}}


def accuracy(r):
    parts = [r.get("frame_field_mean"), r.get("covers_accuracy"), r.get("json_valid"), r.get("pipeline_indicative_pass")]
    parts = [p for p in parts if p is not None]
    return round(sum(parts) / len(parts), 4) if parts else None


def recommend(results):
    ran = [r for r in results if r.get("ran")]
    for r in ran:
        r["accuracy"] = accuracy(r)
    eligible = [r for r in ran if r.get("accuracy") is not None and (r.get("l4_fit") or {}).get("fits")]
    out = {"ranked": [], "excluded": [], "not_run": [{"setup": r["setup"], "reason": r.get("reason")} for r in results if not r.get("ran")], "recommended": None}
    if not eligible:
        out["why"] = "no setup ran and fits an L4 with chike-core's settings"
        return out
    best_safety = min(r["safety_misses"] for r in eligible)
    keep = [r for r in eligible if r["safety_misses"] <= best_safety]
    out["excluded"] = [{"setup": r["setup"], "why": "more safety misses (%d) than the best (%d)" % (r["safety_misses"], best_safety)} for r in eligible if r not in keep]
    top = max(r["accuracy"] for r in keep)
    tied = [r for r in keep if top - r["accuracy"] <= 0.01]
    tied.sort(key=lambda r: (r["vram_peak_gb"], r["latency_median_s"]))
    rest = sorted([r for r in keep if r not in tied], key=lambda r: -r["accuracy"])
    out["ranked"] = [{"setup": r["setup"], "accuracy": r["accuracy"], "vram_peak_gb": r["vram_peak_gb"], "latency_median_s": r["latency_median_s"], "safety_misses": r["safety_misses"]} for r in tied + rest]
    out["recommended"] = tied[0]["setup"]
    out["why"] = "accuracy first (ties within 0.01 ordered by VRAM then latency); %d setup(s) in the tie" % len(tied)
    return out
