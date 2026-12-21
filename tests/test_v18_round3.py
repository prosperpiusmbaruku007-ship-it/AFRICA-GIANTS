# -*- coding: utf-8 -*-
"""v18 round 3 (founder verdict on the round-2 sample, 2026-12-12): the three rejected rows as permanent tests, each planted both ways (R26).
  q18_03046  a two-part question must keep BOTH sentences (A12 + the tailor);   q18_07498  a qualifier no fact carries gets S1 (A10 limb c);   q18_01970  'si X?' asks to CONFIRM X (A11, the CLAIMS table)."""
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import audit_dataset as AD  # noqa: E402
import build_dataset as B  # noqa: E402
import v18_questions as V2  # noqa: E402

V18 = os.path.join(REPO, "datasets", "qwen17_v18")
built = pytest.mark.skipif(not os.path.exists(os.path.join(V18, "train.jsonl")), reason="v18 not built")
ROW = lambda **kw: dict({"kind": "answer", "covers": True, "id": "p", "answer": "", "facts": ["x"], "question": "q"}, **kw)    # noqa: E731


def test_a_two_part_question_keeps_the_headline_and_the_qualifier_sentence():
    text = "Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa."
    q = "nimesikia kampuni zilizoorodheshwa DSE zinapata punguzo la kodi, ni kweli na hali ikoje kwa kampuni zisizoorodheshwa?"
    out = B.tailor(text, "rate_amount", question=q)
    assert "asilimia 30" in out and "DSE" in out
    only = B.tailor(text, "rate_amount", question="kampuni zilizoorodheshwa DSE zinalipa kodi kiasi gani?")           # a SINGLE-part question about DSE still gets the DSE sentence alone (control: the rule is not 'always both')
    assert "DSE" in only and "asilimia 30" not in only


def test_a12_fires_when_a_sentence_answering_a_part_is_dropped_and_not_otherwise():
    facts = ["Kodi ya mapato ya biashara Tanzania ni asilimia 30 kwa makampuni ya kawaida. Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu."]
    q = "kampuni za DSE zinapata punguzo, na hali ikoje kwa kampuni zisizoorodheshwa?"
    assert AD.a12(ROW(answer="Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu.", facts=facts, question=q, ask_type="rate_amount"))
    assert not AD.a12(ROW(answer=facts[0], facts=facts, question=q, ask_type="rate_amount"))
    assert not AD.a12(ROW(answer="Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu.", facts=facts, question="DSE inalipa kiasi gani?", ask_type="rate_amount"))     # single-part: not governed


def test_an_uncovered_qualifier_gets_s1_and_a_covered_one_does_not():
    q = "Mwenzangu kazini anasema anastaafu mapema kuliko mimi na bado anapata pensheni, sijui kuna umri maalum wa kuanza."
    assert B.uncovered_qualifier(q, "pensionable age: 60 years") == "kustaafu mapema"
    assert B.uncovered_qualifier(q, "Kustaafu mapema kunawezekana kuanzia miaka 55") is None
    assert B.uncovered_qualifier("Umri wa kustaafu NSSF ni upi?", "pensionable age: 60 years") is None
    r = ROW(answer="Umri wa pensheni wa NSSF ni miaka 60.", facts=["pensionable age: 60 years"], question=q)
    assert AD.a10(r)
    r["answer"] += " Sina taarifa kuhusu kustaafu mapema."
    assert not AD.a10(r)


def test_si_asks_to_confirm_x_and_every_claim_lead_is_derived_from_the_table():
    assert V2.claim_lead("sdl_employer") == "Ndiyo, ni ya mwajiri."                                    # the founder's own example
    assert V2.claim_lead("sdl_deducted") == "Hapana, haikatwi kwa mfanyakazi."
    by_q = {q: lead for _s, q, _a, lead, _c in V2.AN15}
    for q in ("Je, SDL si ya mwajiri?", "Je, SDL si ni ya mwajiri?", "Je, SDL siyo ya mwajiri?", "Je, SDL sio ya mwajiri?"):
        assert by_q[q] == "Ndiyo, ni ya mwajiri.", q
    assert by_q["Je, SDL si inakatwa kwa mfanyakazi?"] == "Hapana, haikatwi kwa mfanyakazi."
    forms = [q for _s, q, *_ in V2.AN15]
    plain = sum(1 for q in forms if re.search(r"\bsi\s+(?!ni\b)", q) and "sivyo" not in q)
    sini = sum(1 for q in forms if re.search(r"\bsi\s+ni\b", q))
    assert plain >= 8 and sini >= 5 and any(re.search(r"\bsiyo\b", q) for q in forms) and any(re.search(r"\bsio\b", q) for q in forms)       # BOTH forms, and the siyo/sio variants


