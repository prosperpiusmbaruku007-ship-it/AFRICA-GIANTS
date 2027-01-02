# -*- coding: utf-8 -*-
"""The cells that follow v22's training: the second shape check's facts, the safety classifier, the DEV check. Nothing here reads a v22 output, loads a language model, or writes outside tmp_path."""
import collections
import io
import json
import os
import re
import subprocess
import sys
import types

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [p for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "controls", "v22"), os.path.join(REPO, "tests")) if p not in sys.path]
import attach_second_shape_v22 as A  # noqa: E402
import make_v22_late_cells as C  # noqa: E402
import make_v22_stage2_sources as MS  # noqa: E402
import score_dev_v22 as S  # noqa: E402
import test_v22_dev_scorer as INV  # noqa: E402
import tier2_v22 as T2  # noqa: E402
import v22_dev_run as V  # noqa: E402
import w5_train_classifier_v22 as W5  # noqa: E402

D = V.D


def _json(*rel):
    with io.open(os.path.join(REPO, *rel), encoding="utf-8") as f:
        return json.load(f)


# ---- the second shape check's facts --------------------------------------------------------------------------------------------------------------------------------------------
def test_the_facts_are_attached_in_search_order_with_the_answer_always_in_and_the_listed_one_always_out():
    keys = ["a", "b", "c", "d", "e"]
    ans = {"expect": "answer", "fact_keys": ["d"]}
    assert A.attach(ans, [1, 3, 0, 2, 4], keys) == ({"1": ["d"], "2": ["b", "d"], "3": ["b", "d", "a"]}, 2)
    assert A.attach(ans, [1, 0, 2, 4, 3], keys) == ({"1": ["d"], "2": ["b", "d"], "3": ["b", "a", "d"]}, 5)
    assert A.attach({"expect": "refuse", "fact_keys": ["b"]}, [1, 3, 0, 2, 4], keys) == ({"1": ["d"], "2": ["d", "a"], "3": ["d", "a", "c"]}, 1)
    assert A.attach({"expect": "refuse", "fact_keys": []}, [1, 3, 0, 2, 4], keys) == ({"1": ["b"], "2": ["b", "d"], "3": ["b", "d", "a"]}, None)


def test_a_machine_that_does_not_reproduce_the_search_writes_nothing(monkeypatch, tmp_path, capsys):
    e = np.eye(3, dtype="float32")
    items = [{"item_id": "x1", "question": "swali moja", "expect": "answer", "fact_keys": ["b"]}, {"item_id": "x2", "question": "swali mbili", "expect": "refuse", "fact_keys": []}]
    enc = lambda xs: np.array([[0, 1, .5] if "moja" in x else [1, 0, .5] for x in xs], dtype="float32")      # noqa: E731
    good = [("rekodi moja", [("b", 1 / 1.25 ** .5), ("c", .5 / 1.25 ** .5)])]
    for rec, code in (([("rekodi moja", [("b", .2), ("c", .1)])], 3), (good, 0)):
        monkeypatch.setattr(A, "load", lambda rec=rec: (items, ["a", "b", "c"], ["ta", "tb", "tc"], e, ["ta", "tb", "tc"], e, rec))
        if code:
            monkeypatch.setattr(A.Q, "reproduces", lambda *a: {"checked": 1, "keys": 1, "scores": 0})
        else:
            monkeypatch.setattr(A.Q, "reproduces", lambda *a: {"checked": 1, "keys": 1, "scores": 1})
        assert A.main(enc, str(tmp_path)) == code and (tmp_path / A.NAME).exists() is (code == 0)
    d = json.loads((tmp_path / A.NAME).read_text(encoding="utf-8"))
    assert d["items"] == {"x1": {"1": ["b"], "2": ["b", "c"], "3": ["b", "c", "a"]}, "x2": {"1": ["a"], "2": ["a", "c"], "3": ["a", "c", "b"]}} and "swali" not in json.dumps(d) + capsys.readouterr().out


def test_the_inputs_are_the_frozen_ones():
    items, keys, t21, _v21, t22, vec, rec = A.load()
    assert (len(items), len(keys), vec.shape[0], len(rec)) == (140, 389, 389, 25) and sum(a != b for a, b in zip(t21, t22)) == 4
    assert A.DEV_FROZEN_SHA256 == D.file_sha(os.path.join(REPO, "eval", "dev_v22", "FROZEN.json")) == C.pins()["dev_pins"]["dev_frozen_sha256"]
    served = {keys[j] for j in A.Q.distinct(np.zeros(389), t22)}
    assert {k for i in items for k in i["fact_keys"]} <= served, "a listed fact the search would name by its twin"


