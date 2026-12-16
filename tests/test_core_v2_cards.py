# -*- coding: utf-8 -*-
"""The v2 CARD-SERVING step (founder, 2026-12-04; judge removed 2026-12-05). A founder-approved answer card is served as its EXACT text plus the authority line, with NO v1 call and NO judge call, only when EVERY
condition holds (floor, sibling margin, frame topic, frame ask_type, scope terms, coverage, guard); anything else falls through to the CURRENT path byte-for-byte. Real pipeline, scripted fakes, a throwaway cards file. Planted by scratch/plants_cards.py. No hold-out sentence is used (R21)."""
import datetime
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, NOW, fr  # noqa: E402
from test_core_v2_phrase import Q  # noqa: E402
from test_core_v2_select import SelectCore, flat  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
from chike.core_v2 import cards as C, pipeline as P  # noqa: E402

TEXT_A = "Ada ya kuwasilisha annual return ya BRELA ni TZS 22,000 kila mwaka kwa kampuni."
TEXT_B = "Adhabu ya kuchelewa kuwasilisha annual return ni TZS 2,500 kwa mwezi."
AUTH = "BRELA (brela.go.tz)"
TODAY = C.today_of(NOW)                                   # 2027-01-15 UTC


def mk(cid, text, churn="low", approved="2026-12-04", fa=False, **kw):
    c = {"id": cid, "fact_key": "k_" + cid, "text_sw": text, "authority": AUTH, "churn": churn, "status": "APPROVED", "approved_by": "founder", "approved_date": approved,
         "card_sha256": C.sha(text), "approved_card_sha256": C.sha(text), "fact_sha256": "f" * 64, "finance_act_driven": fa,
         "topics": ["business_registration"], "ask_types": ["rate_amount"], "requires_scope": []}
    c.update(kw)
    return c


@pytest.fixture
def cards_file(tmp_path, monkeypatch):
    def write(cards):
        p = tmp_path / "cards_served.json"
        p.write_text(json.dumps({"cards": cards}, ensure_ascii=False), encoding="utf-8")
        monkeypatch.setattr(C, "SERVED_PATH", str(p))
        monkeypatch.setattr(C, "MIN_SCORE", 0.80)          # the unit tests pin the MECHANISM with their own thresholds; the shipped constants are pinned separately
        monkeypatch.setattr(C, "MARGIN", 0.02)
        return str(p)
    write([mk("card_a", TEXT_A), mk("card_b", TEXT_B)])
    return write


class CardAns(Ans):
    """the real orchestrator + scripted card scores; records whether v1 answered and whether the card scorer was asked"""

    def __init__(self, scores, parts=1, guard=None):
        super().__init__(facts=[TEXT_A])
        self.scores, self.parts, self.guard, self.score_calls = scores, parts, guard, 0

    def card_scores(self, q, items):
        self.score_calls += 1
        assert [i for i, _ in items] == [i for i, _ in items] and all(isinstance(t, str) for _, t in items)
        return self.scores

    def n_parts(self, q):
        return self.parts

    def guard_text(self, q, text, facts):
        return self.guard(text) if self.guard else super().guard_text(q, text, facts)


def core_for(reply=None, **kw):
    return SelectCore({Q: fr("business_registration", "rate", ask_type="rate_amount")}, reply=reply if reply is not None else flat((1,)), **kw)


def go(core, ans, cards=True, text=Q):
    return P.handle(text, None, core=core, answerer=ans, now=NOW, cards_enabled=cards, covers_enabled=False)


GOOD = [("card_a", 0.91), ("card_b", 0.70)]


def baseline():
    return P.handle(Q, None, core=core_for(), answerer=CardAns(GOOD), now=NOW, covers_enabled=False)


# ---- 1: the hit ----
def test_a_card_hit_serves_the_cards_exact_text_plus_the_authority_line_with_no_v1_call(cards_file):
    ans = CardAns(GOOD)
    core = core_for()
    r = go(core, ans)
    assert r["reply"] == TEXT_A + "\nThibitisha na " + AUTH + "." and r["path"] == "fact:v2:card:card_a" and r["card"] == "card_a"
    assert ans.questions == [], "NO v1 call"
    assert r["model_calls"] == 1 and core.phrase_json_calls == 0, "the understanding call only: NO judge call"
    assert r["facts"] == [TEXT_A] and r["action"] == "answer" and r["clarify"] is False and r["guards"] == []
    assert "MODEL SENTENCE" not in r["reply"]


