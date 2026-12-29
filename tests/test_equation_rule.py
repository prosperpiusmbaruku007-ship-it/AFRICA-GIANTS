# -*- coding: utf-8 -*-
"""The equation rule (founder, 2026-12-29), alone and inside the audit: a derived figure stands only as the recomputed result of an equation the reply states."""
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import audit_dataset as AD  # noqa: E402
import equation_rule as EQ  # noqa: E402

F = ["Ushuru wa huduma ni asilimia 0.25 ya mauzo."]
Q = "mauzo ni milioni 60, ushuru wa huduma ni sh ngapi"
GOOD = "Ushuru wa huduma ni asilimia 0.25 ya mauzo: 0.25% × TZS 60,000,000 = TZS 150,000."


def row(reply, q=Q, facts=F):
    return {"id": "planted", "kind": "answer", "covers": True, "question": q, "facts": facts, "answer": reply}


def refused(r):
    return [n[:3] for n, fn in AD.CHECKS if n[:4] in ("A1_a", "A17_", "A25_") and fn(r, None)]


@pytest.mark.parametrize("reply,ok", [
    (GOOD, True),
    (GOOD + " Hivyo unalipa TZS 150,000.", True),
    (GOOD.replace("150,000", "160,000"), False),                                           # a wrong result
    (GOOD.replace("0.25% ×", "0.35% ×").replace("150,000", "210,000"), False),              # a rate from nowhere
    (GOOD.replace("60,000,000 = TZS 150,000", "80,000,000 = TZS 200,000"), False),          # an amount nobody typed
    ("Ushuru wa huduma ni TZS 150,000.", False),                                            # the right figure, no equation
    (GOOD + " Faini ni TZS 9,000.", False),                                                 # a loose figure beside a right equation
])
def test_the_audit_takes_a_derived_figure_only_from_a_proven_equation(reply, ok):
    assert (refused(row(reply)) == []) == ok, refused(row(reply))


def test_a_wrong_equation_is_refused_even_when_every_figure_is_in_the_facts():
    facts = ["Asilimia 5 ya TZS 1,000 au TZS 70."]
    assert "A25" in refused(row("Ni 5% × TZS 1,000 = TZS 70.", q="ni ngapi", facts=facts))


def test_an_invented_claim_beside_a_right_equation_is_still_refused():
    assert "A17" in refused(row(GOOD + " Halmashauri hufunga maduka yanayochelewa kulipa alfajiri."))


def test_a_question_figure_alone_does_not_pass_without_an_equation():
    assert "A1_" in refused(row("Mauzo ni TZS 60,000,000."))


def test_order_of_operations_chains_and_division_by_zero():
    assert EQ.equations("TZS 20,000 + 20% × TZS 120,000 = TZS 44,000")[0][2] is True
    assert EQ.equations("TZS 20,000 + 20% × TZS 120,000 = TZS 28,000")[0][2] is False
    assert EQ.equations("10 ÷ 0 = 10")[0][2] is False
    got, why = EQ.check("nina 9", ["7 na 3"], "9 − 7 = 2, kisha 3 × 2 = 6.")
    assert why is None and got == {"2", "6"}


def test_the_committed_v20_dataset_gets_the_same_verdicts_as_before():
    import json
    n = 0
    for f in ("train.jsonl", "valid.jsonl"):
        with open(os.path.join(REPO, "datasets", "qwen17_v20", f), encoding="utf-8") as h:
            for ln in h:
                r = json.loads(ln)
                if r["kind"] == "answer" and r.get("covers"):
                    n += 1
                    assert not [x for x in refused(r) if x == "A25"], r["id"]
    assert n > 1000


def test_a_band_row_quoted_from_the_fact_is_a_range_not_a_subtraction():
    import equation_rule as EQ
    fact = "Ngazi: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000."
    assert EQ.check("PAYE", [fact], fact) == (set(), None)
    assert EQ.check("PAYE", [fact], "520,000-270,000 = 8% ya kinachozidi 270,000.")[1]                     # not the fact's own text
    assert EQ.check("PAYE", ["270,001 - 520,000 = 8%"], "270,001 - 520,000 = 8%")[1]                       # a spaced minus is a subtraction even when quoted