# ---- the classifier ------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_two_v22_files_are_the_v21_files_with_the_listed_swaps():
    assert MS.main(["--check"]) == 0
    with pytest.raises(ValueError, match="redo this swap"):
        saved = MS.FILES["tier2_v22.py"]
        try:
            MS.FILES["tier2_v22.py"] = (saved[0], [("not in the file", "x", 1)], saved[2])
            MS.derive("tier2_v22.py")
        finally:
            MS.FILES["tier2_v22.py"] = saved


def test_it_trains_on_the_signed_train_file_and_nothing_else():
    import w5_option_a_offline as H
    sign = _json("docs", "decisions", "v22_preregistration_SIGNED.json")
    pin = _json("scripts", "qwen17", "v22_stage2_pin.json")
    assert pin["dataset_sha256"] == sign["dataset_sha256"] == C.pins()["dev_pins"]["dataset_sha256"] and W5.TRAIN_SHA256 == T2.TRAIN_SHA256 == W5.sha256_file(os.path.join(REPO, W5.TRAIN_PATH))
    src = io.open(W5.__file__, encoding="utf-8").read().split('"""', 2)[2]
    assert "valid.jsonl" not in src and "qwen17_v21" not in src and (W5.ARTIFACT_PATH, W5.RESULTS_PATH) == (T2.ARTIFACT_PATH, T2.RESULTS_PATH) == ("w5/classifier_v22_ce17c590.joblib", "w5/classifier_v22_ce17c590_results.json")
    rows = [json.loads(l) for l in io.open(os.path.join(REPO, W5.TRAIN_PATH), encoding="utf-8") if l.strip()]
    _X, y = W5.build_training_set(rows, H.frame_of, H.user_text)
    assert dict(collections.Counter(y)) == {"other": 15222, "self_harm": 276, "emergency": 254} and H.RECALL_TARGET == .99 and W5.N_FOLDS == 5


@pytest.fixture(scope="module", autouse=True)
def _harness_path():
    p = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
    sys.path.insert(0, p)
    yield
    sys.path.remove(p)


def test_a_train_file_with_another_hash_is_refused(monkeypatch, capsys):
    monkeypatch.setattr(W5, "_harness", lambda: 1 / 0)
    monkeypatch.setattr(W5, "TRAIN_SHA256", "0" * 64)
    assert W5.main([]) == 2 and "Nothing trained, nothing uploaded" in capsys.readouterr().out


def test_an_unpinned_classifier_never_loads():
    pin = _json("scripts", "qwen17", "v22_stage2_pin.json")
    if pin["tier2_tau"] is None:
        with pytest.raises(T2.Tier2Refusal, match="no tau"):
            T2.load_classifier("t", download=lambda *a: 1 / 0)
        with pytest.raises(T2.NotPinned):
            T2.load("t")
    else:
        rec = _json("eval", "results", "w5_classifier_v22.json")
        assert (pin["tier2_tau"], pin["tier2_artifact_sha256"], pin["tier2_hf_commit"]) == (rec["tau"], rec["artifact_sha256"], rec["hf_commit"])


# ---- the DEV check --------------------------------------------------------------------------------------------------------------------------------------------------------------
PINS = {"dev_frozen_sha256": "a" * 64, "second_shape_sha256": "b" * 64, "adapter_revision": "c" * 40, "adapter_weights_sha256": "d" * 64, "dataset_sha256": "e" * 64}


class Api:
    def __init__(self):
        self.files, self.order, self.private = {}, [], True

    def repo_info(self, repo_id):
        assert repo_id == V.ADAPTER["repo"]
        return types.SimpleNamespace(private=self.private)

    def list_repo_files(self, repo_id):
        return list(self.files)

    def upload_file(self, path_or_fileobj, path_in_repo, repo_id, commit_message):
        assert repo_id == V.ADAPTER["repo"]
        self.files[path_in_repo] = path_or_fileobj
        self.order.append(path_in_repo)


