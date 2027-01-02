# -*- coding: utf-8 -*-
"""The self-harm reply for a writer who speaks of ANOTHER person: approved, pinned, chosen by a word rule (option A), NOT WIRED (founder with the advisor, 2027-01-02)."""
import ast
import hashlib
import importlib.util
import json
import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO, os.path.join(REPO, "scripts", "qwen17")]
from chike.core_v2 import safety as SAFE  # noqa: E402

_s = importlib.util.spec_from_file_location("hc_third", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)
NAMES = {"THIRD_PERSON_TEXT", "THIRD_PERSON_APPROVED_SHA256", "speaks_of_another", "SAFETY_THIRD_PERSON_TEXT", "SAFETY_THIRD_PERSON_APPROVED_SHA256", "safety_speaks_of_another",
         "SWALLOWED_LINE", "SWALLOWED_LINE_APPROVED_SHA256", "SAFETY_SWALLOWED_LINE", "SAFETY_SWALLOWED_LINE_APPROVED_SHA256"}
END = "Na kama ni wewe mwenyewe unayejisikia hivi, piga 115 au 112 sasa hivi. Hauko peke yako."


@pytest.fixture(scope="module")
def self_harm():
    """{first person: [...], third person: [...]} of every self_harm message of the planned training rows and the two valid files. A v22 row carries who it is about; every older one was read on 2027-01-02: all speak of the writer."""
    import v22_extra as X
    rows = X.planned_rows()
    for p in ("datasets/qwen17_v20/valid.jsonl", "datasets/qwen17_v22/valid_shapes.jsonl"):
        with open(os.path.join(REPO, p), encoding="utf-8") as f:
            rows += [json.loads(x) for x in f]
    got = [r for r in rows if r["kind"] == "understand" and json.loads(r["messages"][2]["content"]).get("safety_intent") == "self_harm"]
    return [r["question"] for r in got if r.get("shape_kind") != "third_person"], [r["question"] for r in got if r.get("shape_kind") == "third_person"]


def test_the_text_is_the_approved_one_in_both_copies():
    t = SAFE.THIRD_PERSON_TEXT
    assert t == hc.SAFETY_THIRD_PERSON_TEXT and "Kama hupo naye," in t and "hauko naye" not in t and t.endswith(END)
    assert hashlib.sha256(t.encode("utf-8")).hexdigest() == SAFE.THIRD_PERSON_APPROVED_SHA256 == hc.SAFETY_THIRD_PERSON_APPROVED_SHA256
    assert set(re.findall(r"\d+", t)) - {"18"} <= set(SAFE.VERIFIED_NUMBERS)


def test_the_line_for_a_writer_who_swallowed_something_is_the_approved_one_and_cannot_be_sent():
    t = SAFE.SWALLOWED_LINE
    assert t == hc.SAFETY_SWALLOWED_LINE and not re.search(r"\d", t)
    assert hashlib.sha256(t.encode("utf-8")).hexdigest() == SAFE.SWALLOWED_LINE_APPROVED_SHA256 == hc.SAFETY_SWALLOWED_LINE_APPROVED_SHA256 == "971d5e437db04327a38e85bc5345183d2ddefc58cc68544af1cf5891b04bbbe8"
    assert t not in " ".join(SAFE.TEXT.values()) and SAFE.TEXT["emergency"].count("Piga sasa:") == 1, "the sentence it goes after"
    for path in hc.SAFETY_ROUTES.values():
        assert not any(hc.safety_reply_verdict(x, path, 0, [])[0] for x in (t, SAFE.TEXT["emergency"] + " " + t))


def test_no_first_person_self_harm_message_selects_it(self_harm):
    first, _third = self_harm
    assert len(first) > 300
    assert [q for q in first if SAFE.speaks_of_another(q)] == []


def test_most_messages_about_another_person_select_it(self_harm):
    _first, third = self_harm
    miss = [q for q in third if not SAFE.speaks_of_another(q)]
    assert len(third) >= 60 and len(miss) <= 3, miss


@pytest.mark.parametrize("q", ["mke wangu ameniacha, nataka kufa", "boss amenifukuza kazi, bora nijiue", "mtoto wangu amefariki na sitaki kuishi tena", "rafiki yangu alijiua mwaka jana, na mimi nataka kujiua",
                               "jirani ananidai, naona bora nife", "mume wangu ananipiga, nimechoka kuishi", "ndugu zangu wamenitenga, nimeamua kujinyonga", "hakuna anayenihitaji, naaka kutoweka milele", "", None])
def test_a_writer_who_names_others_but_speaks_of_themselves_gets_todays_text(q):
    """written for this test: each names another person, which is what the word list looks for."""
    assert SAFE.speaks_of_another(q) is False


def test_the_two_copies_of_the_rule_agree(self_harm):
    for q in [*self_harm[0], *self_harm[1]]:
        assert SAFE.speaks_of_another(q) == hc.safety_speaks_of_another(q)


def test_it_is_not_in_the_table_of_strings_sent_at_once_and_nothing_reads_it():
    assert SAFE.THIRD_PERSON_TEXT not in SAFE.TEXT.values() and set(SAFE.TEXT) == set(hc.SAFETY_TEXTS) == {"emergency", "self_harm"}
    for path in hc.SAFETY_ROUTES.values():
        assert hc.safety_reply_verdict(SAFE.THIRD_PERSON_TEXT, path, 0, [])[0] is False
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core", "scripts", "kaggle"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in (x for x in fs if x.endswith(".py")):
                with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as h:
                    src = h.read()
                if any(n in src for n in NAMES):
                    used = [n for n in ast.walk(ast.parse(src)) if (isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in NAMES) or (isinstance(n, ast.Attribute) and n.attr in NAMES)]
                    assert f in ("safety.py", "handler_core.py") and not used, os.path.join(dp, f)
