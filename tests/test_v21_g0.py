# -*- coding: utf-8 -*-
"""The v21 G0 signature (scripts/qwen17/v21_g0.py): each refusal for its own reason with a positive control (R26), CRLF-equivalence, the extraction pin of the pre-registration, and the finder of unguarded build steps shown to fire on a planted one.
Tests write only under tmp_path and leave no global state (cwd, env, default paths); the real docs/v21_g0_signoff.json is never written."""
import hashlib
import io
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_g0 as G  # noqa: E402

F_BODY_SHA256 = "23dddae6c05bbc74bb1c78f4a2d4b8e1162a0688bfc9c9735ebc8dd705de7235"       # section F of the master plan as committed at 37e4b4e, CRLF read as LF


def _docs(tmp_path, plan="PLAN", prereg="PREREG"):
    p, r = tmp_path / "plan.md", tmp_path / "pre.md"
    p.write_bytes(plan.encode())
    r.write_bytes(prereg.encode())
    return str(tmp_path / "sign.json"), str(p), str(r)


def test_sign_then_check_whole_and_each_refusal_for_its_own_reason(tmp_path):
    s, p, r = _docs(tmp_path)
    assert any("has not signed" in x for x in G.signoff_problems(s, p, r))                                  # absent
    assert G.cmd_sign(s, p, r, today="2026-12-29") == 0
    assert G.signoff_problems(s, p, r) == []                                                                # POSITIVE CONTROL
    rec = json.load(open(s))
    assert rec["plan_sha256"] == hashlib.sha256(b"PLAN").hexdigest() and rec["preregistration_sha256"] == hashlib.sha256(b"PREREG").hexdigest() and rec["signed_by"] == "founder"
    (tmp_path / "plan.md").write_bytes(b"PLAN edited")
    assert any("plan.md no longer matches" in x for x in G.signoff_problems(s, p, r))
    (tmp_path / "plan.md").write_bytes(b"PLAN")
    (tmp_path / "pre.md").write_bytes(b"PREREG edited")
    assert any("pre.md no longer matches" in x for x in G.signoff_problems(s, p, r))
    (tmp_path / "pre.md").write_bytes(b"PREREG")
    assert G.signoff_problems(s, p, r) == []
    for bad in ({"signed_by": "assistant"}, {"signed_date": ""}):
        j = json.load(open(s))
        j.update(bad)
        json.dump(j, open(s, "w"))
        assert any("not recorded as the founder's" in x for x in G.signoff_problems(s, p, r))
        G.cmd_sign(s, p, r, today="2026-12-29")
    os.remove(p)
    assert any("plan.md is missing" in x for x in G.signoff_problems(s, p, r))
    assert G.cmd_sign(s, p, r) == 2                                                                         # cannot evaluate is never a signature


def test_crlf_and_lf_checkouts_verify_against_one_signature(tmp_path):
    s, p, r = _docs(tmp_path, plan="a\nb\n", prereg="c\nd\n")
    G.cmd_sign(s, p, r, today="2026-12-29")
    (tmp_path / "plan.md").write_bytes(b"a\r\nb\r\n")
    (tmp_path / "pre.md").write_bytes(b"c\r\nd\r\n")
    assert G.signoff_problems(s, p, r) == []


def test_require_g0_stops_a_build_step_and_passes_a_signed_one(tmp_path, capsys):
    s, p, r = _docs(tmp_path)
    with pytest.raises(SystemExit) as e:
        G.require_g0(s, p, r)
    assert e.value.code == 1 and "REFUSED" in capsys.readouterr().err
    G.cmd_sign(s, p, r, today="2026-12-29")
    assert G.require_g0(s, p, r) is None                                                                    # POSITIVE CONTROL
    (tmp_path / "plan.md").write_bytes(b"changed after G0")
    with pytest.raises(SystemExit):
        G.require_g0(s, p, r)


def test_the_real_documents_are_signed_only_by_the_founder():
    """The signature is recorded only on the founder's reply. While it is absent the check refuses for that reason; once the founder signs, it must pin the current files."""
    assert os.path.exists(G.PLAN) and os.path.exists(G.PREREG)
    if os.path.exists(G.SIGNOFF):
        assert G.signoff_problems() == []
    else:
        assert "has not signed" in G.signoff_problems()[0]


def test_the_preregistration_is_section_f_unchanged_and_the_plan_points_to_it():
    t = io.open(G.PREREG, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    body = t.split("\n---\n\n", 1)[1]
    assert hashlib.sha256(body.encode("utf-8")).hexdigest() == F_BODY_SHA256                                 # no wording change since the extraction
    plan = io.open(G.PLAN, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    assert "Stage-2 bars unchanged from v20" not in plan and "v21_preregistration.md" in plan and "v21_g0.py sign" in plan


def test_the_finder_of_unguarded_build_steps_fires_on_a_planted_one_and_the_repo_is_clean(tmp_path):
    root = tmp_path
    d = root / "scripts" / "qwen17"
    d.mkdir(parents=True)
    (d / "build_v21_bad.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    (d / "build_v21_comment.py").write_text("# require_g0() is called elsewhere\nimport v21_g0\ndef main():\n    s = 'require_g0()'\n", encoding="utf-8")
    (d / "build_v21_good.py").write_text("import v21_g0\ndef main():\n    v21_g0.require_g0()\n", encoding="utf-8")
    (d / "build_v21_name.py").write_text("from v21_g0 import require_g0\ndef main():\n    require_g0()\n", encoding="utf-8")
    (d / "v21_g0.py").write_text("def main():\n    pass\n", encoding="utf-8")
    (d / "unrelated.py").write_text("def main():\n    pass\n", encoding="utf-8")
    found = G.build_steps(str(root))
    assert found == ["scripts/qwen17/build_v21_bad.py", "scripts/qwen17/build_v21_comment.py", "scripts/qwen17/build_v21_good.py", "scripts/qwen17/build_v21_name.py"]
    assert G.unguarded_build_steps(str(root)) == ["scripts/qwen17/build_v21_bad.py", "scripts/qwen17/build_v21_comment.py"]       # a comment, a string or an import is not a call
    assert G.unguarded_build_steps() == []                                                                  # the real repo: every v21 build step (none yet) is guarded


def test_the_allowlist_of_non_build_steps_is_named_and_cannot_grow():
    assert sorted(G.NOT_BUILD_STEPS) == ["scripts/qwen17/make_v21_review_sheets.py", "scripts/qwen17/v21_g0.py"]       # shrink-only: adding an entry is a change to G0
    for p, why in G.NOT_BUILD_STEPS.items():
        assert os.path.exists(os.path.join(REPO, p)) and len(why) > 20
    assert not G.calls_require_g0(os.path.join(REPO, "scripts", "qwen17", "make_v21_review_sheets.py"))       # it is allowlisted, not guarded: the allowlist is what keeps it out of the finder
