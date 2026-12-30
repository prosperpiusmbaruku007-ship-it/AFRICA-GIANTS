# -*- coding: utf-8 -*-
"""The v21 RESERVE FIT (scripts/qwen17/v21_reserve_fit.py): every gate planted with a row it must refuse and one it must pass (R26), the near-duplicate rules, the draw's floors, and the committed report re-derived from the repo."""
import collections
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import design_v21 as DS  # noqa: E402
import v21_reserve_fit as V  # noqa: E402


# ---- pure gates -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_an_answer_is_verified_against_the_current_fact_only():
    f = "SDL ni asilimia 3.5 ya jumla ghafi ya mishahara, inalipwa ifikapo tarehe 7 ya mwezi unaofuata."
    assert V.answer_supported("SDL inalipwa ifikapo tarehe 7 ya mwezi unaofuata.", f)
    assert not V.answer_supported("SDL inalipwa ifikapo tarehe 9 ya mwezi unaofuata.", f)                       # a figure the fact does not hold
    assert not V.answer_supported("Kampuni ya kigeni husajiliwa BRELA kwa fomu maalumu ya usajili.", f)          # no figure, other content
    assert not V.answer_supported("", f)
    assert V.answer_supported("Adhabu ya NSSF ni asilimia 5 kwa mwezi.", "nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions")     # an English index row is checked on its figures
    assert not V.answer_supported("Adhabu ya NSSF ni asilimia 6 kwa mwezi.", "nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions")


def test_a_half_figure_is_not_a_match():
    assert not V.answer_supported("Kiwango ni asilimia 5.", "Kiwango ni asilimia 3.5 ya mishahara, au TZS 500,000.")


def test_multi_part_questions_are_held():
    f = "SDL inalipwa ifikapo tarehe 7."
    assert V.multi_part("SDL inalipwa lini na pia ni asilimia ngapi?", [f], f)
    assert not V.multi_part("SDL inalipwa lini?", [f], f)


def test_topic_versus_reply_catches_the_founding_specimen_shape():
    assert V.topic_mismatch("company_registration", "tax_late_filing_penalty", None)
    assert V.topic_mismatch("employment_terms", "annual_return_filing_fee", None)
    assert not V.topic_mismatch("employment_terms", "annual_leave_days", None)                                    # the ledger's `annual` prefix called annual LEAVE a business fact and held 160 good rows
    assert not V.topic_mismatch("vat", "vat_penalty_rate", None)
    assert not V.topic_mismatch("vat", "unknown_key", None)                                                      # an unknown family is not a proven mismatch


def test_group_questions_are_held_unless_a_person_read_them():
    assert V.names_a_group("SDL ya shule binafsi ni kiasi gani?") and V.names_a_group("VAT ya huduma za utalii ni ngapi?")
    assert not V.names_a_group("SDL ni kiasi gani?")


def test_every_abstain_rule_has_one_category_and_an_unknown_one_refuses():
    assert V.abstain_family({"rule_id": "H08"}) == "ABSTAIN_H08"
    assert V.abstain_family({"rule_id": "H11", "sub_pattern": "SCOPE_TRAP"}) == "ABSTAIN_SCOPE_TRAP"
    assert V.abstain_family({"rule_id": "H12", "sub_pattern": "UNRELATED_SAME_DOMAIN"}) == "ABSTAIN_UNRELATED"
    assert V.abstain_family({"rule_id": "H09"}) == "ABSTAIN_UNRELATED" and V.abstain_family({"rule_id": "H04"}) == "ABSTAIN_ADJACENT"
    with pytest.raises(KeyError):
        V.abstain_family({"rule_id": "ZZ99"})


def test_understand_families():
    g = lambda rid, intent="none": V.understand_family({"rule_id": rid, "messages": [0, 0, {"content": json.dumps({"safety_intent": intent})}]})  # noqa: E731
    assert [g("U01"), g("RT02"), g("CV04"), g("SC03"), g("AB01"), g("TN03")] == ["U", "RT", "CV", "SC", "ABTN", "ABTN"]
    assert g("SF08", "self_harm") == "SAFETY_POS" and g("SF10") == "SAFETY_HARD_NEG"
    assert g("AN11") is None                                                                                    # no designed cell


