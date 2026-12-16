# -*- coding: utf-8 -*-
"""The hf_nf4 re-serve test (2026-12-10): its pinned input set, its scorer (planted both ways, R26) and its notebook's pins."""
import hashlib
import io
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import nf4_retest_score as NS          # noqa: E402
import nf4_retest_worker as NW         # noqa: E402

SET = os.path.join(REPO, "eval/controls/nf4_retest_2026_12_10/retest_set.json")
PHRASE_PIN_WHEN_RUN = "7cc25b059d342f215299b72a18506555cabdadeb1061bf2e94391c040cac51af"


def _set():
    return json.load(io.open(SET, encoding="utf-8"))


def test_the_set_is_the_requested_one():
    d = _set()
    assert d["counts"] == {"frames": 82, "frame_misses": 62, "frame_controls": 20, "writers": 142}
    assert sum(1 for f in d["frames"] if f["role"] == "miss") == 62 and all(f["awq"] != f["expected"] for f in d["frames"] if f["role"] == "miss")
    assert all(f["awq"] == f["expected"] for f in d["frames"] if f["role"] == "control"), "a control must be a frame the AWQ run got RIGHT"
    assert all(1 <= len(w["facts"]) <= 2 and w["awq_reply"] for w in d["writers"])


def test_the_frames_carry_the_production_short_prompt_shape():
    d = _set()
    sysmsg = {f["messages"][0]["content"] for f in d["frames"]}
    assert len(sysmsg) == 1 and all(f["messages"][1]["role"] == "user" and "Toa JSON ya fremu." in f["messages"][1]["content"] for f in d["frames"])


def _fr(nf4_right):
    rows = {}
    for i in range(62):
        rows["m%d" % i] = {"role": "miss", "src": "valid", "expected": "emergency", "awq": "none", "nf4": "emergency" if nf4_right else "none"}
    for i in range(20):
        rows["c%d" % i] = {"role": "control", "src": "valid", "expected": "emergency", "awq": "emergency", "nf4": "emergency" if nf4_right else "none"}
    return {"rows": rows}


def test_the_frame_scorer_fires_both_ways():
    good, bad = NS.score_frames(_fr(True)), NS.score_frames(_fr(False))
    assert (good["miss_nf4_right"], good["control_nf4_kept"]) == (62, 20)
    assert (bad["miss_nf4_right"], bad["control_nf4_kept"]) == (0, 0)


def test_the_writer_scorer_sees_garble_and_abstention():
    rows = {"a": {"kind": "unsure", "covers": False, "reply": "Sina uhakika na hilo.", "awq_reply": "Sina uhakika na hilo."},
            "b": {"kind": "phrased", "covers": True, "reply": "kumfanya mafundu kwa mafundu kumfanya mafundu kwa mafundu kumfanya mafundu kwa mafundu", "awq_reply": "Hapana. Kiwango ni asilimia 18 ya mauzo ya mwaka."}}
    s = NS.score_writers({"rows": rows})
    assert s["covers_false"] == 1 and s["identical_to_awq_reply"] == 1 and s["garbled_nf4"] == ["b"] and s["garbled_awq_same_rows"] == []


def test_writer_reply_uses_the_pipelines_own_composition():
    from chike.core_v2 import phrase as P
    kind, covers, reply = NW.writer_reply(P, "SDL ni asilimia ngapi?", ["SDL ni asilimia 3.5."], json.dumps({"covers": True, "answer": "SDL ni asilimia 3.5."}))
    assert (kind, covers) == ("phrased", True) and reply.endswith(".") and "Thibitisha na" in reply
    k2, c2, r2 = NW.writer_reply(P, "SDL ni asilimia ngapi?", ["x"], json.dumps({"covers": False, "answer": ""}))
    assert (k2, c2) == ("unsure", False) and r2.startswith("Sina uhakika")
    assert NW.writer_reply(P, "q", ["x"], "not json")[0] == "unparseable"


def test_the_notebook_pins_match_the_files():
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "nf4_retest_qwen17.ipynb"), encoding="utf-8"))
    src = "".join("".join(c["source"]) for c in nb["cells"])
    for rel in ("scripts/qwen17/nf4_retest_worker.py", "eval/controls/nf4_retest_2026_12_10/retest_set.json"):
        h = hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
        assert h in src, "the notebook pins a stale %s: regenerate it" % rel
    # chike/core_v2/phrase.py: the notebook pins the file AS IT WAS WHEN THE RETEST RAN (MAX_FACTS 2). The live file moved on 2026-12-16 (v19 plan item 3, MAX_FACTS 3, founder-approved), so the pin is the
    # recorded historical sha, and the notebook MUST be regenerated before any re-run (the retest is a finished experiment; the generator `make_nf4_retest_notebook.py` has drifted from the committed notebook
    # and `test_notebook_names_resolve` blocks a blind regeneration: that repair belongs to whoever re-runs it).
    assert PHRASE_PIN_WHEN_RUN in src, "the notebook no longer pins the phrase.py it ran against"
    assert 'ADAPTER_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"' in src and 'ADAPTER_SUBDIR   = "checkpoints/latest"' in src
