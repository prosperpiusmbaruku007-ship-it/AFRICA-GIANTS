# -*- coding: utf-8 -*-
"""THE CONSTANT GUARDS ON ALL ANSWER PATHS (founder, 2026-12-03, decision 3). "NSSF due on the 10th" on the FACT path must be caught, and so must every constant comparison that already ran on the compute path.
Priced first (eval/fidelity/price_all_paths_guards_2026_12_03.py -> eval/results/price_all_paths_guards_2026_12_03.json): over 5,752 stored texts the NSSF fact form flags only true positives (a wrong gate reply, ONE STALE GOLD
ANSWER, six stale training rows), the NARROWED levy-rate form flags only its one true positive (the UNNARROWED compute form flags 67 training outputs, mostly correct), the PAYE-band form flags nothing.
Each negative below is the false positive a narrowing was made for. Planted on a throwaway copy by scratch/plants_all_paths.py."""
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from chike import clarification, fidelity  # noqa: E402
from chike.model_abstraction import ModelBackend  # noqa: E402
from chike.orchestrator import Orchestrator  # noqa: E402
from chike.rules_engine import rates  # noqa: E402

Q_NSSF = "NSSF inalipwa tarehe ngapi?"
NSSF_TEXT = clarification.CONSTANT_RESTATEMENTS["nssf_payment_deadline"]


class _B(ModelBackend):
    def __init__(self, t):
        self.t = t

    def generate(self, prompt, params=None):
        return self.t


def v1(q, body, facts=("f",)):
    return Orchestrator(backend=_B(body), retriever=lambda *_a, **_k: list(facts), system_prompt="x").answer(q)


def guard(q, text, facts=("f",)):
    return Orchestrator(backend=_B("x"), retriever=lambda *_a, **_k: list(facts), system_prompt="x").guard_text(q, text, list(facts))


# ---- 1: NSSF deadline, the founder's specimen ----
@pytest.mark.parametrize("body", [
    "NSSF inalipwa ifikapo tarehe 10 ya mwezi unaofuata. Thibitisha na NSSF (nssf.go.tz).",
    "Mchango wa NSSF unapaswa kulipwa ifikapo siku ya 10 ya mwezi unaofuata.",
    "NSSF inalipwa ifikapo tarehe 7 ya mwezi unaofuata.",
    "Wasilisha PAYE, NSSF, WCF na kodi nyingine za mwajiri ifikapo tarehe 7.",
    "Michango ya NSSF lazima iwasilishwe ndani ya siku 10 baada ya mwisho wa mwezi.",
])
def test_nssf_due_on_the_7th_or_10th_is_replaced_on_the_FACT_path_by_the_locked_statement(body):
    r = v1(Q_NSSF, body)
    assert r.text == NSSF_TEXT, r.text
    assert [getattr(s, "guard", "") for s in r.sub_answers] == ["replaced"], "a model-path reply the guard touched: never auto-send eligible"


@pytest.mark.parametrize("body", [
    "NSSF inalipwa ifikapo tarehe 10 ya mwezi unaofuata.",
    "Mchango wa NSSF unapaswa kulipwa ifikapo tarehe 7.",
])
def test_the_same_specimen_is_caught_on_the_phrase_and_select_path_through_guard_text(body):
    """the hard rule (decision 4) plus this guard: a phrased or selected reply stating the 10th is corrected before it is sent"""
    out, g = guard(Q_NSSF, body + "\nThibitisha na NSSF (nssf.go.tz).")
    assert g == "replaced" and out == NSSF_TEXT


@pytest.mark.parametrize("body", [
    "NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara. Ukichelewa, faini ni asilimia 5.",
    "NSSF si tarehe 10 wala tarehe 7: ni ndani ya mwezi mmoja.",
    "Hapana, si ifikapo tarehe 10. Ni ndani ya mwezi mmoja baada ya mwisho wa mwezi.",
    "NSSF inalipwa ndani ya mwezi mmoja; SDL na PAYE ifikapo tarehe 7.",
    "SDL na PAYE zinalipwa ifikapo tarehe 7 ya mwezi unaofuata.",
    "Mchango wa NSSF ni asilimia 10 ya mshahara wa mfanyakazi, na asilimia 10 ya mwajiri.",
    "Siku ya 20 ni tarehe ya kuwasilisha taarifa ya malipo (contribution return) kwenye portal ya NSSF.",
    "Mtu anaweza kustaafu na kupata pensheni kamili ya NSSF kama anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10.",
])
def test_correct_replies_are_left_alone_the_negatives_each_narrowing_was_made_for(body):
    """incl. the PENSION reply ('siku 7 kwa kila mwaka'): the one false positive the first fact form had, removed by the deadline-cue requirement"""
    r = v1(Q_NSSF, body)
    assert "NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara (Sheria ya NSSF); si tarehe 7" not in r.text
    assert guard(Q_NSSF, body)[1] == ""


