# -*- coding: utf-8 -*-
"""DSE public-float condition (R37, 2026-12-06). First Schedule para 3(2)(a) of the Income Tax Act says "thirty percent" in the Cap.332 R.E.2023 consolidation; Finance Act 2025 s.60(d)(i) replaced it with "twenty five
percent" from 1 July 2025. The advisor read the locked fact `dse_25_rate_three_years_only`, whose SOURCE QUOTE was the stale R.E.2023 text, and flagged the served 25% as wrong. It is not: the amending Act governs. This test
pins (1) the served rows say 25, (2) the locked fact now cites the amending Act, (3) the Act's own text still contains the amendment (skipped where the gitignored source PDF is absent), (4) no served surface states a 30%
float. Planted: the detector must flag the stale sentence."""
import io
import json
import os
import re
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

STALE = re.compile(r"(?:angalau|at least|kuanzia)\s+(?:asilimia\s+30|30\s?%|thirty percent)\s+(?:ya\s+(?:hisa|umiliki)|of\s+(?:its\s+)?(?:equity|shares))", re.I)


def _served_texts():
    out = {}
    rows = json.load(io.open(os.path.join(_ROOT, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    for i, t in enumerate(rows):
        out[f"index row {i}"] = t
    from chike.rules_engine import fixed_statements as FS
    for n, v in FS.STATEMENTS.items():
        out[f"fixed statement {n}"] = v[1]
    for c in json.load(io.open(os.path.join(_ROOT, "chike", "core_v2", "cards_served.json"), encoding="utf-8"))["cards"]:
        out[f"card {c['id']}"] = c["text_sw"]
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
    import answer_statements as A
    for b in (A.BATCH_01, A.BATCH_02):
        for k, item in b.items():
            out[f"statement {k}"] = item[0]
    return out


def test_the_served_index_row_states_a_25_percent_public_float():
    rows = json.load(io.open(os.path.join(_ROOT, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    row = next(t for t in rows if t.startswith("Kodi ya kampuni Tanzania ni asilimia 30"))
    assert "angalau asilimia 25 ya hisa zao kwa umma" in row and "asilimia 30 ya hisa" not in row


def test_the_locked_fact_cites_the_amending_act_not_only_the_consolidation():
    f = json.load(io.open(os.path.join(_ROOT, "scripts", "locked_facts.json"), encoding="utf-8"))
    f = f.get("facts", f)["dse_25_rate_three_years_only"]
    assert "Finance Act 2025" in f["primary_source"] and "s.60(d)(i)" in f["primary_source"] and "TWENTY FIVE percent" in f["primary_source"]
    assert "SUPERSEDED" in f["primary_source"], "the stale 'thirty percent' may be mentioned only as superseded"
    assert "25%" in f["correct_value"] and f["status"].startswith("CONFIRMED") and "keyword false negative" in f["verified_by"].lower()


def test_the_engine_constants_agree():
    from chike.rules_engine import rates as R
    assert str(R.CORPORATE_DSE_PUBLIC_FLOAT_CURRENT) == "0.25" and str(R.CORPORATE_DSE_PUBLIC_FLOAT_BEFORE) == "0.30" and R.CORPORATE_DSE_PUBLIC_FLOAT_CHANGE_DATE == "2025-07-01"


def test_the_finance_act_2025_text_contains_the_amendment():
    pdf = os.path.join(_ROOT, "data", "source_documents", "tra", "finance_act_2025_no11.pdf")
    if not os.path.exists(pdf):
        pytest.skip("source PDF is gitignored and absent on this machine")
    import pypdf
    txt = " ".join((p.extract_text() or "") for p in pypdf.PdfReader(pdf).pages)
    txt = re.sub(r"\s+", " ", txt.replace("“", '"').replace("”", '"'))
    assert re.search(r'in paragraph 3, by- \(i\) deleting the words .{0,3}thirty percent.{0,3} appearing in subparagraph \(2\)\(a\) and substituting for them the words .{0,3}twenty five percent', txt), "FA2025 s.60(d)(i)"


def test_no_served_surface_states_a_30_percent_public_float():
    bad = {k: v[:120] for k, v in _served_texts().items() if STALE.search(v)}
    assert bad == {}, bad


def test_PLANT_the_detector_flags_the_stale_sentence_and_not_the_current_one():
    assert STALE.search("Kampuni zenye angalau asilimia 30 ya hisa kwa umma hulipa asilimia 25.")
    assert STALE.search("with at least thirty percent of its equity ownership issued to the public")
    assert not STALE.search("Kampuni zenye angalau asilimia 25 ya hisa kwa umma hulipa asilimia 25.")