def test_a11_fires_on_each_way_a_negative_question_can_go_wrong():
    facts = ["SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi."]
    q = "Je, SDL si ya mwajiri?"
    good = ROW(answer="Ndiyo, ni ya mwajiri. SDL inalipwa na mwajiri peke yake.", facts=facts, question=q, claim="sdl_employer")
    assert not AD.a11(good)
    assert AD.a11(dict(good, answer="Hapana, ni ya mwajiri. SDL inalipwa na mwajiri peke yake."))                    # the founding defect: the flipped lead
    assert AD.a11(dict(good, answer="Ndiyo. SDL inalipwa na mwajiri peke yake."))                                       # no restatement
    assert AD.a11(dict(good, facts=["Kodi ya mapato ni asilimia 30."], answer="Ndiyo, ni ya mwajiri. Kodi ya mapato ni asilimia 30."))                                                  # a restatement the facts do not carry
    assert AD.a11(dict(good, claim=None, answer="Hapana. SDL inalipwa na mwajiri peke yake."))                          # a negatively phrased yes/no question nobody declared
    assert not AD.a11(dict(good, claim=None, question="Je, SDL ni ya mwajiri?", answer="Ndiyo. SDL inalipwa na mwajiri peke yake."))      # a plain positive question is not governed


def test_every_claim_is_grounded_in_its_source_text():
    for cid, (sid, _ask, _t, _r, supports, qs) in V2.CLAIMS.items():
        if sid in B.SOURCES:
            assert re.search(supports, B.SOURCES[sid]["text"]), (cid, supports)
        assert qs


def _rows():
    out = []
    for f in ("train", "valid"):
        out += [dict(json.loads(l), _file=f) for l in io.open(os.path.join(V18, f + ".jsonl"), encoding="utf-8") if l.strip()]
    return out


@built
def test_the_built_dataset_has_no_wrong_polarity_and_no_undeclared_negative_question():
    old = AD._old_valid_ids()
    bad = [(r["id"], r["question"][:50]) for r in _rows() if r["kind"] == "answer" and r.get("covers") and r["id"] not in old and AD.a11(r)]
    assert bad == [], bad[:5]
    claims = [r for r in _rows() if r.get("claim")]
    assert len(claims) > 200
    assert all(r["answer"].startswith(V2.claim_lead(r["claim"]) + " ") for r in claims)
    assert not [r for r in claims if r["answer"].startswith("Ndiyo.") or r["answer"].startswith("Hapana.")]     # every AN15 lead carries its restatement


V20 = os.path.join(REPO, "datasets", "qwen17_v20")
built20 = pytest.mark.skipif(not os.path.exists(os.path.join(V20, "train.jsonl")), reason="v20 not built")


# 2026-12-21 (W6), RESOLUTION (a): this DATASET audit is RE-POINTED at the v20 build, the dataset v20 actually trains on (the v18 build it used to audit is superseded and is not trained on). The xfail marker and the frozen
# v18 id list are removed: a NEW failing id fails. Train and new rows are judged with the current index's rarity table; the frozen VALID split (kept byte for byte) is judged with the table of the index it was written
# against (audit_dataset._valid_df, founder option 1, pinned by sha256). The rule is unchanged: A12 dropped multi-part sentence + A10 ignored uncovered qualifier, over every covering answer row.
@built20
def test_the_built_dataset_has_no_dropped_multipart_sentence_and_no_ignored_uncovered_qualifier():
    """Reads the v20 audit report the build's own audit wrote (scripts/qwen17/v20_finish.py, every check over EVERY row, the sources registered exactly as the build does: re-running A10 here without that setup gives different rarity tables and a false result). It is bound to the CURRENT bytes by the report's dataset sha256, so a stale report cannot pass."""
    rep = json.load(io.open(os.path.join(V20, "audit_report.json"), encoding="utf-8"))
    assert rep["dataset_sha256"] == AD.dataset_sha256(V20), "audit_report.json is not the audit of the current v20 bytes: rebuild and re-audit"
    bad = {name: c["failures"] for name, c in rep["checks"].items() if name.split("_")[0] in ("A10", "A12", "A23") and c["failures"]}
    assert "A10_qualifier_honoured" in rep["checks"] and "A12" in " ".join(rep["checks"]), "the report must contain the A10 and A12 checks (a report without them proves nothing)"
    assert bad == {}, bad


def test_s1_is_never_appended_when_the_answer_or_the_statement_covers_the_qualifier():
    q = "Mwanachama wa NSSF anastaafu akiwa na umri gani, na je kuna kustaafu mapema kunakoruhusiwa?"
    ans = "Umri wa kustaafu wa NSSF ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55."
    assert B.uncovered_qualifier(q, "pensionable age: 60 years " + ans) is None                      # the statement/answer carries it: no S1
    bad = ROW(answer=ans + " Sina taarifa kuhusu kustaafu mapema.", facts=["pensionable age: 60 years"], question=q)
    assert AD.a10(bad)                                                                                 # an S1 that contradicts the answer's own sentence (the round-3 defect found on rebuild: 3 rows)
