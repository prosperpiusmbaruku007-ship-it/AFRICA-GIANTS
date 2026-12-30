# -*- coding: utf-8 -*-
"""The v21 training run (master plan section G). The stop rules and the session logic are PLANTED in both directions; the worker scenarios run a real transformers Trainer on CPU in a clean interpreter (tests/_v21_train_probe.py)."""
import hashlib
import json
import os
import re
import subprocess
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v21_train_cell as M  # noqa: E402
import v21_train_run as R  # noqa: E402

PINNED = ["scripts/qwen17/v21_train_run.py", "scripts/qwen17/train_worker_v21.py", "scripts/qwen17/train_worker.py", "scripts/qwen17/v21_train_slices.json", "scripts/qwen17/v21_g0.py", "scripts/qwen17/training_gate.py",
          "scripts/futa_deletion.py", "docs/v21_g0_signoff.json", "datasets/qwen17_v20/train.jsonl", "datasets/qwen17_v20/valid.jsonl"]


def ev(*pairs):
    return [{"step": s, "eval_loss": v} for s, v in pairs]


OK_TRAIN = [{"step": 5, "loss": 2.0}, {"step": 100, "loss": 0.3}]


# ---- the signed recipe and rules --------------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_recipe_is_the_signed_plans_sentence():
    plan = open(os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_master_plan.md"), encoding="utf-8").read()
    s = plan[plan.index("## G. TRAINING"):plan.index("## H. ORDER")]
    c = R.RECIPE
    for text in ("r %d / alpha %d / dropout %s" % (c["lora_r"], c["lora_alpha"], c["lora_dropout"]), "LR 1e-4", "%d epochs" % c["epochs"], "cosine with warmup ratio %s" % c["warmup_ratio"], "weight decay %s" % c["weight_decay"],
                 "global batch %d rows (two DDP ranks x 8 accumulations, per-device batch %d)" % (c["global_batch_rows"], c["per_device_batch"]), "MAX_SEQ {:,}".format(c["max_seq"]), "checkpoint every %d steps" % c["save_every"],
                 c["base_model"], "SESSION_LIMIT_HOURS %d" % R.SESSION_LIMIT_HOURS, "EVAL_ROWS %d" % c["eval_rows"], "by more than 25% at two consecutive evals after step 300", "train loss not below 1.0 by step 100"):
        assert text in s, text
    assert c["lr"] == 1e-4 and c["eval_every"] == 100
    assert R.STOP == {"eval_rise": 1.25, "eval_after_step": 300, "eval_consecutive": 2, "train_loss_below": 1.0, "train_loss_by_step": 100} and R.CLEAN_REPORTED == 0.0695


def test_the_training_arguments_carry_the_recipe(tmp_path):
    code = ("import sys,json;sys.path.insert(0,%r);import torch,transformers,train_worker as B,v21_train_run as R\n"
            "seen={}\nclass A:\n    def __init__(self, warmup_ratio=0, eval_strategy='no', **kw): seen.update(kw, warmup_ratio=warmup_ratio)\n"
            "transformers.TrainingArguments=A\nB.CFG.update(R.config('full','p','d','s','','w',0))\nB.make_args(2,n_train=15200)\nprint('X'+json.dumps(seen))") % os.path.join(REPO, "scripts", "qwen17")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300, cwd=str(tmp_path))
    assert r.returncode == 0, r.stderr[-800:]
    a = json.loads(r.stdout.splitlines()[-1][1:])
    assert (a["learning_rate"], a["num_train_epochs"], a["lr_scheduler_type"], a["warmup_ratio"], a["weight_decay"], a["per_device_train_batch_size"], a["gradient_accumulation_steps"], a["save_steps"], a["eval_steps"], a["max_steps"]) == (
        1e-4, 2, "cosine", 0.03, 0.01, 1, 8, 100, 100, -1)
    assert a["fp16"] and not a["bf16"] and a["save_strategy"] == "steps"