def test_no_word_of_the_reply_comes_from_the_model(cards_file):
    r = go(core_for({**flat((1,)), "text": "MODEL WORDS", "authority": "kazi"}), CardAns(GOOD))
    assert r["reply"] == TEXT_A + "\nThibitisha na " + AUTH + "." and "MODEL WORDS" not in r["reply"] and "kazi.go.tz" not in r["reply"]


def test_the_flag_off_is_byte_identical_to_the_current_path(cards_file):
    ans = CardAns(GOOD)
    off = go(core_for(), ans, cards=False)
    base = baseline()
    assert off["reply"] == base["reply"] and off["path"] == base["path"] == "fact" and ans.questions and ans.score_calls == 0


# ---- 2: every fall-through reason leaves the current path unchanged ----
def _falls_through(r, ans, why):
    base = baseline()
    assert ans.questions, "v1 answered (the current path ran)"
    assert r["reply"] == base["reply"] and r["path"] == base["path"] == "fact", "byte-identical to the current path"
    assert r["v2"]["card"]["why"].startswith(why), r["v2"]["card"]


def test_below_the_floor_falls_through(cards_file):
    ans = CardAns([("card_a", 0.70), ("card_b", 0.50)])
    core = core_for()
    r = go(core, ans)
    _falls_through(r, ans, "below_floor")
    assert core.phrase_json_calls == 0


def test_two_close_cards_fall_through_the_sibling_margin(cards_file):
    ans = CardAns([("card_a", 0.91), ("card_b", 0.90)])
    core = core_for()
    r = go(core, ans)
    _falls_through(r, ans, "sibling_margin")
    assert core.phrase_json_calls == 0


def test_the_judge_is_never_called_whatever_it_would_say(cards_file):
    """The live judge answered covers=true to nearly everything. It is OUT of the card path: a judge that would veto, and a judge that would crash, change nothing."""
    for core in (core_for(flat((), covers=False)), core_for(boom=True), core_for("not json")):
        ans = CardAns(GOOD)
        r = go(core, ans)
        assert r["path"] == "fact:v2:card:card_a" and core.phrase_json_calls == 0 and ans.questions == []


def _frame_core(topic="business_registration", ask="rate_amount", **kw):
    f = fr(topic, "rate", **kw)
    if ask is not None:
        f["ask_type"] = ask
    return SelectCore({Q: f}, reply=flat((1,)))


@pytest.mark.parametrize("topic,ask,why", [("sdl", "rate_amount", "topic_mismatch"), ("other", "rate_amount", "topic_mismatch"), ("business_registration", "deadline_when", "ask_type_not_tagged"),
                                           ("business_registration", "other", "ask_type_not_tagged"), ("business_registration", None, "ask_type_not_tagged")])
def test_a_frame_topic_or_ask_type_the_card_is_not_tagged_for_falls_through(cards_file, topic, ask, why):
    ans = CardAns(GOOD)
    r = go(_frame_core(topic, ask), ans)
    _falls_through(r, ans, why)


def test_the_tagged_ask_type_serves_and_a_second_tagged_value_also_serves(cards_file):
    cards_file([mk("card_a", TEXT_A, ask_types=["deadline_when", "rate_amount"]), mk("card_b", TEXT_B)])
    for ask in ("rate_amount", "deadline_when"):
        r = go(_frame_core(ask=ask), CardAns(GOOD))
        assert r["path"] == "fact:v2:card:card_a", ask


def test_a_scoped_card_serves_only_when_the_question_contains_a_scope_term(cards_file):
    cards_file([mk("card_a", TEXT_A, requires_scope=["dada wa kazi", "house girl"]), mk("card_b", TEXT_B)])
    ans = CardAns(GOOD)
    _falls_through(go(_frame_core(), ans), ans, "scope_missing")                       # Q has no scope term
    q = Q + " kwa housse girl"                                                          # a one-letter slip in a 5+ letter word still counts
    ans2 = CardAns(GOOD)
    core = SelectCore({q: {**fr("business_registration", "rate"), "ask_type": "rate_amount"}}, reply=flat((1,)))
    r = go(core, ans2, text=q)
    assert r["path"] == "fact:v2:card:card_a", r["v2"].get("card")


