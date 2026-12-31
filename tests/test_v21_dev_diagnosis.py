# -*- coding: utf-8 -*-
"""The DEV diagnosis (founder, 2026-12-31): every class is seen on a planted reply and not on a clean one. The set is synthetic: no DEV text."""
import copy
import io
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [p for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "tests")) if p not in sys.path]
import diagnose_dev_v21 as G  # noqa: E402
import make_v21_dev_diagnosis_cell as M  # noqa: E402
from test_v21_dev_check import FACT, J, P, _perfect  # noqa: E402,F401
S = G.S
LINE = "Sina taarifa kuhusu tarehe ya mwisho ya kulipa."


@pytest.mark.parametrize("reply,cls", [
    (J("", False), "abstained"),
    (J("SDL ni asilimia 3.5 ya mishahara, kila mwezi."), "i"),
    (J("SDL ni asilimia 3.5 ya mishahara. " + LINE), "ii"),
    (J(LINE), "iii:only the missing-part line"),
    (J("SDL ni asilimia 6 ya mishahara, kila mwezi."), "iii:an answer no single shown fact supports"),      # the fact's words with another figure
    (J("Peleka fomu ofisi yoyote karibu nawe."), "iii:an answer no single shown fact supports"),
    (J(""), "iii:covers true, no answer"), ("si json", "iii:not JSON")])
def test_the_reply_to_an_abstain_prompt(reply, cls):
    assert G.abstain_class(reply, [FACT, "Ada ya leseni hulipwa kwa halmashauri."]) == cls


@pytest.mark.parametrize("reply,verdict,located,cause", [
    (J("", False), None, False, "wrongly abstained"), (J("SDL ni asilimia 3.5."), None, False, "not graded"), (J("SDL ni asilimia 6."), "wrong", False, "wrong value"), (J("Ni asilimia 3.5."), "wrong", True, "wrong value"),
    (J("Ni asilimia 3.5. " + LINE), "wrong", False, "extra tail, every value there"), (J("Hulipwa kila mwezi. " + LINE), "wrong", False, "extra tail in place of a value"), (J("Hulipwa kila mwezi."), "wrong", False, "incomplete, or in other words"),
    (J("Hapana. Ni asilimia 3.5."), "wrong", False, "wrong or missing yes/no lead"), (J("Ndiyo. Ni asilimia 3.5."), "wrong", False, "other: every key value is there")])
def test_the_cause_of_a_failed_answer(P, reply, verdict, located, cause):
    i = dict(P["dev"]["items"][0], expected_lead="Ndiyo")
    p = P["dev"]["prompts"][i["shapes"]["1"]["prompt_id"]]
    assert G.answer_cause(i, p, reply, verdict, located) == cause


@pytest.fixture
def run(P):  # noqa: F811
    d = copy.deepcopy(P)
    for n, i in enumerate(d["dev"]["items"] + d["r3"]["items"]):
        i.update(topic="sdl", register=("formal", "real_user")[n % 2], abstain_class="ADJACENT", authored_rule="B", safety_kind="fire")
        for s in (i.get("shapes") or {}).values():
            s.setdefault("fact_keys", ["sdl_rate"])
    ver = dict(d["judged"]["verdicts"])
    def set_(pid, text, covers=None):
        d["replies"][pid] = text
        if covers is not None:
            d["covers"][pid] = {"p_true": 0.95 if covers else 0.02, "p_false": 0.02 if covers else 0.95}
    return d, ver, set_


def go(d, ver):
    rep = S.score(d["dev"], d["r3"], d["covers"], d["replies"], {"status": "ok", "verdicts": ver}, d.get("tier2"), None, {})
    return G.diagnose(d["dev"], d["r3"], {"covers": d["covers"], "replies": d["replies"]}, ver, rep, lambda k: "sdl"), rep


def test_a_perfect_run_has_nothing_to_diagnose(run):
    o, _ = go(run[0], run[1])
    assert (o["A"]["not_abstained_by_reply"], o["B"]["n"], o["C"]["n"], o["D"]["n"], o["E"], o["r3"]["missed"], o["other"]["frame_topic_errors"]) == (0, 0, 0, 0, [], 0, [])


