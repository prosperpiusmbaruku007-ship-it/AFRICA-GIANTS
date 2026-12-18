# -*- coding: utf-8 -*-
"""The top-up stop diagnosis (founder 2026-12-12): the pre-registered rule applied mechanically, the pinned rows, the worker's encoding against the training worker's, and a DRY EXECUTION of the generated notebook's cells
(R26: a text test of a notebook certifies wiring, not behaviour; every earlier notebook that only passed text tests died on Kaggle at its first cell)."""
import io
import json
import os
import sys
import types

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import topup_stop_apply_rule as T  # noqa: E402


def _nb_cells():
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "topup_diag_qwen17.ipynb"), encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


# ---------------------------------------------------------------- the pinned inputs
def test_step1_conflict_file_is_the_one_committed_before_any_loss():
    clean, conflict = T.clean_ids()
    assert (len(clean), len(conflict)) == (121, 29) and not set(clean) & set(conflict)
    sl, new = T.select_rows()
    assert len(sl) == 150
    assert set(clean) | set(conflict) == {r["id"] for r in sl}
    assert len(new) == 300 and all(r["id"].startswith("q18_") for r in new)


def test_changed_conflict_file_is_refused(tmp_path):
    p = tmp_path / "c.json"
    p.write_bytes(open(T.CONFLICTS, "rb").read() + b" ")
    with pytest.raises(AssertionError):
        T.clean_ids(str(p))


# ---------------------------------------------------------------- the rule (planted both ways, R26)
def _losses(clean, conflict, d_conflict, d_clean, base=0.0666):
    a = {i: base for i in clean + conflict}
    b = dict(a)
    for i in conflict:
        b[i] += d_conflict
    for i in clean:
        b[i] += d_clean
    return {"ckpt1400": a, "v18ck200": b}


def _ids():
    clean, conflict = T.clean_ids()
    return clean, conflict


def test_stale_yardstick_when_the_increase_sits_on_conflict_rows_and_clean_rows_hold():
    clean, conflict = _ids()
    # recorded numbers: 0.06662 -> 0.08805 means a total increase of 150*0.02143 = 3.2145; put all of it on the 29 conflict rows
    L = _losses(clean, conflict, d_conflict=(0.08805454522371292 - 0.06662) * 150 / 29, d_clean=0.0, base=0.06662)
    r = T.apply_rule(L, clean, conflict, repro_tol=0.003)
    assert r["verdict"] == "STALE_YARDSTICK" and r["conflict_share"] > 0.99 and abs(r["clean_stop_value"] - (r["clean_mean_1400"] + 0.02)) < 1e-12


def test_forgetting_when_the_clean_rows_rose_too():
    clean, conflict = _ids()
    L = _losses(clean, conflict, d_conflict=0.0, d_clean=(0.08805454522371292 - 0.06662) * 150 / 121, base=0.06662)
    r = T.apply_rule(L, clean, conflict, repro_tol=0.003)
    assert r["verdict"] == "FORGETTING" and r["conflict_share"] < 0.01 and not r["cond_a_share_ge_75pct"]


def test_forgetting_when_share_is_enough_but_clean_rows_rose_over_the_margin():
    clean, conflict = _ids()
    inc = (0.08805454522371292 - 0.06662) * 150
    # conflict rows carry 0.8 of the increase, clean rows the rest (0.2*inc/121 per row = 0.0053 < 0.02: condition b holds); raise clean over the margin while keeping the share >= .75 by making the conflict part larger
    L = _losses(clean, conflict, d_conflict=0.0, d_clean=0.0, base=0.06662)
    for i in clean:
        L["v18ck200"][i] += 0.0201
    for i in conflict:
        L["v18ck200"][i] += 20.0 / len(conflict)
    r = T.apply_rule(L, clean, conflict, repro_tol=10.0)    # the reproduction gate is tested separately
    assert r["cond_a_share_ge_75pct"] and not r["cond_b_clean_within_0.02"] and r["verdict"] == "FORGETTING"