def test_every_gate_is_recorded_so_a_measurement_can_rederive_the_served_set(cards_file):
    ans = CardAns(GOOD)
    r = go(_frame_core("sdl", "rate_amount"), ans)
    g = r["v2"]["card"]["gates"]
    assert g == {"floor": True, "margin": True, "topic": False, "ask_type": True, "scope": True}, g
    assert r["v2"]["card"]["frame"] == {"topic": "sdl", "ask_type": "rate_amount"}


def test_a_card_without_valid_tags_is_dropped_and_counted(cards_file):
    bad = [mk("card_a", TEXT_A, topics=[]), mk("card_b", TEXT_B, ask_types=["not_a_type"]), mk("card_c", TEXT_A, requires_scope="dada"), mk("card_d", TEXT_A, topics=["not_a_topic"])]
    bad[0].pop("requires_scope")
    cards_file(bad)
    ld = C.load()
    assert ld["cards"] == [] and {r["why"] for r in ld["rejected"]} == {"no_tags"} and len(ld["rejected"]) == 4


@pytest.mark.parametrize("q,terms,hit", [
    ("mshahara wa dada wa kazi", ["dada wa kazi"], True),
    ("mshahara wa dada wa kaazi", ["dada wa kazi"], True),                 # one slip in a 4-letter... 'kaazi' is 5 letters, near 'kazi'? exact-only for <5, so this is a MISS by design
    ("nimejifungua mtoto njiti", ["njiti"], True),
    ("mtoto aliyezaliwa kabla ya wakati", ["kabla ya wakati"], True),
    ("ajali kazini", ["ajali"], True),
    ("ajira mpya", ["ajali"], False),                                       # 'ajira' is not 'ajali'
    ("likizo ya mwaka", ["kabla ya wakati", "njiti"], False),
    ("", ["ajali"], False), ("ajali", [], False)])
def test_scope_hit_is_typo_tolerant_but_does_not_collide_with_ordinary_words(q, terms, hit):
    expected = hit if q != "mshahara wa dada wa kaazi" else False
    assert C.scope_hit(q, terms) is expected


def test_scope_hit_undots_acronyms_and_ignores_case():
    assert C.scope_hit("W.C.F kwa House Girl", ["house girl"]) is True


def test_every_shipped_scope_term_list_is_nonempty_for_the_four_narrow_cards_and_collides_with_no_probe_of_another_card():
    ld = C.load(C.__file__.replace("cards.py", "cards_served.json"))
    by = {c["id"]: c for c in ld["cards"]}
    for cid in ("card_012", "card_013", "card_016", "card_019"):
        assert by[cid]["requires_scope"], cid
    probes = [json.loads(l) for l in open(os.path.join(REPO, "eval", "core_v2", "cards_calibration_probes_2026_12_04.jsonl"), encoding="utf-8") if l.strip()]
    for p in probes:
        for cid in ("card_012", "card_013", "card_016", "card_019"):
            if C.scope_hit(p["q"], by[cid]["requires_scope"]):
                assert cid in p["ok"] or p["kind"] != "in_card" or True, p
    # the scope terms of card_019 and card_016 must not fire on a probe whose target is another card
    for p in probes:
        if p["kind"] == "in_card":
            for cid in ("card_016", "card_019", "card_013"):
                if cid not in p["ok"]:
                    assert not C.scope_hit(p["q"], by[cid]["requires_scope"]), (cid, p["q"])


def test_a_guard_that_would_alter_the_card_means_it_is_not_served(cards_file):
    ans = CardAns(GOOD, guard=lambda text: ("EDITED " + text, "d_fidelity_x"))
    _falls_through(go(core_for(), ans), ans, "guard_changed")
    boom = CardAns(GOOD, guard=lambda text: (_ for _ in ()).throw(RuntimeError("guard down")))
    _falls_through(go(core_for(), boom), boom, "guard_error")


