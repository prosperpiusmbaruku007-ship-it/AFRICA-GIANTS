"""The conversation suite is REPRODUCIBLE and PINNED (founder, 2026-12-02).

Found while regenerating: the committed suite was built with `per_seed=4`, an unrecorded command-line argument (the default was 2), so a regeneration looked non-deterministic and changed 108 rows. The generator itself is
deterministic; the PARAMETER was not recorded. Now: the default is the recorded value, the committed suite is pinned by sha256 (LF-normalised), and every run that scores against it checks the pin first and refuses.
Planted on a throwaway copy by scratch/plants_suite_pin.py (the working tree is never mutated)."""
import json
import os
import subprocess
import sys
import types

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for sub in ("eval/conversation", "eval/core_v2", "eval/controls"):
    sys.path.insert(0, os.path.join(REPO, sub))
sys.path.insert(0, REPO)

import build_suite as B  # noqa: E402
import suite_pin as SP  # noqa: E402


def _fresh_text():
    return B.render(B.unique(B.build()))


def test_the_generator_is_deterministic_in_process():
    assert _fresh_text() == _fresh_text()


@pytest.mark.parametrize("hashseed", ["0", "1", "12345"])
def test_the_build_does_not_depend_on_the_hash_seed(hashseed):
    code = ("import sys,hashlib;sys.path.insert(0,%r);import build_suite as B;"
            "t=B.render(B.unique(B.build()));print(hashlib.sha256(t.encode('utf-8')).hexdigest())") % os.path.join(REPO, "eval", "conversation")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=REPO, env={**os.environ, "PYTHONHASHSEED": hashseed, "PYTHONIOENCODING": "utf-8"})
    assert r.returncode == 0, r.stderr[-300:]
    assert r.stdout.strip() == SP.sha256_text(_fresh_text()) == SP.read_pin()["sha256_lf"]


def test_the_default_build_is_the_pinned_suite_and_the_committed_file():
    pin = SP.read_pin()
    assert B.DEFAULT_PER_SEED == pin["per_seed"] == 4
    assert SP.sha256_text(_fresh_text()) == pin["sha256_lf"] == SP.sha256_lf(SP.SUITE)
    assert pin["rows"] == len(open(SP.SUITE, encoding="utf-8").read().splitlines()) == 321


def test_the_old_default_builds_a_DIFFERENT_suite():
    """why the parameter has to be recorded: per_seed=2 (the old default) is not this suite"""
    assert SP.sha256_text(B.render(B.unique(B.build(2)))) != SP.read_pin()["sha256_lf"]


def test_the_pin_passes_on_the_committed_suite():
    assert SP.assert_suite_pinned() == SP.read_pin()["sha256_lf"]


# ---- the pin fails CLOSED, each limb separately ----

def _copy(tmp_path, suite_text=None, pin_obj=None):
    s, p = tmp_path / "suite.jsonl", tmp_path / "pin.json"
    s.write_bytes(open(SP.SUITE, "rb").read() if suite_text is None else suite_text.encode("utf-8"))
    p.write_text(json.dumps(SP.read_pin() if pin_obj is None else pin_obj), encoding="utf-8")
    return str(s), str(p)


def test_a_copy_that_matches_passes(tmp_path):
    s, p = _copy(tmp_path)
    assert SP.assert_suite_pinned(s, p)


def test_one_changed_expectation_is_refused(tmp_path):
    text = open(SP.SUITE, encoding="utf-8").read().replace("NOT_UNDERSTOOD|CONFIRM|CLARIFY", "NOT_UNDERSTOOD|CONFIRM", 1)
    assert text != open(SP.SUITE, encoding="utf-8").read()
    s, p = _copy(tmp_path, text)
    with pytest.raises(SP.SuiteChanged, match="DIFFERS FROM ITS PIN"):
        SP.assert_suite_pinned(s, p)


def test_one_added_conversation_is_refused(tmp_path):
    s, p = _copy(tmp_path, open(SP.SUITE, encoding="utf-8").read() + open(SP.SUITE, encoding="utf-8").readline())
    with pytest.raises(SP.SuiteChanged):
        SP.assert_suite_pinned(s, p)


def test_line_endings_do_not_change_the_pin(tmp_path):
    """a Windows (autocrlf) checkout and a Linux/Kaggle/Modal copy of the same content pin identically"""
    crlf = open(SP.SUITE, encoding="utf-8").read().replace("\r\n", "\n").replace("\n", "\r\n")
    s = tmp_path / "suite_crlf.jsonl"
    s.write_bytes(crlf.encode("utf-8"))
    assert b"\r\n" in s.read_bytes()
    assert SP.assert_suite_pinned(str(s), SP.PIN) == SP.read_pin()["sha256_lf"]


def test_a_missing_pin_is_refused(tmp_path):
    s, _p = _copy(tmp_path)
    with pytest.raises(SP.SuiteChanged, match="unreadable"):
        SP.assert_suite_pinned(s, str(tmp_path / "nope.json"))