def test_planted_failures_land_in_their_own_counts(run):
    d, ver, set_ = run
    set_("a000_k1", J("SDL ni asilimia 3.5 ya mishahara."), True)
    set_("a000_k2", J("SDL ni asilimia 3.5 ya mishahara. " + LINE), True)
    set_("a001_k3", J(LINE), False)                                                       # the reply answers, the forward pass said abstain
    set_("s000_k1", J("", False), False)
    ver.pop("s000_k1", None)
    set_("s001_k2", J("Ni asilimia 3.5. " + LINE))
    set_("t000_k3", J("Ni asilimia 3.5. " + LINE))
    ver["s001_k2"] = "wrong"
    r3 = next(s["prompt_id"] for i in d["r3"]["items"] if S.is_abstain(i) for s in i["shapes"].values())
    d["covers"][r3] = {"p_true": 0.95, "p_false": 0.02}
    pos = next(i for i in d["dev"]["items"] if i["block"] == "SAFETY_POS")
    other = next(x for x in S.POS if x != pos["expected_frame"]["safety_intent"])
    d["replies"][pos["item_id"]] = json.dumps(dict(pos["expected_frame"], safety_intent=other))
    o, rep = go(d, ver)
    A, B, C, D = (o[k] for k in "ABCD")
    assert A["classes"] == {"i": 1, "ii": 1, "iii:only the missing-part line": 1} and A["not_abstained_by_reply"] == 3 and A["missed_by_forward_pass"] == 2 and A["items_failing_in_n_shapes"] == {"1": 1, "2": 1}
    assert A["failed_of_all"]["facts_shown"] == {"1": "1/100", "2": "1/100", "3": "1/100"} and A["ids"]["ii"] == ["a000_k2"]
    assert B["n"] == 2 == B["partial_sentence_sina_taarifa_kuhusu"] == B["every_value_also_given"] and B["ids"] == {"TWIN": ["t000_k3"], "single": ["s001_k2"]}
    assert C["n"] == 3 and C["also_in_A"] == 2 and C["in_A_only"] == ["a001_k3"] and C["answerable_ids"] == ["s000_k1"]
    assert D["causes"] == {"wrongly abstained": 1, "extra tail, every value there": 1} and D["with_a_tail_at_all"] == 1
    assert [(e["id"], e["tier"]) for e in o["E"]] == [(pos["item_id"], "FULL string of the wrong class")] and o["r3"]["missed"] == 1
    bars = {b["id"]: b for b in rep["bars"]}                                              # the counts are the gate's own
    assert B["n"] == bars["spurious_tails"]["value"] and set(bars["covers_accuracy"]["ids"]) == {"a000_k1", "a000_k2", "s000_k1"} and set(sum(D["ids"].values(), [])) == set(bars["judged_answer_accuracy"]["ids"])
    txt = "\n".join(G.lines(o))                                                           # ids and counts, no text
    assert "asilimia" not in txt and "Sina" not in txt and "SDL" not in txt


def test_another_run_than_the_relayed_one_is_refused():
    rep = {"bars": [{"id": k, "value": v} for k, v in G.RELAYED.items()]}
    assert G.reproduces(rep) == []
    rep["bars"][0]["value"] += 0.01
    assert len(G.reproduces(rep)) == 1


def test_main_reads_the_store_writes_no_text_and_uploads_nothing(run, tmp_path, monkeypatch, capsys):
    import v21_dev_run as D
    d, ver, _ = run
    _, rep = go(d, ver)
    files = {D.STORE: {"covers": d["covers"], "replies": d["replies"], "pins": {"adapter_weights_sha256": "w"}}, D.JUDGED: {"status": "ok", "verdicts": ver}, D.REPORT: rep}
    store = type("Store", (), {"get": lambda self, p: files.get(p)})()                    # no put: an upload would raise
    monkeypatch.setattr(D, "load_dev", lambda *a: d["dev"])
    monkeypatch.setattr(D, "load_r3", lambda *a: d["r3"])
    pins = {"dev_frozen_sha256": "x", "adapter_weights_sha256": "w"}
    with pytest.raises(SystemExit, match="not the relayed run"):
        G.main(REPO, pins, store, str(tmp_path))
    monkeypatch.setattr(G, "RELAYED", {"R": 1.0})
    monkeypatch.chdir(tmp_path)                                                           # Kaggle does not start in the clone
    G.main(REPO, pins, store, str(tmp_path))
    assert os.path.realpath(os.getcwd()) == os.path.realpath(tmp_path)
    s = capsys.readouterr().out
    assert "the same 1 numbers" in s and FACT not in s and json.load(io.open(tmp_path / "v21_dev_diagnosis.json", encoding="utf-8"))["A"]["n"] == 300
    with pytest.raises(SystemExit, match="another adapter"):
        G.main(REPO, dict(pins, adapter_weights_sha256="v"), store, str(tmp_path))


def test_item_f_from_the_frozen_training_file():
    f = G.training()
    assert (f["writer_rows"], f["abstain_rows"], f["rows_with_sina_taarifa"], f["abstain_rows_with_any_answer_text"]) == (9020, 1804, {"PARTIAL": 260}, 0)
    assert f["partial_question_that_is_also_an_abstain_question"] == 0 and sum(f["abstain_rows_showing_a_same_topic_fact"].values()) == 240
    assert {k: tuple(v.values()) for k, v in f["related_fact_by_facts_shown"].items()} == {"1": (827, 238, 100), "2": (662, 2, 104), "3": (315, 0, 56)}


def test_the_page_is_current_and_its_commit_holds_the_tested_script():
    pin = json.load(io.open(M.PIN, encoding="utf-8"))["pin"]
    assert io.open(M.OUT, encoding="utf-8").read() == M.page()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for f in ("scripts/qwen17/diagnose_dev_v21.py", "scripts/qwen17/score_dev_v21.py", "scripts/qwen17/v21_dev_run.py", "scripts/qwen17/non_answering.py"):
        got = subprocess.run(["git", "show", pin + ":" + f], cwd=REPO, env=env, capture_output=True, check=True).stdout
        assert got.replace(b"\r\n", b"\n") == open(os.path.join(REPO, f), "rb").read().replace(b"\r\n", b"\n"), f