def test_boundaries_just_inside_and_just_outside():
    clean, conflict = _ids()
    for dc, want in ((0.02 - 1e-7, "STALE_YARDSTICK"), (0.02 + 1e-6, "FORGETTING")):
        L = _losses(clean, conflict, d_conflict=0.0, d_clean=dc, base=0.06662)
        for i in conflict:
            L["v18ck200"][i] += 20.0 / len(conflict)           # conflict rows carry well over 75% of the increase in both cases
        r = T.apply_rule(L, clean, conflict, repro_tol=100.0)   # the reproduction gate is tested separately
        assert r["cond_a_share_ge_75pct"] and r["verdict"] == want, (dc, r)


def test_share_boundary():
    clean, conflict = _ids()
    for share, want in ((0.76, "STALE_YARDSTICK"), (0.74, "FORGETTING")):
        total = 3.0
        L = _losses(clean, conflict, d_conflict=share * total / len(conflict), d_clean=(1 - share) * total / len(clean), base=0.06662)
        r = T.apply_rule(L, clean, conflict, repro_tol=100.0)
        assert r["verdict"] == want, (share, r)


@pytest.mark.parametrize("what", ["repro_1400", "repro_200", "not_increasing", "missing_rows"])
def test_cannot_evaluate_is_not_a_verdict(what):
    clean, conflict = _ids()
    inc = (0.08805454522371292 - 0.06662) / 29 * 150
    L = _losses(clean, conflict, d_conflict=inc, d_clean=0.0, base=0.06662)
    if what == "repro_1400":
        L["ckpt1400"] = {i: v + 0.01 for i, v in L["ckpt1400"].items()}
        L["v18ck200"] = {i: v + 0.01 for i, v in L["v18ck200"].items()}
    elif what == "repro_200":
        L["v18ck200"] = {i: v + 0.01 for i, v in L["v18ck200"].items()}
    elif what == "not_increasing":
        L["v18ck200"] = dict(L["ckpt1400"])
    else:
        L["v18ck200"].pop(clean[0])
    r = T.apply_rule(L, clean, conflict)
    assert r["verdict"] == "CANNOT_EVALUATE" and r["reasons"]


# ---------------------------------------------------------------- the worker encodes exactly like the training worker
class _Tok:
    """A fake tokenizer: characters are tokens; the chat template is a fixed string format (same for both Encoders)."""
    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False, enable_thinking=True):
        assert enable_thinking is False
        s = "".join("<|im_start|>%s\n%s<|im_end|>\n" % (m["role"], m["content"]) for m in messages)
        return s + ("<|im_start|>assistant\n" if add_generation_prompt else "")

    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": [ord(c) for c in text]}


def test_worker_encoding_equals_the_training_encoder():
    import topup_diag_worker as W
    import train_worker as TW
    TW.CFG.update({"max_seq": 2560})
    tok = _Tok()
    enc = TW.Encoder(tok)
    sl, _ = T.select_rows()
    for r in sl[:20]:
        a = enc.encode(r)
        b = W.encode(tok, r["messages"])
        assert (a is None) == (b is None)
        if a:
            assert a["input_ids"] == b[0] and a["labels"] == b[1]