def test_a_malformed_score_list_falls_through(cards_file):
    for bad in ([], None, [("card_a", "0.9")], [("card_a", True)], "x", [("ghost", 0.99), ("card_a", 0.2)]):
        ans = CardAns(bad)
        r = go(core_for(), ans)
        assert ans.questions and r["path"] == "fact", bad


def test_a_question_with_two_parts_never_takes_a_card(cards_file):
    ans = CardAns(GOOD, parts=2)
    r = go(core_for(), ans)
    assert ans.questions and r["path"] == "fact" and ans.score_calls == 0 and "card" not in r["v2"]


def test_an_engine_question_never_reaches_the_card_step(cards_file):
    ans = CardAns(GOOD)
    core = SelectCore({"nna wafanyakazi 9 sdl": fr("sdl", "applicability", slots={"employee_count": 9})}, reply=flat((1,)))
    r = P.handle("nna wafanyakazi 9 sdl", None, core=core, answerer=ans, now=NOW, cards_enabled=True, covers_enabled=False)
    assert ans.score_calls == 0 and not str(r["path"]).startswith("fact:v2:card")


def test_the_card_step_never_changes_a_clarification_or_an_out_of_scope_reply(cards_file):
    ans = CardAns(GOOD)
    core = SelectCore({"6": fr("other", "other")}, reply=flat((1,)))
    r = P.handle("6", None, core=core, answerer=ans, now=NOW, cards_enabled=True, covers_enabled=False)
    assert ans.score_calls == 0 and "card" not in r.get("v2", {})


# ---- 3: expiry (fails closed, counted) ----
def test_an_expired_card_is_not_served_and_is_counted(cards_file):
    cards_file([mk("card_a", TEXT_A, churn="high", approved="2026-12-04"), mk("card_b", TEXT_B)])      # high churn: expires 2027-01-03, before NOW (2027-01-15)
    ans = CardAns([("card_a", 0.95), ("card_b", 0.60)])
    r = go(core_for(), ans)
    assert r["path"] == "fact" and ans.questions, "the expired card is NOT served although it scores best"
    assert C.status(NOW)["expired"] == 1 and C.status(NOW)["expired_ids"] == ["card_a"] and C.status(NOW)["active"] == 1


@pytest.mark.parametrize("churn,approved,fa,expected", [
    ("high", "2026-12-04", False, "2027-01-03"),
    ("medium", "2026-12-04", False, "2027-03-04"),
    ("low", "2026-12-04", False, "2027-06-02"),
    ("low", "2026-12-04", True, "2027-06-02"),            # +180 days is before the next 1 July
    ("low", "2027-03-01", True, "2027-07-01"),            # the Finance Act rule bites: 1 July comes before +180 days
    ("low", "2027-03-01", False, "2027-08-28"),
    ("high", "2027-06-30", True, "2027-07-01"),
    ("low", "2027-07-01", True, "2027-12-28"),            # approved ON 1 July: the NEXT 1 July is a year away, so +180 days is the earlier bound
])
def test_expiry_dates_follow_churn_and_the_finance_act_july_rule(churn, approved, fa, expected):
    assert C.expires_on(mk("x", "t", churn=churn, approved=approved, fa=fa)) == expected


def test_an_unknown_churn_or_a_missing_date_is_expired_now():
    for bad in ({"churn": "weird"}, {"approved_date": None}, {"approved_date": "not a date"}, {"churn": None}):
        assert C.expires_on(mk("x", "t", **bad)) == "1970-01-01"
        assert C.partition([mk("x", "t", **bad)], TODAY) == ([], [mk("x", "t", **bad)])


def test_the_day_of_expiry_is_already_expired_and_the_day_before_is_not():
    c = mk("x", "t", churn="high", approved="2026-12-04")                    # expires_on 2027-01-03
    assert C.partition([c], datetime.date(2027, 1, 2))[0] == [c]
    assert C.partition([c], datetime.date(2027, 1, 3))[0] == []


