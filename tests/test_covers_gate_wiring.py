"""The covers gate is wired for v2 senders ONLY (founder, 2026-12-03, decision 1). Structural: the handler computes `_covers_on` from `_v2_on` (so a v1 sender can never get it), passes it to run_v2 in the
right positional slot, never to the v1 `run`; chike-inference's run_v2 defaults it to False; the env switch is ON unless explicitly off. Planted by scratch/plants_covers_wiring.py."""
import ast
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")
WA = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
INF = open(os.path.join(ROOT, "chike-inference", "modal_app.py"), encoding="utf-8").read()


def test_covers_is_derived_from_the_v2_sender_flag_so_a_v1_sender_can_never_get_it():
    m = re.search(r"^\s*_covers_on = (.+)$", WA, re.M)
    assert m and m.group(1).startswith("bool(_v2_on and "), m and m.group(1)


def test_the_env_switch_is_on_unless_explicitly_off():
    m = re.search(r'os\.environ\.get\("CORE_V2_COVERS", "1"\)\.strip\(\)\.lower\(\) not in \(([^)]*)\)', WA)
    assert m, "default ON; only an explicit off value turns it off"
    assert {x.strip().strip('"') for x in m.group(1).split(",")} == {"0", "false", "no", "off"}


def test_run_v2_receives_covers_in_its_sixth_positional_slot_and_the_v1_run_never_does():
    tree = ast.parse(WA)
    v2calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "aio"
               and isinstance(n.func.value, ast.Attribute) and n.func.value.attr == "remote" and isinstance(n.func.value.value, ast.Attribute) and n.func.value.value.attr == "run_v2"]
    assert len(v2calls) == 1
    args = v2calls[0].args
    assert [ast.unparse(a) for a in args] == ["message", "_raw_session", "_phrase_on", "None", "False", "_covers_on", "_cards_on"]   # the covers gate stays in the SIXTH slot; the card flag rides in the seventh (founder, 2026-12-04)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "aio" and isinstance(n.func.value, ast.Attribute) and n.func.value.attr == "remote" \
                and isinstance(n.func.value.value, ast.Attribute) and n.func.value.value.attr == "run":
            assert "_covers_on" not in ast.unparse(n), "the v1 path must never receive the gate"


def test_run_v2_defaults_the_gate_off_and_passes_it_to_the_pipeline():
    sig = re.search(r"def run_v2\(self, message: str, session: dict = None, phrase: bool = False, phrase_min_score: float = None, select: bool = False, covers: bool = False, cards: bool = False\)", INF)
    assert sig, "covers must default to False so any other caller of run_v2 is unchanged"
    assert "covers_enabled=bool(covers)" in INF


def test_the_row_records_whether_the_gate_was_on_for_this_message():
    assert '"covers_gate": _covers_on' in WA