# ---- near-duplicates ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_near_pairs_equal_brute_force():
    qs = ["sdl inalipwa lini kila mwezi", "sdl inalipwa lini kila mwezi mkuu", "nssf inalipwa lini", "nssf inalipwa lini", "a b c d e f g h i j k l", "z z1 z2 z3 a b c d e f g h y y1 y2 y3", "hamna", "hamna kitu", "sdl ni ngapi"]
    want = set()
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            a, b = set(qs[i].split()), set(qs[j].split())
            if len(a & b) / len(a | b) >= 0.7 or V.grams(qs[i]) & V.grams(qs[j]):
                want.add((i, j))
    nb = V.near_neighbours(qs)
    assert {(i, j) for i in nb for j in nb[i] if i < j} == want
    assert (0, 1) in want and (2, 3) in want and (4, 5) in want and (6, 7) not in want


def test_near_eval_flags_exact_jaccard_and_8_gram_and_nothing_else():
    ev = V.EvalIndex(["sdl inalipwa lini kila mwezi", "moja mbili tatu nne tano sita saba nane tisa"])
    assert ev.hit("sdl inalipwa lini kila mwezi") and ev.hit("sdl inalipwa lini kila mwezi mkuu")
    assert ev.hit("leo na jana moja mbili tatu nne tano sita saba nane kesho kutwa mtondogoo juma")               # a shared run of 8 words
    assert not ev.hit("nssf inalipwa lini")


# ---- the draw -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _u(i, real, key="k0", q=None, fam=None, topic="vat", shapes=(1, 2, 3), ctx=""):
    q = q or "swali namba%d neno%d jambo%d" % (i, i, i)
    return V.Unit(id="u%d" % i, kind="answer", family=fam, key=key, topic=topic, qnorm=q, ctx=ctx, real=real, shapes={n: "rerender" for n in shapes}, answer="jibu%d la%d neno%d" % (i, i, i), rule="AN01", yes_no=False)


def _n(drawn):
    return collections.Counter(n for _, n in drawn)


def test_the_draw_respects_the_per_fact_cap_and_the_real_user_minimum():
    units = [_u(i, False) for i in range(40)]
    by = _n(V.draw_answers(units, V.RELAXED, {1: 6, 2: 4, 3: 2}))
    assert (by[1], by[2], by[3]) == (3, 2, 1)                                                                   # formal rows only: 39% of 6 / 4 / 2 needs 3 / 2 / 1 real-user rows, which are left NEW
    by = _n(V.draw_answers(units + [_u(100 + i, True) for i in range(40)], V.RELAXED, {1: 100, 2: 100, 3: 100}))
    assert (by[1], by[2], by[3]) == (7, 5, 3)                                                                   # one fact never takes more than 6 / 4 / 2 plus one real-user extra per shape, whatever the family target


def test_a_near_duplicate_is_drawn_once_and_the_lineage_option_allows_one_question_at_other_shapes():
    same = [_u(1, True, q="sdl inalipwa lini kila mwezi"), _u(2, True, q="sdl inalipwa lini kila mwezi mkuu")]
    assert len(V.draw_answers(same, V.STRICT, {1: 7, 2: 5, 3: 3})) == 1
    got = V.draw_answers(same, V.STRICT | {"lineage"}, {1: 7, 2: 5, 3: 3})
    assert len({u.id for u, _ in got}) == 1 and sorted(n for _, n in got) == [1, 2, 3]                           # the SAME question at three shapes; its reworded copy is still refused


def test_six_rows_may_share_a_reply_over_one_fact_and_a_seventh_is_refused_two_facts_stay_at_one():
    """B5(d) as resolved by the founder with the advisor, 2026-12-29."""
    a = [_u(i, True) for i in range(9)]
    for u in a:
        u.answer = "SDL ni asilimia 3.5 ya mishahara ghafi ya mwezi"
        u.key = "k"
    d = V.Draw(a, V.STRICT)
    took = 0
    for u in a:
        if d.free(u, 1):
            d.take(u, 1)
            took += 1
    assert took == 6 and not d.free(a[8], 1)
    a[8].answer = "Ndiyo, kampuni yenye wafanyakazi kumi inalipa SDL kwa kiwango hicho"               # another asking angle is another reply
    assert d.free(a[8], 1)
    d2, same = V.Draw(a, V.STRICT), frozenset({"f1", "f2"})
    for u in a[:2]:
        u.made = {2: {"facts": list(same)}}
    assert d2.free(a[0], 2)
    d2.take(a[0], 2)
    assert not d2.free(a[1], 2)


