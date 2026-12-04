"""A live harness must call the SAME entry point, with the SAME positional flags, as the WhatsApp handler (founder, 2026-12-04; R45). Pinned by AST so a harness and the phone cannot diverge again
without a failing test. Planted by editing either call in scratch/plants_live_entry.py."""
import ast
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "eval", "conversation"))
import live_entry  # noqa: E402


def _run_v2_calls(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("remote", "aio")
            and "run_v2" in ast.unparse(n.func) and n.args]


def test_the_harness_passes_the_same_seven_positional_arguments_as_the_handler():
    h = _run_v2_calls(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"))
    e = _run_v2_calls(os.path.join(ROOT, "eval", "conversation", "live_entry.py"))
    assert len(h) == 1 and len(e) == 1
    ha, ea = [ast.unparse(a) for a in h[0].args], [ast.unparse(a) for a in e[0].args]
    assert len(ha) == len(ea) == 7
    assert ha[:2] == ["message", "_raw_session"] and ea[:2] == ["message", "session"]
    assert ha[2:5] == ["_phrase_on", "None", "False"] and ea[2:5] == ["False", "None", "False"], "phrase off, no min score, select off"
    assert ha[5] == "_covers_on" and ea[5] == "covers_on()", "the covers gate must be passed, never left to the default"
    assert ha[6] == "_cards_on" and ea[6] == "bool(cards)", "the card flag must be passed explicitly (founder, 2026-12-04); the harness default is OFF"


def test_covers_is_on_by_default_and_off_only_for_an_explicit_off_value(monkeypatch):
    monkeypatch.delenv("CORE_V2_COVERS", raising=False)
    assert live_entry.covers_on() is True
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv("CORE_V2_COVERS", v)
        assert live_entry.covers_on() is False
    monkeypatch.setenv("CORE_V2_COVERS", "garbage")
    assert live_entry.covers_on() is True


def test_every_live_demo_harness_uses_the_shared_entry():
    for f in ("demo_rehearsal_v2.py",):
        src = open(os.path.join(ROOT, "eval", "conversation", f), encoding="utf-8").read()
        assert "run_like_handler" in src and ".run_v2.remote(" not in src, f