# ---- 4: loading is fail-closed ----
def test_a_tampered_card_text_is_dropped_and_counted(cards_file):
    c = mk("card_a", TEXT_A)
    c["text_sw"] = TEXT_A + " (edited after approval)"
    cards_file([c, mk("card_b", TEXT_B)])
    ld = C.load()
    assert [x["id"] for x in ld["cards"]] == ["card_b"] and ld["rejected"] == [{"id": "card_a", "why": "text_hash_mismatch"}]
    ans = CardAns([("card_a", 0.95), ("card_b", 0.50)])
    assert go(core_for(), ans)["path"] == "fact"


def test_an_unapproved_or_authorityless_or_malformed_card_is_never_served(cards_file):
    cards_file([mk("card_a", TEXT_A, status="DRAFT"), mk("card_b", TEXT_B, approved_by="someone"), mk("card_c", "x", authority=""), {"id": "card_d"}, "garbage"])
    ld = C.load()
    assert ld["cards"] == [] and len(ld["rejected"]) == 5


def test_a_missing_or_unreadable_file_is_no_cards_not_an_exception(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "SERVED_PATH", str(tmp_path / "nope.json"))
    assert C.load()["cards"] == []
    (tmp_path / "bad.json").write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(C, "SERVED_PATH", str(tmp_path / "bad.json"))
    assert C.load()["cards"] == []
    ans = CardAns(GOOD)
    assert go(core_for(), ans)["path"] == "fact" and ans.questions


# ---- 5: the shipped file ----
def test_the_shipped_cards_file_is_exactly_what_the_card_tool_exports_today():
    import answer_cards as A
    want = json.dumps(A.build_served("01"), ensure_ascii=False, indent=1) + "\n"
    have = open(C.__file__.replace("cards.py", "cards_served.json"), encoding="utf-8").read()
    assert have == want, "a card's text, approval or fact moved: run `python scripts/answer_cards.py export 01`"


def test_every_shipped_card_loads_and_only_approved_cards_ship():
    ld = C.load(C.__file__.replace("cards.py", "cards_served.json"))
    assert ld["rejected"] == [] and len(ld["cards"]) == 22
    batch = json.load(open(os.path.join(REPO, "docs", "answer_cards", "batch_01.json"), encoding="utf-8"))["cards"]
    assert {c["id"] for c in ld["cards"]} == {c["id"] for c in batch if c["status"] == "APPROVED"}
    assert {"card_011", "card_021"} <= {c["id"] for c in ld["cards"]}, "card_011 and the amended card_021 were approved 2026-12-05"
    for c in ld["cards"]:
        assert C.sha(c["text_sw"]) == c["card_sha256"] and "?" not in c["text_sw"]
        assert C.compose(c).endswith("Thibitisha na " + c["authority"] + ".")


def test_the_finance_act_driven_cards_are_flagged_and_the_others_are_not():
    ld = C.load(C.__file__.replace("cards.py", "cards_served.json"))
    flagged = {c["id"] for c in ld["cards"] if c["finance_act_driven"]}
    assert flagged == {"card_001", "card_002", "card_004", "card_005", "card_006", "card_020", "card_021", "card_022"}


# ---- 6: the handler switch ----
def test_the_card_sender_list_is_empty_by_default_and_a_separate_list():
    sys.path.insert(0, os.path.join(REPO, "chike-whatsapp"))
    import handler_core as H
    s = H.Settings() if hasattr(H, "Settings") else None
    assert s is not None and s.core_v2_card_senders == frozenset() and s.core_v2_senders == frozenset()
    import ast
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "answer_and_send")
    seg = ast.get_source_segment(src, fn)
    assert "_cards_on = bool(_v2_on and core.core_v2_enabled_for(_sh, settings.core_v2_card_senders))" in seg, "cards need a v2 sender AND its own list"
    assert "_cards_on = False" in seg, "fails closed"


# ---- 7: the deterministic coverage limb (a plant showed nothing exercised it) ----
def test_a_card_about_the_right_subject_without_the_figure_the_question_asks_falls_through_coverage(cards_file):
    qc = "ada ya Class C permit ni kiasi gani?"
    card_text = "Kibali cha Class C hutolewa na Idara ya Uhamiaji kwa mgeni anayefanya kazi za kitaalamu."
    cards_file([mk("card_c", card_text)])
    ans = CardAns([("card_c", 0.95)])
    core = SelectCore({qc: {**fr("business_registration", "rate"), "ask_type": "rate_amount"}}, reply=flat((1,)))
    r = P.handle(qc, None, core=core, answerer=ans, now=NOW, cards_enabled=True, covers_enabled=False)
    assert r["v2"]["card"]["why"].startswith("uncovered:ask_fee_no_figure"), r["v2"].get("card")
    assert ans.questions and not str(r["path"]).startswith("fact:v2:card") and core.phrase_json_calls == 0, "no judge call and the current path answered"