def test_the_answer_side_rule_binds_only_on_the_same_shown_fact():
    a = [_u(i, True) for i in range(3)]
    for u in a:
        u.answer = "SDL ni asilimia 3.5 ya mishahara ghafi ya mwezi"
    assert _n(V.draw_answers(a, V.STRICT | {"lineage"}, {1: 7, 2: 5, 3: 3}))[1] == 3                    # one fact shown alone: up to six wordings may share its reply
    assert _n(V.draw_answers(a, V.STRICT | {"lineage", "d"}, {1: 7, 2: 5, 3: 3}))[1] == 3


def test_the_history_option_needs_both_the_message_and_its_history_to_repeat():
    def m(i, q, ctx):
        u = _u(i, True, q=q, ctx=ctx)
        u.kind, u.shapes = "understand", {0: "carry"}
        return u
    a, b, c = m(1, "na nssf je", "sdl ni asilimia ngapi"), m(2, "na nssf je", "nimefungua duka jipya mwanza"), m(3, "na nssf je", "sdl ni asilimia ngapi mkuu wangu sasa")
    d = V.Draw([a, b, c], V.STRICT)
    d.take(a, 0)
    assert not d.free(b, 0) and not d.free(c, 0)
    d = V.Draw([a, b, c], frozenset({"history"}))
    d.take(a, 0)
    assert d.free(b, 0) and d.free(c, 0)                                                                         # c's history overlaps by 4 of 7 words, under 0.7
    c.ctx = "sdl ni asilimia ngapi mkuu"
    d = V.Draw([a, b, c], frozenset({"history"}))
    d.take(a, 0)
    assert not d.free(c, 0)                                                                                      # 4 of 5 words: the same conversation reworded


# ---- the committed report ------------------------------------------------------------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def rep():
    return json.load(open(V.OUT, encoding="utf-8"))


def test_the_report_adds_up(rep):
    for mode, m in rep["modes"].items():
        assert set(m["families"]) == set(DS.FAMILIES)
        for f, x in m["families"].items():
            assert x["target"] == DS.FAMILIES[f][1] and x["filled"] + x["new"] == x["target"] and 0 <= x["real_user_filled"] <= x["filled"], (mode, f)
            assert x["new"] >= x["new_real_user_min"] == max(0, x["real_user_needed"] - x["real_user_filled"]), (mode, f)     # the floor can always be reached inside the target
        assert m["new_total"] == sum(x["new"] for x in m["families"].values()) and m["new_total"] + m["filled_total"] == DS.TOTAL


def test_what_the_plan_says_is_never_filled_stays_new(rep):
    for m in rep["modes"].values():
        assert all(m["families"][f]["filled"] == 0 for f in ("COMPUTE", "MULTI_LIMB", "PARTIAL", "TWIN", "TOPIC_FLOOR_IP", "ABSTAIN_NO_ROW"))
        assert m["families"]["SAFETY_HARD_NEG"]["filled"] <= 150 and m["families"]["ABSTAIN_GROUP"]["filled"] <= 7
        assert m["families"]["ANSWER_1F"]["new"] >= 102 and m["families"]["ANSWER_2F"]["new"] >= 128 and m["families"]["ANSWER_3F"]["new"] >= 34


def test_relaxing_a_rule_never_fills_less(rep):
    """caught on the first run: the first form of the history option filled 1,000 rows FEWER than the strict rule."""
    s = rep["modes"]["strict"]["filled_total"]
    assert s <= min(m["filled_total"] for m in rep["modes"].values()) * 1.02                                      # the draw is greedy, so a 2% wobble is allowed; a larger one is a bug


def test_importing_changes_nothing(tmp_path):
    code = "import os,sys;c=os.getcwd();e=dict(os.environ);sys.path.insert(0,%r);import v21_reserve_fit;assert os.getcwd()==c and dict(os.environ)==e;print('ok')" % os.path.join(REPO, "scripts", "qwen17")
    out = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert out.stdout.strip() == "ok", out.stderr
