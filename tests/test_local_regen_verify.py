# -*- coding: utf-8 -*-
"""eval/index_quality/local_regen_verify.py runs the regen's OWN pre-save text, so it can never disagree with the Kaggle run and can never upload. Offline: no e5, no torch (R40, the Windows trainer-import segfault)."""
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "index_quality"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import local_regen_verify as lrv  # noqa: E402


def _regen_src():
    return io.open(lrv.SCRIPT, encoding="utf-8").read()


def test_one_cut_marker_and_the_pre_save_text_cannot_write():
    src = _regen_src()
    assert src.count(lrv.CUT) == 1
    lrv.assert_cannot_write(src[:src.index(lrv.CUT)])


@pytest.mark.parametrize("call", ["api.create_commit(x)", "HfApi()", "np.save('a', b)", "f.upload_file(x)", "json.dump(a, f)"])
def test_planted_write_is_refused(call):
    # positive control: the check fires on the thing it exists to block (R26)
    with pytest.raises(AssertionError):
        lrv.assert_cannot_write("x = 1\n" + call + "\n")


def test_a_docstring_naming_create_commit_is_not_a_call():
    lrv.assert_cannot_write('"""atomic create_commit, not upload_file"""\nx = 1\n')    # the regen's own docstring says this; the negative control


def test_the_save_section_itself_is_flagged():
    src = _regen_src()
    with pytest.raises(AssertionError):
        lrv.assert_cannot_write(src[src.index(lrv.CUT):])


def test_memory_floor_stops_before_loading_e5(monkeypatch, capsys):
    assert lrv.MIN_FREE_COMMIT_GB >= 10.0
    monkeypatch.setattr(lrv, "free_commit_gb", lambda: 7.9)
    assert lrv.main([]) == 2
    assert "not loading e5" in capsys.readouterr().out


def test_batch_10_aliases_are_retrieval_only_and_target_existing_rows():
    import precompute_rag_embeddings as p
    path = os.path.join(REPO, "docs", "answer_statements", "v19_batch_10_alias_fix_2026_12_18.json")
    rows = json.load(io.open(path, encoding="utf-8"))["rows"]
    texts, keys, _ = p.build_fact_texts()
    assert rows and all(k in keys for k in rows)
    assert not set(rows) & set(p._V19_ROWS)            # old rows only
    for k, al in rows.items():
        suffix = p.embed_suffix(k)
        assert all(a in suffix for a in al)             # reaches the EMBEDDED copy
        assert not any(a in texts[keys.index(k)] for a in al)    # never part of the served text
