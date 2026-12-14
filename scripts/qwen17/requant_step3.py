# -*- coding: utf-8 -*-
"""Pure helpers for the v18 merge + re-quantize notebook (plan step 3; pre-registered in docs/decisions/2026-12-12_requant_step3_preregistration.md before any run).
 * `QUANT_B` / `QUANT_C`: the settings of the two allowed variants, EXACTLY as requant_check2 measured them (reports/requant_check2/20261212T132316Z): b = AWQ, fp16, activations offloaded to cuda (166.5 s per layer, 1.85 h projected for 40 layers, 11.8 GB peak on one T4),
   c = GPTQ W4A16_ASYM, fp16, offload cuda (70.6 s per layer, 0.78 h). The fallback order and the stop rule are data here and are tested.
 * `finite_report(dir)`: the PER-LAYER inf / nan check of a quantized checkpoint (every floating tensor of every decoder layer, the embedding and the head), run after the save; the LIVE check is `requant_timing.flags` on the streamed quantizer log.
 * `provenance(...)`: the file written next to the weights (`requant_provenance.json`) that the stage-2 notebook reads: which adapter revision, which dataset sha, which recipe, which calibration ids.
 * `outcome(...)`: what a run of one variant counts as: ok / overflow / killed / failed.
Importing this module does nothing (R40); torch / safetensors are imported inside `finite_report`."""
import hashlib
import json
import os
import re

QUANT_B = {"name": "b", "variant": "awq", "scheme": "W4A16_ASYM", "dtype": "fp16", "offload": "cuda", "num_samples": 256, "max_seq_length": 2048, "pipeline": "sequential", "ignore": ["lm_head"], "targets": ["Linear"],
           "measured_layer_s": 166.5, "projected_h": 1.85, "peak_gpu_mib": 11811, "check": "reports/requant_check2/20261212T132316Z"}
QUANT_C = {"name": "c", "variant": "gptq", "scheme": "W4A16_ASYM", "dtype": "fp16", "offload": "cuda", "num_samples": 256, "max_seq_length": 2048, "pipeline": "sequential", "ignore": ["lm_head"], "targets": ["Linear"],
           "measured_layer_s": 70.6, "projected_h": 0.78, "peak_gpu_mib": 10649, "check": "reports/requant_check2/20261212T132316Z"}
VARIANTS = {"b": QUANT_B, "c": QUANT_C}
ORDER = ("b", "c")                       # the pre-registered order: b first; ONE rerun with c after an overflow or a watchdog kill; a second failure STOPS
MAX_IDLE_S = 25 * 60                     # no new layer for 25 minutes: the quantizer is killed
MAX_PROJECTED_H = 3.5                    # a projection over 3.5 h: killed
FAILING = ("overflow", "killed", "failed")


def outcome(ended, exit_code, flags, finite_bad=()):
    """'ok' | 'overflow' | 'killed' | 'failed' for ONE variant run. `ended` is the monitor's reason (exited / stalled / too_slow / no_progress_markers / watchdog), `flags` the log flags (nonfinite / oom), `finite_bad` the layers the post-save check found non-finite."""
    if "nonfinite" in (flags or []) or finite_bad:
        return "overflow"
    if ended in ("stalled", "too_slow", "no_progress_markers", "watchdog"):
        return "killed"
    if ended == "exited" and exit_code == 0 and "oom" not in (flags or []):
        return "ok"
    return "failed"


def next_variant(history):
    """Which variant to run next given the list of (variant, outcome) so far: 'b' first; 'c' once after a failing b; None = stop (success, or c also failed, or a variant would repeat)."""
    if not history:
        return "b"
    if history[-1][1] == "ok":
        return None
    done = [v for v, _o in history]
    for v in ORDER:
        if v not in done:
            return v
    return None


def verdict(history):
    """'DONE' | 'RERUN <v>' | 'STOP' for the history so far (the notebook prints it)."""
    if history and history[-1][1] == "ok":
        return "DONE"
    n = next_variant(history)
    return ("RERUN " + n) if n else "STOP"


# ---- 2026-12-14 (founder's setup-cause retry; recipe, calibration, settings and bars unchanged) ------------------------------------------------------------------------------------------------------------------------------------------
RETRY_ORDER = ("c",)          # the ONE more run: variant c (GPTQ) with the memory fault fixed. No AWQ. If it fails the notebook STOPS (no automatic fourth try)
_BEST_ERR = re.compile(r"(\d+)/(\d+)\s*\[[^\]]*best_error=(nan|inf)", re.I)
_BEST_ERR_ONLY = re.compile(r"best_error=(?:nan|inf)", re.I)
_NONFINITE_OTHER = re.compile(r"\bloss\b[^\n]{0,40}\b(?:nan|inf)\b|\bnan\b[^\n]{0,30}\bloss\b|overflow", re.I)


