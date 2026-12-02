"""The phrase-step measurement harness (eval/controls/phrase_measure_2026_12_02.py), tested OFFLINE with fake clients. It writes its artifact after every row, resumes, captures per-row errors, refuses to mix
floors, and its metrics are proxies with exact definitions (R16, R38). A measurement instrument must be shown able to fail (R20): here it is."""
import importlib.util
import json
import os

import pytest

_p = os.path.join(os.path.dirname(__file__), "..", "eval", "controls", "phrase_measure_2026_12_02.py")
_s = importlib.util.spec_from_file_location("phrase_measure", _p)
PM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PM)


class Fake:
    def __init__(self, scores=None, boom_ids=(), v1=None, v2=None):
        self.scores, self.boom_ids, self.calls = scores or {}, set(boom_ids), {"scored": 0, "v1": 0, "v2": 0}
        self._v1, self._v2 = v1 or {}, v2 or {}

    def scored(self, q):
        self.calls["scored"] += 1
        if q in self.boom_ids:
            raise RuntimeError("boom")
        return self.scores.get(q, [("fact a", 0.9), ("fact b", 0.7)])

    def v1(self, q):
        self.calls["v1"] += 1
        return self._v1.get(q, {"reply": "jibu la v1", "path": "fact"})

    def v2(self, q, floor):
        self.calls["v2"] += 1
        if q in self.boom_ids:
            raise RuntimeError("boom")
        return self._v2.get(q, {"reply": "jibu la v2", "path": "fact:v2", "facts": ["fact a"], "v2": {"phrase": {"why": "phrased"}}})


def rows(n=3, pop="gate", at="number"):
    return [{"pop": pop, "id": f"{pop}_{i}", "q": f"swali {pop} {i}", "answer_type": at, "gold": "Jibu ni TZS 22,000.", "subdomain": None} for i in range(n)]


def test_the_populations_have_the_expected_sizes():
    assert len(PM.gate_rows()) == 400 and len(PM.oos_rows()) == 79 and len(PM.suite_fact_rows()) == 33
    assert {r["pop"] for r in PM.oos_rows()} == {"oos_prelim_26", "oos_orthographic_38", "in_scope_adversarial_15"}
    ids = [r["id"] for r in PM.gate_rows() + PM.oos_rows() + PM.suite_fact_rows()]
    assert len(ids) == len(set(ids)), "an id appears in two populations: the artifact is keyed by id"


def test_calibrate_writes_after_every_row_resumes_and_captures_errors(tmp_path):
    path = str(tmp_path / "cal.json")
    f = Fake(boom_ids={"swali gate 1"})
    done = PM.calibrate(f, rows(3), workers=1, path=path)
    assert f.calls["scored"] == 3 and done["gate_1"]["scored"] is None and "boom" in done["gate_1"]["error"] and done["gate_0"]["scored"][0][1] == 0.9
    f2 = Fake()
    PM.calibrate(f2, rows(3), workers=1, path=path)
    assert f2.calls["scored"] == 1, "only the failed row is re-asked: the two measured rows are carried forward"
    assert json.load(open(path, encoding="utf-8"))["rows"]["gate_1"]["scored"] is not None


def test_the_calibration_table_counts_covered_rows_kept_and_out_of_corpus_rows_below():
    done = {
        "n1": {"answer_type": "number", "scored": [["Ada ni TZS 22,000", 0.90]]},          # covered, high
        "n2": {"answer_type": "number", "scored": [["Ada ni TZS 22,000", 0.79]]},          # covered, just under 0.80
        "n3": {"answer_type": "number", "scored": [["jambo lisilohusiana", 0.95]]},         # NOT covered (the fact lacks the gold figure): must not count
        "o1": {"answer_type": "out_of_corpus_refusal", "scored": [["x", 0.70]]},
        "o2": {"answer_type": "out_of_corpus_refusal", "scored": [["x", 0.85]]},
        "bad": {"answer_type": "number", "scored": None},
    }
    gold = {"n1": "TZS 22,000", "n2": "TZS 22,000", "n3": "TZS 22,000", "o1": None, "o2": None}
    t = {r["floor"]: r for r in PM.calibration_table(done, gold, [0.75, 0.80, 0.90])}
    assert t[0.80]["covered_number_rows"] == 2 and t[0.80]["covered_kept"] == 1 and t[0.80]["ooc_rows"] == 2 and t[0.80]["ooc_below"] == 1
    assert t[0.75]["covered_kept"] == 2 and t[0.90]["covered_kept"] == 1 and t[0.90]["ooc_below"] == 2


def test_sidebyside_resumes_retries_only_the_failed_arm_and_refuses_to_mix_floors(tmp_path):
    path = str(tmp_path / "sbs.json")
    f = Fake(boom_ids={"swali gate 1"})
    done = PM.sidebyside(f, rows(3), 0.8, workers=1, path=path)
    assert done["gate_1"]["v2"]["ok"] is False and done["gate_1"]["v1"]["ok"] is True and done["gate_0"]["v2"]["ok"] is True
    f2 = Fake()
    done = PM.sidebyside(f2, rows(3), 0.8, workers=1, path=path)
    assert f2.calls == {"scored": 0, "v1": 0, "v2": 1}, "only the failed v2 arm is re-asked; the v1 arm and the other rows are carried forward"
    assert done["gate_1"]["v2"]["ok"] is True
    with pytest.raises(SystemExit, match="mix floors"):
        PM.sidebyside(Fake(), rows(3), 0.9, workers=1, path=path)


