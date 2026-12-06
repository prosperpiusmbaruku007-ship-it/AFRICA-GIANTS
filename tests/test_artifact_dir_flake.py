# -*- coding: utf-8 -*-
"""The pre-push hook failed once (2026-12-06) because the per-session artifact temp dir was missing when a sweep wrote its proof file. Planted here: delete the directory, run the REAL writer
(sweep_section_citations.prove, the function that failed), and watch it survive; and watch the autouse fixture recreate the directory for the next test (R26: plant the violation)."""
import os
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))


def test_the_real_writer_survives_a_missing_artifact_dir():
    import sweep_section_citations_2026_11_16 as S
    d = os.environ["CHIKE_ARTIFACT_DIR"]
    shutil.rmtree(d)
    assert not os.path.exists(d)                                   # the plant: the directory is really gone
    cwd = os.getcwd()
    try:
        S.prove()                                                   # the real writer; it chdirs to the repo root, restored below
    finally:
        os.chdir(cwd)
    assert os.path.exists(os.path.join(d, "sweep_section_citations_proof_2026_11_16.json"))


def test_the_autouse_fixture_recreated_the_directory():
    assert os.path.isdir(os.environ["CHIKE_ARTIFACT_DIR"])        # the previous test deleted it; the fixture restored it before this one ran
