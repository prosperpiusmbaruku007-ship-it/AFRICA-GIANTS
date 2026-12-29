# -*- coding: utf-8 -*-
"""The committed result of the 2026-12-29 retrieval replay: the exact bytes the founder uploaded, no question or fact text inside, and the decision record states its numbers."""
import hashlib
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(REPO, "eval", "controls", "v21_phase1", "retrieval_replay_v21.json")
SHA = "076d596bc6333982ee854d273c85d782aa63102737231bf2f2cc1a9a0901fb0f"


def _strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)
    elif isinstance(x, str):
        yield x


def test_the_result_is_the_uploaded_file_and_holds_no_text():
    raw = open(RESULT, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA
    strings = set(_strings(json.loads(raw)))
    texts = {t for t in json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8"))}
    questions = {r["question_sw"] for r in json.load(open(os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json"), encoding="utf-8"))["rows"]}
    assert strings and texts and questions and not strings & (texts | questions)


def test_the_decision_record_states_the_numbers_of_the_file():
    d = json.load(open(RESULT, encoding="utf-8"))
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-29_v21_replay_result.md"), encoding="utf-8").read()
    assert SHA in doc and d["first_arm_clearing_every_bar"] is None and "**First arm clearing every bar: none.**" in doc
    for arm, r in d["arms"].items():
        b = r["b"]
        line = next(x for x in doc.splitlines() if x.startswith("| %s |" % arm) or x.startswith("| %s (" % arm))
        assert "%d/14" % (14 - len(r["a"]["misses"])) in line, arm
        assert "%d / %d / %d" % (len(b["rank1_changed"]), len(b["lost_correct"]), len(b["lost_other_to_read"])) in line, arm
        assert line.count("13/13") == 2 and r["c"]["pass"] and r["d"]["pass"] and r["e"]["pass"], arm
