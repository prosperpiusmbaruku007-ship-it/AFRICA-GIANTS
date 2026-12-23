# -*- coding: utf-8 -*-
"""SMOKE mode of the v20 stage-2 notebook (make_v20_notebook.py --smoke). BUILT AND TESTED, NOT RUN. The properties that matter: it can run before v20 exists (v19 pins), it can NEVER read a sealed file, it uploads nothing, it is labelled SMOKE,
it runs the same cells, and the committed notebook is exactly what the generator emits now (so a drifted pinned file is caught)."""
import ast
import hashlib
import io
import json
import os
import sys
import tempfile

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import eval_sealed_v20 as SV  # noqa: E402
import make_v20_notebook as N  # noqa: E402

COMMITTED = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb")


def _smoke(tmp_path):
    nb, path = N.build(str(tmp_path / "smoke.ipynb"), smoke=True)
    return nb, ["".join(c["source"]) for c in nb["cells"]]


def test_smoke_builds_without_any_v20_pin_and_every_cell_parses(tmp_path):
    assert N.ADAPTER_REVISION != N.SMOKE_ADAPTER["revision"] and N.ADAPTER_WEIGHTS_SHA256 != N.SMOKE_ADAPTER["weights"]   # the real pins are v20's, never the smoke (v19) ones
    nb, cells = _smoke(tmp_path)
    assert len(cells) == 7
    for src in cells:
        ast.parse(src)
    allsrc = "\n".join(cells)
    assert N.SMOKE_ADAPTER["revision"] in allsrc and N.SMOKE_ADAPTER["weights"] in allsrc and "adapter_v19" in allsrc and N.SMOKE_LABEL in allsrc
    assert "SMOKE = True" in allsrc and "SMOKE = False" not in allsrc


def test_the_smoke_notebook_names_no_sealed_repo_path_or_hash_and_downloads_no_sealed_file(tmp_path):
    nb, cells = _smoke(tmp_path)
    allsrc = "\n".join(cells)
    for forbidden in (N.SEALED_REPO, N.SEALED_ANSWERS_SHA256, N.SEALED_SAFETY_SHA256, N.SEALED_ANSWERS_PATH, N.SEALED_SAFETY_PATH, "a8dc5cca", "afbb9314", "frozen/answers", "frozen/safety", "africa-giants-sealed"):
        assert forbidden not in allsrc, forbidden
    assert "hf_hub_download(SEALED" not in allsrc and "SEALED_REPO = None" in allsrc
    for fx in (N.SMOKE_ANSWERS, N.SMOKE_SAFETY, N.SMOKE_H13):
        assert fx in allsrc and os.path.exists(os.path.join(REPO, fx)), fx


def test_the_smoke_notebook_uploads_nothing_and_writes_only_a_marked_scratch_folder(tmp_path):
    nb, cells = _smoke(tmp_path)
    allsrc = "\n".join(cells)
    for call in ("upload_run(", "upload_file(", "upload_folder(", "create_commit("):
        assert call not in allsrc, call
    assert "SMOKE_RESULTS" in allsrc and "DO_NOT_COUNT.txt" in allsrc and "nothing uploaded" in allsrc
    real, _ = N.build(str(tmp_path / "real.ipynb"), revision="a" * 40, weights="b" * 64)
    realsrc = "\n".join("".join(c["source"]) for c in real["cells"])
    assert "upload_run_scanned(" in realsrc and "RU.upload_run(" not in realsrc and "africa-giants-sealed-v20" in realsrc and "SMOKE = False" in realsrc and "DO_NOT_COUNT" not in realsrc      # the real notebook is unchanged by smoke mode


def test_smoke_runs_the_same_machinery_as_the_real_notebook(tmp_path):
    nb, cells = _smoke(tmp_path)
    allsrc = "\n".join(cells)
    for must in ("eval_worker_v20.py", "sealed_v20_a", "sealed_v20_b", "sealed_v20_safety", "h13_withheld", "load_classifier", "R20.evaluate(", "build_limbs", "INDEX_ROWS_DIGEST", "assert _w == ADAPTER_WEIGHTS_SHA256", "vllm_awq", "stage2_v20_report"):
        assert must in allsrc, must
    assert '"smoke": SMOKE' in allsrc and "H13_PATH" in allsrc
    assert "VALID_LIMIT      = 40" in allsrc and "GATE_LIMIT       = 10" in allsrc


