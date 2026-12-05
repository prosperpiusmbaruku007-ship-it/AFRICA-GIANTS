import importlib.util, pathlib
_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "preflight_ram.py"
_s = importlib.util.spec_from_file_location("preflight_ram", _p); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)


def test_low_free_ram_warns_and_names_the_cause():
    w = M.verdict(1.0, 10.0)
    assert len(w) == 1 and "RAM free" in w[0]


def test_low_commit_warns():
    w = M.verdict(6.0, 1.0)
    assert len(w) == 1 and "commit" in w[0]


def test_healthy_machine_is_silent():  # negative control for the two arms above
    assert M.verdict(4.0, 8.0) == []


def test_it_never_blocks():
    assert M.main() == 0


def test_hook_calls_it_and_ignores_its_status():
    hook = (pathlib.Path(__file__).resolve().parents[1] / ".githooks" / "pre-push").read_text()
    assert 'preflight_ram.py" || true' in hook
