"""WHICH CODE ANSWERED is never a guess again (founder, 2026-12-04): chike-core stamps its build on every generate result, ModalCore keeps it, run_v2 returns served_by {inference, core}, and the stored row
records served_by {whatsapp, inference, core} plus the sender's phrase_on / covers_gate flags. Planted by scratch/plants_served_by.py."""
import ast
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from chike.core_v2.client import ModalCore  # noqa: E402

CORE = open(os.path.join(ROOT, "chike-core", "modal_core.py"), encoding="utf-8").read()
INF = open(os.path.join(ROOT, "chike-inference", "modal_app.py"), encoding="utf-8").read()
WA = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


def test_the_core_stamps_its_build_on_every_generate_result():
    gen = next(n for n in ast.walk(ast.parse(CORE)) if isinstance(n, ast.FunctionDef) and n.name == "_gen")
    ret = next(n for n in ast.walk(gen) if isinstance(n, ast.Return))
    keys = {k.value for k in ret.value.keys if isinstance(k, ast.Constant)}
    assert "build" in keys, "every result carries the build that produced it"
    assert 'os.environ.get("CHIKE_BUILD")' in ast.unparse(ret.value).replace("'", '"')


class _Fut:
    def __init__(self, out):
        self.out = out

    def get(self, timeout=None):
        return self.out


class _Gen:
    def __init__(self, out):
        self.out = out

    def spawn(self, *a, **k):
        return _Fut(self.out)


class _Inst:
    def __init__(self, out):
        self.generate = _Gen(out)


def _client(out):
    c = ModalCore()
    c._inst = _Inst(out)
    return c


def test_the_client_keeps_the_build_of_the_last_result():
    c = _client({"text": "{}", "build": "abc1234"})
    assert c.last_build is None
    assert c.understand([], {}) == "{}" and c.last_build == "abc1234"


def test_a_core_that_predates_the_stamp_reads_as_none_not_as_a_crash():
    c = _client({"text": "{}"})
    c.understand([], {})
    assert c.last_build is None


def test_run_v2_returns_both_builds_and_never_drops_them():
    m = re.search(r'out\["served_by"\] = \{"inference": os\.environ\.get\("CHIKE_BUILD", "dev"\), "core": core_client\.last_build, "core_adapter": core_client\.last_adapter\}', INF)
    assert m, "run_v2 stamps served_by from its own build and the core client's last_build"
    assert "core=core_client" in INF, "the stamped client is the one the pipeline used"


def test_the_stored_row_records_the_flags_and_all_three_builds():
    assert '"phrase_on": _phrase_on' in WA and '"covers_gate": _covers_on' in WA
    assert '"served_by": {**(captured.get("served_by") or {}), "whatsapp": BUILD}' in WA
    assert 'captured["served_by"] = result.get("served_by")' in WA
