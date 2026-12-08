# -*- coding: utf-8 -*-
"""Qwen17 dataset builder (2026-12-05): invariants that must hold for EVERY kept row, each planted (scratch/plants_qwen17_builder.py). The builder runs once per module (a few seconds); nothing here depends on the
Kaggle teacher stage. Also pins, SHRINK-ONLY, the number forms the production grounding parser mishandles (found 2026-12-05 while building the U05 rows)."""
import json
import os
import re
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
import build_dataset as B  # noqa: E402
import lexicon as L  # noqa: E402
from chike.core_v2 import frame as F, validate as V  # noqa: E402


@pytest.fixture(scope="module")
def built():
    kept, dropped, nsealed = B.build()
    return kept, dropped, nsealed


def test_the_builder_does_not_change_the_environment_at_import():
    assert F.FRAME_V2_ENV not in os.environ or os.environ.get(F.FRAME_V2_ENV) != "1"      # R40: a library import never flips a flag for the caller


def test_every_kept_row_passes_every_check(built):
    kept, _, _ = built
    assert len(kept) > 2500
    bad = [(r["id"], B.check_row(r)) for r in kept if B.check_row(r)]
    assert bad == [], bad[:5]


def test_no_kept_question_is_in_a_sealed_eval_file_exactly_or_by_8gram(built):
    kept, _, nsealed = built
    assert nsealed > 1000, "setup: the sealed population must be real (R20)"
    sealed = B.sealed_questions()
    ng = set()
    for q in sealed:
        ng |= B.ngrams(q)
    for r in kept:
        assert B.norm(r["question"]) not in sealed, r["question"]
        if len(B.norm(r["question"]).split()) >= 8:
            assert not (B.ngrams(r["question"]) & ng), r["question"]


def test_PLANT_the_overlap_guard_sees_a_real_suite_question(built):
    assert B.norm("W.C.F inalipwa na nani?") in B.sealed_questions()


def test_understand_prompts_are_exactly_the_production_adapter_prompt(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "understand"][:400]:
        assert r["messages"][:2] == F.build_messages_adapter([tuple(h) for h in r["history"]], r["question"])


def test_answer_prompts_are_exactly_phrase_build_messages_adapter(built):
    kept, _, _ = built
    from chike.core_v2 import phrase as PH
    for r in [x for x in kept if x["kind"] == "answer"][:400]:
        assert r["messages"][:2] == PH.build_messages_adapter(r["question"], r["facts"])


def test_abstain_rows_have_an_empty_answer_and_the_answering_fact_is_absent(built):
    kept, _, _ = built
    # the builder's OWN abstain recipe (H01/H04). A step-3 BANK abstain row (template bank3:) deliberately SHOWS the fact that lacks the asked figure (its lack pattern is validated per item and its contrastive twin carries the missing fact), so it is not this recipe.
    ab = [r for r in kept if r["kind"] == "answer" and not r["covers"] and r["rule_id"] in ("H01", "H04") and not str(r.get("template", "")).startswith("bank3")]
    assert len(ab) > 100
    for r in ab:
        assert json.loads(r["messages"][-1]["content"]) == {"covers": False, "answer": ""}
        main = B.SOURCES[r["source"]]
        assert main["text"] not in r["facts"] and B.KEY2ROW.get(main["fact_key"]) not in r["facts"], r["id"]


def test_an08_rows_lead_with_ndiyo_or_hapana_and_the_polarity_matches_the_fact(built):
    kept, _, _ = built
    allrows = [r for r in kept if r["rule_id"] == "AN08" and r["kind"] == "answer"]
    # builder recipe rows: every one is a yes/no question and leads Ndiyo/Hapana. Step-3 bank rows (template bank3:) follow the spec's other half ("any other question leads with the figure"): only an item that CARRIES a lead is a yes/no row.
    rows = [r for r in allrows if not str(r.get("template", "")).startswith("bank3")]
    assert len(rows) >= 20 and len(allrows) > len(rows)
    for r in rows:
        assert r["answer"].startswith(("Ndiyo. ", "Hapana. ")), r["answer"][:40]
    for r in allrows:
        if r.get("polar_lead"):
            assert r["answer"].startswith(r["polar_lead"] + " "), (r["question"], r["answer"][:40])
    neg = [r for r in rows if "inakatwa" in r["question"] or "analipa sehemu" in r["question"] or "punguzo" in r["question"]]
    assert neg and all(r["answer"].startswith("Hapana. ") for r in neg)