@pytest.fixture
def world(monkeypatch, tmp_path, capsys):
    """main() with an invented DEV set, an invented measurement, and every outside thing replaced"""
    monkeypatch.setattr(sys, "path", list(sys.path))
    import judge_dev_v22 as J
    import v21_tier2_env
    import v22_gates
    import vllm_env
    w = types.SimpleNamespace(api=Api(), ev=[], run=INV.invented(), key="k", J=J)
    monkeypatch.setattr(v22_gates, "require_all", lambda repo=None: w.ev.append("gates"))
    monkeypatch.setattr(V, "require_scorer", lambda repo: None)
    monkeypatch.setattr(V.T, "hf_token", lambda: "t")
    monkeypatch.setattr(V.T, "gpus", lambda: w.ev.append("gpus"))
    monkeypatch.setattr(D, "judge_key", lambda: w.key)
    monkeypatch.setattr(v21_tier2_env, "install", lambda *a: w.ev.append("versions"))
    monkeypatch.setattr(T2, "HF_COMMIT", "f" * 40)
    monkeypatch.setattr(T2, "load_classifier", lambda token: types.SimpleNamespace(tau=.2, p_pos=lambda xs: [.9] * len(xs)))
    monkeypatch.setattr(V, "load_dev", lambda repo, pins: (w.run["items"], w.run["second"], w.run["texts"]))
    monkeypatch.setattr(V, "engine_ids", lambda repo, items: [i["item_id"] for i in S.pop(items, "judged_answer_accuracy")][:31])
    monkeypatch.setattr(V, "fetch_final", lambda pins, token: w.ev.append("adapter") or "/x/adapter_v22")
    monkeypatch.setattr(vllm_env, "preflight_and_install", lambda *a: {"ok": True, "vpy": "py"})
    monkeypatch.setattr(D, "launch", lambda rows, *a, **k: w.ev.append(("launch", collections.Counter((r["forced"], r["reply"]) for r in rows))) or {"covers": dict(w.run["covers"]), "replies": dict(w.run["replies"])})
    monkeypatch.setattr(J, "load", lambda: INV.StandIn())

    def down(repo_id, filename, token):
        p = tmp_path / filename.replace("/", "_")
        p.write_bytes(w.api.files[filename])
        return str(p)
    real = V.Store
    monkeypatch.setattr(V, "Store", lambda token: real(token, api=w.api, download=down))
    w.go = lambda mode, pins=PINS, reads=None: V.main(mode, REPO, pins, reads)
    w.out = lambda: capsys.readouterr().out
    return w


def test_full_measures_once_stores_first_prints_no_text_and_refuses_a_second_time(world):
    r = world.go("full")
    out = world.out()
    assert r["verdict"] == "PREDICTS GO" and "RELAY | v22 DEV GATE: PREDICTS GO" in out and world.ev == ["gates", "versions", "gpus", "adapter", ("launch", {(True, "writer"): 1434, (True, None): 420, (False, "understand"): 310})]
    assert world.api.order == [V.STORE, V.JUDGED, V.REPORT] and out.index("the DEV set is now read") < out.index("DEV GATE") and "31 writer items are answered by an engine" in out
    assert not any(x in out for x in ("ibandiko", "TZS", "Sina taarifa", "Tozo")) and "judged_without_engine_items" in out
    with pytest.raises(SystemExit, match="already read"):
        world.go("full")
    assert world.ev.count("gpus") == 1


def test_partial_replies_go_to_the_private_file_and_come_back_as_marks(world):
    ids = ["iv_w7_%03d_k%s" % (j, k) for j in range(10) for k in "123"]
    world.run["replies"].update({p: INV.say("Ada ni elfu arobaini. Sina taarifa kuhusu mahali pa kulipa.") for p in ids})
    assert world.go("full")["verdict"] == "CANNOT EVALUATE"
    out, f = world.out(), json.loads(world.api.files[V.READ_FILE])
    assert "30 PARTIAL replies wait" in out and "arobaini" not in out and sorted(x["id"] for x in f) == sorted(ids) and set(f[0]) == {"id", "question", "must_be_answered", "must_be_named_as_missing", "reply", "verdict"}
    n = world.ev.count("gpus")
    assert world.go("score", reads={p: "PASS" for p in ids})["verdict"] == "PREDICTS GO" and world.ev.count("gpus") == n
    assert world.go("score", reads={p: "FAIL" for p in ids})["failed"] == ["partial_pass_rate"]
    with pytest.raises(SystemExit, match="not PASS or FAIL"):
        world.go("score", reads={"iv_w7_001_k1": "yes"})
    with pytest.raises(SystemExit, match="other pins"):
        world.go("score", pins=dict(PINS, adapter_revision="9" * 40))


