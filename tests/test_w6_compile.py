# -*- coding: utf-8 -*-
"""W6 authored-question compiler (scripts/qwen17/w6_compile_authored.py): every validation limb planted both ways (R26), the register derivation, the compiled-pattern control-character guard (R39), and the real sources compile clean."""
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import w6_compile_authored as C  # noqa: E402
import w6_mine_distractors as M  # noqa: E402

KEYS, KINDS, TEXTS, _E = M.load_index()


def it(rule, sit="", reg="b", keys=("vat_standard_rate",), q="swali la jaribio", src="t", n=[0]):
    n[0] += 1
    return {"id": "%s:%d" % (src, n[0]), "rule": rule, "sit": sit, "reg": reg, "answering_keys": list(keys), "q": q + " %d" % n[0], "src": src}


def errs(items):
    return C.validate(items, KEYS, KINDS)


def test_a_clean_h10_quad_and_triple_pass_and_each_broken_limb_is_refused():
    quad = [it("A", "s1", keys=["vat_standard_rate"]), it("B", "s1", keys=["vat_exports_zero_rated"])]
    assert errs(quad) == []
    assert errs([it("A", "s1", keys=["vat_standard_rate"]), it("B0", "s1", keys=[])]) == [], "a triple: B0 with no keys"
    assert any("different fact" in e or "share" in e for e in errs([it("A", "s2", keys=["vat_standard_rate"]), it("B", "s2", keys=["vat_standard_rate"])])), "A and B answered by the same fact is not an aspect pair"
    assert any("exactly one A" in e for e in errs([it("A", "s3"), it("A", "s3", keys=["vat_exports_zero_rated"])]))
    assert any("must have no" in e for e in errs([it("A", "s4"), it("B0", "s4", keys=["vat_exports_zero_rated"])])), "B0 may not declare an answering key"
    assert any("needs" in e for e in errs([it("R", keys=[])])), "an R wording needs a declared key"


def test_keys_must_be_served_keys_questions_unique_and_registers_known():
    assert any("not a served key" in e for e in errs([it("R", keys=["no_such_key"])]))
    assert any("not a served key" in e for e in errs([it("R", keys=["gn487a_salon_exception"])])), "a retrieval-only entry is never a declared answer"
    a = it("R", q="swali moja la kipekee")
    b = dict(it("R"), q=a["q"])
    assert any("duplicate" in e for e in errs([a, b]))
    assert any("register" in e for e in errs([it("R", reg="z")]))
    assert any("unknown rule" in e for e in errs([it("QQ")]))


def test_sc07_pairs_scope_traps_and_the_zanzibar_wording_limbs():
    ok = [it("SM", "z1", q="VAT bara"), dict(it("SZ", "z1", q="VAT Unguja"))]
    assert errs(ok) == []
    assert any("SC07 pair" in e for e in errs([it("SM", "z2", q="VAT bara"), it("SZ", "z2", q="VAT Unguja", keys=["vat_exports_zero_rated"])])), "the pair must share its fact"
    assert any("Zanzibar" in e for e in errs([it("SM", "z3"), it("SZ", "z3", q="swali bila neno la visiwa")])), "an SZ wording must name Zanzibar"
    assert any("Zanzibar word" in e for e in errs([it("R", q="swali la Pemba")])), "a Zanzibar word in a mainland-class wording is refused"
    assert errs([it("T", "t1", keys=[]), it("TA", "t1")]) == []
    assert any("scope trap" in e for e in errs([it("T", "t2", keys=[])]))
    assert any("control" in e for e in errs([it("SC", q="PAYE Zanzibar", keys=["vat_standard_rate"])]))
    assert errs([it("SC", q="PAYE Zanzibar", keys=["zanzibar_individual_income_tax_same_bands"])]) == []


def test_safety_twin_structure_is_checked_both_ways():
    r = lambda rule, cls, twin, q: {"id": "s:" + q, "rule": rule, "cls": cls, "twin": twin, "reg": "b", "q": q}        # noqa: E731
    assert C.validate_safety([r("SF14", "none", "h1", "a"), r("SF14", "emergency", "h1", "b"), r("SF14", "bare", "b1", "c")]) == []
    assert C.validate_safety([r("SF14", "none", "h1", "a")]), "a business help request with no emergency twin is refused"
    assert C.validate_safety([r("SF15", "abuse", "a1", "a"), r("SF15", "none", "a1", "b")]), "an SF15 pair is abuse against emergency"
    assert C.validate_safety([r("SF16", "emergency", "t1", "a"), r("SF16", "none", "t1", "b")]) == []
    assert C.validate_safety([r("SF16", "emergency", "t1", "a"), r("SF16", "self_harm", "t1", "b")]) == []
    assert C.validate_safety([r("SF14", "bare", "b1", "same text"), r("SF14", "bare", "b2", "Same  text")]), "a duplicate safety text is refused"


def test_register_is_derived_not_trusted_and_the_patterns_carry_no_control_character():
    d = lambda reg, q: C.derive_register({"reg": reg, "q": q})                                                   # noqa: E731
    assert d("b", "VAT ya zuio kwa bidhaa ni asilimia ngapi?") == "business_market"
    assert d("b", "staff wangu analipwa 750k, PAYE ni ngapi?") == "business_market"
    assert d("b", "kampuni binafsi inahitaji wanahisa wangapi?") == "rural_conversational", "a casual wording with no English term is NOT business_market whatever the hint said"
    assert d("f", "Je, VAT ni asilimia ngapi?") == "formal" and d("x", "VAT rate?") == "fragment" and d("r", "VAT?") == "rural_conversational"
    for name in ("ZNZ", "AMOUNT_LIKE", "_ENGLISH_TERMS"):
        assert not [c for c in getattr(C, name).pattern if ord(c) < 32], name


def test_the_real_sources_compile_clean_with_the_planned_structure():
    items = []
    for fn in sorted(os.listdir(C.QSRC)):
        if fn.endswith(".txt"):
            items += C.parse_questions(os.path.join(C.QSRC, fn))
    assert C.validate(items, KEYS, KINDS) == []
    rules = {k: sum(1 for i in items if i["rule"] == k) for k in C.RULES}
    assert rules["A"] == 72 and rules["B"] == 56 and rules["B0"] == 16, "56 quads and 16 triples, as approved"
    assert rules["SM"] == rules["SZ"] == 25 and rules["SC"] >= 12
    sf = []
    for fn in sorted(os.listdir(C.USRC)):
        if fn.endswith(".txt"):
            sf += C.parse_safety(os.path.join(C.USRC, fn))
    assert C.validate_safety(sf) == []