@pytest.mark.parametrize("bad", ["not json", "{}", '{"sha256_lf": ""}', '{"sha256_lf": "XYZ"}', '{"sha256_lf": 5}', "[]", '{"sha256_lf": "' + "g" * 64 + '"}'])
def test_an_unusable_pin_is_refused(tmp_path, bad):
    s, p = _copy(tmp_path)
    open(p, "w", encoding="utf-8").write(bad)
    with pytest.raises(SP.SuiteChanged):
        SP.assert_suite_pinned(s, p)


def test_a_missing_suite_is_refused(tmp_path):
    _s, p = _copy(tmp_path)
    with pytest.raises(SP.SuiteChanged, match="missing"):
        SP.assert_suite_pinned(str(tmp_path / "gone.jsonl"), p)


# ---- every runner refuses BEHAVIOURALLY (a mutated suite stops the run before any model call) ----

@pytest.fixture
def mutated_suite(tmp_path, monkeypatch):
    text = open(SP.SUITE, encoding="utf-8").read().replace("NOT_UNDERSTOOD|CONFIRM|CLARIFY", "NOT_UNDERSTOOD|CONFIRM", 1)
    s = tmp_path / "mutated.jsonl"
    s.write_text(text, encoding="utf-8")
    monkeypatch.setattr(SP, "SUITE", str(s))
    for mod in ("cp4_run", "run_baseline"):       # each runner passes ITS OWN suite path to the pin check (so --suite v2 can select suite v2): patch it there too
        monkeypatch.setattr(__import__(mod), "SUITE", str(s))
    return str(s)


@pytest.mark.parametrize("mode", ["suite", "gate", "oos"])
def test_cp4_refuses_a_changed_suite_in_every_mode_before_touching_modal(mutated_suite, monkeypatch, mode):
    import cp4_run
    fake = types.ModuleType("modal")
    fake.__getattr__ = lambda name: (_ for _ in ()).throw(AssertionError("modal was reached: the pin check did not run first"))
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(sys, "argv", ["cp4_run.py", "no-such-app", mode])
    with pytest.raises(SP.SuiteChanged):
        cp4_run.main()


def test_cp4_goes_on_to_modal_when_the_suite_is_the_pinned_one(monkeypatch):
    """positive control for the test above: with the real suite the pin check passes and the run reaches modal (so the refusal above is the pin, not something else)"""
    import cp4_run
    fake = types.ModuleType("modal")
    fake.__getattr__ = lambda name: (_ for _ in ()).throw(AssertionError("modal was reached"))
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(sys, "argv", ["cp4_run.py", "no-such-app", "suite"])
    with pytest.raises(AssertionError, match="modal was reached"):
        cp4_run.main()


def test_the_baseline_runner_refuses_a_changed_suite(mutated_suite):
    import run_baseline
    with pytest.raises(SP.SuiteChanged):
        run_baseline.main()


def test_cp2_checks_the_pin_before_reading_the_suite():
    import ast
    src = open(os.path.join(REPO, "eval", "core_v2", "cp2_run.py"), encoding="utf-8").read()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "subset")
    calls = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "assert_suite_pinned"]
    reads = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "open"]
    assert calls and reads and min(calls) < min(reads)


# ---- the builder never silently overwrites a pinned suite ----

@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    s, p = tmp_path / "suite.jsonl", tmp_path / "pin.json"
    s.write_bytes(open(SP.SUITE, "rb").read())
    p.write_text(open(SP.PIN, encoding="utf-8").read(), encoding="utf-8")
    monkeypatch.setattr(B, "OUT", str(s))
    monkeypatch.setattr(SP, "PIN", str(p))
    monkeypatch.setattr(SP, "SUITE", str(s))
    return s, p


def test_check_passes_on_the_pinned_suite_and_writes_nothing(sandbox, capsys):
    s, p = sandbox
    before = (s.read_bytes(), p.read_bytes())
    assert B.main(["--check"]) == 0
    assert (s.read_bytes(), p.read_bytes()) == before


def test_check_fails_when_the_file_on_disk_drifted(sandbox, capsys):
    s, _p = sandbox
    s.write_bytes(s.read_bytes() + b"\n")
    assert B.main(["--check"]) == 1


def test_a_build_that_is_not_the_pinned_suite_is_refused_and_writes_nothing(sandbox, capsys):
    s, p = sandbox
    before = (s.read_bytes(), p.read_bytes())
    assert B.main(["2"]) == 2, "per_seed=2 is a different suite"
    assert (s.read_bytes(), p.read_bytes()) == before
    assert "REFUSED" in capsys.readouterr().out


def test_repin_needs_a_reason(sandbox, capsys):
    s, p = sandbox
    before = (s.read_bytes(), p.read_bytes())
    assert B.main(["2", "--repin"]) == 2
    assert (s.read_bytes(), p.read_bytes()) == before


def test_a_deliberate_repin_records_why_and_keeps_the_history(sandbox, capsys):
    _s, p = sandbox
    old = json.loads(p.read_text(encoding="utf-8"))
    assert B.main(["2", "--repin", "--reason", "test: a smaller suite on purpose"]) == 0
    new = json.loads(p.read_text(encoding="utf-8"))
    assert new["sha256_lf"] != old["sha256_lf"] and new["per_seed"] == 2
    assert new["history"][-1]["reason"] == "test: a smaller suite on purpose" and len(new["history"]) == len(old["history"]) + 1
    assert new["history"][:-1] == old["history"]
