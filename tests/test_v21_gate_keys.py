# -*- coding: utf-8 -*-
"""The gate-key check against the frozen index, and the loader that applies the founder's answers: each detector planted firing and passing, the refusals, the committed artifacts."""
import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QW = os.path.join(REPO, "scripts", "qwen17")


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def K():
    old = list(sys.path)
    m = _mod("t_check_gate_keys_v21", os.path.join(REPO, "eval", "controls", "v21_gate_keys", "check_gate_keys_v21.py"))
    m.data = m.load()
    yield m
    sys.path[:] = old


@pytest.fixture()
def L():
    old = list(sys.path)
    yield _mod("t_gate_keys_v21", os.path.join(QW, "gate_keys_v21.py"))
    sys.path[:] = old


def _hits(K, q, key, facts, locked=None):
    ks = list(facts) + ["pad%d" % i for i in range(max(0, 4 - len(facts)))]
    F = dict({k: "Maelezo mengine." for k in ks}, **facts)
    return {x["detector"] for x in K.candidates([{"id": "x", "question_sw": q, "correct_answer_sw": key}], F, {"x": [[k, 1.0] for k in ks]}, K.data[3], locked or {})}


BAD_GOOD = [
    ("A", "Adhabu ni ngapi?", "Ni TZS 700,000.", "Ni TZS 300,000.", "Adhabu ni TZS 300,000 kwa kampuni."),
    ("E", "Kiwango ni kipi?", "Ni asilimia 7.", "Ni asilimia 5.", "Kiwango ni asilimia 5."),
    ("F", "VAT ya zuio inalipwa lini?", "VAT ya zuio inapelekwa ifikapo tarehe 20.", "VAT ya zuio inapelekwa ndani ya siku 10.", "VAT ya zuio inapelekwa TRA ndani ya siku 10."),
    ("F", "NSSF inalipwa lini?", "NSSF inalipwa ifikapo tarehe 10.", "NSSF inalipwa ndani ya mwezi mmoja.", "NSSF inalipwa ndani ya mwezi mmoja, si tarehe 10."),
    ("C", "Je, OSHA inaweza kufunga duka langu dogo?", "Hapana. Haiwezi.", "Ndiyo. Inaweza.", "Je, OSHA inaweza kufunga duka langu dogo? Ndiyo. Inaweza."),
    ("D", "Je, cheti cha BRELA kinatosha bila TIN?", "Hapana. Ni nyaraka mbili tofauti.", "Namba ya BRELA inatosha.", "Namba ya usajili ya BRELA ndiyo TIN ya kampuni."),
]


@pytest.mark.parametrize("d,q,bad,good,fact", BAD_GOOD)
def test_detector_fires_on_the_planted_conflict_and_not_on_the_agreeing_key(K, d, q, bad, good, fact):
    assert d in _hits(K, q, bad, {"f": fact})
    assert d not in _hits(K, q, good, {"f": fact})


def test_detector_b_uses_the_locked_wrong_patterns(K):
    locked = {"facts": {"p45": {"fact": "x", "correct_value": "cheti cha zuio", "wrong_patterns": ["fomu ya P9"]}}} if "facts" in K.data[4] else {"p45": {"fact": "x", "correct_value": "cheti cha zuio", "wrong_patterns": ["fomu ya P9"]}}
    assert "B" in _hits(K, "Nimpe nini?", "Mpe fomu ya P9.", {"f": "Mpe cheti."}, locked)
    assert "B" not in _hits(K, "Nimpe nini?", "Mpe cheti cha zuio.", {"f": "Mpe cheti."}, locked)


def test_a_computed_figure_is_followed_but_a_wrong_one_is_not(K):
    fact = {"f": "Kiwango cha SDL ni asilimia 3.5. Mfano: TZS 21,000."}
    q = "Watu 3 wanapata TZS 1,200,000 na watu 9 wanapata TZS 500,000, SDL ni ngapi?"
    assert "A" not in _hits(K, q, "3 x 1,200,000 + 9 x 500,000 = 3,600,000 + 4,500,000 = TZS 8,100,000. SDL = 3.5% = TZS 283,500.", fact)
    assert "A" in _hits(K, q, "SDL = TZS 291,777.", fact)


