# -*- coding: utf-8 -*-
"""v21 PC1: a question with several limbs shows a fact for EACH limb, inside the unchanged cap of three; a single-limb question keeps exactly its old selection."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from chike.core_v2 import phrase as PH                                          # noqa: E402

Q2 = "Mtu anapata pensheni ya NSSF akiwa na umri gani na michango ya miezi mingapi?"
Q3 = "Kama mgeni je naweza kufanya biashara ya jumla na je adhabu yangu ni ngapi na je raia aliyenisaidia anaadhibiwa?"
Q1 = "NSSF inalipwa lini?"


class Ans:
    """retrieval stub: `whole` for the full question, `by` for a limb containing the key."""

    def __init__(self, question, whole, by):
        self.q, self.whole, self.by, self.calls = question, whole, by, []

    def retrieve_scored(self, q):
        self.calls.append(q)
        if q == self.q:
            return self.whole
        return next((v for k, v in self.by.items() if k in q), [])


class Core:
    def phrase_json(self, messages, schema, n):
        self.user = messages[-1]["content"]
        return json.dumps({"covers": True, "answer": "Jibu."})


WHOLE = [("fact A", 0.90), ("fact B", 0.89), ("fact C", 0.885), ("fact D", 0.88)]


def _shown(q, whole, by):
    a, c = Ans(q, whole, by), Core()
    out = PH.run(c, a, q, [q])
    assert out["kind"] == "phrased", out
    return [ln[3:] for ln in c.user.splitlines() if ln[:2] in ("1.", "2.", "3.", "4.")], out, a


def test_two_limbs_the_second_fact_at_rank_four_is_shown():
    shown, out, _ = _shown(Q2, WHOLE, {"umri gani": [("fact A", 0.9)], "miezi mingapi": [("fact D", 0.91)]})
    assert "fact D" in shown and shown[0] == "fact A" and len(shown) <= PH.MAX_FACTS
    assert set(shown) <= set(out["facts"]), "the reviewer sees every fact the writer saw (R41)"


def test_two_limbs_a_fact_outside_the_whole_questions_top_four_is_shown():
    shown, out, _ = _shown(Q2, WHOLE, {"umri gani": [("fact A", 0.9)], "miezi mingapi": [("fact Z", 0.88)]})
    assert "fact Z" in shown and "fact Z" in out["facts"]


def test_three_limbs_fill_the_cap_and_the_cap_does_not_grow():
    shown, _, _ = _shown(Q3, WHOLE, {"biashara ya jumla": [("L1", 0.9)], "adhabu yangu": [("L2", 0.9)], "raia aliyenisaidia": [("L3", 0.9)]})
    assert shown == ["L1", "L2", "L3"] and PH.MAX_FACTS == 3


def test_a_single_limb_question_keeps_its_old_selection_and_makes_one_lookup():
    shown, _, a = _shown(Q1, WHOLE, {})
    assert shown == PH.select_facts(WHOLE, PH.DEFAULT_MIN_SCORE)[0] == ["fact A", "fact B", "fact C"]
    assert a.calls == [Q1]


def test_a_limb_below_the_floor_adds_nothing():
    shown, _, _ = _shown(Q2, WHOLE, {"umri gani": [("fact A", 0.9)], "miezi mingapi": [("noise", 0.5)]})
    assert shown == ["fact A", "fact B", "fact C"]


def test_a_failed_limb_lookup_keeps_the_old_selection():
    class Bad(Ans):
        def retrieve_scored(self, q):
            if q != self.q:
                raise RuntimeError("down")
            return self.whole
    c = Core()
    out = PH.run(c, Bad(Q2, WHOLE, {}), Q2, [Q2])
    assert out["kind"] == "phrased" and "fact C" in c.user


def test_limbs_of():
    l2 = PH.limbs_of(Q2)
    assert len(l2) == 2 and "umri gani" in l2[0] and "miezi mingapi" in l2[1] and "NSSF" in l2[1], "a limb with no subject carries the question's"
    assert len(PH.limbs_of(Q3)) == 3
    short = PH.limbs_of("PAYE inalipwa kiasi gani na lini?")
    assert short == ["PAYE inalipwa kiasi gani", "PAYE inalipwa lini?"]
    assert PH.limbs_of("Kodi ya awali hulipwa kwa awamu ngapi na katika miezi ipi?")[1] == "Kodi ya awali hulipwa kwa awamu katika miezi ipi?"
    assert PH.limbs_of(Q3)[1].startswith("mgeni: "), "the asker named once governs every limb"
    for one in (Q1, "Nani anatakiwa kulipa SDL na WCF?", "Naweza kudai VAT ya simu na mtandao?", "Mshahara wa chini wa mlinzi na mpishi ni kiasi gani?",
                "Nina duka na wafanyakazi 3, nalipa SDL kiasi gani?", ""):
        assert PH.limbs_of(one) == ([one] if one else []), one


def test_blast_radius_on_the_400_gate_questions_is_these_rows():
    """R12c: every other row has one limb, so its selection is byte-identical (the test above). The nine are measured in the Kaggle replay."""
    rows = json.load(open(os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json"), encoding="utf-8"))["rows"]
    assert sorted(r["id"] for r in rows if len(PH.limbs_of(r["question_sw"])) > 1) == ["eval_" + n for n in ("080", "117", "120", "159", "235", "238", "332", "395", "400")]