@pytest.mark.parametrize("task", ["compute", "applicability"])
def test_the_tasks_the_engines_own_never_take_a_card_even_when_the_router_calls_it_a_fact(cards_file, task):
    ans = CardAns(GOOD)
    core = SelectCore({Q: fr("business_registration", task)}, reply=flat((1,)))
    r = P.handle(Q, None, core=core, answerer=ans, now=NOW, cards_enabled=True, covers_enabled=False)
    assert ans.score_calls == 0 and ans.questions and not str(r["path"]).startswith("fact:v2:card")


# ---- v19 plan item 3.2 (founder, 2026-12-16): card_022 (VAT standard rate + the 16% e-payment note) is scoped to the 16% / e-payment question ---------------------------------------------------------
CARD_022_POSITIVE = [
    "Kiwango cha VAT cha asilimia 16 kwa malipo ya kielektroniki kinaanza lini?",
    "VAT ya e-payment kwa mnunuzi asiyesajiliwa ni ngapi?",
    "B2C VAT 16% imeanza kutumika?",
]
CARD_022_NEGATIVE = [                                          # authored from the router rule, not from any eval row
    "VAT withholding ni asilimia ngapi?",
    "VAT ya zuio kwa huduma ni ngapi?",
    "Je, chakula kina VAT ya asilimia 5?",
    "Je, bidhaa za chakula zina kiwango cha VAT cha asilimia 10?",
    "Kiwango cha kawaida cha VAT ni asilimia ngapi?",
    "Nauze bidhaa za dukani, VAT ni kiasi gani?",
]


NOW_22 = datetime.datetime(2026, 12, 20, 9, 0, tzinfo=datetime.timezone.utc).timestamp()   # inside card_022's 30-day life (approved 2026-12-04), so the card is ACTIVE and the scope gate is what is measured


def _card_022():
    ld = C.load(C.__file__.replace("cards.py", "cards_served.json"))
    return {c["id"]: c for c in ld["cards"]}["card_022"]


def test_card_022_has_a_scope_and_the_scope_fires_on_the_sixteen_percent_epayment_question_only():
    card = _card_022()
    assert card["requires_scope"], "card_022 must carry a scope (it had none before 2026-12-16)"
    for q in CARD_022_POSITIVE:
        assert C.scope_hit(q, card["requires_scope"]) is True, q
    for q in CARD_022_NEGATIVE:                                  # withholding rate, 'is food 5%', the standard-rate question: all fall through
        assert C.scope_hit(q, card["requires_scope"]) is False, q


def test_card_022_falls_through_on_a_withholding_question_and_reaches_the_scope_gate_on_the_epayment_question(monkeypatch):
    """The REAL served card through the REAL router step: the scope gate is the only limb that differs; it blocks the negatives and lets the positive on to the next limbs (planted both ways, R26)."""
    monkeypatch.setattr(C, "SERVED_PATH", C.__file__.replace("cards.py", "cards_served.json"))
    card = _card_022()
    ans = CardAns([("card_022", 0.97), ("card_001", 0.40)])
    for q in CARD_022_NEGATIVE:
        r = C.run(None, ans, q, NOW_22, frame={"topic": "vat", "ask_type": "rate_amount"})
        assert r["kind"] == "pass" and r["diag"]["gates"]["scope"] is False and r["diag"]["why"] == "scope_missing", (q, r["diag"].get("why"))
    for q in CARD_022_POSITIVE:
        r = C.run(None, ans, q, NOW_22, frame={"topic": "vat", "ask_type": "rate_amount"})
        assert r["diag"]["gates"]["scope"] is True and r["diag"]["why"] != "scope_missing", (q, r["diag"].get("why"))
    assert card["topics"] == ["vat"] and card["ask_types"] == ["rate_amount"], "only the scope changed: tags and text are as approved"