def test_the_real_check_is_not_inert_and_finds_the_row_that_started_it(K):
    found = {(x["id"], x["detector"]) for x in K.candidates(*K.data)}
    assert {("eval_076", "D"), ("eval_205", "F"), ("eval_328", "F"), ("eval_397", "F"), ("eval_089", "F"), ("eval_203", "B"), ("eval_235", "B")} <= found


def test_every_candidate_is_read_and_the_sheet_is_current():
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(REPO, "eval", "controls", "v21_gate_keys", "check_gate_keys_v21.py"), "--check"], capture_output=True, text=True, encoding="utf-8", cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "problems 0" in r.stdout


def _verdicts():
    with open(os.path.join(REPO, "eval", "controls", "v21_gate_keys", "verdicts.json"), encoding="utf-8") as f:
        return json.load(f)


def _settled():
    """as if every open row were settled: fixed where there is a quote, kept elsewhere (in memory only)."""
    v = _verdicts()
    for c in v["conflicts"].values():
        c["founder"] = "fix" if c.get("quotes") else "keep"
    return v


OPEN = set()       # settled on 2026-12-29; a new open row belongs here


def test_a_key_is_fixed_only_on_a_quoted_source_line_and_the_rest_are_open(L):
    c = _verdicts()["conflicts"]
    assert {i for i, x in c.items() if x["founder"] == "fix"} == set(c) - OPEN and all(c[i]["founder"] == "" and c[i]["open_because"] and not c[i].get("quotes") for i in OPEN)
    man = json.load(open(os.path.join(REPO, "data", "source_documents", "MANIFEST.json"), encoding="utf-8"))["files"]
    n = 0
    for i, x in c.items():
        for q in x.get("quotes", []):
            assert (man[q["file"]]["sha256"], man[q["file"]]["edition"]) == (q["sha256"], q["edition"]) and "UNDECLARED" not in q["edition"], i
            n += 1
    assert n >= 100
    v = _settled()
    v["conflicts"]["eval_164"]["quotes"] = []
    with pytest.raises(ValueError, match="without a quoted primary-source line .eval_164"):
        L.questions(REPO, v)


def test_the_audit_names_a_bare_fix_a_silent_open_row_and_a_wrong_edition(K, monkeypatch, tmp_path):
    v = _verdicts()
    v["conflicts"]["eval_164"]["quotes"] = []
    v["conflicts"]["eval_079"].update(founder="", quotes=[])
    v["conflicts"]["eval_098"]["quotes"][0]["edition"] = "R.E. 2015"
    p = tmp_path / "v.json"
    p.write_text(json.dumps(v), encoding="utf-8")
    monkeypatch.setattr(K, "VERDICTS", str(p))
    bad = "\n".join(K.audit()[4])
    assert "eval_164: fixed without a quoted source line" in bad and "eval_079: open, and nothing says why" in bad and "eval_098: nssf/nssf_act_cap50_re2023.pdf is not in the manifest with this edition" in bad and bad.count("\n") == 2


@pytest.fixture(scope="module")
def Q():
    return _mod("t_check_quotes_v21", os.path.join(REPO, "eval", "controls", "v21_gate_keys", "check_quotes_v21.py"))


