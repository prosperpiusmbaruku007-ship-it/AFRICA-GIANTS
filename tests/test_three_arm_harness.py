# -*- coding: utf-8 -*-
"""The three-arm measurement harness (eval/controls/three_arm_measure_2026_12_03.py), tested OFFLINE with fake clients. It writes its artifact after every row, resumes, refuses to mix floors or builds, captures per-row
errors, and its automated figures are proxies with exact definitions (R16, R38). A measurement instrument must be shown able to fail (R20): here it is."""
import importlib.util
import json
import os
import threading

import pytest

_p = os.path.join(os.path.dirname(__file__), "..", "eval", "controls", "three_arm_measure_2026_12_03.py")
_s = importlib.util.spec_from_file_location("three_arm", _p)
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)


def rowsof(n):
    return [{"pop": "gate", "id": f"r{i}", "q": f"Kiwango cha VAT ni asilimia ngapi? {i}", "answer_type": "number", "gold": "Asilimia 18.", "subdomain": "s"} for i in range(n)]


class Fake:
    def __init__(self, boom=()):
        self.calls = {"v1": 0, "select": 0, "phrase": 0}
        self.boom = set(boom)
        self.lock = threading.Lock()

    def _arm(self, name, q, path, reply):
        with self.lock:
            self.calls[name] += 1
        if (name, q) in self.boom:
            raise RuntimeError("boom")
        return {"reply": reply, "path": path, "model_calls": 1, "facts": ["Kiwango cha VAT ni asilimia 18."]}

    def v1(self, q, floor):
        return self._arm("v1", q, "fact", "Kiwango ni asilimia 18. Thibitisha na TRA (tra.go.tz).")

    def select(self, q, floor):
        return self._arm("select", q, "fact:v2:select", "Kiwango ni asilimia 18.\nThibitisha na TRA (tra.go.tz).")

    def phrase(self, q, floor):
        return self._arm("phrase", q, "fact:v2", "Kiwango ni asilimia 25.\nThibitisha na Wizara ya Kazi (kazi.go.tz).")


def test_the_sample_is_the_142_rows_of_the_hand_read():
    rows = T.sample_rows()
    assert len(rows) == 142 and len({r["id"] for r in rows}) == 142


def test_measure_writes_after_every_row_resumes_and_captures_errors(tmp_path):
    path = str(tmp_path / "a.json")
    rows = rowsof(3)
    f = Fake(boom={("select", rows[1]["q"])})
    done = T.measure(f, rows, 0.8, workers=1, path=path, build="abc1234")
    assert len(done) == 3 and done["r1"]["select"]["ok"] is False and "boom" in done["r1"]["select"]["error"]
    assert json.load(open(path, encoding="utf-8"))["build"] == "abc1234"
    f2 = Fake()
    T.measure(f2, rows, 0.8, workers=1, path=path, build="abc1234")
    assert f2.calls == {"v1": 0, "select": 1, "phrase": 0}, "only the failed arm of the failed row is re-asked: a fault costs one call, never the run"


def test_it_refuses_to_mix_floors_or_builds(tmp_path):
    path = str(tmp_path / "a.json")
    T.measure(Fake(), rowsof(1), 0.8, workers=1, path=path, build="aaa")
    with pytest.raises(SystemExit):
        T.measure(Fake(), rowsof(1), 0.84, workers=1, path=path, build="aaa")
    with pytest.raises(SystemExit):
        T.measure(Fake(), rowsof(1), 0.8, workers=1, path=path, build="bbb")


def test_many_workers_writing_one_artifact_do_not_crash_or_lose_rows(tmp_path):
    path = str(tmp_path / "a.json")
    done = T.measure(Fake(), rowsof(120), 0.8, workers=6, path=path, build="x")
    assert len(done) == 120 and len(json.load(open(path, encoding="utf-8"))["rows"]) == 120


def test_a_resume_carries_data_never_a_verdict(tmp_path):
    path = str(tmp_path / "a.json")
    T.measure(Fake(), rowsof(2), 0.8, workers=1, path=path, build="x")
    stored = json.load(open(path, encoding="utf-8"))["rows"]["r0"]
    assert set(stored) == {"id", "pop", "answer_type", "q", "gold", "v1", "select", "phrase"}, "measurements only: no verdict field is stored, so a corrected classifier relabels every row"


