"""Every chike-core Qwen call (understand AND covers/phrase_json) must decode greedily: temperature 0.0, never overridden by a caller (founder, 2026-12-04, after the covers judge appeared to give two
verdicts on one text). Static pin of the settings; the LIVE repeat check is eval/controls/qwen_determinism_live_2026_12_04.py (5x per input, 7 inputs, 0 differences on 2026-12-04, artifact
eval/results/qwen_determinism_live_2026_12_04.json). Planted by editing the default or a call in scratch/plants_decoding.py."""
import ast
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
CORE = ast.parse(open(os.path.join(ROOT, "chike-core", "modal_core.py"), encoding="utf-8").read())
CLIENT = ast.parse(open(os.path.join(ROOT, "chike", "core_v2", "client.py"), encoding="utf-8").read())


def _fn(tree, name):
    return next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)


def _default(fn, arg):
    names = [a.arg for a in fn.args.args]
    d = fn.args.defaults
    return ast.literal_eval(d[names.index(arg) - (len(names) - len(d))])


def test_the_sampling_defaults_are_temperature_zero():
    assert _default(_fn(CORE, "_sp"), "temperature") == 0.0
    assert _default(_fn(CORE, "_gen"), "temperature") == 0.0


def test_sampling_params_receive_the_temperature_and_no_sampling_knob_is_added():
    calls = [n for n in ast.walk(_fn(CORE, "_sp")) if isinstance(n, ast.Call) and ast.unparse(n.func) == "SamplingParams"]
    assert len(calls) == 1
    kws = {k.arg for k in calls[0].keywords if k.arg}
    assert "temperature" in kws and not kws & {"top_p", "top_k", "seed", "n", "best_of", "min_p"}, kws


def test_no_caller_overrides_the_temperature():
    for tree in (CORE, CLIENT):
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and any(k.arg == "temperature" for k in n.keywords):
                assert ast.unparse(n.func) == "SamplingParams", ast.unparse(n)[:80]
    gens = [n for n in ast.walk(CORE) if isinstance(n, ast.Call) and ast.unparse(n.func) in ("self._gen", "self._sp")]
    assert gens and all(len(n.args) <= 3 for n in gens), "no call passes a 4th positional (temperature)"