def test_the_quote_check_covers_the_quotes_as_they_are_and_is_not_inert(Q):
    assert Q.main(["--check"]) == 0
    v = {"conflicts": {"a": {"quotes": [{"file": "f", "edition": "e", "sha256": "s", "quote": "liable to a fine of not less than ten million shillings"}]}}}
    ed = []
    find = lambda t: Q.find(v, read=lambda p: [Q.norm(t)], assert_edition=lambda p, e: ed.append(e))      # noqa: E731
    assert find("shall be liable to a FINE of not less\n than ten million  shillings or") == [] and ed == ["e"]
    assert find("shall be liable to a fine of not less than five million shillings") and find("")
    assert Q.norm("a speci\ufb01ed of\ufb01ce") == Q.norm("a specified office")
    v["conflicts"]["a"]["quotes"][0]["quote"] = "ten million"
    assert find("a fine of ten million"), "two common words are not a source line"


@pytest.mark.skipif(not os.path.exists(os.path.join(REPO, "data", "source_documents", "immigration", "gn487a_official_gazette.pdf")) or not shutil.which("pdftotext"), reason="the source documents are gitignored; the record above covers this")
def test_the_quotes_are_in_the_sources_themselves(Q):
    v = _verdicts()
    for c in v["conflicts"].values():
        c["quotes"] = [q for q in c.get("quotes", []) if not q["file"].endswith(".doc")]      # the Word file needs soffice: read by the script, not here
    assert len(Q.quotes(v)) > 40 and Q.find(v) == []


def test_the_gn487a_keys_say_fine_or_prison_with_revocation_word_for_word():
    c = _verdicts()["conflicts"]
    for i in ("eval_164", "eval_167", "eval_231", "eval_332", "eval_380"):
        k = c[i]["proposed_key"]
        assert "faini isiyopungua TZS 10,000,000 au kifungo kisichozidi miezi 6, na kufutwa kwa visa na kibali cha ukazi" in k.replace("Faini", "faini"), i
        assert "na/au" not in k and any("ten million shillings or imprisonment" in q["quote"] for q in c[i]["quotes"]), i
    for i in ("eval_167", "eval_332"):
        assert "faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3" in c[i]["proposed_key"], i


def test_the_four_osha_closure_keys_give_one_answer_from_the_act():
    c = _verdicts()["conflicts"]
    one = "Mkaguzi wa OSHA anaweza kuzuia kwa maandishi shughuli au matumizi ya mtambo au mashine inayotishia afya au usalama, na kuziba sehemu inayohusika ya eneo la kazi. Kufunga eneo lote la kazi ni kwa amri ya Mahakama ya Hakimu, kwa malalamiko ya mkaguzi."
    for i in ("eval_183", "eval_187", "eval_188", "eval_189"):
        k, q = c[i]["proposed_key"], " | ".join(x["quote"] for x in c[i]["quotes"])
        assert one in k and "TZS 1,000,000 hadi TZS 5,000,000" in k and "miezi 12" in k and "TZS 100,000 kwa kila siku" in k, i
        assert all(w in q for w in ("in writing prohibit that employer", "barricade or fence off that part", "prohibit the operation of the factory or workplace", "not more than five million shillings", "one hundred thousand shillings")), i