@pytest.mark.parametrize("name,history,rule", [
    ("a healthy run", OK_TRAIN + ev((100, .2), (200, .15), (300, .12), (400, .12), (500, .13)), None),
    ("(i) a NaN eval", OK_TRAIN + ev((100, float("nan"))), "i"),
    ("(i) an infinite train loss", [{"step": 5, "loss": float("inf")}], "i"),
    ("(ii) exactly 25% above is not above", ev((100, .2), (400, .25), (500, .25)), None),
    ("(ii) just over, twice in a row", ev((100, .2), (400, .2501), (500, .2501)), "ii"),
    ("(ii) one high eval, then back", ev((100, .2), (400, .3), (500, .2), (600, .3)), None),
    ("(ii) step 300 itself is not after step 300", ev((100, .2), (300, .3), (400, .3)), None),
    ("(ii) the first two evals after step 300", ev((100, .2), (300, .3), (400, .3), (500, .3)), "ii"),
    ("(ii) the minimum moves with the run", ev((100, .2), (300, .1), (400, .126), (500, .126)), "ii"),
    ("(iii) exactly 1.0 at step 100 is not below", [{"step": 100, "loss": 1.0}], "iii"),
    ("(iii) just under", [{"step": 100, "loss": .9999}], None),
    ("(iii) high before step 100 is not judged yet", [{"step": 95, "loss": 1.7}], None),
    ("(iii) a later high loss is not this rule", OK_TRAIN + [{"step": 105, "loss": 1.4}], None),
    ("the CLEAN slice is never a rule", OK_TRAIN + ev((100, .2)) + [{"step": s, "clean121_loss": 9.0} for s in (400, 500, 600)], None)])
def test_the_three_stop_rules_at_and_around_their_lines(name, history, rule):
    d = R.stop_decision(history)
    assert (d and d["rule"]) == rule, (name, d)


def test_a_non_finite_loss_seen_by_the_trainer_stops_whatever_the_log_says():
    assert R.stop_decision(OK_TRAIN, nonfinite_step=37) == {"rule": "i", "step": 37, "why": "a non-finite training loss"}


# ---- the worker, on a real Trainer ----------------------------------------------------------------------------------------------------------------------------------------------------
NAMES = ("resume", "one_long_row", "smoke_worst_case", "nan_hidden_from_the_log", "eval_rises", "clean_only_rises", "train_loss_high")


