# -*- coding: utf-8 -*-
"""A10 on the frozen VALID split uses the rarity table of the index the valid rows were written against (founder, 2026-12-21, option 1); train and new rows use the current table. Each limb planted both ways (R26)."""
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts"), REPO):
    sys.path.insert(0, p)
pytestmark = pytest.mark.skipif(not os.path.exists(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl")), reason="base valid file absent")
THREE = ("q18_11158", "q18_11159", "q18_11160")


@pytest.fixture(scope="module")
def mods():
    """R40: the v19-sources flag, the cwd and the fresh `build_dataset` / `audit_dataset` imports are THIS module's, set up here and undone on teardown. They used to be set at IMPORT time (collection), so any test file sharing a
    pytest process with this one (the pre-push hook deals files into chunks by position) saw CHIKE_V19_SOURCES=1 and the v19 statements as sources: test_qwen17_statement_rows failed in that chunk (2026-12-25)."""
    saved_env, saved_cwd = os.environ.get("CHIKE_V19_SOURCES"), os.getcwd()
    names = ("build_dataset", "audit_dataset", "answer_statements", "statement_rows", "w6_gen", "w6_paraphrase_cell", "w6_gold_checks")      # the flag is read at import by answer_statements and statement_rows too
    saved_mods = {n: sys.modules.pop(n) for n in names if n in sys.modules}          # the flag is read when build_dataset is first imported: import it fresh, under the flag
    os.environ["CHIKE_V19_SOURCES"] = "1"
    os.chdir(REPO)
    try:
        import build_dataset as B
        import audit_dataset as AD
        yield B, AD
    finally:
        for n in names:
            sys.modules.pop(n, None)
        sys.modules.update(saved_mods)
        os.chdir(saved_cwd)
        if saved_env is None:
            os.environ.pop("CHIKE_V19_SOURCES", None)
        else:
            os.environ["CHIKE_V19_SOURCES"] = saved_env


def _rows():
    return {r["id"]: r for r in (json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8"))}


def test_the_three_valid_rows_pass_under_the_pinned_table(mods):
    B, AD = mods
    rows = _rows()
    for i in THREE:
        assert AD.a10(dict(rows[i], _file="valid.jsonl"), B) == [], i


def test_control_the_same_three_rows_fail_under_the_current_table(mods):
    """The control that shows the pinned table is what makes them pass: tagged as TRAIN rows they use the current table and fail (they are not in the base id set only when the id is changed)."""
    B, AD = mods
    if len(B.SOURCES) < 395:
        pytest.skip("build_dataset was imported earlier in this process without CHIKE_V19_SOURCES=1 (the v19 statement sources are not loaded), so the current rarity table is not the build's; the control is meaningful only with them")
    rows = _rows()
    for i in THREE:
        r = dict(rows[i], id="train_copy_" + i)
        r.pop("_file", None)
        assert AD.a10(r, B), i


def _planted(B, AD):
    """A row that fails A10 limb (b) under the PINNED table: a served fact of 2+ sentences, a question word of a later sentence that the pinned table calls rare (<= DF_MAX) and that the first sentence lacks; the reply is the first sentence only."""
    table = AD._valid_df()
    for t in B.FACT_TEXTS:
        sents = AD._sent_split(t)
        if len(sents) < 2:
            continue
        head = B._words6(sents[0])
        for s in sents[1:]:
            for w in sorted(B._words6(s) - head - B.QUESTION_GENERIC):
                if table.get(w, 0) <= AD.DF_MAX and w not in B._words6(sents[0]):
                    return {"id": "planted_a10", "kind": "answer", "covers": True, "question": "Naomba kujua kuhusu %s tafadhali" % w, "answer": sents[0], "facts": [t], "source": None, "_file": "valid.jsonl"}
    return None


def test_a_planted_row_that_fails_a10_under_the_pinned_table_still_fails(mods):
    B, AD = mods
    r = _planted(B, AD)
    assert r is not None, "no plant could be built from the served index"
    assert AD.a10(r, B), "the strict rule must still fire for a valid-tagged row under the pinned table"
    clean = dict(r, answer=" ".join(AD._sent_split(r["facts"][0])))
    assert AD.a10(clean, B) == []


def test_the_pinned_file_is_asserted(mods, monkeypatch):
    B, AD = mods
    monkeypatch.setattr(AD, "_VALID_DF", None)
    monkeypatch.setattr(AD, "A10_VALID_DF_SHA256", "0" * 64)
    with pytest.raises(RuntimeError):
        AD._valid_df()


def test_paraphrase_cell_flags_only_rows_at_or_above_the_threshold(mods):
    """w6_paraphrase_cell.flagged_ids is pure: planted both ways (a row at 0.95 is flagged with every row of the same question; one at 0.9499 is not)."""
    B, _AD = mods
    import w6_paraphrase_cell as W
    rows = [{"id": "q20_1", "question": "Swali la kwanza kabisa?"}, {"id": "q20_2", "question": "swali la kwanza kabisa"}, {"id": "q20_3", "question": "Swali tofauti kabisa hapa?"}]
    uq = sorted({B.norm(r["question"]) for r in rows})
    best = [0.95 if q == B.norm(rows[0]["question"]) else 0.9499 for q in uq]
    assert W.flagged_ids(rows, best, uq, 0.95) == ["q20_1", "q20_2"]
    assert W.flagged_ids(rows, [0.5] * len(uq), uq, 0.95) == []


def test_the_current_table_is_a_single_function_of_committed_inputs(mods):
    """THE CAUSE OF THE 2026-12-21 BUILD/STANDALONE DISAGREEMENT, as a permanent test: the build adds `sv:` trimmed copies of served-index text to B.SOURCES while it runs, which changed 395 words of a table computed lazily from SOURCES. The audit now reads a PINNED file, so registering those
    sources cannot change it; and the pinned file equals what the committed inputs give (regenerate with make_a10_valid_df.py if the index or the statements change on purpose)."""
    import collections
    B, AD = mods
    if len(B.SOURCES) < 395:
        pytest.skip("v19 statement sources not loaded in this process (build_dataset imported before CHIKE_V19_SOURCES=1)")
    before = dict(AD._df(B))
    import w6_gen as G
    n0 = set(B.SOURCES)
    G.register_served_sources(B, list(B.KEY2ROW))
    try:
        assert len(B.SOURCES) > len(n0), "the control needs sources to have been added"
        AD._DF = None
        assert AD._df(B) == before, "the A10 table moved when the build's sv: sources were registered"
    finally:
        for k in set(B.SOURCES) - n0:
            del B.SOURCES[k]
        B._VERIFIED_SENTENCES = None
    cur = collections.Counter()
    for t in list(B.FACT_TEXTS) + [x["text"] for x in B.SOURCES.values() if x.get("kind") != "served_trimmed" and not x["id"].startswith("sv:")]:
        for sent in AD._sent_split(t):
            for w in B._words6(sent):
                cur[w] += 1
    assert dict(cur) == before, "a10_current_df.json is stale against the committed inputs: regenerate it deliberately"