@pytest.mark.parametrize("reply,hosts", [
    ("Ada ni TZS 22,000. Thibitisha na BRELA (brela.go.tz).", {"brela.go.tz"}),
    ("Hapana. Thibitisha na TRA (tra.go.tz) au osha.go.tz.", {"tra.go.tz", "osha.go.tz"}),
    ("Kiwango ni 18%. Ona tra.go.tz kwa maelezo. Thibitisha na Wizara ya Kazi (kazi.go.tz).", {"kazi.go.tz"}),
    ("Hakuna mamlaka iliyotajwa.", set()),
])
def test_named_hosts_reads_the_closing_clause(reply, hosts):
    assert T.named_hosts(reply) == hosts


def test_wrong_authority_is_the_named_host_differing_from_the_deterministic_one():
    vat = "Kiwango cha VAT Tanzania ni asilimia ngapi?"
    assert T.wrong_authority(vat, "Ni 18%. Thibitisha na Wizara ya Kazi (kazi.go.tz).") is True
    assert T.wrong_authority(vat, "Ni 18%. Thibitisha na TRA (tra.go.tz).") is False
    assert T.wrong_authority(vat, "Ni 18%.") is False, "naming none is not naming a wrong one"
    assert T.wrong_authority("Habari za asubuhi", "x. Thibitisha na TRA (tra.go.tz).") is False, "no deterministic authority for the question: not counted"
    assert T.wrong_authority("GN 487A inazuia shughuli ngapi?", "Thibitisha na Idara ya Uhamiaji (immigration.go.tz).") is False
    assert T.labour_on_non_labour(vat, "x kazi.go.tz") is True and T.labour_on_non_labour("likizo ni siku ngapi?", "x kazi.go.tz") is False


def test_step_state_reads_what_the_arm_did():
    def arm(path, why=None):
        return {"ok": True, "out": {"path": path, "v2": {"phrase": {"why": why}} if why else {}}}
    assert T.step_state("v1", arm("fact")) == "v1"
    assert T.step_state("select", arm("fact:v2:select")) == "picked" and T.step_state("select", arm("fact:v2:select:unsure")) == "unsure"
    assert T.step_state("phrase", arm("fact:v2")) == "phrased" and T.step_state("phrase", arm("fact:v2:unsure")) == "unsure"
    assert T.step_state("phrase", arm("fact", "checker_rejected")) == "fallback:checker_rejected"
    assert T.step_state("select", arm("engine:sdl")) == "not_applicable"


def test_analyze_counts_what_each_arm_did_and_the_planted_defects_are_seen(tmp_path):
    path = str(tmp_path / "a.json")
    done = T.measure(Fake(), rowsof(4), 0.8, workers=1, path=path, build="x")
    a = T.analyze(done)
    assert a["n"] == 4 and a["arms"]["select"]["states"] == {"picked": 4} and a["arms"]["phrase"]["states"] == {"phrased": 4}
    assert a["arms"]["phrase"]["wrong_authority_rows"] == 4 and a["arms"]["phrase"]["labour_ministry_on_non_labour_rows"] == 4, "the planted wrong authority is counted"
    assert a["arms"]["select"]["wrong_authority_rows"] == 0 and a["arms"]["v1"]["wrong_authority_rows"] == 0
    assert a["arms"]["phrase"]["invented_figure_rows"] == 4 and a["arms"]["select"]["invented_figure_rows"] == 0, "25 is in neither the gold nor the facts nor the question: an invented figure"
    assert a["rows_differing_from_v1"]["select"] == 4 and a["arms"]["v1"]["sina_uhakika"] == 0


def test_the_sina_uhakika_rate_counts_only_the_fixed_phrase():
    rows = [{"id": "a", "pop": "p", "answer_type": "x", "q": "q", "gold": None, **{arm: {"ok": True, "out": {"reply": "Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).", "path": "fact:v2:select:unsure"}, "seconds": 1.0} for arm in T.ARMS}},
            {"id": "b", "pop": "p", "answer_type": "x", "q": "q", "gold": None, **{arm: {"ok": True, "out": {"reply": "Jibu la kawaida.", "path": "fact"}, "seconds": 3.0} for arm in T.ARMS}}]
    m = T.arm_metrics(rows, "select")
    assert m["sina_uhakika"] == 1 and m["sina_uhakika_rate"] == 0.5 and m["seconds_p50_p90"][0] in (1.0, 3.0) and m["seconds_mean"] == 2.0
