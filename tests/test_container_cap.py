"""MAX ONE CONTAINER for chike-core and chike-inference during the pilot (founder, 2026-12-04). Measured cause: the parallel warm-up and the real request each looked like a pending input while the first container
was still starting, so Modal started a SECOND container of each (two EngineCore inits; two 8B loads; the second never used). Planted by scratch/plants_cap.py."""
import ast
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")


def _cls_decorators(path):
    tree = ast.parse(open(os.path.join(ROOT, path), encoding="utf-8").read())
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.ClassDef):
            for d in n.decorator_list:
                if isinstance(d, ast.Call) and ast.unparse(d.func) == "app.cls":
                    out.append((n.name, {k.arg: ast.unparse(k.value) for k in d.keywords}))
    return out


def test_every_gpu_class_is_capped_at_one_container():
    for path, name in (("chike-core/modal_core.py", "CoreQwen"), ("chike-inference/modal_app.py", "ChikeModel")):
        decs = _cls_decorators(path)
        assert [n for n, _ in decs] == [name], (path, decs)
        kw = decs[0][1]
        assert kw.get("max_containers") == "1", (path, kw)


def test_no_keep_warm_sneaks_in_with_the_cap_and_the_scaledown_window_is_150():
    for path in ("chike-core/modal_core.py", "chike-inference/modal_app.py"):
        (_, kw), = _cls_decorators(path)
        assert "min_containers" not in kw and "buffer_containers" not in kw, "keep-warm is a separate, undecided founder decision"
        assert kw.get("scaledown_window") == "150"  # 600 -> 150, founder 2026-12-04 (cost)


def test_the_gpu_and_timeout_settings_are_untouched():
    (_, core_kw), = _cls_decorators("chike-core/modal_core.py")
    assert core_kw["gpu"] == "'L4'" and core_kw["timeout"] == "1800"
    (_, inf_kw), = _cls_decorators("chike-inference/modal_app.py")
    assert inf_kw["gpu"] == "_GPU" and inf_kw["timeout"] == "600"
