# -*- coding: utf-8 -*-
"""Shared paths for the v19 stage-2 diagnosis (2026-12-19). Offline, CPU, committed artifacts only. No sealed text is read anywhere in this folder."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
V19 = "eval/results/runs/qwen17_v19_vllm_awq_20261219T064144Z/"
V18 = "eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/"
LIVE_GATE = "eval/results/gate_production_0e11c3d.json"
def jl(p): return json.load(open(p, encoding="utf-8"))
def dump(o, name):
    import collections
    json.dump(o, open(os.path.join(H, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda x: dict(x) if isinstance(x, collections.Counter) else str(x))
