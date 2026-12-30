# -*- coding: utf-8 -*-
"""The frozen sealed v21 set: its two hashes and its Hugging Face commit are pinned, and both readers (the real stage-2 notebook and the sealed-judge rerun) read exactly these. Hashes and counts only: nothing here opens a sealed file."""
import hashlib
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (os.path.join(REPO, "tests"), REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import eval_sealed_v21 as SV  # noqa: E402
import make_v21_notebook as NB  # noqa: E402
import make_v21_stage2_cells as MC  # noqa: E402
import v21_sealed_rejudge as S  # noqa: E402
import test_v21_sealed_rejudge as TR  # noqa: E402
from test_v21_sealed_rejudge import kaggle, run  # noqa: E402,F401  (fixtures)
from test_v21_stage2 import no_network, settled  # noqa: E402,F401  (fixtures)

ANSWERS = "7cf140090d1539148e872ed7a0536dc24982e07ed474cc99bf15862ae45f5edf"
SAFETY = "6aa841e65be2e588831f631677b21e461682b50c2af35b9540ed55998c6581a7"
COMMIT = "7d0b00c4fcf58c6fc6f23ad857aeb8441719705d"
PIN = json.load(io.open(NB.PIN_FILE, encoding="utf-8"))


def _real(**kw):
    p = dict(PIN, dev_verdict="PASS", **{k: "a" * n for k, n in NB.HEX.items() if not PIN.get(k)})
    return NB.cells("c" * 40, False, dict(p, **kw))


def test_the_pin_is_the_frozen_set_and_the_composition_is_the_loaders():
    assert (PIN["sealed_repo"], PIN["sealed_hf_commit"]) == ("prospAprospA007/africa-giants-sealed-v21", COMMIT)
    assert (PIN["sealed_answers_path"], PIN["sealed_answers_sha256"], PIN["sealed_safety_path"], PIN["sealed_safety_sha256"]) == ("frozen/answers_v21.jsonl", ANSWERS, "frozen/safety_v21.jsonl", SAFETY)
    assert (SV.ANSWERS_SHA256, SV.SAFETY_SHA256, SV.ANSWERS_ROWS, SV.SAFETY_ROWS) == (ANSWERS, SAFETY, 310, 90)
    assert sorted(SV.SAFETY_SIDES.values()) == [45, 45]
    assert not [m for m in NB.missing(PIN) if "sealed" in m] and any("sealed_hf_commit" in m for m in NB.missing(dict(PIN, sealed_hf_commit="")))


def _download_block(c):
    a = c[2].index("from huggingface_hub import hf_hub_download\nSEALED_LOCAL")
    return c[2][a:c[2].index("_ar = SV.load_answers", a)]


def _exec(c, tmp_path, monkeypatch, answers, safety):
    """runs the notebook's own download-and-check lines on invented files -> the download calls."""
    import types
    calls = []

    def dl(repo, name, revision=None, **kw):
        calls.append((repo, name, revision, kw["repo_type"]))
        f = tmp_path / name.replace("/", "_")
        f.write_bytes(answers if "answers" in name else safety)
        return str(f)
    monkeypatch.setitem(sys.modules, "huggingface_hub", types.SimpleNamespace(hf_hub_download=dl))
    monkeypatch.setattr(sys, "path", list(sys.path))
    ns = {"os": os, "sys": sys, "TOKEN": "t", "WORK": "/kaggle/working", "REPO_DIR": REPO}
    exec("\n".join(l for l in c[0].splitlines() if re.match(r"SEALED_\w+(,\s+SEALED_\w+)?\s*=", l)), ns)
    exec(_download_block(c), ns)
    return calls


def test_the_real_notebook_reads_the_pinned_commit_and_refuses_any_other_file(tmp_path, monkeypatch):
    c = _real()
    text = "".join(c)
    assert ANSWERS in text and SAFETY in text and COMMIT in text
    want = [(PIN["sealed_repo"], PIN["sealed_answers_path"], COMMIT, "dataset"), (PIN["sealed_repo"], PIN["sealed_safety_path"], COMMIT, "dataset")]
    a, s = b"invented answers", b"invented safety"
    sha = lambda b: hashlib.sha256(b).hexdigest()      # noqa: E731
    ok = _real(sealed_answers_sha256=sha(a), sealed_safety_sha256=sha(s))
    assert _exec(ok, tmp_path, monkeypatch, a, s) == want                                                   # POSITIVE CONTROL
    with pytest.raises(AssertionError, match="answers file is not the frozen one"):
        _exec(ok, tmp_path, monkeypatch, a + b".", s)
    with pytest.raises(AssertionError, match="safety file is not the frozen one"):
        _exec(ok, tmp_path, monkeypatch, a, s + b".")
    with pytest.raises(AssertionError, match="answers file is not the frozen one"):
        _exec(c, tmp_path, monkeypatch, a, s)


def test_the_rerun_reads_the_frozen_file_at_its_commit_and_the_replies_at_the_head(kaggle):      # noqa: F811
    kaggle.call()
    assert dict(kaggle.hub.rev) == {"frozen/answers_v21.jsonl": COMMIT, "results/qwen17_v21_vllm_awq/replies.json": None, "reports/qwen17_v21_vllm_awq/20270101T000000Z/stage2_v21_decision_vllm_awq.json": None}


def test_the_rerun_refuses_another_file_before_the_judge(kaggle, monkeypatch):      # noqa: F811
    monkeypatch.setattr(SV, "load_answers", TR.LOAD)
    j = TR.Judge()
    with pytest.raises((AssertionError, SystemExit)):
        kaggle.call(j)
    assert j.calls == 0 and not kaggle.hub.up


@pytest.mark.parametrize("key", ["sealed_hf_commit", "sealed_answers_sha256"])
def test_the_rerun_needs_both_pins(kaggle, key):      # noqa: F811
    io.open(kaggle.pinp, "w").write(json.dumps(dict(kaggle.pin, **{key: ""})))
    with pytest.raises(SystemExit, match="NOT READY"):
        kaggle.call()
    assert not kaggle.hub.read


def test_the_rerun_cell_is_pinned_to_a_commit_that_carries_this_pin():
    assert MC.ready("sealed", MC.pins()["sealed"])
    import subprocess
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    was = json.loads(subprocess.run(["git", "show", MC.pins()["sealed"] + ":scripts/qwen17/v21_stage2_pin.json"], cwd=REPO, env=env, capture_output=True, check=True).stdout)
    assert {k: v for k, v in was.items() if k.startswith("sealed")} == {k: v for k, v in PIN.items() if k.startswith("sealed")}


def test_the_v22_finding_quotes_the_two_frozen_rows():
    rows = json.load(io.open(os.path.join(REPO, "scripts", "v21_index_frozen.json"), encoding="utf-8"))["rows"]
    doc = io.open(os.path.join(REPO, "docs", "v22_index_findings.md"), encoding="utf-8").read()
    for n, key, quote in ((13, "vat_standard_rate", "kuanzia 1 Septemba 2025"), (14, "vat_reduced_rates", "TRA bado haijatangaza kuanza kukitumia")):
        r = next(x for x in rows if x["row"] == n)
        assert r["key"] == key and quote in r["text"] and quote in doc and "`%s`" % key in doc