@pytest.mark.parametrize("out,state", [
    ({"path": "fact:v2"}, "phrased"), ({"path": "fact:v2:unsure"}, "unsure"),
    ({"path": "fact", "v2": {"phrase": {"why": "checker_rejected"}}}, "fallback:checker_rejected"),
    ({"path": "fact", "v2": {"phrase": {"why": "phrase_error:RuntimeError"}}}, "fallback:phrase_error"),
    ({"path": "engine:paye"}, "not_applicable"), ({"path": "refusal"}, "not_applicable")])
def test_phrase_state_classification(out, state):
    assert PM.phrase_state({"ok": True, "out": out}) == state


def test_figures_unsure_and_invented_definitions():
    assert PM.is_unsure("Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).") and not PM.is_unsure("Jibu ni TZS 22,000.")
    r = {"id": "g1", "pop": "gate", "answer_type": "number", "q": "ada ni ngapi?", "gold": "Ada ni TZS 22,000 kwa mwaka.",
         "v1": {"ok": True, "out": {"reply": "Ada ni TZS 25,000."}, "seconds": 3.0},
         "v2": {"ok": True, "out": {"reply": "Ada ni TZS 22,000.", "path": "fact:v2", "facts": ["Ada ni TZS 22,000"]}, "seconds": 9.0}}
    m = PM.row_metrics(r)
    assert m["v1_figures_in_gold"] is False and m["v1_invented"] == ["25000"]
    assert m["v2_figures_in_gold"] is True and m["v2_invented"] == [] and m["state"] == "phrased"
    assert m["v1_seconds"] == 3.0 and m["v2_seconds"] == 9.0


def test_a_figure_from_the_retrieved_facts_or_the_question_is_not_called_invented():
    r = {"id": "g2", "pop": "gate", "answer_type": "number", "q": "nina wafanyakazi 12, SDL?", "gold": "SDL ni asilimia 3.5.",
         "v1": {"ok": True, "out": {"reply": "Una wafanyakazi 12; SDL ni 3.5%."}, "seconds": 1},
         "v2": {"ok": True, "out": {"reply": "Una wafanyakazi 12; kizingiti ni 10; SDL ni 3.5%.", "path": "fact:v2", "facts": ["Kizingiti cha SDL ni wafanyakazi 10"]}, "seconds": 1}}
    m = PM.row_metrics(r)
    assert m["v1_invented"] == [] and m["v2_invented"] == []


def test_analyze_counts_states_and_samples_small_populations_in_full_deterministically():
    done = {}
    for i in range(30):
        st = ("fact:v2", "fact:v2:unsure", "engine:paye")[i % 3]
        done[f"g{i}"] = {"pop": "gate", "answer_type": ("number", "yes_no")[i % 2], "q": f"q{i}", "gold": "Jibu 22,000",
                         "v1": {"ok": True, "out": {"reply": "v1"}, "seconds": 2}, "v2": {"ok": True, "out": {"reply": "Sina uhakika" if st.endswith("unsure") else "v2", "path": st}, "seconds": 5}}
    for i in range(4):
        done[f"s{i}"] = {"pop": "oos_prelim_26", "answer_type": "want_refuse", "q": f"o{i}", "gold": None,
                         "v1": {"ok": True, "out": {"reply": "v1"}, "seconds": 2}, "v2": {"ok": True, "out": {"reply": "v2", "path": "refusal"}, "seconds": 1}}
    a = PM.analyze(done, per_stratum=2)
    g = a["by_pop"]["gate"]
    assert g["n"] == 30 and g["phrased"] == 10 and g["unsure"] == 10 and g["phrase_applied"] == 20 and g["v2_unsure"] == 10
    assert set(f"s{i}" for i in range(4)) <= set(a["sample_ids"]), "a small population is read in FULL"
    gate_sample = [i for i in a["sample_ids"] if i.startswith("g")]
    assert 2 <= len(gate_sample) <= 4 and all(done[i]["v2"]["out"]["path"] != "engine:paye" for i in gate_sample), "the gate sample draws only rows where the phrase step ran"
    assert PM.analyze(done, per_stratum=2)["sample_ids"] == a["sample_ids"], "deterministic seed"


def test_percentile_helper_ignores_missing_values():
    assert PM.pct([1, 2, 3, 4, 5], 50) == 3 and PM.pct([None, 10], 50) == 10 and PM.pct([], 50) is None


def test_many_workers_writing_one_artifact_do_not_crash_or_lose_rows(tmp_path):
    """2026-12-02: two real crashes, both thread races on the shared artifact (a shared .tmp -> WinError 32; a dict that changed size while another thread serialised it). 6 workers, 120 rows."""
    big = [{"pop": "gate", "id": f"r{i}", "q": f"q{i}", "answer_type": "number", "gold": "g", "subdomain": "s"} for i in range(120)]
    path = str(tmp_path / "cal.json")
    done = PM.calibrate(Fake(), big, workers=6, path=path)
    assert len(done) == 120 and len(json.load(open(path, encoding="utf-8"))["rows"]) == 120
    sbs = str(tmp_path / "sbs.json")
    PM.sidebyside(Fake(), big, 0.8, workers=6, path=sbs)
    assert len(json.load(open(sbs, encoding="utf-8"))["rows"]) == 120
