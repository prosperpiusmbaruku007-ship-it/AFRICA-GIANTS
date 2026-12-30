# -*- coding: utf-8 -*-
"""Every shown fact of a v21 row is a row of the FROZEN index, by hash (founder, 2026-12-29): each refusal planted beside a clean case, then the committed parts."""
import glob
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_index as IX  # noqa: E402

T = IX.load()
CH = json.load(open(os.path.join(REPO, "docs", "v21_index_final_changes.json"), encoding="utf-8"))
sha = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()  # noqa: E731


def row(*facts, **k):
    return dict({"id": "x", "kind": "answer", "facts": list(facts), "fact_sha256": [sha(f) for f in facts]}, **k)


def test_the_index_is_the_frozen_one_and_one_text_has_one_key():
    assert len(T) == 387 and len(set(T.values())) == 387 and not [k for k in T if k.startswith("entry:")]
    for k, x in CH["a_kept_changed_texts"]["facts"].items():
        assert sha(T[k]) == x["new_text_sha256"]
    assert not set(CH["c_rejected_new_facts"]["facts"]) & set(T) and set(IX.NEW_KEYS) == {k for k, x in CH["a_kept_changed_texts"]["facts"].items() if x["kind"] == "new fact"}


def test_a_fact_outside_the_index_is_refused_in_any_position_and_a_clean_row_passes():
    a, b = T["sdl_threshold"], T["efd_device_failure_steps"]
    IX.refuse_unfrozen([row(a), row(b, a, v21_answering_key="sdl_threshold"), {"id": "u", "kind": "understand"}])
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    old = dict(zip(keys, texts))["efd_device_failure_steps"]                                     # the served index's older text of a changed fact
    assert old != b
    bad = {"old text": row(a, old), "one letter off": row(a + " "), "no hashes": dict(row(a), fact_sha256=[]), "a stale hash": dict(row(a), fact_sha256=[sha(b)]), "no fact at all": row(),
           "the answering fact is not shown": row(b, v21_answering_key="sdl_threshold"), "an unknown key": row(a, v21_answering_key="brela_what_is_brela")}
    for name, r in bad.items():
        assert IX.problems([r]), name
        with pytest.raises(SystemExit):
            IX.refuse_unfrozen([row(a), r])


def test_every_committed_v21_row_shows_only_frozen_facts():
    n = 0
    for p in glob.glob(os.path.join(REPO, "datasets", "v21_parts", "**", "*.jsonl"), recursive=True):
        with open(p, encoding="utf-8") as f:
            rows = [json.loads(ln) for ln in f]
        n += sum(r["kind"] != "understand" for r in rows)
        assert IX.problems(rows) == [], p
    assert n > 4000


def test_the_new_facts_have_a_topic():
    import non_answering as NA
    C = IX.checker()
    assert C.T == T and all(C.key_family(k) for k in IX.NEW_KEYS) and C.fact_ok("mkate ni bei gani", "gn487a_wholesale_retail_meaning")
    assert len(NA.Checker().T) == 381, "older builds keep the served index"


def test_a_corrected_row_topic_is_the_facts_own_family():
    """ROW_TOPIC mends a label, it opens nothing: the topic-against-fact rule refused the old label and passes the new one, and refuses a wrong new one."""
    import v21_reserve_fit as V
    ch = IX.checker()
    for k, t in IX.ROW_TOPIC.items():
        assert k in IX.load() and V.topic_mismatch(ch._key_topics()[k], k, ch) and not V.topic_mismatch(t, k, ch) and V.topic_mismatch("osha", k, ch)
