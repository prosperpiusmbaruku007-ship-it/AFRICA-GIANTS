# -*- coding: utf-8 -*-
"""The v22 smoke, whole, through the worker: a REAL transformers Trainer on CPU, the tiny model of tests/_v21_train_probe.py and the smoke's own on-disk hub. Run by tests/test_v22_train_smoke.py in a clean interpreter.
    python tests/_v22_train_probe.py whole|no_plant WORKDIR"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts", "qwen17")]
import _v21_train_probe as P  # noqa: E402


def whole(work, plant=True):
    """the driver itself, on the real current rows: three launches through the worker, one process, tiny model. Stubbed: the GPU memory files and the line only a bitsandbytes optimizer prints."""
    import contextlib
    import train_worker_v22 as W
    import v22_train_smoke as S

    def go(cfg, token):
        cfg = dict(cfg) if plant else dict(cfg, plant_nonfinite_at=None)
        with open(os.path.join(work, S.LOG), "a", encoding="utf-8") as log, contextlib.redirect_stdout(log):
            if cfg["resume_path"]:
                print("RESUME: optimizer state loaded (stub)")
            P.run(W, S.LocalHub(cfg["hub_dir"], cfg["hub_run"]), cfg)
        for r in (0, 1):
            json.dump({"rank": r, "peak_reserved_gb": 12.0, "gpu_gb": 15.0}, open(os.path.join(work, "v22_memory_%s_rank%d.json" % (cfg["launch"], r)), "w"))
    try:
        S.run("p" * 40, work, __import__("time").time(), None, False, go=go)
        code = None
    except SystemExit as e:
        code = str(e)
    return {"exit": code, "report": json.load(open(os.path.join(work, S.OUT))), "left": sorted(os.listdir(work))}


if __name__ == "__main__":
    n, w = sys.argv[1:]
    print("PROBE_RESULT " + json.dumps(whole(w, n == "whole")))
