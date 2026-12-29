# -*- coding: utf-8 -*-
"""The pinned judge (chike/judge.py: qwen/qwen3-32b, DeepInfra, temperature 0, seed 42, majority of 5) with the ONE sentence the founder signed on 2026-12-27 (docs/decisions/2026-12-26_partial_coverage_measurement_impact.md section 6b).
SYMMETRIC: the same module grades v21's replies and the live baseline's stored replies. It is a private copy of the module, so the shared `chike.judge` keeps its own instructions."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SENTENCE = ("On a multi-part gold, covered parts are graded against the gold; a missing-part line is not a defect only when no shown fact carries that part; a missing-part line on a fully covered answer is a defect.")


def load():
    spec = importlib.util.spec_from_file_location("chike_judge_v21", os.path.join(REPO, "chike", "judge.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.JUDGE_SYS = m.JUDGE_SYS + " " + SENTENCE
    return m