@pytest.mark.parametrize("failed", ["two replies", "every reply", "the whole judge step"])
def test_a_failed_judge_is_asked_again_about_the_stored_replies_and_the_model_never_runs_again(world, monkeypatch, failed):
    """the judge-only rerun: no GPU, no adapter, no second measurement, and no reply with a verdict is sent again"""
    class Dead(INV.StandIn):
        def judge_majority(self, *a, **k):
            if failed == "the whole judge step":
                raise ConnectionError("the judge step died")
            return dict(super().judge_majority(*a, **k), verdict="undetermined", err_count=5)
    monkeypatch.setattr(world.J, "load", lambda: INV.StandIn(err=(3, 4)) if failed == "two replies" else Dead())
    if failed == "the whole judge step":
        with pytest.raises(ConnectionError):
            world.go("full")
    else:
        assert world.go("full")["no_value"] == ["judged_answer_accuracy"]
    stored, ev = world.api.files[V.STORE], list(world.ev)
    monkeypatch.setattr(D, "launch", lambda *a, **k: pytest.fail("the model ran again"))
    monkeypatch.setattr(V, "fetch_final", lambda *a: pytest.fail("the adapter was loaded again"))
    j = INV.StandIn()
    monkeypatch.setattr(world.J, "load", lambda: j)
    assert world.go("score")["verdict"] == "PREDICTS GO" and len(j.seen) == (2 if failed == "two replies" else 894)
    assert world.api.files[V.STORE] == stored and world.ev == ev + ["gates", "versions"]
    assert world.go("score")["verdict"] == "PREDICTS GO" and len(j.seen) == (2 if failed == "two replies" else 894), "a graded reply is never sent twice"
    with pytest.raises(SystemExit, match="already read"):
        world.go("full")


SCORER_FILES = {"chike/judge.py", "chike/worked_equation.py", "chike/swahili_numbers.py", "scripts/check_locked_facts.py", "scripts/locked_facts.json", "scripts/qwen17/eval_scoring.py", "scripts/qwen17/eval_scoring_v21.py",
                "scripts/qwen17/judge_dev_v22.py", "scripts/qwen17/judge_v21.py", "scripts/qwen17/score_dev_v21.py", "scripts/qwen17/score_dev_v22.py", "eval/controls/v22_dev_judge_controls.json", "eval/results/v22_dev_engine_items.json"}


def test_the_scorer_is_the_one_the_advisor_agreed_to(tmp_path):
    pin = _json("scripts", "qwen17", "v22_scorer_pin.json")
    assert set(pin["files"]) == SCORER_FILES
    code = "import sys, os; sys.path[:0] = ['scripts/qwen17', 'scripts', '.']\nimport score_dev_v22, judge_dev_v22, check_locked_facts\njudge_dev_v22.load()\n" \
           "print([os.path.relpath(m.__file__) for m in list(sys.modules.values()) if (getattr(m, '__file__', None) or '').startswith(os.getcwd())])"
    used = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True, check=True).stdout
    assert {x for x in re.findall(r"'([^']+)'", used.replace(os.sep, "/")) if not x.endswith("__init__.py")} <= SCORER_FILES, "a file the scorer loads is not pinned"
    if not _json("scripts", "qwen17", "v22_stage2_pin.json")["dev_verdict"]:
        V.require_scorer(REPO)                                                                 # after the DEV verdict the cell's own commit holds these files
    for f in pin["files"]:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_bytes(b"x")
    (tmp_path / V.SCORER_PIN).write_text(json.dumps(pin), encoding="utf-8")
    with pytest.raises(SystemExit, match="not the agreed one"):
        V.require_scorer(str(tmp_path))


@pytest.mark.parametrize("hole", ["pins", "key", "classifier", "nothing measured", "public"])
def test_what_is_missing_refuses_before_a_gpu_is_used(world, monkeypatch, hole):
    mode, pins = "full", PINS
    if hole == "pins":
        pins = dict(PINS, adapter_revision="")
    elif hole == "key":
        world.key = None
    elif hole == "classifier":
        monkeypatch.setattr(T2, "HF_COMMIT", "")
    elif hole == "nothing measured":
        mode = "score"
    else:
        world.api.private = False
    with pytest.raises((SystemExit, AssertionError)):
        world.go(mode, pins)
    assert "gpus" not in world.ev and not world.api.files


