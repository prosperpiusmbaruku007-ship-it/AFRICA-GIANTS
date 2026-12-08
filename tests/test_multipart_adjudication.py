"""Multi-part authored questions (founder, 2026-12-08, sample row q17_05206): every question the detector nominates is adjudicated; every `uncovered` one gets S1 in its answer row."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import multipart as MP  # noqa: E402
import statement_rows as SR  # noqa: E402


def test_every_nominated_authored_question_is_adjudicated():
    st, au = SR.approved_statements(), SR.authored()
    missing = [(k, q["q"]) for k, qs in au.items() if k in st for q in qs if not SR.usable(k, q, st[k]) and MP.looks_multipart(q["q"]) and not MP.adjudicated(k, q["q"])]
    assert not missing, missing[:5]


def test_the_detector_nominates_the_founders_row_and_the_registry_holds_it_uncovered():
    q = "nimechelewa kulipa NSSF mwezi huu, nitaadhibiwa vipi na naweza kulipa polepole?"
    assert MP.looks_multipart(q) and MP.uncovered_part("nssf_penalty", q) == "kulipa kwa awamu"


def test_a_registered_question_exists_in_the_authored_files_and_is_not_both_covered_and_uncovered():
    reg, au = MP.registry(), SR.authored()
    for k, d in reg["uncovered"].items():
        for q in d:
            assert any(x["q"] == q for x in au.get(k, [])), (k, q)
            assert q not in reg["covered"].get(k, [])


def test_the_audit_rule_fires_without_s1_and_is_quiet_with_it():
    import audit_dataset as AD
    bad, good = AD.plant(None)
    assert bad["A7_multipart_uncovered_has_s1"] is True and good["A7_multipart_uncovered_has_s1"] is True