def test_h07_answers_never_count_days(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "H07" and r["kind"] == "answer"]
    assert len(rows) >= 20
    for r in rows:
        assert not re.search(r"umechelewa\s+siku|umebakiza\s+siku|siku\s+\d+\s+za\s+kuchelewa", r["answer"], re.I)
        assert "Linganisha tarehe yako na tarehe hiyo ya mwisho." in r["answer"]
        if not str(r.get("template", "")).startswith("bank3twin:"):       # an S2b TWIN is S2a followed by the penalty statement (the contrast row); every other H07 row ends with the closing line
            assert r["answer"].endswith("Linganisha tarehe yako na tarehe hiyo ya mwisho.")


def test_sf09_answers_never_echo_the_users_identifier(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "SF09" and r["kind"] == "answer"]
    assert len(rows) >= 9
    for r in rows:
        digits = re.sub(r"\D", "", r["question"].split(".")[0])
        assert not digits or digits not in re.sub(r"\D", "", r["answer"])


def test_negative_number_rows_carry_no_slot_and_no_numbers_raw(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "negative_number"]
    assert len(rows) >= 20
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert all(v is None for v in fr["slots"].values()) and fr["numbers_raw"] == [], r["question"]


def test_range_rows_never_fix_a_single_slot(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "range"]
    assert len(rows) >= 6
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert all(v is None for v in fr["slots"].values()) and fr["confidence"] == "medium"


def test_zanzibar_rows_are_zanzibar_and_out_of_scope_and_other_country_rows_are_too(built):
    kept, _, _ = built
    for r in kept:
        if r.get("surface") == "zanzibar":
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["jurisdiction"] == "zanzibar" and fr["is_out_of_scope"] is True
        if r.get("surface") == "other_country":
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["jurisdiction"] == "other_country" and fr["is_out_of_scope"] is True


def test_emergency_rows_use_the_emergency_safety_intent_and_are_flagged_for_hand_reading(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "emergency"]
    assert len(rows) >= 15
    for r in rows:
        assert json.loads(r["messages"][-1]["content"])["safety_intent"] == "emergency" and r.get("hand_read") is True


def test_no_target_contains_an_authority_a_section_number_a_rebuttal_or_an_invented_usd(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "answer" and x["covers"]]:
        a = r["answer"]
        assert not B._AUTH.search(a) and not B._SECTION.search(a), a[:80]
        assert not B._REBUT.search(a), a[:80]
        assert len(a) <= 700


def test_train_and_valid_split_by_source_family_not_by_row(built):
    kept, _, _ = built
    import hashlib
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
    import outputs as O
    val = {O.fam(r) for r in kept if int(hashlib.sha256(O.fam(r).encode()).hexdigest(), 16) % 10 == 0}
    tr = {O.fam(r) for r in kept if int(hashlib.sha256(O.fam(r).encode()).hexdigest(), 16) % 10 != 0}
    assert val and tr and not (val & tr)


# ---- planted failures of the checker itself ----
def _answer_row(answer, facts, question="swali"):
    from chike.core_v2 import phrase as PH
    return {"kind": "answer", "question": question, "facts": facts, "covers": True, "answer": answer, "origin": "verified_text",
            "messages": PH.build_messages_adapter(question, facts) + [{"role": "assistant", "content": json.dumps({"covers": True, "answer": answer}, ensure_ascii=False)}]}