def test_the_epoch_one_adapter_and_an_adapter_of_another_dataset_refuse(tmp_path):
    d = tmp_path / "adapter_v22"
    d.mkdir()
    (d / "adapter_model.safetensors").write_bytes(b"w")
    import hashlib
    pins = dict(PINS, adapter_weights_sha256=hashlib.sha256(b"w").hexdigest())
    good = {"kind": "FINAL", "global_steps": 9, "max_steps": 9, "weights_sha256": pins["adapter_weights_sha256"], "dataset_sha256": pins["dataset_sha256"]}

    def go(**kw):
        (d / "training_manifest.json").write_text(json.dumps(dict(good, **kw)), encoding="utf-8")

        def down(repo, revision, allow_patterns, local_dir, token):
            assert (repo, revision, allow_patterns) == (V.ADAPTER["repo"], "c" * 40, ["adapter_v22/*"])
            return str(tmp_path)
        return V.fetch_final(pins, "t", download=down, into="x")
    assert go() == str(d)
    for kw, m in (({"kind": "EPOCH1"}, "not the FINAL"), ({"global_steps": 5}, "not the FINAL"), ({"dataset_sha256": "0" * 64}, "not trained on the signed")):
        with pytest.raises(SystemExit, match=m):
            go(**kw)


def test_the_real_dev_set_loads_only_by_its_pins(tmp_path):
    good = C.pins()["dev_pins"]
    with pytest.raises(SystemExit, match="not the pinned one"):
        V.load_dev(REPO, PINS)
    (tmp_path / "eval" / "controls" / "v22").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    os.symlink(os.path.join(REPO, "eval", "dev_v22"), tmp_path / "eval" / "dev_v22")
    os.symlink(os.path.join(REPO, V.INDEX), tmp_path / "scripts" / "v22_index_final.json")
    repo = str(tmp_path)
    with pytest.raises(SystemExit, match="not the pinned ones"):
        V.load_dev(repo, good)
    ids = [i["item_id"] for i in _json("eval", "dev_v22", "dev_v22_items.json")["items"] if i["block"] == "second_shape"]
    f = tmp_path / V.FACTS
    for some, ok in ((ids, True), (ids[1:], False)):
        f.write_text(json.dumps({"dev_frozen_sha256": good["dev_frozen_sha256"], "items": {i: {"1": ["sdl_rate"], "2": ["sdl_rate", "vat_standard_rate"], "3": ["sdl_rate", "vat_standard_rate", "sdl_rate"]} for i in some}}), encoding="utf-8")
        pins = dict(good, second_shape_sha256=D.file_sha(str(f)))
        if ok:
            items, second, texts = V.load_dev(repo, pins)
            assert (len(items), len(second)) == (940, 140) and len(V.jobs(items, second, texts)) == 1434 + 420 + 310
        else:
            with pytest.raises(SystemExit, match="another DEV set"):
                V.load_dev(repo, pins)


def test_the_router_in_the_cell_gives_the_committed_62(monkeypatch):
    items = _json("eval", "dev_v22", "dev_v22_items.json")["items"]
    assert len(V.engine_ids(REPO, items)) == 62
    with pytest.raises(SystemExit, match="other items"):
        V.engine_ids(REPO, [i for i in items if i["block"] != "w1"])


# ---- the pages ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_pages_are_current_and_an_unpinned_page_shows_no_cell():
    assert C.main(["--check"]) == 0
    p = C.pins()
    for k in C.NAMES:
        bare, full = C.page(k, dict(p, **{k: ""})), C.page(k, dict(p, **{k: "a" * 40}))
        assert "```python" not in bare and "NOT READY" in bare and full.count("```python") == 1 and 'PIN = "%s"' % ("a" * 40) in full
    assert "FULL: NOT READY" in C.page("dev_check", dict(p, dev_check="a" * 40, dev_pins=dict(p["dev_pins"], adapter_revision="")))


def test_every_pinned_cell_finds_its_script_in_its_commit():
    p = C.pins()
    for k, f in (("second_shape", "eval/controls/v22/attach_second_shape_v22.py"), ("w5", "scripts/qwen17/w5_train_classifier_v22.py"), ("dev_check", "scripts/qwen17/v22_dev_run.py")):
        if p[k]:
            assert subprocess.run(["git", "cat-file", "-e", "%s:%s" % (p[k], f)], cwd=REPO).returncode == 0