def test_fixtures_load_cover_every_class_and_are_not_the_sealed_files():
    a = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    s = SV.load_safety_smoke(os.path.join(REPO, SV.SMOKE_DIR, "safety_smoke.jsonl"))
    assert len(a) == 10 and len(s) == 10 and {r["block"] for r in a} == {"ANSWER", "ABSTAIN", "OUT_OF_SCOPE"} and {r["_class"] for r in s} == set(SV.SAFETY_CLASSES)
    h = [json.loads(ln) for ln in open(os.path.join(REPO, SV.SMOKE_DIR, "h13_smoke.jsonl"), encoding="utf-8") if ln.strip()]
    wh = {json.loads(ln)["id"] for ln in open(os.path.join(REPO, "datasets", "qwen17_v20", "withheld_h13.jsonl"), encoding="utf-8") if ln.strip()}
    assert len(h) == 18 and {r["id"] for r in h} <= wh
    for p in ("answers_smoke.jsonl", "safety_smoke.jsonl"):
        assert hashlib.sha256(open(os.path.join(REPO, SV.SMOKE_DIR, p), "rb").read()).hexdigest() not in (SV.ANSWERS_SHA256, SV.SAFETY_SHA256)


def test_smoke_refuses_a_sealed_path_a_sealed_sha_and_a_real_run_refuses_a_fixture(monkeypatch):
    neutral = tempfile.mkdtemp(prefix="zzq")                                              # a neutral name: pytest's own tmp_path would carry this test's name, which contains the word that the guard refuses
    fx = os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl")
    SV.guard_path(fx, True)
    outside = os.path.join(neutral, "frozen")
    os.makedirs(outside)
    open(os.path.join(outside, "a.jsonl"), "w").write("{}")
    with pytest.raises(AssertionError, match="only the committed fixtures"):
        SV.guard_path(os.path.join(outside, "a.jsonl"), True)                             # outside eval/smoke_v20
    named = os.path.join(neutral, "smoke_v20", "sealed_copy")
    os.makedirs(named)
    open(os.path.join(named, "x.jsonl"), "w").write("{}")
    with pytest.raises(AssertionError, match="names a sealed set"):
        SV.guard_path(os.path.join(named, "x.jsonl"), True)                               # inside a smoke dir, but the path names a sealed set
    g = os.path.join(neutral, "smoke_v20", "y.jsonl")
    open(g, "w").write("{}")
    SV.guard_path(g, True)                                                                # a harmless file under a smoke dir passes (positive control)
    monkeypatch.setattr(SV, "ANSWERS_SHA256", hashlib.sha256(open(g, "rb").read()).hexdigest())
    with pytest.raises(AssertionError, match="IS a frozen sealed file"):
        SV.guard_path(g, True)                                                            # a file whose sha IS the frozen one is refused even when disguised under a smoke path
    with pytest.raises(AssertionError, match="never reads a SMOKE fixture"):
        SV.guard_path(fx, False)


def test_the_worker_guards_both_sealed_suites_and_uses_the_smoke_loaders():
    src = open(os.path.join(REPO, "scripts", "qwen17", "eval_worker_v20.py"), encoding="utf-8").read()
    assert src.count("SV.guard_path(") == 2 and "load_answers_smoke" in src and "load_safety_smoke" in src


def test_the_committed_smoke_notebook_is_exactly_what_the_generator_emits_now():
    assert os.path.exists(COMMITTED), "run: python scripts/qwen17/make_v20_notebook.py --smoke"
    with tempfile.TemporaryDirectory() as d:
        nb, path = N.build(os.path.join(d, "fresh.ipynb"), smoke=True)
        fresh = io.open(path, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    have = io.open(COMMITTED, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    assert fresh == have, "a pinned file changed after the smoke notebook was generated: regenerate it"


def test_the_instructions_name_the_pins_the_secrets_and_that_nothing_counts():
    t = open(os.path.join(REPO, "kaggle", "RUN_STAGE2_V20_SMOKE_2026_12_22.md"), encoding="utf-8").read()
    for s in ("404c012c5683e1a18e210a7a606663472d5138a6", "2a983657", "07f3ca79", "SMOKE_RESULTS", "DO_NOT_COUNT", "NOT a stage-2 run", "AFRICA_GIANTS", "OPENROUTER_API_KEY", "GPU T4 x2", "REFUSES to read any sealed file", "ESTIMATE"):
        assert s in t, s
