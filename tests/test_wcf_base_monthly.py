"""2026-12-04 (founder, queue item 6: the primary source wins): the served `wcf_base` statement and the locked fact say the WCF contribution is on MONTHLY gross earnings.
Pins the change AND the R37 'kept' column of docs/decisions/2026-12-04_wcf_base_monthly.md: nothing correct was taken out with the wrong sentence."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from chike.rules_engine import fixed_statements as fs  # noqa: E402

_F = json.load(open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
FACT = _F.get("facts", _F)["wcf_contribution_base"]
TEXT = fs.STATEMENTS[fs.WCF_BASE][1]

KEPT = (
    "mshahara wa msingi NA posho nyingine ZISIZOBADILIKA zinazolipwa kila mwezi pamoja na mshahara",   # the base: basic + fixed monthly allowances
    "si 'fedha taslimu' tu",
    "Ritani ya mwaka inaonyesha mapato hadi kiwango cha juu ambacho Waziri anaweza kukitangaza",         # Act s.73(1)(a), s.74(7): the RETURN is annual
    "asilimia 0.5 kwa mujibu wa WCF",
    "Michango ya mwezi hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi huo",                        # reg 13(3), already the Regulation's wording
    "Mwajiri haruhusiwi kukata mchango huu kutoka kwenye mshahara wa mfanyakazi",
)


def test_the_served_statement_and_the_fact_say_monthly_and_no_longer_call_the_base_annual():
    for name, t in (("statement", TEXT), ("fact", FACT["fact"])):
        assert "MAPATO GHAFI ya kila mwezi" in t and "si mapato ya mwaka" in t, name
        assert "MAPATO YA KILA MWAKA" not in t and "base is annual" not in t, name


def test_every_correct_sentence_of_the_old_statement_was_kept_R37():
    for needle in KEPT:
        assert needle in TEXT, needle
        assert needle in FACT["fact"], needle


def test_the_fact_cites_the_regulation_that_decides_it_and_that_gn_668_leaves_it_alone():
    ps, vb = FACT["primary_source"], FACT["verified_by"]
    assert "reg 13(1)" in ps and "reg 13(3)" in ps and "within a period of one month after the end of the month" in ps
    assert "GN 668/2021 amends reg 13 only in sub-regulation (7)" in ps
    assert "2026-12-04" in vb and "queue item 6" in vb and "the primary source wins" in ps


def test_the_decision_record_names_where_annual_came_from_and_what_was_kept():
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-04_wcf_base_monthly.md"), encoding="utf-8").read()
    assert "WHERE \"ANNUAL\" CAME FROM" in doc and "annual RETURN of earnings" in doc and "R37" in doc
    assert doc.count("**kept**") >= 5 and "**replaced**" in doc
