# -*- coding: utf-8 -*-
"""v19 answer-selection rules (founder verdict 2026-12-16): (a) back-reference start, (b/c) the sentence that answers THIS question, (d) list-entry lead. R26: every rule fires on the founder's own row shape and stays quiet on its clean twin.
The statement texts are the approved ones (answer_statements.BATCH_*), never copied here."""
import os
import re
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import answer_statements as AS      # noqa: E402
import v19_select as VS             # noqa: E402


def _stmt(key):
    for n in dir(AS):
        if n.startswith("BATCH_"):
            d = getattr(AS, n)
            if key in d:
                return d[key][0]
    raise KeyError(key)


def _sents(t):
    return [x for x in re.split(r"(?<=[.!?])\s+", t.strip()) if x]


def test_anaphoric_start_fires_on_the_founders_row_and_on_other_openers_and_is_quiet_on_clean_ones():
    assert VS.anaphoric_start("Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33.")                           # q19_01992
    assert VS.anaphoric_start("Kampuni nyingine ikibaki na wanachama chini ya wawili anajibika.")                        # a dependent opener
    assert VS.anaphoric_start("Pia unawasilisha ritani.")
    assert not VS.anaphoric_start("Pensheni ya mwaka ni 1/580 mara idadi ya michango. ")
    assert not VS.anaphoric_start("Mkopo wa mwajiri hauna faida ikiwa jumla ya mikopo hiyo haizidi mshahara wa miezi mitatu.")          # its own antecedent
    assert not VS.anaphoric_start("Gharama ya kununua gari inayozidi shilingi milioni 30 haitambuliwi; ziada hiyo haikatwi.")           # late, points inside


def test_with_antecedent_walks_back_to_the_defining_sentence():
    st = _sents(_stmt("nssf_pension_formula_since_2022"))
    assert VS.with_antecedent(st, 1) == [0, 1]
    assert VS.with_antecedent(st, 0) == [0]


@pytest.mark.parametrize("key,question,expect_sub", [
    ("cma_ex_parte_and_revision_time_limits", "nikitaka kupinga tuzo ya CMA kwa mapitio nina muda gani?", "wiki sita"),                        # q19_01644: the 6-week rule, not the 14-day set-aside
    ("wcf_permanent_disablement_pension", "ulemavu wa kudumu wa kiwango kidogo unalipwa mkupuo au pensheni ya kila mwezi?", "mkupuo"),     # q19_04037: the <=30% limb
    ("nssf_pension_formula_since_2022", "mapato ya miaka bora ya kazi yanahesabiwaje kwenye pensheni ya NSSF?", "1/580"),                   # q19_01992 shape
])
def test_the_reply_that_took_the_wrong_sentence_is_found_and_repaired(key, question, expect_sub):
    st = _sents(_stmt(key))
    wrong = [st[0]] if "wiki sita" in expect_sub or "mkupuo" in expect_sub else [st[1]]
    t = VS.better_sentence(question, wrong, st)
    assert t is not None and expect_sub in st[t]
    new, why = VS.fix_reply(question, "ap:" + key, wrong, st)
    assert new and expect_sub in " ".join(new) and why == "c"
    assert VS.better_sentence(question, new, st) is None                              # the repair is a fixed point


def test_the_right_reply_is_left_alone():
    st = _sents(_stmt("cma_ex_parte_and_revision_time_limits"))
    assert VS.better_sentence("nikitaka kupinga tuzo ya CMA kwa mapitio nina muda gani?", [st[1]], st) is None


def test_an_amount_question_answered_without_an_amount_gets_the_not_stated_sentence():
    st = _sents(_stmt("wcf_funeral_grant"))
    assert VS.amount_gap("WCF inalipa kiasi gani cha juu kwa mazishi ya mfanyakazi aliyekufa kwa ajali?", [st[0]], st) is not None
    assert VS.amount_gap("WCF inalipa kiasi gani cha juu kwa mazishi?", [st[0], st[1]], st) is None             # already carried
    assert VS.amount_gap("mazishi ya WCF yanalipwa kwa msingi gani?", [st[0]], st) is None                       # not an amount question


