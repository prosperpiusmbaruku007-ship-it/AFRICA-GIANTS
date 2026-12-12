# -*- coding: utf-8 -*-
"""List / table / bracket facts (founder verdict 2026-12-12, sample rows q18_10257 and q18_04341): a question that SELECTS one entry is answered with that entry, never the whole table; a question that selects nothing keeps the full list.
The bracket lookup is computed (value <= the upper bound, > the previous one). R26: every limb fires on the planted defect and stays quiet on the clean case; the real dataset is re-scanned."""
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v18_lists as L  # noqa: E402

LADDER = "ap:company_registration_ladder"
GN = "ap:GN605A_key_sector_rates"


def test_the_two_rejected_rows_are_answered_with_their_one_entry():
    q1 = "Nataka kusajili kampuni ya vifaa vya ujenzi nikiwa na mtaji wa mamilioni mia mbili, ada yake ni ya kundi gani?"
    assert L.render(LADDER, q1) == ["Kwa mtaji wa TZS 200,000,000, ada ni TZS 450,000."]
    q2 = "mshahara wa chini wa mafundi wa ujenzi daraja la kwanza ni kias gan"
    assert L.render(GN, q2) == ["Kima cha chini kwa ujenzi Daraja la I ni TZS 515,000 kwa mwezi (GN 605A)."]
    dated = L.render(GN, q2, ["GN605A effective date: gazetted 13 October 2025, effective 1 January 2026."])
    assert dated == ["Kima cha chini kwa ujenzi Daraja la I ni TZS 515,000 kwa mwezi (GN 605A, tangu 1 Januari 2026)."], "the date only when a shown fact states it"


def test_the_bracket_lookup_is_computed_at_every_boundary():
    for value, fee in ((1000000, 95000), (1000001, 175000), (5000000, 175000), (5000001, 260000), (20000000, 260000), (20000001, 290000), (50000000, 290000), (50000001, 400000), (100000000, 400000),
                       (100000001, 450000), (200000000, 450000), (500000000, 450000), (500000001, 500000), (1000000000, 500000), (1000000001, 600000), (10000000000, 600000), (10000000001, 1000000)):
        got = L.render(LADDER, "mtaji wa TZS {:,}, ada ni kiasi gani?".format(value))
        assert got == ["Kwa mtaji wa TZS {:,}, ada ni TZS {:,}.".format(value, fee)], (value, got)
    assert L.render(LADDER, "kampuni isiyo na mtaji wa hisa, ada ni kiasi gani?") == ["Kampuni isiyo na mtaji wa hisa, ada ni TZS 500,000."]


def test_a_question_that_selects_nothing_keeps_the_full_list():
    assert L.render(LADDER, "ada ya kusajili kampuni ni shilingi ngapi?") == []
    assert L.render(GN, "viwango vya mshahara wa chini GN 605A ni vipi kwa sekta zote?") == []
    assert L.render("card_019", "kima cha chini cha dada wa kazi ni kiasi gani?") == [], "the category depends on the employer: the full list stays (founder, row 12)"
    assert L.render(GN, "benki na mawasiliano na nishati na kilimo ni kiasi gani?") == [], "four sectors is a list again, not a selection"
    assert L.render("ap:paye_bands_monthly_2025_26", "viwango vya PAYE ni vipi?") == []


def test_paye_and_presumptive_bands_are_computed_from_the_figure():
    P = "ap:paye_bands_monthly_2025_26"
    assert "asilimia 8" in L.render(P, "PAYE ya mshahara wa 400,000 kwa mwezi?")[0]
    assert "hayatozwi" in L.render(P, "PAYE ya mshahara wa 270,000 kwa mwezi?")[0] and "asilimia 8" in L.render(P, "PAYE ya mshahara wa 270,001 kwa mwezi?")[0]
    assert "asilimia 30" in L.render(P, "PAYE ya mshahara wa 1,000,001 kwa mwezi?")[0] and "asilimia 25" in L.render(P, "PAYE ya mshahara wa 1,000,000 kwa mwezi?")[0]
    assert "asilimia 30" in L.render(P, "PAYE kwa mapato ya zaidi ya milioni 1 kwa mwezi?")[0], "more than the bound moves the figure above it"
    assert L.render(P, "PAYE ya mshahara wa 400,000 na 600,000?") == [], "two figures select nothing"
    z = L.render("ap:presumptive_tax_bands", "kodi ya makadirio kwa mauzo ya milioni 15 kwa mwaka")
    assert "asilimia 4 ya mauzo yote" in z[0]
    assert L.render("ap:presumptive_tax_bands", "kodi ya makadirio kwa mauzo ya milioni 3 kwa mwaka")[0].endswith("kodi ya makadirio ni sifuri.")