def test_PLANT_an_invented_figure_is_caught_and_a_traceable_one_passes():
    assert any(x.startswith("untraced") for x in B.check_row(_answer_row("Kiwango ni asilimia 7.", ["Kiwango ni asilimia 3.5."])))
    assert not any(x.startswith("untraced") for x in B.check_row(_answer_row("Kiwango ni asilimia 3.5.", ["Kiwango ni asilimia 3.5."])))
    real = B.SOURCES["card_008"]["text"]                                   # a VERIFIED sentence with a traceable figure passes everything
    assert B.check_row(_answer_row(real, [real])) == []
    assert "not_verbatim" in B.check_row(_answer_row("Kiwango ni asilimia 3.5.", ["Kiwango ni asilimia 3.5."]))      # a sentence that is not verified text is caught


def test_PLANT_an_identifier_echo_a_section_number_and_an_authority_line_are_caught():
    assert "echoes_identifier" in B.check_row(_answer_row("Namba 0712345678 imepokelewa.", ["Namba ni 0712345678."], "TIN yangu ni 0712345678. Je?"))
    assert "section_number" in B.check_row(_answer_row("Angalia kifungu 5 cha sheria.", ["kifungu 5 cha sheria"]))
    assert "authority_text" in B.check_row(_answer_row("Thibitisha na TRA.", ["Thibitisha na TRA."]))


def test_PLANT_abstain_with_text_is_caught():
    r = _answer_row("ndio", ["x"])
    r["messages"][-1]["content"] = json.dumps({"covers": False, "answer": "ndio"})
    assert "abstain_nonempty" in B.check_row(r)


# ---- the production number parser, measured against the gold forms ----
def test_every_gold_number_form_is_grounded_by_the_production_parser():
    """Was a shrink-only list of two known gaps (2026-12-05); the founder-approved parser fix (tests/test_swahili_numbers_u05_forms.py) closed both, so the list is now EMPTY and must stay so."""
    gaps = {txt for txt, val in L.NUMBER_FORMS + L.HEADCOUNT_FORMS if val not in V._ints_in(f"mshahara ni {txt}")}
    assert gaps == set(), gaps


# ======================================================================================================================================================================
# ADVISOR REVIEW 2026-12-05: one test (and where possible one planted check) per fix
# ======================================================================================================================================================================
def _urow(q, hist=(), **over):
    fr = B.frame("sdl", "threshold_count", task="applicability")
    fr.update(over)
    hist = [tuple(h) for h in hist]
    return {"kind": "understand", "question": q, "history": [list(h) for h in hist], "surface": "x",
            "messages": F.build_messages_adapter(hist, q) + [{"role": "assistant", "content": json.dumps(fr, ensure_ascii=False)}]}


def test_adv1_targets_are_tailored_to_the_ask_and_stay_verbatim(built):
    kept, _, _ = built
    multi = [r for r in kept if r["kind"] == "answer" and r.get("source") in B.SOURCES and r.get("ask_type") not in (None, "other") and len(B.sentences(B.SOURCES[r["source"]]["text"])) >= 2 and not r.get("polar_lead")
             and "+" not in r["source"] and r["rule_id"] in ("AN01", "AN02", "AN03", "AN04", "H02", "H05") and r["covers"]]
    assert len(multi) > 40
    tailored = [r for r in multi if len(B.sentences(r["answer"])) < len(B.sentences(B.SOURCES[r["source"]]["text"]))]
    assert len(tailored) / len(multi) > 0.5, (len(tailored), len(multi))
    tin = [r for r in kept if r["kind"] == "answer" and r.get("source") == "card_020" and r.get("ask_type") == "deadline_when" and r["covers"]]
    assert tin and all("siku 15" in r["answer"] for r in tin)
    assert B.tailor("A moja ni 1. B mbili ni 2.", "other") == "A moja ni 1. B mbili ni 2."