def nonfinite_in_log(text):
    """True when a streamed quantizer log shows a real non-finite value. requant_timing.NONFINITE is unchanged (the frozen check-2 notebook pins that file), with ONE exception made here: AWQ's grid search prints best_error=inf at progress 0 of every
    mapping BEFORE its first candidate is scored (`0/20 [00:00<?, ?it/s, best_error=inf]`), which is the initial value, not an overflow (the v18 step-3 variant-b run was flagged `nonfinite` with bad_layers [] and every later best_error finite).
    nan anywhere, an inf once a candidate has been scored (n >= 1), and every non-best_error pattern (loss nan / inf, 'overflow') still count."""
    import requant_timing as RT
    for line in (text or "").replace("\r", "\n").split("\n"):
        if not RT.NONFINITE.search(line):
            continue
        if _BEST_ERR_ONLY.search(line) and not _NONFINITE_OTHER.search(line):
            m = _BEST_ERR.search(line)
            if m and m.group(3).lower() == "inf" and int(m.group(1)) == 0:
                continue
        return True
    return False


def flags(text):
    """['nonfinite', 'oom'] for a log, with `nonfinite_in_log`'s rule (requant_timing.flags minus the best_error=inf-at-progress-0 false positive)."""
    import requant_timing as RT
    out = []
    if nonfinite_in_log(text):
        out.append("nonfinite")
    if RT.OOM.search(text or ""):
        out.append("oom")
    return out


def retry_verdict(history):
    """The retry's own rule (history = [(variant, outcome)] of THIS notebook run): 'DONE' after an ok run; 'STOP' after any failure (one run only)."""
    if history and history[-1][1] == "ok":
        return "DONE"
    return "STOP" if history else "RUN " + RETRY_ORDER[0]


_LAYER = re.compile(r"(?:^|\.)layers\.(\d+)\.")


def finite_report(save_dir):
    """{'layers_checked': n, 'tensors_checked': n, 'bad_layers': [layer indices or 'embed'/'head'], 'bad_tensors': [first 10 names]} over every FLOATING tensor of every safetensors shard in `save_dir` (packed integer weights are skipped:
    their scales and zero points are floating tensors and are checked)."""
    import torch
    from safetensors import safe_open
    layers, bad_layers, bad_tensors, n = set(), set(), [], 0
    shards = sorted(f for f in os.listdir(save_dir) if f.endswith(".safetensors"))
    for f in shards:
        with safe_open(os.path.join(save_dir, f), framework="pt") as sf:
            for k in sf.keys():
                t = sf.get_tensor(k)
                m = _LAYER.search(k)
                where = int(m.group(1)) if m else ("embed" if "embed" in k else ("head" if "lm_head" in k else "other"))
                if isinstance(where, int):
                    layers.add(where)
                if t.is_floating_point():
                    n += 1
                    if not bool(torch.isfinite(t).all()):
                        bad_layers.add(where)
                        if len(bad_tensors) < 10:
                            bad_tensors.append(k)
    return {"layers_checked": len(layers), "tensors_checked": n, "bad_layers": sorted(bad_layers, key=str), "bad_tensors": bad_tensors, "shards": len(shards)}


def sha_of(path, lf=True):
    b = open(path, "rb").read()
    return hashlib.sha256(b.replace(b"\r\n", b"\n") if lf else b).hexdigest()


def provenance(adapter_repo, adapter_subdir, adapter_revision, base_model, base_revision, dataset_sha256, calibration_ids, variant, repo_head, versions, quantize_s, merge_report, finite):
    """The file the stage-2 notebook reads before it trusts a merged model (and refuses on any mismatch)."""
    return {"what": "v18 adapter merged into bf16 Qwen3-14B and quantized W4A16 by LLM Compressor", "adapter_repo": adapter_repo, "adapter_subdir": adapter_subdir, "adapter_revision": adapter_revision, "base_model": base_model, "base_revision": base_revision,
            "dataset_sha256": dataset_sha256, "calibration_n": len(calibration_ids), "calibration_ids_sha256": hashlib.sha256("\n".join(calibration_ids).encode("utf-8")).hexdigest(), "variant": dict(variant), "repo_head": repo_head,
            "versions": versions, "quantize_seconds": quantize_s, "merge": merge_report, "finite_check": finite}