# ---------------------------------------------------------------- DRY EXECUTION of the notebook
def _sandbox(tmp_path, monkeypatch, watchdog=False, mutate=None):
    root = str(tmp_path).replace("\\", "/")
    work = root + "/working"
    os.makedirs(work)
    nl = chr(10)
    cells = [nl.join(l.replace("/kaggle/working", work) for l in c.split(nl)) for c in _nb_cells()]
    if mutate:
        cells = mutate(cells)
    pins = json.loads(cells[1].split("PINS = ", 1)[1].split(nl + "bad = []", 1)[0])
    import builtins
    real_open = builtins.open                       # Kaggle's default encoding is UTF-8; this Windows console's is cp1252 and the cell reads a UTF-8 source file as text
    monkeypatch.setattr(builtins, "open", lambda f, mode="r", *a, **k: real_open(f, mode, *a, **(k if ("b" in mode or "encoding" in k or a) else dict(k, encoding="utf-8"))))
    ns = {"__name__": "__main__"}
    exec(compile(cells[0], "diag:cell1", "exec"), ns)
    calls = []

    def fake_run(cmd, *a, **k):
        calls.append(list(cmd))
        if cmd[:2] == ["git", "clone"]:
            for rel in list(pins) + ["chike/orchestrator.py"]:
                dst = os.path.join(cmd[-1], rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                data = open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")
                open(dst, "wb").write(data)
        out = "Tesla T4, 15360 MiB\nTesla T4, 15360 MiB\n" if cmd and cmd[0] == "nvidia-smi" else ("abc1234\n" if "rev-parse" in cmd else "")
        return types.SimpleNamespace(stdout=out, stderr="", returncode=0)
    started = []

    class FakeProc:
        def __init__(self, cmd, **k):
            self.cmd, self.k, self.alive = cmd, k, watchdog
            started.append(self)
            cfg = json.load(open(cmd[-1]))
            self.cfg = cfg
            if not watchdog:
                self._write(cfg, full=True)
            else:
                self._write(cfg, full=False)

        def _write(self, cfg, full):
            sl, new = T.select_rows(REPO)
            rows = {r["id"]: {"loss": 0.07, "set": "slice", "reply_tokens": 10} for r in sl}
            rows.update({r["id"]: {"loss": 0.05, "set": "new", "reply_tokens": 10} for r in new})
            if not full:
                rows = dict(list(rows.items())[:25])
            json.dump({"label": cfg["label"], "ran": True, "rows": rows, "done": len(rows), "elapsed_s": 5}, open(os.path.join(cfg["out_dir"], "diag_%s.json" % cfg["label"]), "w"))

        def poll(self):
            return None if self.alive else 0

        def terminate(self):
            self.alive = False

        kill = terminate
    fake = types.SimpleNamespace(PIPE=-1, STDOUT=-2, DEVNULL=-3, run=fake_run, Popen=FakeProc)
    ns["subprocess"] = fake
    monkeypatch.setitem(sys.modules, "subprocess_fake_marker", fake)
    monkeypatch.setattr("time.sleep", lambda s: None)
    # cell 2 imports subprocess itself: give it the fake through sys.modules for the duration
    real_sub = sys.modules["subprocess"]
    monkeypatch.setitem(sys.modules, "subprocess", fake)
    exec(compile(cells[1], "diag:cell2", "exec"), ns)
    assert ns["HEAD"] == "abc1234"
    fkm = types.ModuleType("kaggle_secrets")
    fkm.UserSecretsClient = lambda: types.SimpleNamespace(get_secret=lambda n: "hf_dummy" if n == "AFRICA_GIANTS" else (_ for _ in ()).throw(Exception("no such secret")))
    monkeypatch.setitem(sys.modules, "kaggle_secrets", fkm)
    snaps = []

    def fake_snapshot(repo, revision=None, token=None, local_dir=None, allow_patterns=None):
        snaps.append((repo, revision, tuple(allow_patterns)))
        sub = allow_patterns[0].rsplit("/", 1)[0]
        d = os.path.join(local_dir, sub)
        os.makedirs(d, exist_ok=True)
        json.dump({"r": 32, "lora_alpha": 64}, open(d + "/adapter_config.json", "w"))
        open(d + "/adapter_model.safetensors", "wb").write(b"x")
        return local_dir
    fhf = types.ModuleType("huggingface_hub")
    fhf.snapshot_download = fake_snapshot
    monkeypatch.setitem(sys.modules, "huggingface_hub", fhf)
    exec(compile(cells[2], "diag:cell3", "exec"), ns)
    if watchdog:
        ns["T0"] = ns["T0"] - 41 * 60
    ns["subprocess"] = fake
    exec(compile(cells[3], "diag:cell4", "exec"), ns)
    exec(compile(cells[4], "diag:cell5", "exec"), ns)
    compile(cells[5], "diag:cell6", "exec")
    return ns, started, snaps, calls, work


def test_notebook_dry_executes_end_to_end_and_reads_only_the_two_pinned_revisions(tmp_path, monkeypatch):
    ns, started, snaps, calls, work = _sandbox(tmp_path, monkeypatch)
    assert [s[1] for s in snaps] == [T.CK1400_REVISION, T.V18_CK200_REVISION]                      # the pinned shas, nothing else
    assert [s[2][0].split("/")[0:2] for s in snaps] == [["checkpoints", "latest"], ["checkpoints_v18", "latest"]]
    assert len(started) == 2 and all(p.cmd[1].endswith("scripts/qwen17/topup_diag_worker.py") for p in started)
    assert [p.k["env"]["CUDA_VISIBLE_DEVICES"] for p in started] == ["0", "1"]
    rep = json.load(open(work + "/smoke_out/topup_diag_report.json"))
    assert rep["watchdog_fired"] is False and set(rep["adapters"]) == {"ckpt1400", "v18ck200"}
    assert rep["revisions"] == {"ckpt1400": T.CK1400_REVISION, "v18ck200": T.V18_CK200_REVISION} and rep["slice_ids_sha256"] == T.SLICE_IDS_SHA256
    L = T.losses_from_report(rep)
    assert len(L["ckpt1400"]) == 450
    nb_text = "\n".join(_nb_cells())
    for bad in ("upload_folder", "upload_file", "create_commit", "delete_file", "push_to_hub"):
        assert bad not in nb_text.replace("RU.upload_run", ""), "the diagnostic must not write to any adapter path: " + bad


def test_hard_watchdog_terminates_both_workers_and_still_reports(tmp_path, monkeypatch):
    ns, started, snaps, calls, work = _sandbox(tmp_path, monkeypatch, watchdog=True)
    assert ns["WATCHDOG_FIRED"] is True and all(not p.alive for p in started)
    rep = json.load(open(work + "/smoke_out/topup_diag_report.json"))
    assert rep["watchdog_fired"] is True and len(rep["adapters"]["ckpt1400"]["rows"]) == 25         # what was on disk is reported, not lost


def test_planted_a_branch_name_instead_of_a_sha_is_refused_by_cell_3(tmp_path, monkeypatch):
    def plant(cells):
        assert 'REV_V18CK200     = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"' in cells[0]
        cells[0] = cells[0].replace('REV_V18CK200     = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"', 'REV_V18CK200     = "main"')
        return cells
    with pytest.raises(AssertionError, match="40-hex"):
        _sandbox(tmp_path, monkeypatch, mutate=plant)


# ---------------------------------------------------------------- the two pre-registered follow-up notebooks (prepared, not run)
sys.path.insert(0, os.path.dirname(__file__))
import test_notebook_dry_execution as D  # noqa: E402

V17_REPO = "prospAprospA007/africa-giants-adapter-v17"


def _gen(variant, tmp_path, monkeypatch, verdict=None, clearance=None, guard_doc="the founder's guard decision\n"):
    import make_topup_notebook as MK
    vf, cf, gf = tmp_path / "verdict.json", tmp_path / "clearance.json", tmp_path / "guard.md"
    monkeypatch.setattr(MK, "VERDICT_FILE", str(vf))
    monkeypatch.setattr(MK, "CLEARANCE_FILE", str(cf))
    monkeypatch.setattr(MK, "GUARD_DOC", str(gf))
    if verdict is not None:
        vf.write_text(json.dumps(verdict), encoding="utf-8")
    if guard_doc is not None:
        gf.write_bytes(guard_doc.encode("utf-8"))
    if clearance is not None and guard_doc is not None:
        cf.write_text(json.dumps(clearance(MK.norm_sha(str(gf)))), encoding="utf-8")
    elif clearance is not None:
        cf.write_text(json.dumps(clearance("0" * 64)), encoding="utf-8")
    out = tmp_path / ("nb_%s.ipynb" % variant)
    MK.build_topup(variant, str(out))
    return out


def _exec_nb(path, tmp_path, monkeypatch, stubs=()):
    """The existing dry-execution helper, pointed at a generated notebook."""
    monkeypatch.setattr(D, "_cells", lambda name: ["".join(c["source"]) for c in json.load(io.open(str(path), encoding="utf-8"))["cells"] if c["cell_type"] == "code"])
    root = tmp_path / "sbx"
    root.mkdir()
    D._bundle_topup(str(root))
    return D._run("x.ipynb", str(root))


import hashlib  # noqa: E402

_CLEAN, _CONFLICT = T.clean_ids()
_VERDICT = json.load(io.open(os.path.join(REPO, "eval", "results", "topup_stop_verdict_2026_12_12.json"), encoding="utf-8"))      # the committed FORGETTING verdict (carries the clean ids and the flag-file sha)
_STALE = {"verdict": "STALE_YARDSTICK", "clean_stop_value": 0.0866, "clean_ids": _CLEAN}
_FORGET = {"verdict": "FORGETTING"}
_CLEAR = lambda dsha: {"recorded_by": "founder", "decision": "clear_marker_resume_clean_slice", "guard_correction_doc_sha256": dsha}      # noqa: E731


@pytest.mark.parametrize("variant", ["resume_clean", "restart_lr2e5"])
def test_followup_notebooks_as_committed(variant):
    import hashlib
    name = {"resume_clean": "topup_resume_clean_qwen17.ipynb", "restart_lr2e5": "topup_restart_lr2e5_qwen17.ipynb"}[variant]
    cells = D._cells(name)
    assert "NOT READY" in cells[4]
    raw = io.open(os.path.join(REPO, "eval", "results", "topup_stop_verdict_2026_12_12.json"), "rb").read()
    assert json.loads(raw.decode("utf-8"))["verdict"] == "FORGETTING"
    if variant == "restart_lr2e5":                      # the one restart already ran (stopped at step 200, 0.09254); the file is kept as generated
        assert 'VERDICT_FILE_SHA256 = "%s"' % hashlib.sha256(raw).hexdigest() in cells[0]
        return
    import make_topup_notebook as MK
    dsha = MK.norm_sha(MK.GUARD_DOC)
    clr = json.load(io.open(MK.CLEARANCE_FILE, encoding="utf-8"))
    assert clr["recorded_by"] == "founder" and clr["guard_correction_doc_sha256"] == dsha
    assert 'GUARD_DOC_SHA256 = "%s"' % dsha in cells[0] and 'CLEARANCE_SHA256 = "%s"' % MK.norm_sha(MK.CLEARANCE_FILE) in cells[0] and "CLEAN_STOP_VALUE = 0.0695" in cells[0]
    assert 'RESUME_REVISION = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"' in cells[0] and "STOP_EVAL_LOSS = CLEAN_STOP_VALUE" in cells[0]


def test_resume_refuses_without_the_guard_decision_or_the_clearance(tmp_path, monkeypatch):
    cases = [{"clearance": None},                                                                            # founder's marker-clearance missing
             {"clearance": lambda d: dict(_CLEAR(d), guard_correction_doc_sha256="0" * 64)},                  # a clearance that names another decision
             {"clearance": lambda d: dict(_CLEAR(d), recorded_by="claude")},                                  # not recorded as the founder's
             {"clearance": lambda d: dict(_CLEAR(d), decision="something_else")},
             {"clearance": _CLEAR, "guard_doc": None}]                                                        # the decision file itself missing
    for n, kw in enumerate(cases):
        sub = tmp_path / ("a%d" % n)
        sub.mkdir()
        p = _gen("resume_clean", sub, monkeypatch, verdict=_VERDICT, **kw)
        with pytest.raises(AssertionError, match="NOT READY"):
            _exec_nb(p, sub, monkeypatch)


def test_resume_filled_runs_with_the_clean_guard_and_the_same_write_paths(tmp_path, monkeypatch):
    p = _gen("resume_clean", tmp_path, monkeypatch, verdict=_VERDICT, clearance=_CLEAR)
    cleared, pinned = [], []

    def mutate_stubs(ns):
        ns["clear_marker_with_founder_decision"] = lambda: cleared.append(1)
        ns["find_resume"] = lambda: "/x/checkpoints_v18/latest"
        ns["check_resume_is_checkpoint_200"] = lambda path: pinned.append(path)
    cells = ["".join(c["source"]) for c in json.load(io.open(str(p), encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
    seg = cells[4][cells[4].index("clear_marker_with_founder_decision()"):]
    assert seg.index("find_resume()") < seg.index("check_resume_is_checkpoint_200") < seg.index("launch(")          # the marker is cleared FIRST, then the checkpoint is found and proved to be the pinned one, then the worker starts
    root = tmp_path / "sbx"
    root.mkdir()
    D._bundle_topup(str(root))
    monkeypatch.setattr(D, "_cells", lambda name: cells)
    import builtins
    real = builtins.exec

    def hooked(code, g=None, *a):
        if g is not None and getattr(code, "co_filename", "").endswith(":cell5"):
            mutate_stubs(g)
            g["stop_marker_present"] = lambda: False
        return real(code, g, *a)
    monkeypatch.setattr(builtins, "exec", hooked)
    ns, launches = D._run("x.ipynb", str(root))
    assert cleared == [1] and pinned == ["/x/checkpoints_v18/latest"] and launches == [("full", "/x/checkpoints_v18/latest")]
    cfg = ns["worker_config"]("full", "/x/checkpoints_v18/latest")
    _sl, newrows = T.select_rows()
    assert cfg["mode"] == "topup" and cfg["lr"] == 5e-5 and cfg["epochs"] == 1 and cfg["stop_eval_loss"] == 0.0695 and cfg["eval_ids"] == _CLEAN and len(cfg["eval_ids"]) == 121
    assert cfg["info_eval_ids"] == [r["id"] for r in newrows] and len(cfg["info_eval_ids"]) == 300 and cfg["guard_label"].startswith("CLEAN-slice")
    assert cfg["push_subdir"] == "checkpoints_v18/latest" and cfg["final_subdir"] == "adapter_v18" and cfg["marker_path"] == "checkpoints_v18/stop_rule.json"
    assert ns["RESUME_REVISION"] == T.V18_CK200_REVISION
    assert 0.0695 <= T.CLEAN_MARGIN + _VERDICT["clean_mean_1400"]             # the founder's figure is never looser than CLEAN1400 + 0.02


def _callback_methods():
    """The worker's SessionCallback.on_evaluate / info_eval, extracted by AST and run against a fake trainer (importing the worker would import torch)."""
    import ast
    src = io.open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    cls = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == "SessionCallback"][0]
    keep = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in ("on_evaluate", "info_eval")]
    assert len(keep) == 2
    helper = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "info_prefix"]          # the metric-prefix helper the callback calls (module level in the worker)
    assert len(helper) == 1
    mod = ast.Module(body=helper + [ast.ClassDef(name="CB", bases=[], keywords=[], body=keep, decorator_list=[])], type_ignores=[])
    ns = {"CFG": {"stop_eval_loss": 0.0695, "guard_label": "CLEAN-slice (121 rows)", "out_dir": "."}, "math": __import__("math"), "json": json, "os": os, "is_topup": lambda: True}
    exec(compile(ast.fix_missing_locations(mod), "worker_cb", "exec"), ns)
    return ns


class _Ctl:
    should_save = should_training_stop = False


def test_the_clean_guard_stops_above_its_value_and_logs_the_info_eval_without_deciding(tmp_path):
    ns = _callback_methods()
    ns["CFG"]["out_dir"] = str(tmp_path)

    class Tr:
        calls = []

        def evaluate(self, eval_dataset=None, metric_key_prefix="eval"):
            Tr.calls.append(metric_key_prefix)
            return {"info_new_v18_loss": 9.9}                   # an awful information-only number must never stop anything
    St = types.SimpleNamespace(global_step=400, is_world_process_zero=True)
    cb = ns["CB"]()
    cb.trainer, cb.info_ds = Tr(), [1, 2, 3]
    ok = _Ctl()
    cb.on_evaluate(None, St, ok, metrics={"eval_loss": 0.0694})                        # passes the guard
    assert not ok.should_training_stop and not ns["CFG"].get("_stop_rule")
    assert ns["CFG"]["_info_evals"] == [{"step": 400, "info_new_v18_loss": 9.9, "rows": 3}] and Tr.calls == ["info_new_v18"]
    assert json.load(open(str(tmp_path / "info_evals.json"))) == ns["CFG"]["_info_evals"]
    bad = _Ctl()
    cb.on_evaluate(None, St, bad, metrics={"eval_loss": 0.0696})                       # above the CLEAN guard: stop
    assert bad.should_training_stop and ns["CFG"]["_stop_rule"]["limit"] == 0.0695 and ns["CFG"]["_stop_rule"]["guard"].startswith("CLEAN-slice")
    again = _Ctl()
    ns["CFG"].pop("_stop_rule")
    cb.on_evaluate(None, St, again, metrics={"info_new_v18_loss": 9.9})                # the nested info evaluation re-enters the callback: never a decision
    assert not again.should_training_stop and "_stop_rule" not in ns["CFG"]


def test_the_info_eval_failing_does_not_stop_training(tmp_path):
    ns = _callback_methods()
    ns["CFG"]["out_dir"] = str(tmp_path)

    class Tr:
        def evaluate(self, **k):
            raise RuntimeError("boom")
    cb = ns["CB"]()
    cb.trainer, cb.info_ds = Tr(), [1]
    c = _Ctl()
    cb.on_evaluate(None, types.SimpleNamespace(global_step=200, is_world_process_zero=True), c, metrics={"eval_loss": 0.05})
    assert not c.should_training_stop


def test_restart_filled_goes_to_the_fresh_path_at_2e5_with_the_original_stop_rule(tmp_path, monkeypatch):
    p = _gen("restart_lr2e5", tmp_path, monkeypatch, verdict=_FORGET)
    ns, launches = _exec_nb(p, tmp_path, monkeypatch)
    assert launches == [("full", None)]
    cfg = ns["worker_config"]("full", None)
    assert cfg["lr"] == 2e-5 and cfg["epochs"] == 1 and cfg["stop_eval_loss"] == 0.0866 and cfg["eval_ids"] is None
    assert (cfg["push_subdir"], cfg["final_subdir"], cfg["marker_path"]) == ("checkpoints_v18b/latest", "adapter_v18b", "checkpoints_v18b/stop_rule.json")
    g = D._worker_guards(ns)
    g["CFG"].update({"mode": "topup"})
    for ok in ("checkpoints_v18b/latest", "adapter_v18b", "checkpoints_v18b/stop_rule.json", "checkpoints_v18/latest"):
        assert g["topup_path_guard"](ok) == ok
    for bad in ("checkpoints/latest", ".", "adapter_model.safetensors", "checkpoints_v1/x", ""):
        with pytest.raises(AssertionError):
            g["topup_path_guard"](bad)


def test_restart_refuses_unless_the_verdict_is_forgetting(tmp_path, monkeypatch):
    p = _gen("restart_lr2e5", tmp_path, monkeypatch, verdict=_STALE)
    with pytest.raises(AssertionError, match="NOT READY"):
        _exec_nb(p, tmp_path, monkeypatch)


def test_the_base_topup_notebook_is_unchanged_in_behaviour():
    cells = D._cells("topup_qwen17.ipynb")
    for must in ('LEARNING_RATE = 5e-5', 'STOP_EVAL_LOSS = 0.0866', 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_v18/latest", "adapter_v18"', 'MARKER_PATH = "checkpoints_v18/stop_rule.json"', "EVAL_IDS = None"):
        assert must in cells[0], must


def test_v19_info_label_logs_the_v19_slice_and_still_never_decides(tmp_path):
    """The v19 top-up sets CFG info_label = "v19": the information-only slice is logged under info_new_v19 and, as in v18, an awful value never stops anything."""
    ns = _callback_methods()
    ns["CFG"].update({"out_dir": str(tmp_path), "info_label": "v19"})
    seen = []

    class Tr:
        def evaluate(self, eval_dataset=None, metric_key_prefix="eval"):
            seen.append(metric_key_prefix)
            return {"info_new_v19_loss": 9.9}
    St = types.SimpleNamespace(global_step=200, is_world_process_zero=True)
    cb = ns["CB"]()
    cb.trainer, cb.info_ds = Tr(), [1, 2]
    ctl = _Ctl()
    cb.on_evaluate(None, St, ctl, metrics={"eval_loss": 0.0694})
    assert seen == ["info_new_v19"] and not ctl.should_training_stop
    assert ns["CFG"]["_info_evals"] == [{"step": 200, "info_new_v19_loss": 9.9, "rows": 2}]
    cb.on_evaluate(None, St, ctl, metrics={"info_new_v19_loss": 9.9})                  # the re-entrant info metrics are never a stop decision
    assert not ctl.should_training_stop
