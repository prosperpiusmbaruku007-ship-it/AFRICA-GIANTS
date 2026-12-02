"""chike-core defines ONE served model class (founder, 2026-12-02: 'why does chike-core still create CoreGemma? remove it if unused').

CoreGemma was the CP2 comparison challenger. Nothing in production referenced it, yet every deploy of the app still created a function for it (a second GPU class, a gated-licence model, and a second
snapshot class on the same GPU type). A class that exists only for a finished measurement must not ship in the production app. The check is on the SOURCE (parsed, not run: the file imports modal)."""
import ast
import os

CORE = os.path.join(os.path.dirname(__file__), "..", "chike-core", "modal_core.py")


def app_cls_names(source):
    """Names of the classes decorated with @app.cls(...). PURE."""
    out = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.ClassDef):
            for d in n.decorator_list:
                f = d.func if isinstance(d, ast.Call) else d
                if isinstance(f, ast.Attribute) and f.attr == "cls" and getattr(f.value, "id", "") == "app":
                    out.append(n.name)
    return out


def test_the_checker_flags_a_stray_class_positive_control():
    src = "import modal\napp = modal.App('x')\n@app.cls(gpu='L4')\nclass CoreQwen: pass\n@app.cls(gpu='L4')\nclass CoreGemma: pass\nclass _Core: pass\n"
    assert app_cls_names(src) == ["CoreQwen", "CoreGemma"]
    assert app_cls_names("import modal\napp = modal.App('x')\n@app.cls()\nclass CoreQwen: pass\n") == ["CoreQwen"]


def test_chike_core_serves_only_coreqwen():
    src = open(CORE, encoding="utf-8").read()
    assert app_cls_names(src) == ["CoreQwen"]


def test_no_gemma_model_id_remains_in_the_app():
    tree = ast.parse(open(CORE, encoding="utf-8").read())
    assigned = {t.id for n in ast.walk(tree) if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    assert "GEMMA_ID" not in assigned
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and not n.value.startswith("chike-core:")]
    assert not [s for s in strings if "google/gemma" in s and len(s) < 80], "a Gemma model id is still a string constant in the production app"