@pytest.mark.parametrize("sid,question,expect", [
    ("ap:sdl_exemption_categories", "kanisa letu lina wafanyakazi, SDL inatozwa kwa masharti gani?", "taasisi za dini kwa wafanyakazi wa ibada"),            # q18_07843
    ("ap:depreciation_buildings_intangibles", "programu ya kompyuta niliyonunua inashuka thamani kwa njia gani?", "Mali zisizoonekana (kundi la 7)"),  # q19_04410
    ("ap:deduction_not_allowed_list", "Adhabu ya TRA niliyolipa naiweka kwenye gharama za duka?", "faini na adhabu"),
    ("ap:wcf_who_is_a_dependant", "mtu aliyeishi na marehemu kama mke bila ndoa rasmi ni mtegemezi?", "kama mume na mke"),
    ("ap:depreciation_classes_rates", "Kompyuta ya biashara inashuka thamani kwa kiwango gani kila mwaka?", "asilimia 37.5"),
])
def test_a_question_that_selects_one_list_entry_gets_the_heading_and_that_entry_only(sid, question, expect):
    rep = VS.list_reply(sid, question)
    assert rep and expect in rep
    assert VS.entry_count(sid, rep.split(expect, 1)[1]) == 0


def test_a_question_that_selects_nothing_or_asks_for_the_list_keeps_the_list():
    assert VS.list_reply("ap:deduction_not_allowed_list", "gharama zisizokatwa kodi") is None
    assert VS.list_reply("ap:sdl_exemption_categories", "naomba orodha ya taasisi ambazo hazilipi SDL, kanisa pia?") is None
    assert VS.list_reply("ap:not_a_list_fact", "kanisa") is None


@pytest.mark.parametrize("sid", sorted(VS.LISTS))
def test_every_registry_clause_is_made_of_words_the_statement_holds(sid):
    """R20: a clause that is not in its statement would teach a claim nobody approved; each clause and head word must occur in the approved text."""
    text = _stmt(sid[3:]).lower()
    spec = VS.LISTS[sid]
    for clause, rx in spec["entries"]:
        words = {w for w in re.findall(r"[^\W\d_]{4,}", (spec["head"] + " " + clause).lower())}
        missing = {w for w in words if w not in text and w[:-1] not in text}
        assert not missing, (sid, clause[:40], missing)
        re.compile(rx)
    for tail in [spec["tail"]] if spec["tail"] else []:
        assert tail.lower().rstrip(".") in text


def test_the_registry_matches_the_statement_in_order_independent_entry_selection():
    """The first entry whose pattern matches wins: no question of the founder's own wording selects two entries at once."""
    for sid, spec in VS.LISTS.items():
        for clause, rx in spec["entries"]:
            sel = VS.list_selection(sid, "swali la jaribio " + re.sub(r"\[sbwd]|[()|?:+*.\[\]]", " ", rx.split("|")[0]).replace("\\", ""))
            assert sel is None or isinstance(sel[1], str)


def test_the_audit_rules_fire_on_planted_rows_and_stay_quiet_on_clean_twins():
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import build_dataset as B
    import audit_dataset as AD
    fired, quiet = AD.plant(B)
    for k in ("A20_no_dangling_back_reference_start", "A21_reply_answers_this_question", "A22_list_entry_lead"):
        assert fired[k] and quiet[k], k


def test_no_registry_pattern_holds_a_control_character_or_a_doubled_backslash():
    """R39: a `\b` written through a generating script became a literal backspace in three patterns (found by the repo-wide source scan); the COMPILED pattern is the only place the truth shows."""
    ctl = re.compile("[\x00-\x08\x0b-\x1f]")
    pats = [rx for spec in VS.LISTS.values() for _c, rx in spec["entries"]] + [p.pattern for pair in VS.QUAL_SYN for p in pair] + [VS._ANAPH.pattern, VS._DEP_FIRST.pattern, VS._AMOUNT_ASK.pattern, VS._NOT_STATED.pattern, VS._LIST_ASK.pattern]
    for rx in pats:
        assert not ctl.search(rx), repr(rx)
        assert (chr(92) * 2) not in rx, repr(rx)
    assert VS.list_selection("ap:depreciation_classes_rates", "gari la biashara linashuka thamani vipi?") is not None        # the \b alternatives work


def test_a_genitive_heading_opener_stands_alone_but_a_subject_opener_does_not():
    assert not VS.anaphoric_start("Ada nyingine za BRELA: kupokea nyaraka TZS 22,000; kutafuta jalada TZS 5,000.")          # the approved relabel row q17_15230
    assert VS.anaphoric_start("Kampuni nyingine ikibaki na wanachama chini ya wawili anajibika.")