@pytest.fixture(scope="module")
def probe(tmp_path_factory):
    ps = {n: subprocess.Popen([sys.executable, os.path.join(REPO, "tests", "_v21_train_probe.py"), n, str(tmp_path_factory.mktemp(n))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") for n in NAMES}
    out = {}
    for n, p in ps.items():
        s = p.communicate(timeout=600)[0]
        line = [x for x in s.splitlines() if x.startswith("PROBE_RESULT ")]
        assert p.returncode == 0 and line, (n, s[-1500:])
        out[n] = json.loads(line[-1][len("PROBE_RESULT "):]) | {"stdout": s}
    return out


def test_a_second_session_resumes_with_the_optimizer_and_finishes(probe):
    r = probe["resume"]
    assert r["resumed_at"] == 5 and r["steps_done"] == 3 and r["end"] == 8 and r["optimizer"]
    assert not any(f.startswith((R.FINAL, R.MARKER)) for f in r["first"]) and R.LATEST + "/optimizer.pt" in r["first"]
    assert r["eval_steps"] == r["clean_steps"] == [2, 4, 6, 8], "the evals of session 1 are in the history the rules read"
    assert "SESSION LIMIT at step 5 of 8" in r["stdout"] and "NOT FINISHED: step 5 of 8" in r["stdout"] and "FINISHED: the final adapter" in r["stdout"]
    m = r["manifest"]
    assert m["kind"] == "FINAL" and m["global_steps"] == m["max_steps"] == 8 and {k: v for k, v in m["recipe"].items() if k not in ("save_every", "eval_every", "eval_rows")} == {k: v for k, v in R.RECIPE.items() if k not in ("save_every", "eval_every", "eval_rows")} and re.fullmatch("[0-9a-f]{64}", m["weights_sha256"]) and [s for s, _v in m["evals"]["clean121_loss"]] == [2, 4, 6, 8]


def test_the_epoch_1_adapter_is_mirrored_once_at_the_epoch_end_only(probe):
    r = probe["resume"]
    assert [m for d, m in r["log"] if d == R.EPOCH1] == ["epoch 1, step 4: never read on DEV"], "not at the stop of session 1 (epoch 1.25) nor at the end"
    assert [f for f in r["files"] if f.startswith(R.EPOCH1)] == [R.EPOCH1 + "/adapter_config.json", R.EPOCH1 + "/adapter_model.safetensors"]


def test_a_row_over_the_limit_is_dropped_and_counted_never_cut(probe):
    r = probe["one_long_row"]
    assert r["rows"] == 63 and r["max"] < 100 and r["manifest"]["dropped"]["too_long"] == 1 and r["manifest"]["train_rows"] == 63
    assert "63 kept of 64 | dropped: 1 longer than 500 tokens" in r["stdout"]


def test_the_smoke_trains_two_worst_case_rows(probe):
    r = probe["smoke_worst_case"]
    assert r["rows"] == 64 and r["max"] == 400 and r["n_max"] == 2 and "smoke_x/" in r["stdout"]


@pytest.mark.parametrize("name,rule,step", [("nan_hidden_from_the_log", "i", 3), ("eval_rises", "ii", 8), ("train_loss_high", "iii", 2)])
def test_each_rule_stops_the_real_trainer_leaves_a_marker_and_a_checkpoint_and_no_rerun(probe, name, rule, step):
    r = probe[name]
    assert r["stop"]["rule"] == rule and r["step"] == step and r["marker"]["rule"] == rule and r["marker"]["log_tail"]
    assert R.STOPPED + "/adapter_model.safetensors" in r["files"] and R.STOPPED + "/optimizer.pt" in r["files"]
    assert not any(f.startswith(R.FINAL) for f in r["files"]), "nothing is published as final"
    assert "a stop rule fired in an earlier session" in r["refused"]
    if rule == "ii":
        assert [m for d, m in r["log"] if d == R.LATEST][-1] == "step 4", "the last healthy checkpoint is not overwritten by the stopped one"


def test_the_clean_slice_alone_never_stops_the_run(probe):
    r = probe["clean_only_rises"]
    assert r["stop"] is None and r["step"] == 8 and r["refused"] is None and "REPORTED only" in r["stdout"]


# ---- the driver -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
class Api:
    def __init__(self, files=(), private=True, fail=False):
        self.f, self.private, self.fail, self.wrote = list(files), private, fail, []

    def create_repo(self, repo, private, exist_ok):
        assert private and exist_ok

    def repo_info(self, repo_id):
        return types.SimpleNamespace(private=self.private)

    def list_repo_files(self, repo_id):
        if self.fail:
            raise ConnectionError("down")
        return self.f


def full_hub(**kw):
    return R.Hub("full", "", api=Api(**kw))


def test_the_hub_writes_two_private_repos_and_five_paths_only():
    assert R.ADAPTER_REPO.endswith("adapter-v21") and R.SMOKE_REPO.endswith("adapter-v21-smoke")
    assert full_hub().open().repo == R.ADAPTER_REPO and R.Hub("smoke", "smoke_1/", api=Api()).repo == R.SMOKE_REPO
    with pytest.raises(AssertionError, match="not private"):
        full_hub(private=False).open()
    for mode, root in (("full", "smoke_1/"), ("smoke", ""), ("topup", "")):
        with pytest.raises(AssertionError, match="refused"):
            R.Hub(mode, root, api=Api())
    for p in ("adapter_v20", "", "checkpoints_v21", "README.md"):
        with pytest.raises(AssertionError, match="may not write"):
            full_hub().dest(p)
    assert R.Hub("smoke", "smoke_1/", api=Api(files=["adapter_v21/x", "smoke_1/adapter_v21/y"])).files() == ["adapter_v21/y"]


def test_a_hub_fault_is_an_error_never_a_first_session(tmp_path):
    assert R.find_resume(full_hub(), {}, str(tmp_path / "r")) is None, "positive control: an empty repo is a first session"
    with pytest.raises(ConnectionError):
        R.find_resume(full_hub(fail=True), {}, str(tmp_path / "r"))
    with pytest.raises(SystemExit, match="FINISHED"):
        R.find_resume(full_hub(files=[R.FINAL + "/adapter_model.safetensors"]), {}, str(tmp_path / "r"))


def test_a_checkpoint_of_another_dataset_or_recipe_or_an_incomplete_one_is_refused(tmp_path):
    cfg = R.config("full", "p", "d", "a" * 64, "", "w", 0)
    card = R.run_card(cfg)
    src = tmp_path / "ck" / "checkpoints_v21" / "latest"
    src.mkdir(parents=True)
    for n in ("adapter_model.safetensors", "optimizer.pt", "scheduler.pt"):
        (src / n).write_text("x")
    (src / "trainer_state.json").write_text('{"global_step": 700}')
    (src / "run_card.json").write_text(json.dumps(card))
    h = R.Hub("full", "", api=Api(files=[R.LATEST + "/optimizer.pt"]), download=lambda **kw: str(tmp_path / "ck"))
    go = lambda c: R.find_resume(h, c, str(tmp_path / "into"))
    assert R.step_of(go(card)) == 700, "positive control"
    for other in (R.run_card(dict(cfg, dataset_sha256="b" * 64)), R.run_card(dict(cfg, lr=5e-5))):
        with pytest.raises(SystemExit, match="another dataset or recipe"):
            go(other)
    (src / "optimizer.pt").unlink()
    with pytest.raises(SystemExit, match="lacks optimizer.pt"):
        go(card)


def _dataset(tmp_path):
    d = tmp_path / "datasets" / "qwen17_v21"
    d.mkdir(parents=True)
    for n in ("train.jsonl", "valid.jsonl"):
        (d / n).write_text(json.dumps({"id": n, "messages": []}) + "\n", encoding="utf-8")
    (tmp_path / "eval" / "dev_v21_full").mkdir(parents=True)
    (tmp_path / "eval" / "dev_v21_full" / "FROZEN.json").write_text("{}")
    return R.dataset_sha256(str(d))


def test_the_full_run_refuses_without_the_frozen_hash_or_with_a_gate_that_is_not_0(tmp_path):
    sha = _dataset(tmp_path)
    ran = []
    gate = lambda rc: (lambda a, cwd: ran.append(a) or types.SimpleNamespace(returncode=rc))
    assert R.check_full_dataset(str(tmp_path), sha, run=gate(0)).endswith("qwen17_v21"), "positive control"
    assert ran[0][3:] == ["scripts/qwen17/training_gate.py", "--data", "datasets/qwen17_v21"]
    for rc in (1, 2):
        with pytest.raises(SystemExit, match="exited %d" % rc):
            R.check_full_dataset(str(tmp_path), sha, run=gate(rc))
    with pytest.raises(SystemExit, match="NOT READY"):
        R.check_full_dataset(str(tmp_path), "", run=gate(0))
    with pytest.raises(SystemExit, match="hash"):
        R.check_full_dataset(str(tmp_path), "0" * 64, run=gate(0))
    (tmp_path / "eval" / "dev_v21_full" / "FROZEN.json").rename(tmp_path / "away.json")
    with pytest.raises(SystemExit, match="DEV set is not frozen"):
        R.check_full_dataset(str(tmp_path), sha, run=gate(0))
    (tmp_path / "away.json").rename(tmp_path / "eval" / "dev_v21_full" / "FROZEN.json")
    (tmp_path / "datasets" / "qwen17_v21" / "train.jsonl").write_text(json.dumps({"participant_hash": "h" * 64}) + "\n", encoding="utf-8")
    with pytest.raises(Exception, match="(?i)pii|deletion|participant"):
        R.check_full_dataset(str(tmp_path), R.dataset_sha256(str(tmp_path / "datasets" / "qwen17_v21")), run=gate(0))


def test_two_gpus_or_nothing():
    two = "Tesla T4, 15360, 7.5\nTesla T4, 15360, 7.5\n"
    assert [g[0] for g in R.gpus(two)] == ["Tesla T4"] * 2 and R.gpus(two)[0][2] == 7
    for bad in ("Tesla T4, 15360, 7.5\n", ""):
        with pytest.raises(SystemExit, match="T4 x2"):
            R.gpus(bad or "\n")


def test_the_slices_are_pinned_and_real(monkeypatch, tmp_path):
    c = R.clean_rows()
    assert len(c) == 121 and R._ids_sha([r["id"] for r in c]) == "4c0038cd06ca6a9b792bfb47a3d8904c0a1f90cc150e16204dd7a8c64d688ac4", "the slice of the 0.0695 figure (kaggle/RUN_TRAIN_V20_2026_12_22.md)"
    d = R.smoke_data(str(tmp_path / "s"))
    assert [sum(1 for _ in open(os.path.join(d, f), encoding="utf-8")) for f in ("train.jsonl", "valid.jsonl", "clean121.jsonl")] == [64, 8, 4]
    s = json.load(open(R.SLICES, encoding="utf-8"))
    s["clean"]["ids"][0] = "q17_00001"
    p = tmp_path / "x.json"
    p.write_text(json.dumps(s))
    monkeypatch.setattr(R, "SLICES", str(p))
    with pytest.raises(AssertionError, match="clean changed"):
        R.slices()


def test_importing_the_driver_does_nothing_and_main_needs_g0(monkeypatch, tmp_path):
    import v21_g0
    monkeypatch.setattr(v21_g0, "SIGNOFF", str(tmp_path / "absent.json"))
    with pytest.raises(SystemExit):
        R.main("smoke", REPO, "p")
    r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,%r);import v21_train_run;print(sorted(m for m in sys.modules if m in ('torch','transformers','huggingface_hub')))" % os.path.join(REPO, "scripts", "qwen17")], capture_output=True, text=True)
    assert r.stdout.strip() == "[]", (r.stdout, r.stderr)


# ---- the cell ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _git(*a):
    return subprocess.run(["git"] + list(a), cwd=REPO, env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, capture_output=True)


def test_the_page_is_generated_and_the_cell_is_one_pure_python_cell():
    s = open(M.OUT, encoding="utf-8").read()
    assert s == M.page() and s.count("```python") == 1
    assert ('MODE = "full"' in M.cell()) == bool(M.pin()["dataset_sha256"]) and 'MODE = "smoke"' in M.cell({"pin": "a" * 40, "dataset_sha256": ""})
    p = M.pin()
    assert re.fullmatch("[0-9a-f]{40}", p["pin"]) and ("**FULL: NOT READY" in s) == (not p["dataset_sha256"])
    ready = M.page({"pin": "a" * 40, "dataset_sha256": "b" * 64})
    assert "**FULL: READY" in ready and 'DATASET_SHA256 = "%s"' % ("b" * 64) in ready


def test_the_pinned_commit_holds_the_files_this_suite_tested():
    """Fails when a file the cell runs changes: pin the cell again (make_v21_train_cell.py --pin COMMIT)."""
    p = M.pin()
    for f in PINNED:
        r = _git("show", p["pin"] + ":" + f)
        assert r.returncode == 0, (f, r.stderr[-200:])
        assert r.stdout.replace(b"\r\n", b"\n") == open(os.path.join(REPO, f), "rb").read().replace(b"\r\n", b"\n"), "%s changed since the pinned commit: pin the cell again" % f
    assert M.dataset_sha_at(p["pin"]) == p["dataset_sha256"]


def test_the_two_run_pages_carry_the_frozen_dataset():
    """the training cell checks train + valid together, the classifier checks train.jsonl alone: each pin is the one its own run compares."""
    fz = json.load(open(os.path.join(REPO, "datasets", "qwen17_v21", "FROZEN.json"), encoding="utf-8"))
    st = json.load(open(os.path.join(REPO, "scripts", "qwen17", "v21_stage2_pin.json"), encoding="utf-8"))
    assert M.pin()["dataset_sha256"] == st["dataset_sha256"] == fz["dataset_sha256"] == R.dataset_sha256(os.path.join(REPO, "datasets", "qwen17_v21"))
    assert st["train_jsonl_sha256"] == fz["train_sha256"] != fz["dataset_sha256"]
