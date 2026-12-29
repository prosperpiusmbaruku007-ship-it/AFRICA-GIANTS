# -*- coding: utf-8 -*-
"""The V2 replay's result (founder, 2026-12-29): the exact relayed bytes, rebuilt from this repository, published for T3 and T4, and NOT frozen."""
import importlib.util
import json
import os
import re

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("v21_index_final", os.path.join(REPO, "scripts", "v21_index_final.py"))
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)


@pytest.fixture(scope="module")
def L():
    return X.load()


def _r(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def test_the_final_index_rebuilds_from_the_repository(L):
    assert len(L["final"]) == 389 and X.vectors().shape == (389, 768)
    assert sum(s["kept"] for s in L["res"]["steps"]) == 16 and L["res"]["freeze_allowed"] is True


def test_another_file_or_a_moved_vector_is_refused(monkeypatch, tmp_path):
    p = tmp_path / "x.json"
    p.write_bytes(open(X.RESULT, "rb").read() + b" ")
    monkeypatch.setattr(X, "RESULT", str(p))
    with pytest.raises(ValueError, match="not the file"):
        X.result()
    monkeypatch.undo()
    r = X.result()
    r["final_index"]["vectors_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="vectors"):
        X.vectors(r)


def test_a_result_that_names_another_text_is_refused(monkeypatch):
    r = X.result()
    r["final_index"]["text_sha256"][5] = "0" * 64
    monkeypatch.setattr(X, "result", lambda: r)
    with pytest.raises(ValueError, match="not the index"):
        X.load()


def test_the_result_holds_no_question_and_no_fact_text(L):
    raw = _r(X.RESULT)
    assert not [t for t in list(L["old"].values()) + list(L["v2"].values()) + list(L["ask"].values()) if len(t) > 12 and json.dumps(t, ensure_ascii=False)[1:-1] in raw]


def test_shown_facts_recomputed_from_the_top_10_give_the_recorded_gains_and_losses(L):
    res, new = L["res"], {k: t for k, t, _p in L["final"]}
    b = res["final_bars"]["b"]
    lost, gained = ({x["id"]: set(x["keys"]) for x in b[f]} for f in ("lost_other_to_read", "gained"))
    skip = set(L["inputs"]["targets"]) | set(L["inputs"]["multi_limb"]) | {"eval_" + g for g in L["inputs"]["_gate_rows"].values()}
    n = 0
    for i, top in res["top10"]["today"].items():
        if i in skip or i.startswith(("own:", "register:")):
            continue
        a, c = X.shown(top, L["old"]), X.shown(res["top10"]["final"][i], new)
        assert (set(a) - set(c), set(c) - set(a)) == (lost.get(i, set()), gained.get(i, set())), i
        assert top[0][0] == res["top10"]["final"][i][0][0], i
        n += 1
    assert n == sum(b["population"].values())


def test_the_three_lists_cover_every_waiting_fact_once(L):
    c = X.changes(L)
    a, b, d = c["a_kept_changed_texts"]["facts"], c["b_rejected_changes_old_text_stays"], c["c_rejected_new_facts"]["facts"]
    lists = [set(a), set(b["facts"]), set(b["no_change_drafted"]), set(d)]
    waiting = set(json.loads(_r(os.path.join(REPO, "docs", "v21_v2_waiting_fact_keys.json")))["keys"])
    assert set().union(*lists) == waiting and sum(map(len, lists)) == len(waiting)
    assert [k["kind"] for k in a.values()].count("text") == 5 and len(a) == 11 and len(b["facts"]) == 25 and len(d) == 7
    final = {k: X.sha(t) for k, t, _p in L["final"]}
    assert all(final[k] == v["new_text_sha256"] for k, v in a.items()) and not set(d) & set(final)
    assert all(final[k] == v["text_sha256"] for x in (b["facts"], b["no_change_drafted"]) for k, v in x.items())


def test_the_committed_files_are_current_and_the_sheet_has_a_verdict_field_per_row(L):
    assert json.loads(_r(X.CHANGES)) == X.changes(L) and _r(X.STEPS) == X.steps(L)
    s = _r(X.SHEET)
    from scripts.v21_v2_texts import has_verdicts
    assert len(re.findall(r"^- \*\*Verdict:\*\*", s, re.M)) == 20
    if not has_verdicts(s):
        assert s == X.sheet(L)


def test_the_freeze_is_refused_without_every_verdict_and_when_the_sheet_was_changed(L, monkeypatch, tmp_path):
    s, p = _r(X.SHEET), tmp_path / "sheet.md"
    monkeypatch.setattr(X, "SHEET", str(p))
    p.write_text(s, encoding="utf-8")
    assert X.open_verdicts(L) == [] and X.frozen(L)["status"] == "FROZEN 2026-12-29", "positive control"
    for v in ("- **Verdict:** ", "- **Verdict:** NO, this is a loss", "- **Verdict:** AGREE"):
        p.write_text(re.sub(r"(?m)^- \*\*Verdict:\*\*.*$", v, s, count=1), encoding="utf-8")
        with pytest.raises(ValueError, match="eval_051"):
            X.frozen(L)
    p.write_text(s.replace("harmless", "better", 5), encoding="utf-8")
    with pytest.raises(ValueError, match="sheet"):
        X.frozen(L)


def test_the_freeze_is_refused_when_a_bar_does_not_hold(L):
    with pytest.raises(ValueError, match="bar"):
        X.frozen(dict(L, res=dict(L["res"], freeze_allowed=False)))
    name = next(t for k, t, _p in L["final"] if k == "gn487a_full_legal_name")
    dup = [(k, name + " x" if k == "paye_band_2_rate" else t, q) for k, t, q in L["final"]]            # a guard's anchor now names two facts
    with pytest.raises(ValueError, match="bar"):
        X.frozen(dict(L, final=dup))


def test_the_committed_freeze_is_the_index_and_its_reader_refuses_a_changed_one(L, tmp_path):
    d = json.loads(_r(X.FROZEN))
    assert d == X.frozen(L) and d["counts"] == {"rows": 389, "landed_v20_1": 383, "new_v21": 6, "changed_texts": 5, "alias_lines": 5}
    keys, texts, v = X.load_frozen()
    assert list(zip(keys, texts)) == [(k, t) for k, t, _p in L["final"]] and v.shape == (389, 768)
    d["rows"][7]["text"] += " "
    p = tmp_path / "f.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(ValueError, match="not the frozen index"):
        X.load_frozen(str(p))


def test_the_waiting_list_has_ended_in_the_form_the_other_sessions_read():
    w = json.loads(_r(os.path.join(REPO, "docs", "v21_v2_waiting_fact_keys.json")))
    assert w["status"].startswith("FROZEN") and "v21_index_final_changes.json" in w["status"] and w["count"] == len(w["keys"]) == 54
    assert json.loads(_r(X.CHANGES))["status"].startswith("FROZEN 2026-12-29")


def test_the_two_dataset_notes_are_recorded_and_name_facts_of_the_frozen_index():
    n = json.loads(_r(os.path.join(REPO, "docs", "v21_training_defects.json")))["notes_from_the_v2_reading"]
    assert set(n) == {"eval_051", "eval_163"} and {k for x in n.values() for k in x["facts"]} <= set(X.load_frozen()[0])


def test_the_decision_record_states_the_numbers():
    doc = _r(os.path.join(REPO, "docs", "decisions", "2026-12-29_v21_v2_result.md"))
    for x in (X.RESULT_SHA, X.VECTOR_FILE_SHA, "16 of 54", "389 rows", "3 of 14", "FROZEN"):
        assert x in doc