def test_the_safety_officer_keys_name_no_officer_and_the_efd_keys_ask_for_notice():
    c = _verdicts()["conflicts"]
    assert c["eval_176"]["proposed_key"] == c["eval_217"]["proposed_key"] and all("haimtaki mwajiri kuajiri afisa maalum" in c[i]["proposed_key"] and "anateua wawakilishi" in c[i]["proposed_key"] for i in ("eval_176", "eval_190", "eval_217"))
    for i in ("eval_176", "eval_190", "eval_217"):      # the judge reads only the key, so every headcount stands after the words that make it optional
        required, optional = c[i]["proposed_key"].split("Si lazima kutajwa kwenye jibu")
        assert not any(ch.isdigit() for ch in required) and "20" in optional and "wanne" in optional, i
        assert {"more than twenty" in q["quote"] for q in c[i]["quotes"]} == {True, False} and any("exceeds four" in q["quote"] for q in c[i]["quotes"]) and "contradicts itself" in c[i]["note"], i
    assert all("acceptable by the Commissioner General" in c[i]["proposed_key"] and any("acceptable by the Commissioner General" in q["quote"] for q in c[i]["quotes"]) for i in ("eval_057", "eval_062"))
    for i in ("eval_057", "eval_062"):      # required: notice in 24 hours to both, no permission first, receipts meanwhile; the condition the frozen index omits comes after the optional marker
        required, optional = c[i]["proposed_key"].split("Si lazima kutajwa kwenye jibu")
        assert "acceptable by the Commissioner General" in optional and "acceptable" not in required and "inayokubalika" not in required, i
        assert all(w in required for w in ("saa 24", "msambazaji aliyeidhinishwa", "Kamishna Mkuu", "si maombi ya ruhusa", "risiti za mkono", "Si sahihi kusema biashara lazima isubiri ruhusa")), i
    findings = open(os.path.join(REPO, "docs", "v22_index_findings.md"), encoding="utf-8").read()
    assert "`efd_device_failure_steps`" in findings and "`OSHA_safety_officer_threshold`" in findings
    assert c["eval_057"]["proposed_key"].startswith("Hapana") and c["eval_062"]["proposed_key"].startswith("Ndiyo") and all("saa 24" in c[i]["proposed_key"] and "taarifa" in c[i]["proposed_key"] for i in ("eval_057", "eval_062"))


def test_the_partnership_key_rests_on_the_2023_edition_of_the_business_names_act(L):
    c = _verdicts()["conflicts"]["eval_079"]
    assert c["proposed_key"].startswith("Ndiyo.") and "Companies Act" not in c["proposed_key"]
    assert any(q["edition"] == "R.E. 2023" and "every firm having a place of business in Tanzania" in q["quote"] for q in c["quotes"])


def test_all_41_are_settled_so_the_committed_keys_load(L):
    rows, s = L.questions(REPO)
    assert len(rows) == 400 and len(s["fixed"]) == 41 and s["kept"] == []


def test_the_self_employed_keys_say_the_law_does_not_settle_it():
    c = _verdicts()["conflicts"]
    assert all("haisemi" in c[i]["proposed_key"] and "Ndiyo" not in c[i]["proposed_key"] and c[i]["answer_type"] == "definition" for i in ("eval_095", "eval_098"))


def test_the_loader_refuses_while_one_conflict_is_open(L):
    v = _settled()
    v["conflicts"]["eval_076"]["founder"] = ""
    with pytest.raises(ValueError, match="1 gate-key conflicts have no founder answer .*eval_076"):
        L.questions(REPO, v)
    with pytest.raises(ValueError, match="REFUSED"):
        L.questions(REPO, {"conflicts": {}})
    v["conflicts"]["eval_076"]["founder"] = "Fix?"
    with pytest.raises(ValueError, match="REFUSED"):
        L.questions(REPO, v)


def test_the_loader_applies_fix_and_keep_and_nothing_else(L):
    v = _settled()
    v["conflicts"]["eval_131"]["founder"] = "keep"
    before = copy.deepcopy(v)
    rows, s = L.questions(REPO, v)
    import eval_gate400 as G
    raw = {r["id"]: r for r in G.load_questions(REPO)}
    changed = {r["id"] for r in rows if r["correct_answer_sw"] != raw[r["id"]]["correct_answer_sw"]}
    assert len(rows) == 400 and v == before
    assert changed == set(v["conflicts"]) - OPEN - {"eval_131"} == set(s["fixed"]) and s["kept"] == sorted(OPEN | {"eval_131"})
    r = next(x for x in rows if x["id"] == "eval_205")
    assert "siku 30" in r["correct_answer_sw"] and "siku 15" in r["_key_was"] and r["correct_answer_en"] == ""


def test_the_loader_refuses_a_changed_gate_file(L, monkeypatch):
    monkeypatch.setitem(L.GATE_SHA256, "eval/accuracy_gate/eval_questions_003.jsonl", "0" * 64)
    with pytest.raises(ValueError, match="changed after its keys were checked"):
        L.questions(REPO, _verdicts())