def test_rewrite_keeps_a_polar_lead_and_an_s1_tail_and_leaves_an_unselected_answer_alone():
    q = "mtaji wa TZS 200,000,000, ada ni kiasi gani?"
    full = "Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 500,000,000: 450,000."
    assert L.rewrite(LADDER, q, full) == "Kwa mtaji wa TZS 200,000,000, ada ni TZS 450,000."
    assert L.rewrite(LADDER, q, "Ndiyo. " + full + " Sina taarifa kuhusu muda.") == "Ndiyo. Kwa mtaji wa TZS 200,000,000, ada ni TZS 450,000. Sina taarifa kuhusu muda."
    assert L.rewrite(LADDER, "ada ni ngapi?", full) == full


def test_the_audit_rule_fires_on_a_dump_and_is_quiet_on_the_entry_and_on_an_unselected_question():
    import audit_dataset as AD
    bad, good = AD.plant(None)
    assert bad["A16_list_fact_selected_entry_not_dump"] is True and good["A16_list_fact_selected_entry_not_dump"] is True
    row = {"kind": "answer", "covers": True, "id": "p", "source": LADDER, "facts": ["x"], "question": "ada ya kusajili kampuni ni shilingi ngapi?",
           "answer": "Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000."}
    assert AD.a16(row) == [], "the question selects nothing: the full list is correct"
    row2 = dict(row, question="mtaji wa TZS 200,000,000, ada ni ngapi?", answer="Kwa mtaji wa TZS 200,000,000, ada ni TZS 400,000.")
    assert AD.a16(row2), "a wrong bracket (400,000 for the 450,000 bracket) must fail"


def test_tmda_permit_registration_and_inspection_questions_get_s1_and_no_other_source_does():
    import build_dataset as B
    name = "Jina la sasa la mamlaka ya dawa na vifaa tiba Tanzania ni TMDA (Tanzania Medicines and Medical Devices Authority)."
    sid = "ap:tmda_replaces_tfda"
    assert B.uncovered_qualifier("Kibali cha kuingiza dawa kutoka nje kinatolewa na nani siku hizi?", name, sid) == "vibali vya kuingiza dawa"
    assert B.uncovered_qualifier("Nauza vifaa tiba vya hospitali, nisajili bidhaa zangu kwa taasisi gani ya serikali?", name, sid) == "usajili wa dawa na vifaa tiba"
    assert B.uncovered_qualifier("TMDA inakagua maduka ya dawa lini?", name, sid) == "ukaguzi wa dawa na vifaa tiba"
    assert B.uncovered_qualifier("TFDA sasa inaitwa nini?", name, sid) is None
    assert B.uncovered_qualifier("Kibali cha kuingiza dawa kutoka nje kinatolewa na nani siku hizi?", name, "ap:business_licence_eligibility_age_other_permits") is None, "the TMDA entries apply to the TMDA statement only"
    assert B.uncovered_qualifier("Naomba kusajili biashara BRELA", name, sid) is None


def _rows():
    out = []
    for sp in ("train", "valid"):
        p = os.path.join(REPO, "datasets", "qwen17_v18", sp + ".jsonl")
        if os.path.exists(p):
            out += [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]
    return out


def test_the_built_dataset_has_no_list_dump_for_a_selecting_question_and_no_tmda_row_without_s1():
    import audit_dataset as AD
    import build_dataset as B
    rows = _rows()
    assert len(rows) > 10000
    AD.OUTDIR = os.path.join(REPO, "datasets", "qwen17_v18")
    bad = [(r["id"], r["question"][:60]) for r in rows if AD.a16(r)]
    assert bad == [], bad[:5]
    tm = [r for r in rows if r.get("source") == "ap:tmda_replaces_tfda" and r["kind"] == "answer" and r.get("covers")]
    assert len(tm) >= 10
    for r in tm:
        ph = B.uncovered_qualifier(r["question"], " ".join(r["facts"]), r["source"])
        assert ph is None or ("Sina taarifa kuhusu " + ph + ".") in r["answer"], (r["question"], r["answer"])
    permit = [r for r in tm if "kibali" in r["question"].lower() or "vibali" in r["question"].lower()]
    assert permit and all("Sina taarifa kuhusu vibali vya kuingiza dawa." in r["answer"] for r in permit)
