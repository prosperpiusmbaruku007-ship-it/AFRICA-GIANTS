# -*- coding: utf-8 -*-
"""The sealed-judge rerun, on the open fixtures only: the decision file comes from the notebook's own decision cell with a failed sealed judge."""
import copy
import io
import json
import os
import shutil
import sys
import types

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (os.path.join(REPO, "tests"), REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import eval_sealed_v21 as SV  # noqa: E402
import make_v21_notebook as NB  # noqa: E402
import report_upload as RU  # noqa: E402
import stage2_v21_report as R  # noqa: E402
import v21_g0  # noqa: E402
import v21_judge400 as J  # noqa: E402
import v21_sealed_rejudge as S  # noqa: E402
import test_v21_stage2 as T  # noqa: E402
from test_v21_stage2 import no_network, settled  # noqa: E402,F401  (fixtures)

RUN_JUDGE, LOAD = SV.run_judge, SV.load_answers
ANS = SV.load_answers_smoke(T.FX_A)
IDS = [r["id"] for r in ANS if r["block"] == "ANSWER"]


class Judge:
    """the pinned judge's interface. `wrong`: ids it marks wrong; `down`: every call is an API error."""
    def __init__(self, wrong=(), down=False):
        self.q, self.calls = {r["question_sw"]: r for r in ANS}, 0
        self.wrong, self.down = wrong, down

    def clean_for_judge(self, s):
        return s

    def judge_majority(self, q, gold, reply, api_key=None, **k):
        self.calls += 1
        assert gold == self.q[q]["gold_sw"]
        return {"verdict": "wrong" if self.q[q]["id"] in self.wrong else "correct", "votes": {}, "tie": False, "n": 5, "err_count": 5 if self.down else 0}


def _failed(rows, recs, key):
    return RUN_JUDGE(rows, recs, key, judge=Judge(wrong=IDS, down=True), log=lambda *a: None)


@pytest.fixture
def run(tmp_path, monkeypatch, settled):      # noqa: F811
    """(decision file, stored replies) of a stage 2 whose sealed judge API was down."""
    _, w, _ = T._decision_cell(tmp_path, monkeypatch, sealed_judge=_failed)
    monkeypatch.setattr(SV, "run_judge", RUN_JUDGE)
    recs = {}
    for h in "ab":
        recs.update(json.loads((tmp_path / "priv" / ("sealed_v21_replies_part_%s_vllm_awq.json" % h)).read_text(encoding="utf-8"))["rows"])
    p = w / "stage2_v21_decision_vllm_awq.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["inputs"]["sealed"]["N1"]["judge_status"] == "api_errors"
    return types.SimpleNamespace(d=d, p=str(p), recs=recs)


def rule(res, i):
    return next(r for r in res["rules"] if r["id"] == i)


def test_it_repeats_the_judge_and_changes_n1_only(run):
    doc = S.rejudge(ANS, run.recs, run.d, "k", judge=Judge(wrong=IDS[:1]))
    assert (doc["correct"], doc["queued"], doc["answer_items"], doc["graded"]) == (5, 1, 6, 6) and doc["per_id"][IDS[0]] == "W"
    assert not rule(run.d["result"], "J:sealed")["ok"]                                                      # POSITIVE CONTROL: the failed run failed the rule
    new = S.apply(run.d, doc["per_id"])
    assert rule(new["result"], "J:sealed")["ok"] and rule(new["result"], "N1")["value"] == round(5 / 6, 4)
    a, b = copy.deepcopy(run.d["inputs"]), copy.deepcopy(new["inputs"])
    assert a["sealed"].pop("N1") != b["sealed"].pop("N1")
    for x in (a, b):
        (x["coverage"] or {}).pop("J:sealed", None), ((x["limbs"] or {}).get("coverage") or {}).pop("J:sealed", None)
    assert a == b
    same = [r for r in run.d["result"]["rules"] if r["id"] not in ("J:sealed", "N1")]
    assert same == [r for r in new["result"]["rules"] if r["id"] not in ("J:sealed", "N1")]


def test_the_result_is_what_stage_2_would_have_given(run, tmp_path, monkeypatch, capsys):
    """the same letters through the notebook's own cell give the same inputs and the same decision."""
    letters = S.rejudge(ANS, run.recs, run.d, "k", judge=Judge(wrong=IDS[:2]))["per_id"]
    _, w, _ = T._decision_cell(tmp_path / "again", monkeypatch, sealed_judge=lambda a, b, k: RUN_JUDGE(a, b, k, judge=Judge(wrong=IDS[:2]), log=lambda *x: None))
    want, got = json.loads((w / "stage2_v21_decision_vllm_awq.json").read_text(encoding="utf-8")), json.loads(json.dumps(S.apply(run.d, letters)))
    assert got["inputs"]["sealed"] == want["inputs"]["sealed"] and got["inputs"]["coverage"] == want["inputs"]["coverage"]
    assert got["result"] == want["result"]


@pytest.mark.parametrize("status,word", [("ok", "answered"), ("not run", "no sealed judge API failure"), (None, "no sealed judge API failure")])
def test_it_refuses_unless_the_api_failure_is_recorded(run, status, word):
    d, j = copy.deepcopy(run.d), Judge()
    d["inputs"]["sealed"]["N1"]["judge_status"] = status
    with pytest.raises(SystemExit, match=word):
        S.rejudge(ANS, run.recs, d, "k", judge=j)
    with pytest.raises(SystemExit, match=word):
        S.apply(d, {})
    assert j.calls == 0


def test_it_refuses_replies_of_another_run_and_a_second_api_failure(run):
    j = Judge()
    with pytest.raises(SystemExit, match="cover the sealed rows"):
        S.rejudge(ANS, {k: v for k, v in run.recs.items() if k != IDS[0]}, run.d, "k", judge=j)
    abst = next(r["id"] for r in ANS if r["block"] == "ABSTAIN")
    with pytest.raises(SystemExit, match="not the replies that run scored"):
        S.rejudge(ANS, dict(run.recs, **{abst: {"reply": "Ndiyo, ni asilimia 10."}}), run.d, "k", judge=j)
    d = copy.deepcopy(run.d)
    d["inputs"]["sealed"]["sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="another sealed file"):
        S.rejudge(ANS, run.recs, d, "k", judge=j)
    assert j.calls == 0
    with pytest.raises(SystemExit, match="failed again"):
        S.rejudge(ANS, run.recs, run.d, "k", judge=Judge(down=True))


def test_it_works_with_the_gate_judge_rerun_and_with_settle(run, monkeypatch):
    """both judges failed: the sealed result is applied first, then v21_judge400.py rerun takes that file."""
    import test_v21_smoke_findings as F
    d = copy.deepcopy(run.d)
    d["inputs"]["new"]["judge"] = {"status": "JUDGE_FAILED"}
    new = S.apply(d, dict.fromkeys(IDS, "C"))
    rows = dict(F._json(F.SHARD_A)["rows"], **F._json(F.SHARD_B)["rows"])
    _, both = J.rerun(rows, new, "k", judge=F.FakeJudge(lambda q: "correct"))
    assert rule(both["result"], "J:sealed")["ok"] and rule(both["result"], "Q:judge400")["value"] is not None
    with pytest.raises(SystemExit):
        J.rerun(rows, both, "k", judge=F.FakeJudge(lambda q: "correct"))
    with pytest.raises(SystemExit):
        S.apply(both, dict.fromkeys(IDS, "C"))
    assert R.settle(both, None)["decision"] == both["result"]["decision"]


def test_the_count_of_judged_rows_is_brought_up_to_date(run):
    """a stored "0 of 6 judged" would keep J:sealed failed whatever the new verdicts say."""
    d = copy.deepcopy(run.d)
    d["inputs"]["coverage"]["J:sealed"] = {"generated": 0, "expected": 6}
    r = rule(S.apply(d, dict.fromkeys(IDS, "C"))["result"], "J:sealed")
    assert r["ok"] and r["coverage"] == "6 of 6"
    assert not rule(S.apply(d, dict.fromkeys(IDS[:5], "C"))["result"], "J:sealed")["ok"]                    # 5 of 6 is still partial


def test_the_relay_is_checked_before_it_is_stored(run, tmp_path, capsys):
    doc = S.rejudge(ANS, run.recs, run.d, "k", judge=Judge())
    r, out = tmp_path / "relay.txt", str(tmp_path / "new.json")
    r.write_text("RELAY | RESULT " + json.dumps(doc) + "\n", encoding="utf-8")
    assert S.record(str(r), run.p, out) == 0 and rule(json.load(io.open(out, encoding="utf-8"))["result"], "J:sealed")["ok"]
    os.remove(out)
    for bad in (dict(doc, run_inputs_sha256="0" * 64), dict(doc, correct=1), dict(doc, decision="GO"), dict(doc, graded=5), dict(doc, status="api_errors")):
        r.write_text(json.dumps(bad), encoding="utf-8")
        assert S.record(str(r), run.p, out) == 1 and not os.path.exists(out)


# ------------------------------------------------------------------------------------------------------------------------------ the Kaggle entry
class Hub:
    """the two repos as dicts: path -> local file."""
    def __init__(self, sealed, reports, private=True):
        self.f = {"dataset": sealed, "model": reports}
        self.private, self.up, self.read, self.rev = private, {}, [], []

    def repo_info(self, repo_id, repo_type=None):
        return types.SimpleNamespace(private=self.private)

    def list_repo_files(self, repo_id, repo_type="model"):
        assert repo_id == (RU.SMOKE_REPO if repo_type == "model" else "prospAprospA007/africa-giants-sealed-v21")
        return list(self.f[repo_type])

    def download(self, repo_id, name, revision=None, repo_type=None, token=None, local_dir=None):
        assert local_dir.startswith("/tmp/") and token == "t"
        self.read.append(name)
        self.rev.append((name, revision))
        return self.f[repo_type][name]

    def upload_file(self, path_or_fileobj, path_in_repo, repo_id, repo_type, commit_message):
        assert repo_type == "dataset" and repo_id.endswith("sealed-v21")
        self.up[path_in_repo] = path_or_fileobj.decode("utf-8")


@pytest.fixture
def kaggle(run, tmp_path, monkeypatch):
    """main() with a pinned clone. Returns call(hub changes) and the hub."""
    clone = str(tmp_path / "pinned")
    os.makedirs(os.path.join(clone, "scripts", "qwen17"))
    os.symlink(os.path.join(REPO, "kaggle"), os.path.join(clone, "kaggle"))
    shutil.copy(os.path.join(REPO, "scripts", "locked_facts.json"), os.path.join(clone, "scripts"))
    pin = dict(json.load(io.open(os.path.join(REPO, "scripts", "qwen17", "v21_stage2_pin.json"), encoding="utf-8")), sealed_answers_sha256="a" * 64)
    pinp = os.path.join(clone, "scripts", "qwen17", "v21_stage2_pin.json")
    io.open(pinp, "w").write(json.dumps(pin))
    rep = tmp_path / "replies.json"
    rep.write_text(json.dumps({"rows": run.recs}, ensure_ascii=False), encoding="utf-8")
    hub = Hub({"frozen/answers_v21.jsonl": T.FX_A, "results/qwen17_v21_vllm_awq/replies.json": str(rep)}, {"reports/qwen17_v21_vllm_awq/20270101T000000Z/stage2_v21_decision_vllm_awq.json": run.p})
    monkeypatch.setenv("KAGGLE_KERNEL_RUN_TYPE", "Batch")
    monkeypatch.setattr(SV, "apply_public_exemption", lambda root, rows, **k: None)
    monkeypatch.setattr(sys, "path", list(sys.path))
    secrets = {"AFRICA_GIANTS": "t", "OPENROUTER_API_KEY": "k"}
    return types.SimpleNamespace(hub=hub, pin=pin, pinp=pinp, secrets=secrets, call=lambda j=None: S.main(clone, api=hub, download=hub.download, secrets=secrets.get, judge=j or Judge(wrong=IDS[:1])))


def test_main_prints_ids_letters_and_counts_only(kaggle, capsys):
    capsys.readouterr()
    kaggle.call()
    out = capsys.readouterr().out
    assert "RELAY | sealed judge ok: 5 correct, 1 queued, of 6" in out
    stored = kaggle.hub.up[S.RESULT]
    assert json.loads(out[out.index("RELAY | RESULT ") + 15:].splitlines()[0]) == json.loads(stored)
    recs = json.load(open(kaggle.hub.f["dataset"]["results/qwen17_v21_vllm_awq/replies.json"], encoding="utf-8"))["rows"]
    for r in ANS:
        for t in (r["question_sw"], r["gold_sw"], recs[r["id"]]["reply"]):
            assert t not in out + stored
    assert S.RUN == NB.LABEL + "_vllm_awq"                                                                  # the label the notebook uploads under


def test_a_sealed_text_in_the_result_is_not_printed(kaggle, monkeypatch, capsys):
    real = S.rejudge
    monkeypatch.setattr(S, "rejudge", lambda *a, **k: dict(real(*a, **k), leak=ANS[0]["question_sw"]))
    capsys.readouterr()
    with pytest.raises(SystemExit) as e:
        kaggle.call()
    assert "NOT PRINTED" in str(e.value) and ANS[0]["question_sw"] not in capsys.readouterr().out + str(e.value)


def _no_kaggle(k, mp):
    mp.delenv("KAGGLE_KERNEL_RUN_TYPE")


def _unsigned(k, mp):
    def no():
        raise SystemExit("G0 is not signed")
    mp.setattr(v21_g0, "require_g0", no)


def _unpinned(k, mp):
    io.open(k.pinp, "w").write(json.dumps(dict(k.pin, sealed_answers_sha256="")))


def _answered(k, mp):
    p = list(k.hub.f["model"].values())[0]
    d = json.load(io.open(p, encoding="utf-8"))
    d["inputs"]["sealed"]["N1"]["judge_status"] = "ok"
    io.open(p, "w", encoding="utf-8").write(json.dumps(d))


CASES = [(_no_kaggle, "on Kaggle only"), (_unsigned, "G0"), (_unpinned, "NOT READY"), (_answered, "answered in that run"), (lambda k, mp: k.secrets.pop("OPENROUTER_API_KEY"), "attach the secrets"),
         (lambda k, mp: setattr(k.hub, "private", False), "not private"), (lambda k, mp: k.hub.f["dataset"].update({S.RESULT: "x"}), "already repeated"), (lambda k, mp: k.hub.f["dataset"].pop("results/qwen17_v21_vllm_awq/replies.json"), "not in the private repo"),
         (lambda k, mp: k.hub.f["model"].clear(), "0 stage-2 decision files"), (lambda k, mp: k.hub.f["model"].update({"reports/qwen17_v21_vllm_awq/20270102T000000Z/stage2_v21_decision_vllm_awq.json": "x"}), "2 stage-2 decision files")]


@pytest.mark.parametrize("plant,word", CASES, ids=[w for _, w in CASES])
def test_main_refuses_before_it_opens_a_sealed_file_or_spends(kaggle, monkeypatch, plant, word):
    plant(kaggle, monkeypatch)
    j = Judge()
    with pytest.raises(SystemExit, match=word):
        kaggle.call(j)
    assert j.calls == 0 and not kaggle.hub.up and "frozen/answers_v21.jsonl" not in kaggle.hub.read


def test_a_withheld_decision_file_is_found_in_the_private_repo(kaggle):
    p = kaggle.hub.f["model"].popitem()[1]
    kaggle.hub.f["dataset"]["results/qwen17_v21_vllm_awq/withheld/stage2_v21_decision_vllm_awq.json"] = p
    assert kaggle.call()["status"] == "ok"


def test_a_failed_api_leaves_nothing_so_it_can_be_tried_again(kaggle):
    with pytest.raises(SystemExit, match="failed again"):
        kaggle.call(Judge(down=True))
    assert not kaggle.hub.up and kaggle.call()["status"] == "ok"


def test_the_frozen_file_is_checked_by_its_hash():
    with pytest.raises((AssertionError, SystemExit)):
        LOAD(T.FX_A, "a" * 64)
