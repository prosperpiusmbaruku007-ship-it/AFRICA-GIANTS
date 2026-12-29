# -*- coding: utf-8 -*-
"""v21 T1: the G1 facts verifier must be shown to FAIL on each defect it exists to catch, and to PASS the real draft (R26 both directions). Offline; reads the cached sources only."""
import copy
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_g1_facts as g1                               # noqa: E402
from check_source_editions import assert_edition        # noqa: E402

DOC = json.load(io.open(g1.DRAFT, encoding="utf-8"))


def _one(key="vat_output_tax_meaning"):
    return copy.deepcopy(DOC["facts"][key])


def _check(fact):
    return g1.check_fact("t", fact, {}, assert_edition)


def test_real_draft_passes_and_has_the_planned_shape():
    assert g1.verify(DOC) == []
    assert len(DOC["facts"]) == 13                                       # the 13 sourceable facts of plan C1, no more, no fewer
    assert {f["batch"] for f in DOC["facts"].values()} == {1, 2}
    assert all(f["grade"] in g1.GRADES for f in DOC["facts"].values())
    assert set(DOC["_not_authored"]) == {"126", "142/143/155", "223"}      # the 4 non-locatable facts are NOT written


def test_planted_quote_not_in_source_is_found_out():
    f = _one()
    f["sources"][0]["quote"] = f["sources"][0]["quote"].replace("value added tax payable", "value added tax refundable")
    assert any("QUOTE NOT FOUND" in p for p in _check(f))


def test_planted_wrong_edition_blocks():
    f = _one()
    f["sources"][0]["edition"] = "R.E. 2015"
    assert any("edition not asserted" in p for p in _check(f))


def test_planted_swapped_file_blocks(monkeypatch):
    """the edition is a claim about BYTES: a file swapped under its name must stop the check. Patched through the function's OWN globals, so a module reloaded by another test cannot make this patch miss."""
    g = assert_edition.__globals__
    man = g["load_manifest"]()
    rel = DOC["facts"]["vat_output_tax_meaning"]["sources"][0]["file"]
    bad = copy.deepcopy(man)
    bad["files"][rel]["sha256"] = "0" * 64
    monkeypatch.setitem(g, "load_manifest", lambda: bad)
    assert any("edition not asserted" in p for p in _check(_one()))


def test_planted_section_number_in_text_fails_and_clean_text_passes():
    f = _one()
    f["text"] = f["text"] + " (Kifungu 28 cha Sheria ya VAT)"
    assert any("R44" in p for p in _check(f))
    f2 = _one()
    f2["text"] = f2["text"] + " (Sheria ya Fedha 2025 Kifungu 60)"        # the rule bans consolidated-Act numbers; a regex cannot tell a Finance Act, so it flags this too and a person decides
    assert any("R44" in p for p in _check(f2))
    assert _check(_one()) == []                                           # the clean limb


def test_planted_too_few_wordings_and_overlong_text_and_no_note():
    f = _one()
    f["aliases"] = f["aliases"][:2]
    assert any("asking wordings" in p for p in _check(f))
    f = _one()
    f["text"] = "x" * (g1.MAX_TEXT + 1)
    assert any("chars" in p for p in _check(f))
    f = _one()
    f["note"] = " "
    assert any("no note" in p for p in _check(f))
    f = _one()
    f["grade"] = "C"
    assert any("grade" in p for p in _check(f))


def test_undeclared_source_may_only_corroborate():
    f = _one("vat_unregistered_cannot_charge_vat")
    corro = [s for s in f["sources"] if s["edition"] == "UNDECLARED"]
    assert corro and all(s["role"] == "corroboration" for s in corro)
    assert _check(f) == []
    f["sources"] = corro                                                    # corroboration alone settles nothing
    assert any("no governing source" in p for p in _check(f))
    f = _one("vat_unregistered_cannot_charge_vat")
    for s in f["sources"]:
        if s["edition"] == "UNDECLARED":
            s["role"] = "governing"                                         # an undeclared source promoted to governing: assert_edition('UNDECLARED') would pass it by construction
    assert any("no declared edition" in p for p in _check(f))


def test_the_normaliser_ignores_line_breaks_but_not_words():
    assert g1._norm("A  person\nshall") == g1._norm("a person shall")
    assert g1._norm("a person shall") != g1._norm("a person shell")


def test_the_normaliser_reads_a_typographic_ligature_as_its_letters():
    """2026-12-28: poppler prints the Labour Institutions Act's "officer" / "fine" with the single glyph U+FB01; the founder's pdftotext prints two letters. The glyph was DROPPED, so a real quote failed on Linux only."""
    assert g1._norm("labour of\ufb01cer, a \ufb01ne") == g1._norm("labour officer, a fine")
    assert g1._norm("\ufb00 \ufb02 \ufb03 \ufb04") == "ffflffiffl"
    assert g1._norm("a \ufb01ne") != g1._norm("a line")                   # still a different word


def test_main_refuses_without_the_g0_signature(monkeypatch, tmp_path):
    import v21_g0
    monkeypatch.setattr(v21_g0, "SIGNOFF", str(tmp_path / "absent.json"))
    with pytest.raises(SystemExit) as e:
        g1.main(["verify"])
    assert e.value.code == 1


def test_no_gate_gold_or_live_answer_is_cited_as_a_source():
    for k, f in DOC["facts"].items():
        for s in f["sources"]:
            assert not s["file"].startswith(("eval", "kaggle", "datasets")), (k, s["file"])