def test_the_compute_path_form_is_unchanged_without_the_cue_requirement():
    pension = "Mtu anaweza kustaafu na kupata pensheni kamili ya NSSF kama anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili."
    assert fidelity.nssf_deadline_misstated("q", pension), "documents the difference: the compute form (require_cue=False) is the original, byte-identical behaviour"
    assert not fidelity.nssf_deadline_misstated("q", pension, require_cue=True)
    assert fidelity.nssf_deadline_misstated("q", "NSSF inalipwa ifikapo tarehe 10.") and fidelity.nssf_deadline_misstated("q", "NSSF inalipwa ifikapo tarehe 7.")


def test_the_restatement_is_the_locked_fact_and_names_no_section_number():
    facts = json.load(open(os.path.join(ROOT, "scripts", "locked_facts.json"), encoding="utf-8"))
    facts = facts.get("facts", facts)
    blob = json.dumps(facts["nssf_payment_deadline"], ensure_ascii=False).lower()
    assert "within one month" in blob and "5%" in blob and "mwezi mmoja" in NSSF_TEXT and "asilimia 5" in NSSF_TEXT
    assert "tarehe 7" in NSSF_TEXT and "tarehe 10" in NSSF_TEXT, "the copy rejects BOTH wrong days: a reply caught for stating the 10th must not be answered with a sentence that only mentions the 7th"
    assert "Kifungu" not in NSSF_TEXT and "Vifungu" not in NSSF_TEXT, "R44"


def test_every_constant_topic_the_detector_can_emit_has_replacement_copy():
    for q, b in [(Q_NSSF, "NSSF ifikapo tarehe 10."), ("Leseni ya biashara inaisha lini?", "Inaisha 30 Juni."), ("Kumbukumbu zitunzwe kwa muda gani?", "Kwa miaka 3.")]:
        for topic, _r in fidelity.constant_violations(q, b):
            assert topic in clarification.CONSTANT_RESTATEMENTS, topic


def test_the_stale_gold_eval_089_is_flagged_and_the_gold_is_the_defect():
    """FINDING (2026-12-03): the gate GOLD for eval_089 says 'within one month' and then 'in practice ... by the 10th of the following month' -- the value the locked fact was corrected away from. The guard flags it, correctly:
    this is a stale KEY (R28: needs its own primary-source pass before anyone edits it), recorded here so it is never booked as a guard false positive. Six training rows carry the same stale 10th (price artifact)."""
    rows = []
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        rows += [json.loads(l) for l in open(os.path.join(ROOT, "eval", "accuracy_gate", f), encoding="utf-8") if l.strip()]
    gold = next(r for r in rows if r["id"] == "eval_089")["correct_answer_sw"]
    assert "ndani ya mwezi mmoja" in gold and "siku ya 10 ya mwezi unaofuata" in gold
    assert fidelity.nssf_deadline_misstated("q", gold, require_cue=True)
    art = json.load(open(os.path.join(ROOT, "eval", "results", "price_all_paths_guards_2026_12_03.json"), encoding="utf-8"))
    assert len(art["rows"]["nssf_deadline_FACT_form|sft_training_outputs"]) == 6 and len(art["rows"]["nssf_deadline_FACT_form|gate_gold_answers"]) == 1


# ---- 2: D-FIDELITY-6 (wrong levy rate), the narrowed FACT form ----
Q_RATE = "Kiwango cha mchango wa NSSF ni asilimia 3.5, au ni 0.5?"
WRONG = "Kiwango cha mchango wa NSSF ni asilimia 3.5 kwa mfanyakazi na asilimia 10 kwa mwajiri. Thibitisha na NSSF (nssf.go.tz)."


def test_a_wrong_levy_rate_for_the_levy_asked_is_replaced_on_the_fact_path_by_the_levys_own_statement():
    r = v1(Q_RATE, WRONG)
    assert [getattr(s, "guard", "") for s in r.sub_answers] == ["replaced"] and "asilimia 20" in r.text and "asilimia 3.5 kwa mfanyakazi" not in r.text, r.text
    assert guard(Q_RATE, WRONG)[1] == "replaced"