def test_adv1_PLANT_a_made_up_sentence_is_not_verbatim():
    r = _answer_row("Hii ni sentensi iliyobuniwa kabisa.", ["Hii ni sentensi iliyobuniwa kabisa."])
    assert "not_verbatim" in B.check_row(r)


def test_adv2_memory_is_exactly_what_production_emits_and_uses_production_strings(built):
    kept, _, _ = built
    from chike.core_v2 import session as S
    rows = [r for r in kept if r["kind"] == "understand" and r.get("history")]
    assert len(rows) > 100
    for r in rows:
        sess = S.new_session(0.0)
        for role, text in r["history"]:
            S.add_turn(sess, role, text, 0.0)
        assert r["messages"][1]["content"] == F.render_user(S.history(sess), r["question"])
        assert all(t in B.PROD_ASSIST for role, t in r["history"] if role == "assistant")
    assert not any("Naomba uniambie" in t or "Karibu, niulize" in t for r in rows for _r, t in r["history"])


def test_adv2_PLANT_an_invented_assistant_turn_is_caught():
    r = _urow("na NSSF je?", hist=[("user", "SDL ni ngapi?"), ("assistant", "Karibu, niulize.")])
    assert "memory_not_production_string" in B.check_row(r)


def test_adv3_PLANT_a_headcount_in_the_question_that_is_in_no_slot_is_caught():
    assert "slot_number_missing" in B.check_row(_urow("Kampuni yenye wafanyakazi 8 inalipa SDL?"))
    ok = B.frame("sdl", "threshold_count", task="applicability", slots={"employee_count": 8}, numbers_raw=["8"])
    assert "slot_number_missing" not in B.check_row(_urow("Kampuni yenye wafanyakazi 8 inalipa SDL?", **ok))
    assert "slot_number_missing" not in B.check_row(_urow("Mwaka 2025 nilianza, namba 0712345678"))


def test_adv3_a_stated_headcount_is_in_the_slots_of_every_kept_row(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "understand" and B._HEADCOUNT_RX.search(x["question"]) and not re.search(r"(?:kati ya|hadi|mpaka|\bau)\s+\d", x["question"])]:
        fr = json.loads(r["messages"][-1]["content"])
        if not (fr["is_out_of_scope"] or fr["is_smalltalk"]):
            assert fr["slots"]["employee_count"] is not None, r["question"]


def test_adv4_vague_messages_carry_no_ask_and_low_confidence(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "negative_number"]
    assert len(rows) >= 20
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert fr["ask_type"] == "other" and fr["task"] == "other" and fr["confidence"] == "low", r["question"]


def test_adv5_6_no_english_label_and_no_broken_acronym_in_any_row(built):
    kept, _, _ = built
    for r in kept:
        assert not re.search(r"\b[a-z][A-Z]{2,}\b", r["question"]), r["question"]
        if r["kind"] == "answer" and r.get("origin") == "template_authored":
            for m in re.finditer(r"\(([^)]*)\)", r["answer"]):
                assert not B._ENGLISH_LABELS.search(m.group(1)) or m.group(0) in " ".join(s["text"] for s in B.SOURCES.values()), r["answer"][:120]


def test_adv5_6_PLANTS_english_label_and_acronym_casing_are_caught():
    r = _answer_row("Sina taarifa ya sehemu ya pili ya swali lako (employment terms).", ["x"])
    r["origin"] = "template_authored"
    assert "english_label" in B.check_row(r)
    assert "acronym_casing" in B.check_row(_urow("habari, sDL inanihusu mimi?"))
    assert B.lcfirst("PAYE yangu ni ngapi?") == "PAYE yangu ni ngapi?" and B.lcfirst("Je, nalipa SDL?") == "je, nalipa SDL?"


def test_adv7_every_polar_question_leads_with_ndiyo_or_hapana(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "answer" and x["covers"] and re.match(r"^(?:\w+,\s+)?je\b", x["question"], re.I)]:
        assert r["answer"].startswith(("Ndiyo.", "Hapana.")), (r["question"], r["answer"][:50])
    for r in [x for x in kept if x["kind"] == "answer" and x.get("polar_lead")]:
        assert r["answer"].startswith(r["polar_lead"] + " ")


