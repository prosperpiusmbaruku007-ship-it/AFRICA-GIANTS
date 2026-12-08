"""/health reports the v2 allowlist as COUNTS (founder queue, 2026-12-02). Before this, /health could not prove which senders v2 serves: a typo in CORE_V2_SENDERS shrinks the set silently and reads as
'nobody on v2' with no signal, and the only way to know the test phone was on the list was to message from it. Counts only: never a hash, never a number. `listed: None` (cannot tell) is different from 0.
The wiring is tested by compiling and running the REAL `_health_core_v2` body (modal_whatsapp imports modal, so it is not imported), R41: a claim about what the page shows is checked against the code that produces it."""
import ast
import importlib.util
import json
import os

import pytest

_here = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("hc_v2_health", os.path.join(_here, "..", "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)
MW = os.path.join(_here, "..", "chike-whatsapp", "modal_whatsapp.py")

H1, H2 = "b5908217c09e", "0123456789ab"


@pytest.mark.parametrize("raw,listed,rejected,present", [
    (None, 0, 0, False),
    ("", 0, 0, False),
    ("   ", 0, 0, False),
    (H1, 1, 0, True),
    (f"{H1},{H2}", 2, 0, True),
    (f"{H1} {H2};{H1}", 2, 0, True),                       # a duplicated VALID hash is not 'rejected'
    (f"{H1},255712345678", 1, 1, True),                   # a pasted phone number is dropped and counted
    (f"{H1}, zzzz, 12345", 1, 2, True),                   # typos are dropped and counted
    ("not-a-hash", 0, 1, True),                           # PRESENT but parsed to nothing: distinguishable from unset
    ("ABCDEF123456", 1, 0, True),                         # case-insensitive, as the parser is
])
def test_the_summary_counts(raw, listed, rejected, present):
    assert hc.core_v2_allowlist_summary(raw) == {"listed": listed, "rejected_entries": rejected, "env_present": present}


def test_the_summary_agrees_with_the_parser_on_who_is_listed():
    for raw in (None, "", H1, f"{H1},{H2},255712345678,zz", f"{H1};{H1}"):
        assert hc.core_v2_allowlist_summary(raw)["listed"] == len(hc.parse_core_v2_senders(raw))


def test_it_never_reports_a_hash_or_a_number():
    raw = f"{H1},{H2},255712345678,garbage"
    out = json.dumps(hc.core_v2_allowlist_summary(raw))
    assert H1 not in out and H2 not in out and "255712345678" not in out and "garbage" not in out


def _health_fn(env, core_obj):
    """compile and run the actual body of modal_whatsapp._health_core_v2 with a fake os.environ and a fake _core()"""
    tree = ast.parse(open(MW, encoding="utf-8").read())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_health_core_v2")
    ns = {"os": type("O", (), {"environ": env}), "_core": lambda: core_obj}
    exec(compile(ast.Module([fn], []), MW, "exec"), ns)
    return ns["_health_core_v2"]


def test_the_endpoint_body_reports_the_counts_from_the_environment():
    out = _health_fn({"CORE_V2_SENDERS": f"{H1},oops"}, hc)()
    assert out == {"qwen_writer": False, "listed": 1, "rejected_entries": 1, "env_present": True, "phrase": {"listed": 0, "rejected_entries": 0, "env_present": False}, "cards": {"listed": 0, "rejected_entries": 0, "env_present": False}}


def test_the_endpoint_body_reports_nobody_when_the_key_is_absent():
    assert _health_fn({}, hc)() == {"qwen_writer": False, "listed": 0, "rejected_entries": 0, "env_present": False, "phrase": {"listed": 0, "rejected_entries": 0, "env_present": False}, "cards": {"listed": 0, "rejected_entries": 0, "env_present": False}}


def test_cannot_tell_is_None_not_zero():
    class Broken:
        def core_v2_allowlist_summary(self, raw):
            raise RuntimeError("boom")
    out = _health_fn({"CORE_V2_SENDERS": H1}, Broken())()
    assert out["listed"] is None and out["rejected_entries"] is None and out["env_present"] is True and "boom" in out["error"]


def test_the_health_payload_carries_the_block():
    tree = ast.parse(open(MW, encoding="utf-8").read())
    hits = [n for n in ast.walk(tree) if isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "core_v2" and isinstance(v, ast.Call) and getattr(v.func, "id", "") == "_health_core_v2" for k, v in zip(n.keys, n.values))]
    assert hits, "the /health payload does not call _health_core_v2 under the key 'core_v2'"


def test_the_phrase_senders_list_is_reported_as_counts_too_and_is_independent_of_the_v2_list():
    """CORE_V2_PHRASE_SENDERS is its OWN list (founder, 2026-12-02): a typo in it must be visible, and it must not be read from the v2 list"""
    out = _health_fn({"CORE_V2_SENDERS": H1, "CORE_V2_PHRASE_SENDERS": f"{H1},oops,255712345678"}, hc)()
    assert out["listed"] == 1 and out["phrase"] == {"listed": 1, "rejected_entries": 2, "env_present": True}
    out2 = _health_fn({"CORE_V2_SENDERS": f"{H1},{H2}"}, hc)()
    assert out2["listed"] == 2 and out2["phrase"] == {"listed": 0, "rejected_entries": 0, "env_present": False}, "the phrase list is NOT inferred from the v2 list"
    assert H1 not in json.dumps(out) and H2 not in json.dumps(out2)
