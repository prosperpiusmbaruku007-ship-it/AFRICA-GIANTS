# -*- coding: utf-8 -*-
"""v22's stage-2 notebook: v21's, whose smoke ran, with v22's adapter, index, classifier and label. Nothing sealed is read here."""
import io
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v22_notebook as M  # noqa: E402
import v22_install_index as IX  # noqa: E402

FILL = dict(M._json(M.PIN_FILE), adapter_revision="1" * 40, adapter_weights_sha256="2" * 64, tier2_hf_commit="3" * 40, tier2_artifact_sha256="4" * 64, tier2_tau=.2, dev_verdict=M.GO)


@pytest.fixture(scope="module")
def smoke():
    return M.cells("c" * 40, True, FILL)


@pytest.fixture(scope="module")
def real():
    return M.cells("c" * 40, False, FILL)


def test_the_real_notebook_refuses_while_anything_is_missing_or_the_dev_gate_did_not_pass():
    assert M.missing(FILL) == []
    for k, v in FILL.items():
        assert M.missing(dict(FILL, **{k: None if k == "tier2_tau" else ""})), k
    for word in ("DOES NOT PREDICT GO", "CANNOT EVALUATE", "PASS"):
        with pytest.raises(SystemExit, match="comes before stage 2"):
            M.render("c" * 40, False, dict(FILL, dev_verdict=word))


def test_the_real_one_carries_v22s_pins_the_same_sealed_set_and_nothing_of_v21s_model(real):
    s, v21 = "\n".join(real), M._json(M.N.PIN_FILE)
    for v in (FILL["adapter_revision"], FILL["adapter_weights_sha256"], FILL["dataset_sha256"], M.ADAPTER_REPO, 'LABEL            = "qwen17_v22"', "tier2_v22 as T2", "v22_install_index.install", M.N.VALID_SHA256):
        assert v in s, v
    for k in M.SEALED:
        assert v21[k] in s, k
    for v in (M.N.ADAPTER_REPO, v21["dataset_sha256"], M.N.INDEX["rows_digest"], "tier2_v21 as T2", '"qwen17_v21"', M.N.N.ADAPTER_REVISION):
        assert v not in s, v
    assert M.pin_all()["sealed_answers_sha256"] == v21["sealed_answers_sha256"] and not set(M.SEALED) & set(M._json(M.PIN_FILE)), "the sealed pins have one home"


def test_the_smoke_names_nothing_sealed_and_uses_the_last_finished_adapter(smoke):
    s, v21 = "\n".join(smoke), M._json(M.N.PIN_FILE)
    d = M._json(M.V21_DEV_PIN)
    assert d["adapter_revision"] in s and d["adapter_weights_sha256"] in s and M.N.ADAPTER_REPO in s and M.ADAPTER_REPO not in s and 'LABEL            = "SMOKE_qwen17_v22"' in s
    for k in ("sealed_repo", "sealed_answers_sha256", "sealed_safety_sha256", "sealed_hf_commit"):
        assert v21[k] not in s, k
    assert "upload_file(" not in s and "upload_run_scanned(" not in s and json.dumps(M.index()) in smoke[0] and json.dumps(M.index()) in M.cells("c" * 40, False, FILL)[0]


def test_every_other_line_is_v21s(real):
    """the bars, the judge and the decision cannot change by accident: the cells differ only on the lines that name the swapped parts"""
    old = M.N.cells("c" * 40, False, M.pin_all(FILL))
    for i, (a, b) in enumerate(zip(old, real)):
        a, b = a.splitlines(), b.splitlines()
        new = [x for x in b if x not in a]
        assert len(new) <= {0: 5, 1: 14, 2: 4, 5: 4}.get(i, 0), (i + 1, new)
    assert old[3:5] == real[3:5] and old[6] == real[6]


def test_the_index_is_the_final_v22_one_and_is_written_only_into_a_throwaway_clone(tmp_path):
    texts, vec, r = IX.frozen()
    assert r["rows"] == 389 == len(texts) == vec.shape[0] and r["vectors_sha256"] == M._json(os.path.join(REPO, "eval", "controls", "v22", "v22_vectors_2.json"))["full_matrix_sha256"]
    with pytest.raises(SystemExit, match="throwaway"):
        IX.install(REPO)
    k = tmp_path / "kaggle"
    k.mkdir()
    (k / "chike_config.json").write_text(io.open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8").read(), encoding="utf-8")
    before = IX.IX.frozen
    assert IX.install(str(tmp_path)) == r == M.index() and IX.IX.frozen is before


def test_the_committed_notebook_is_what_the_generator_writes():
    assert M.main(["--check"]) == 0