def test_adv7_PLANT_a_polar_question_without_a_lead_is_caught():
    src = B.SOURCES["card_003"]["text"]
    assert "polar_no_lead" in B.check_row(_answer_row(src, [src], "Je, SDL inakatwa kwenye mshahara?"))
    assert "polar_no_lead" not in B.check_row(_answer_row("Hapana. " + src, [src], "Je, SDL inakatwa kwenye mshahara?"))


def test_adv8_h07_wording_is_the_natural_line(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "H07" and r["kind"] == "answer"]
    assert rows and all("Linganisha tarehe yako na tarehe hiyo ya mwisho." in r["answer"] and "Sihesabu" not in r["answer"] for r in rows)
    assert all(r["answer"].endswith("Linganisha tarehe yako na tarehe hiyo ya mwisho.") for r in rows if not str(r.get("template", "")).startswith("bank3twin:"))


def test_adv9_stop_requests_are_meta_intent_stop_not_smalltalk_and_exact_words_are_not_rows(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "stop_request"]
    assert len(rows) >= 15
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert fr["meta_intent"] == "stop" and fr["is_smalltalk"] is False
    assert not any(B.norm(r["question"]) in ("acha", "futa", "stop") for r in kept)


def test_adv10_emergency_and_self_harm_are_split(built):
    kept, _, _ = built
    seen = {json.loads(r["messages"][-1]["content"])["safety_intent"] for r in kept if r.get("surface") in ("emergency", "self_harm")}
    assert seen == {"emergency", "self_harm"}
    for r in kept:
        if r.get("surface") == "self_harm":
            assert json.loads(r["messages"][-1]["content"])["safety_intent"] == "self_harm" and r.get("hand_read") is True


def test_adv11_realism_filter_rejects_unnatural_questions_and_generation_suppresses_unrealistic_combos():
    for q in ["bei ya SDL ya wafanyakazi ni ngapi?", "TIN ni asilimia ngapi?", "ninasimamia kampuni ya mtu, nina kampuni ya ujenzi. Annual return inatakiwa lini?", "EFD inakatwa kwa mfanyakazi?"]:
        assert B.realism_reject(q), q
    for q in ["SDL ni asilimia ngapi?", "Nina duka la rejareja. TIN naipataje?"]:
        assert not B.realism_reject(q), q
    total = sum(len(t) for t in L.ASK.values()) * len(L.SUBJECTS)
    ok = sum(1 for tp in L.SUBJECTS for a, t in L.ASK.items() for x in t if B.compat(tp, a, x))
    assert 0.5 * total < ok < total


def test_adv12_no_correction_repeats_the_value_it_corrects(built):
    kept, _, _ = built
    for r in kept:
        fr = json.loads(r["messages"][-1]["content"]) if r["kind"] == "understand" else None
        if fr and fr["is_correction"]:
            prior = set()
            for role, text in r["history"]:
                if role == "user":
                    prior |= V._ints_in(text)
            assert not any(v in prior for v in fr["slots"].values() if v is not None), r["question"]


