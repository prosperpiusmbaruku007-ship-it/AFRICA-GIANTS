# -*- coding: utf-8 -*-
"""Timing readers and the pre-registered DECISION RULE for the requant check 2 (founder, 2026-12-12). Pure; tested on the CPU against REAL lines of the requant_check log (tests/test_requant_check2.py).
What the first check showed (reports/requant_check/20261212T094143Z): llmcompressor's sequential pipeline prints "(k/N): Calibrating" / "(k/N): Propagating" per SUBGRAPH, and k = 1 is the EMBEDDING subgraph, so decoder layer j is subgraph j + 2 (a 14B model's 40 layers print N = 41... the first check saw (1/41), (2/41)); and AWQ's grid search prints
"Grid search for model.layers.0.<mapping>: 55%|...| 11/20 [05:54<04:50, 32.25s/it, best_error=...]" with a DIFFERENT cost per mapping (input_layernorm: 8.55 s/it, post_attention_layernorm: 32 s/it).
A layer is therefore timed by its mappings (AWQ) or by its subgraph markers (GPTQ). A projection built from PART of a layer is labelled a projection; it is never reported as a measurement.
Importing this module does nothing (R40)."""
import re

GRID = re.compile(r"Grid search for ([\w.]+):\s+(\d+)%\|[^|]*\|\s*(\d+)/(\d+)\s*\[([\d:]+)<([\d:?]+),\s*([\d.]+)\s*(s/it|it/s)(?:,\s*best_error=([^\]\s]+))?")
NONFINITE = re.compile(r"best_error=(?:nan|inf)|\bloss\b[^\n]{0,40}\b(?:nan|inf)\b|\bnan\b[^\n]{0,30}\bloss\b|overflow", re.I)
OOM = re.compile(r"out of memory|OutOfMemoryError|CUDA error: out of memory", re.I)
MAPPINGS_PER_LAYER = 3          # Qwen3-14B under llmcompressor 0.15.0: input_layernorm (q,k,v), post_attention_layernorm (gate,up), up_proj (down); the o_proj <- v_proj mapping is skipped for grouped-query attention. ASSUMED, not observed in full.
LAYERS = 40


def _secs(hms):
    try:
        p = [int(x) for x in hms.split(":")]
    except ValueError:
        return None
    s = 0
    for x in p:
        s = s * 60 + x
    return s


def parse_grid(text):
    """Ordered [{name, n, total, elapsed_s, s_per_it, error}] one entry per mapping, in order of first appearance, holding the LAST state seen (tqdm redraws the same line)."""
    out, idx = [], {}
    for line in (text or "").replace("\r", "\n").split("\n"):
        m = GRID.search(line)
        if not m:
            continue
        name, n, total, el, rate, unit, err = m.group(1), int(m.group(3)), int(m.group(4)), _secs(m.group(5)), float(m.group(7)), m.group(8), m.group(9)
        s_it = rate if unit == "s/it" else (1.0 / rate if rate else 0.0)          # tqdm prints "it/s" once an iteration is faster than a second
        st = {"name": name, "n": n, "total": total, "elapsed_s": el, "s_per_it": s_it, "error": err}
        if name in idx:
            if n >= out[idx[name]]["n"]:
                out[idx[name]] = st
        else:
            idx[name] = len(out)
            out.append(st)
    return out


def project_awq_layer(text, mappings=MAPPINGS_PER_LAYER, layer=0):
    """Seconds for ONE decoder layer from the grid-search lines of that layer. Completed mappings count at their real elapsed time; the one in progress at s/it x its total; every mapping not yet seen at the MOST EXPENSIVE mapping seen
    (an upper estimate: the unseen one is the down projection, the same size as gate/up). Returns {seconds, method, completed, in_progress, unseen, per_mapping} or None when no grid-search line has been seen."""
    ms = [m for m in parse_grid(text) if (".layers.%d." % layer) in m["name"]]
    if not ms:
        return None
    done = [m for m in ms if m["n"] >= m["total"]]
    cur = [m for m in ms if m["n"] < m["total"]]
    cost = {m["name"]: float(m["elapsed_s"] or 0) for m in done}
    for m in cur:
        cost[m["name"]] = m["s_per_it"] * m["total"]
    unseen = max(0, mappings - len(ms))
    top = max(cost.values())
    secs = sum(cost.values()) + unseen * top
    return {"seconds": secs, "method": "grid-search projection (%d completed, %d in progress, %d unseen priced at the dearest seen)" % (len(done), len(cur), unseen), "completed": len(done), "in_progress": len(cur), "unseen": unseen,
            "per_mapping": {k: round(v) for k, v in cost.items()}}


def project_h(layer_seconds, layers=LAYERS):
    return None if layer_seconds is None else layer_seconds * layers / 3600.0


def flags(text):
    """['nonfinite', 'oom'] seen in a log (an fp16 overflow shows as a nan/inf best_error or loss)."""
    out = []
    if NONFINITE.search(text or ""):
        out.append("nonfinite")
    if OOM.search(text or ""):
        out.append("oom")
    return out


def decide(proj):
    """THE PRE-REGISTERED RULE (recorded before the run, founder 2026-12-12): choose AWQ if its best variant projects <= 3 h; else GPTQ if <= 3 h; else RTN. A variant that overflowed (nonfinite), ran out of memory or produced no projection is
    NOT eligible. proj = {'a': {'h': float|None, 'flags': [...]}, 'b': ..., 'c': ..., 'd': ...} (a = AWQ bf16 cpu offload, b = AWQ fp16 cuda offload, c = GPTQ fp16 cuda offload, d = RTN). Returns (choice, reason)."""
    def ok(k):
        v = proj.get(k) or {}
        return v.get("h") is not None and not set(v.get("flags") or []) & {"nonfinite", "oom"}
    awq = [(proj[k]["h"], k) for k in ("a", "b") if ok(k)]
    if awq and min(awq)[0] <= 3.0:
        return "AWQ", "AWQ variant %s projects %.2f h (<= 3 h)" % (min(awq)[1], min(awq)[0])
    why = "AWQ best %s" % (("%.2f h (variant %s)" % min(awq)) if awq else "not eligible or not measured")
    if ok("c") and proj["c"]["h"] <= 3.0:
        return "GPTQ", "%s > 3 h; GPTQ projects %.2f h (<= 3 h)" % (why, proj["c"]["h"])
    why += "; GPTQ %s" % (("%.2f h" % proj["c"]["h"]) if ok("c") else "not eligible or not measured")
    return "RTN", why + " -> RTN (the fallback; it needs no calibration)"


KERNEL = re.compile(r"[^\n]*(?:Marlin|Exllama|Machete|Conch|Triton|Cutlass|AllSpark|Bitblas)[^\n]*[Kk]ernel[^\n]*|[^\n]*[Kk]ernel[^\n]*(?:WNA16|W4A16|GPTQ|AWQ|Marlin|mixed)[^\n]*|[^\n]*No (?:compatible|available)[^\n]*[Kk]ernel[^\n]*")


def kernel_lines(text, limit=8):
    """The vLLM log lines that name the linear kernel chosen for a W4A16 model (or say none could be)."""
    out = []
    for l in (text or "").replace("\r", "\n").split("\n"):
        if KERNEL.search(l) and l.strip() not in out:
            out.append(l.strip()[:300])
    return out[:limit]