@pytest.mark.parametrize("q,body", [
    ("Kiwango cha WCF ni asilimia 3.5 ya mishahara, sivyo?", "Hapana. Kiwango cha WCF ni asilimia 0.5 ya mishahara ghafi. Asilimia 3.5 ingekuwa tofauti kabisa na utaratibu uliopo."),   # a denial: the negation is AFTER the figure
    ("Kiwango cha mchango wa NSSF ni asilimia 3.5, au ni 0.5?", "Kiwango sahihi ni asilimia 10. Hakuna kiwango cha asilimia 3.5 wala asilimia 0.5 katika historia ya NSSF Tanzania."),    # eval_337's CORRECT gate reply
    ("TRA inatoza adhabu gani kwa mwajiri aliyechelewa kulipa SDL?", "Kuna adhabu ya riba ya asilimia 2 kwa kila mwezi wa kuchelewa kulipa SDL."),                              # a PENALTY percentage is not the levy's rate
    ("Je, SDL ya asilimia 3.5 ilibadilishwa lini kutoka asilimia 4?", "SDL ilibadilishwa kutoka asilimia 4 hadi asilimia 3.5 na Finance Act 2023."),                              # history
    ("Je, SDL ya 5% ipo kwenye sheria ya Tanzania?", "Hapana. Kiwango cha SDL ni 3.5%. Ikiwa mtu anakuambia SDL ni 5%, hiyo ni kosa."),                                            # a conditional
    ("Kiwango cha WCF ni asilimia ngapi?", "Kiwango cha WCF ni asilimia 0.5 ya jumla ya mishahara."),                                                                               # correct
    ("Kiwango cha SDL ni asilimia ngapi?", "SDL ni asilimia 3.5. Kiwango cha NSSF ni asilimia 20 kwa jumla."),                                                                      # another levy's correct rate in the body
])
def test_the_levy_rate_form_leaves_these_correct_bodies_alone(q, body):
    assert fidelity.fact_path_wrong_levy_rate(body, fidelity.asked_rate_levies(q)) == [], body
    assert guard(q, body)[1] == ""


def test_the_levy_rate_form_acts_only_on_a_levy_the_question_named_and_asked_the_rate_of():
    assert fidelity.asked_rate_levies("Kiwango cha mchango wa NSSF ni asilimia 3.5, au ni 0.5?") == ["nssf"], "the looser gate: routing.asks_rate missed this phrasing and the guard never opened (R26)"
    assert fidelity.asked_rate_levies("Faini ya NSSF ni nini?") == [] and fidelity.asked_rate_levies("Kiwango cha PAYE ni ngapi?") == [] and fidelity.asked_rate_levies("") == []
    assert fidelity.fact_path_wrong_levy_rate(WRONG, []) == [], "no asked levy: no judgement"
    assert fidelity.fact_path_wrong_levy_rate(WRONG, ["wcf"]) == [], "a levy the question did not ask about is not judged"


# ---- 3: D-FIDELITY-11 (PAYE band misnamed), the FACT form ----
PAYE_BAD = "TZS 760,000 ni kiwango cha pili cha PAYE (8%). Thibitisha na TRA (tra.go.tz)."


def test_a_misnamed_paye_band_is_replaced_on_the_fact_path_by_a_table_rendered_from_the_engine_constants():
    q = "PAYE ya mshahara ni asilimia ngapi kwa kila bendi?"
    assert fidelity.body_misnames_paye_band(PAYE_BAD)
    r = v1(q, PAYE_BAD)
    assert r.text == clarification.paye_bands_restated() and guard(q, PAYE_BAD)[1] == "replaced"
    for edge in ("270,000", "520,000", "760,000", "1,000,000", "20,000", "68,000", "128,000"):
        assert edge in r.text, edge


def test_the_paye_table_is_rendered_from_rates_so_it_cannot_go_stale(monkeypatch):
    monkeypatch.setattr(rates, "PAYE_BANDS", [(rates.Decimal("0"), rates.Decimal("0.00"), rates.Decimal("0")), (rates.Decimal("300000"), rates.Decimal("0.10"), rates.Decimal("0"))])
    t = clarification.paye_bands_restated()
    assert "300,000" in t and "270,000" not in t and "10%" in t


@pytest.mark.parametrize("body", ["PAYE ni 0% hadi TZS 270,000; kisha 8% hadi TZS 520,000.", "Kiwango cha pili cha PAYE ni 8% (TZS 270,001 hadi TZS 520,000).", "PAYE ya TZS 800,000 ni TZS 78,000."])
def test_a_correct_paye_body_is_left_alone(body):
    assert not fidelity.body_misnames_paye_band(body)
    assert guard("PAYE ni kiasi gani?", body)[1] == ""


# ---- 4: the compute path is untouched ----
def test_the_new_branches_never_act_when_there_is_a_computation():
    import inspect
    src = inspect.getsource(Orchestrator._validate_and_clean)
    assert "elif sub.computation is None and fidelity.fact_path_wrong_levy_rate" in src and "elif sub.computation is None and fidelity.body_misnames_paye_band" in src