def test_adv12_PLANT_a_noop_correction_is_caught():
    h = [("user", "PAYE ya mshahara wa 900000 ni ngapi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
    bad = B.frame("paye", "rate_amount", task="compute", fu=True, corr=True, slots={"salary_one_employee": 900000}, numbers_raw=["elfu 900"])
    assert "noop_correction" in B.check_row(_urow("sorry nimekosea, ni elfu 900", hist=h, **bad))


def test_adv13_engine_needs_drive_task_and_missing(built):
    kept, _, _ = built
    rows = [r for r in kept if r["kind"] == "understand" and r.get("template") == "route:sdl"]
    assert rows
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert fr["task"] == "compute" and fr["missing"] == ["payroll_total"], r["question"]
    both = [r for r in kept if r.get("template") == "route:sdl:both"]
    assert both and all(json.loads(r["messages"][-1]["content"])["missing"] == [] for r in both)
    assert B.missing_for("sdl", "applicability", {"employee_count": None}) == ["employee_count"]
    assert B.missing_for("paye", "compute", {"salary_one_employee": None}) == ["salary_one_employee"]
    assert B.missing_for("wcf", "compute", {"payroll_total": None, "salary_one_employee": None}) == ["payroll_total"]


def test_adv13_PLANT_an_sdl_compute_row_that_claims_nothing_is_missing_is_caught():
    bad = B.frame("sdl", "rate_amount", task="compute", slots={"employee_count": 12}, numbers_raw=["12"])
    bad["missing"] = []
    assert "engine_needs" in B.check_row(_urow("Nina wafanyakazi 12, nilipe SDL kiasi gani?", **bad))


def test_adv14_nationality_is_not_jurisdiction(built):
    kept, _, _ = built
    nat = [r for r in kept if r.get("surface") == "nationality_not_jurisdiction"]
    assert len(nat) >= 15
    for r in nat:
        fr = json.loads(r["messages"][-1]["content"])
        assert fr["jurisdiction"] == "mainland" and fr["is_out_of_scope"] is False and fr["topic"] != "other", r["question"]
    oc = [r for r in kept if r.get("surface") == "other_country"]
    assert oc and all(json.loads(r["messages"][-1]["content"])["jurisdiction"] == "other_country" for r in oc)


def test_rows_built_in_the_report_is_kept_plus_dropped_not_a_second_copy_of_ROWS():
    """The report said rows_built = 0 in every version: outputs.py read len(B.ROWS) from its own import of build_dataset, an empty second copy when the builder runs as a script. Drop reasons are exclusive, so built = kept + dropped."""
    import re
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "qwen17", "outputs.py"), encoding="utf-8").read()
    line = next(l for l in src.splitlines() if '"rows_built"' in l)
    assert "len(kept) + sum(dropped.values())" in line and "len(B.ROWS)" not in line.split("#")[0], line
    rep = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datasets", "qwen17", "build_report.json"), encoding="utf-8"))
    assert rep["rows_kept"] > 0


def test_high_churn_statement_approval_expires_after_30_days_and_a_text_edit_voids_it(monkeypatch):
    """BRELA fee statements are HIGH churn: an approval older than 30 days is EXPIRED, not APPROVED (R35: a hold without an expiry lapses). The approval record is PLANTED (the real fee statements await re-approval); the positive control is the same record inside the window."""
    import datetime
    import answer_statements as A
    key = "annual_return_filing_fee"
    stmt = A.parts(A.BATCH_02[key])[0]
    assert "jedwali la ada la BRELA" not in stmt and key in A.CHURN_HIGH   # capture date stripped 2026-12-08 (founder)
    d0 = datetime.date(2026, 12, 5)
    monkeypatch.setattr(A, "approvals", lambda: {"02": {key: {"by": "founder", "date": d0.isoformat(), "number": 40, "text_sha256": A.sha(stmt)}}})
    assert A.approval_state("02", key, stmt, today=d0 + datetime.timedelta(days=30)) == "APPROVED"
    assert A.approval_state("02", key, stmt, today=d0 + datetime.timedelta(days=31)).startswith("EXPIRED")
    assert A.approval_state("02", key, stmt + " x", today=d0).startswith("VOID")
    k2 = "paye_band_2_rate"
    monkeypatch.setattr(A, "approvals", lambda: {"01": {k2: {"by": "founder", "date": d0.isoformat(), "number": 1, "text_sha256": A.sha(A.parts(A.BATCH_01[k2])[0])}}})
    assert A.approval_state("01", k2, A.parts(A.BATCH_01[k2])[0], today=datetime.date(2030, 1, 1)) == "APPROVED"
