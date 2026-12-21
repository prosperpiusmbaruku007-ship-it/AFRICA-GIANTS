# -*- coding: utf-8 -*-
"""Step-3 answer-rule banks (AN02, AN03, AN05-AN07, AN10, AN11, H03, H07, TN04; 2026-12-07, revised after the advisor's review of a77b718).
R26: every limb is planted and watched, and a clean case must pass.

  * the committed banks have no validation problems, and the validator FIRES on each planted defect (a copied answer, a fact that already holds the asked thing, a qualifier a served row mentions, a period that is not
    verbatim, a yes/no with no lead, an unapproved fact, an abstain / partial / S2b item WITHOUT its contrastive twin, a `qual` on a partial);
  * the fixed strings are read from the PINNED file and a tampered pin REFUSES; the S2 closing line is the re-approved one;
  * a draft bank yields NO rows, an approved one yields rows that pass the builder's own check_row and carry the awaiting-founder flag, an edited one leaves the build;
  * every abstain / partial / S2b item produces its TWIN rows (the missing fact IS shown, the answer covers it fully);
  * AN11 never produces 'general statement + Sina taarifa kuhusu <qualifier>'; TN04's S3 / who_reads questions are ROUTE (understand) rows, not answers;
  * the retired S1 wording is dropped by the verbatim check and the approved one passes;
  * no draft step-3 bank can trip the step-2 listing or its tests (separate listing)."""
import json
import os
import re
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import phrase_banks as PB  # noqa: E402
import gen_floors_step3 as G3  # noqa: E402
import statement_rows as SR  # noqa: E402
import sw_quality as SQ  # noqa: E402
import answer_statements as AS  # noqa: E402

BANK = "step3_answer_rules_ab.json"
BANK_C = "step3_answer_rules_c.json"
BANK_D = "step3_answer_rules_d.json"
BANK_E = "step3_answer_rules_e.json"
DATA = json.load(open(os.path.join(PB.BANK_DIR, BANK), encoding="utf-8"))
DATA_C = json.load(open(os.path.join(PB.BANK_DIR, BANK_C), encoding="utf-8"))
ST = SR.approved_statements()
TX = {k: [ST[k], AS.ROW.get(k, "")] for k in ST}
RULES = {"AN02", "AN03", "AN11", "H03", "H07", "TN04"}
NEW_S2_CLOSING = "Linganisha tarehe yako na tarehe hiyo ya mwisho."
OLD_S2_CLOSING = "Linganisha tarehe uliyolipa na tarehe hiyo ya mwisho."


def _validate(data):
    return G3.validate(data, ST, TX, SQ.kenyan_markers, SQ.copies_answer, AS.ROW)


def _bank(mode, item, rule="AN02"):
    return {"banks": {"b": {"rule": rule, "mode": mode, "items": [item]}}}


# ---------------------------------------------------------------- the committed banks
@__import__("pytest").mark.xfail(strict=False, reason="2026-12-21 (v20 post-Kaggle fix, founder-mandated text): the 10,000,000 non-citizen row now ends with TZS 5,000,000 ni faini ya raia anayemsaidia mgeni, so the advisor-approved bank item H03_partial_two_parts #19 (shows gn487a_penalty_noncitizen, lack anayemsaidia) is no longer a PARTIAL. The bank is pinned to the advisor review (an edit voids it), so it is NOT edited here: the advisor/founder re-pick that item (or its fact) and re-pin the review; then delete this marker. OWNER: the founder. DEADLINE: the v20 dataset build (W6); the bank is a review bank, not the served index, so the 381-row landing does not close it.")
def test_the_committed_banks_have_no_problems():
    assert _validate(DATA) == []
    assert _validate(DATA_C) == []


def test_the_bank_covers_exactly_the_rules_of_orders_a_and_b():
    assert {b["rule"] for b in DATA["banks"].values()} == RULES
    assert sum(len(b["items"]) for b in DATA["banks"].values()) >= 200


def test_every_item_register_is_known_and_questions_are_not_empty():
    for data in (DATA, DATA_C):
        for b in data["banks"].values():
            for it in b["items"]:
                assert it["reg"] in G3.REGS and it["t"].strip()
                tw = it.get("twin")
                if tw and not tw.get("same"):
                    assert tw["reg"] in G3.REGS and tw["t"].strip()


def test_regex_fields_compile_and_hold_no_control_characters():
    """R39: a pattern authored through a script can hold a literal backspace. Introspect the loaded value, not the source."""
    for data in (DATA, DATA_C):
        for b in data["banks"].values():
            for it in b["items"]:
                for rx in (it.get("lack"), (it.get("twin") or {}).get("has")):
                    if rx:
                        assert not any(ord(c) < 32 for c in rx), rx
                        re.compile(rx)
    for rx in G3.authored_patterns():
        assert not any(ord(c) < 32 for c in rx.pattern)


# ---------------------------------------------------------------- the validator fires (planted) and passes a clean case
def test_clean_planted_items_pass_and_each_defect_is_caught():
    clean_answer = {"t": "Mfanyakazi wangu analipwa laki nane, sehemu ya mwajiri ya NSSF ni asilimia ngapi?", "reg": "business", "fact": "nssf_employer_rate", "ask": "R"}
    assert _validate(_bank("answer", clean_answer)) == []                                                       # control: a clean item passes
    copied = dict(clean_answer, t="Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe?")
    assert any("copies the answer" in p[-1] for p in _validate(_bank("answer", copied)))
    unapproved = dict(clean_answer, fact="no_such_fact")
    assert any("no current approved statement" in p[-1] for p in _validate(_bank("answer", unapproved)))
    polar = dict(clean_answer, t="nina wafanyakazi tisa tu, SDL inanihusu?", fact="sdl_threshold")
    assert any("without a lead" in p[-1] for p in _validate(_bank("answer", polar)))
    assert _validate(_bank("answer", dict(polar, lead="Hapana."))) == []                                          # control: the same question WITH its lead passes
    assert any("register" in p[-1] for p in _validate(_bank("answer", dict(clean_answer, reg="sheng"))))
    ken = dict(clean_answer, reg="mtaani", t="Sasa msee, NSSF ya mwajiri ni ngapi?")
    assert any("Kenyan" in p[-1] for p in _validate(_bank("answer", ken)))


def _abstain(**kw):
    base = {"t": "Nikichelewa kulipa SDL, faini ni asilimia ngapi?", "reg": "everyday", "fact": "sdl_payment_deadline", "ask": "P", "lack": "adhabu|faini",
            "twin": {"t": "Nikichelewa kulipa NSSF, faini ni asilimia ngapi kwa mwezi?", "reg": "everyday", "facts": ["nssf_penalty"], "has": "asilimia 5"}}
    base.update(kw)
    return base


def test_every_abstain_partial_and_s2b_item_needs_a_twin_that_really_holds_the_missing_fact():
    ok = _abstain()
    assert _validate(_bank("abstain", ok, "AN03")) == []                                                         # control: with its twin it passes
    notwin = {k: v for k, v in ok.items() if k != "twin"}
    assert any("no `twin`" in p[-1] for p in _validate(_bank("abstain", notwin, "AN03")))
    wrong_has = dict(ok, twin=dict(ok["twin"], has="asilimia 99"))                                                 # the twin does NOT hold what it claims
    assert any("twin.has" in p[-1] for p in _validate(_bank("abstain", wrong_has, "AN03")))
    unapproved = dict(ok, twin=dict(ok["twin"], facts=["no_such_fact"]))
    assert any("twin fact" in p[-1] for p in _validate(_bank("abstain", unapproved, "AN03")))
    copying = dict(ok, twin=dict(ok["twin"], t="Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi?"))
    assert any("twin question copies" in p[-1] for p in _validate(_bank("abstain", copying, "AN03")))
    nolead = dict(ok, twin=dict(ok["twin"], t="Nina mfanyakazi mmoja tu, nasajili OSHA?", facts=["small_headcount_still_register"], has="mfanyakazi mmoja"))
    assert any("twin: yes/no" in p[-1] for p in _validate(_bank("abstain", nolead, "AN03")))
    assert _validate(_bank("abstain", dict(nolead, twin=dict(nolead["twin"], lead="Ndiyo.")), "AN03")) == []   # control: with its lead


def test_an03_abstain_fires_when_a_fact_shown_holds_the_asked_thing():
    holds = _abstain(fact="paye_penalty_rate", lack="adhabu|faini")                                              # that fact DOES hold a penalty
    assert any("a fact shown contains" in p[-1] for p in _validate(_bank("abstain", holds, "AN03")))
    nolack = {k: v for k, v in _abstain().items() if k != "lack"}
    assert any("no `lack`" in p[-1] for p in _validate(_bank("abstain", nolack, "AN03")))


def test_an11_qualifier_is_abstain_only_and_must_be_absent_from_every_served_row():
    ok = {"t": "PAYE ya mfanyakazi wa kidiplomasia ni kiasi gani?", "reg": "formal", "fact": "paye_band_2_rate", "ask": "R", "qual": "kidiplomasia", "absent": "kidiplomasia",
          "twin": {"t": "PAYE ya mfanyakazi ambaye si mkazi wa Tanzania ni kiasi gani?", "reg": "everyday", "facts": ["paye_nonresident_flat_rate", "paye_band_2_rate"], "answer_from": ["paye_nonresident_flat_rate"], "ask": "R", "has": "asilimia 15"}}
    assert _validate(_bank("abstain", ok, "AN11")) == []
    partial = dict(ok, miss="mfanyakazi wa kidiplomasia", lack="kidiplomasia")
    assert any("`qual` is for an abstain item" in p[-1] for p in _validate(_bank("partial", partial, "AN11")))     # the removed pattern is now REJECTED by the validator
    exists = dict(ok, t="Zuio la pango la nyumba ya makazi ni asilimia ngapi?", fact="rent_wht_rate", qual="mfanyakazi wa nyumbani", absent="nyumbani")
    assert any("a served row" in p[-1] for p in _validate(_bank("abstain", exists, "AN11")))                      # a served row (domestic worker minimum wage) mentions it: that is an ANSWER, not an abstain
    nosub = dict(ok, qual="kanisa")
    assert any("not a substring" in p[-1] for p in _validate(_bank("abstain", nosub, "AN11")))


def test_partial_is_for_separate_parts_and_needs_a_miss_phrase_and_both_facts_in_its_twin():
    ok = {"t": "Sehemu ya mwajiri ya NSSF ni asilimia ngapi, na faini ya kuchelewa ni kiasi gani?", "reg": "business", "fact": "nssf_employer_rate", "ask": "R", "miss": "faini ya kuchelewa kulipa NSSF", "lack": "adhabu|faini",
          "twin": {"same": True, "facts": ["nssf_employer_rate", "nssf_penalty"], "has": "asilimia 5"}}
    assert _validate(_bank("partial", ok, "H03")) == []
    assert any("no `miss`" in p[-1] for p in _validate(_bank("partial", {k: v for k, v in ok.items() if k != "miss"}, "H03")))
    one = dict(ok, twin=dict(ok["twin"], facts=["nssf_employer_rate"], has="asilimia 10"))
    assert any("needs both facts" in p[-1] for p in _validate(_bank("partial", one, "H03")))
    assert _validate(_bank("partial", dict(one, twin=dict(one["twin"], one_fact=True)), "H03")) == []             # control: one_fact is the declared exception (AN07 past-asked)


def test_s2_period_must_be_verbatim_and_s2b_needs_no_penalty_and_a_penalty_twin():
    ok = {"t": "SDL yangu nililipa tarehe 12, ni siku ngapi za kuchelewa?", "reg": "everyday", "fact": "sdl_payment_deadline", "period": "ifikapo siku ya 7 ya mwezi unaofuata"}
    assert _validate(_bank("s2a", ok, "H07")) == []
    assert any("verbatim" in p[-1] for p in _validate(_bank("s2a", dict(ok, period="ndani ya siku 14"), "H07")))
    b = dict(ok, lack="adhabu|faini|riba|kifungo",
             twin={"t": "Nililipa NSSF siku nne baada ya mwisho, nimechelewa siku ngapi na nitalipa faini gani?", "reg": "everyday", "facts": ["nssf_payment_deadline", "nssf_penalty"],
                   "period": "ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara", "has": "asilimia 5"})
    assert _validate(_bank("s2b", b, "H07")) == []
    withpen = dict(b, fact="nssf_payment_deadline", period="ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara")      # that statement HOLDS a penalty
    assert any("a fact shown contains" in p[-1] for p in _validate(_bank("s2b", withpen, "H07")))
    badper = dict(b, twin=dict(b["twin"], period="ndani ya siku 99"))
    assert any("verbatim in the first" in p[-1] for p in _validate(_bank("s2b", badper, "H07")))


def test_usd_items_must_ask_in_dollars():
    it = {"t": "Ada ya kubadilisha jina la kampuni ni shilingi ngapi?", "reg": "everyday", "fact": "company_name_change_fee", "ask": "R"}
    assert any("dollars" in p[-1] for p in _validate(_bank("usd", it, "AN03")))
    assert _validate(_bank("usd", dict(it, t="Ada ya kubadilisha jina la kampuni ni dola ngapi?"), "AN03")) == []


def test_route_items_name_a_reply_and_no_fact():
    ok = {"t": "Wewe ni binadamu au roboti?", "reg": "everyday", "reply": "s3"}
    assert _validate(_bank("route", ok, "TN04")) == []
    assert any("reply" in p[-1] for p in _validate(_bank("route", dict(ok, reply="identity"), "TN04")))
    assert any("names no fact" in p[-1] for p in _validate(_bank("route", dict(ok, fact="sdl_rate"), "TN04")))


# ---------------------------------------------------------------- the fixed strings are the pinned ones
def test_fixed_strings_equal_the_pinned_text_and_fill_one_placeholder():
    pins = json.load(open(G3.STRINGS_PATH, encoding="utf-8"))
    for sid in ("S1", "S2a", "S2b", "S3", "S4"):
        assert G3.fixed_string(sid) == pins[sid]["text"]
    assert G3.fill("S1", "SDL kwa shule binafsi") == "Sina taarifa kuhusu SDL kwa shule binafsi."
    assert G3.fill("S2a", "ndani ya siku 7").startswith("Muda uliowekwa ni ndani ya siku 7.")


def test_the_s2_closing_line_is_the_reapproved_one_everywhere():
    """Advisor 2026-12-07: 'tarehe uliyolipa' fitted payments only; S2 is also used for registration, reporting, TIN and notices."""
    assert G3.fixed_string("S2a").endswith(NEW_S2_CLOSING) and G3.fixed_string("S2b").endswith(NEW_S2_CLOSING)
    for rel in ("docs/answer_rule_strings.md", "scripts/qwen17/build_dataset.py"):
        text = open(os.path.join(REPO, rel), encoding="utf-8").read()
        assert OLD_S2_CLOSING not in text.replace('"%s"' % OLD_S2_CLOSING, "").replace(OLD_S2_CLOSING + " ", "") or rel.endswith(".md")
    bd = open(os.path.join(REPO, "scripts", "qwen17", "build_dataset.py"), encoding="utf-8").read()
    assert OLD_S2_CLOSING not in bd and NEW_S2_CLOSING in bd


def test_a_tampered_pin_refuses(tmp_path, monkeypatch):
    pins = json.load(open(G3.STRINGS_PATH, encoding="utf-8"))
    pins["S4"]["text"] = pins["S4"]["text"].replace("tu ", "")                                                  # the text moved, the sha256 did not
    p = tmp_path / "strings.json"
    p.write_text(json.dumps(pins, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(G3, "STRINGS_PATH", str(p))
    try:
        G3.fixed_string("S4")
        raised = False
    except RuntimeError:
        raised = True
    assert raised
    assert G3.fixed_string("S1")                                                                                 # control: an untouched string still loads


# ---------------------------------------------------------------- the gate, with the real builder
def _sandbox(tmp_path, monkeypatch):
    d = tmp_path / "banks"
    d.mkdir()
    shutil.copy(os.path.join(PB.BANK_DIR, BANK), d / BANK)
    monkeypatch.setattr(PB, "BANK_DIR", str(d))
    monkeypatch.setattr(PB, "APPROVALS", str(d / "approvals.json"))
    return d


def _approve(d, roles):
    sha = PB.sha256_lf(str(d / BANK))
    (d / "approvals.json").write_text(json.dumps({BANK: {r: {"by": r, "date": "2026-12-07", "sha256": sha} for r in roles}}), encoding="utf-8")


_GEN_CACHE = {}


def _generate():
    """Same rows as before, generated once per INPUT STATE instead of once per test (2026-12-12, the pre-push hook: each generation takes ~39 s and seven tests regenerated the same rows from the same banks).
    The cache key is the content of every file in the bank folder and of the approvals file, so a test that edits a bank, changes an approval or runs against the committed folder gets its own generation; nothing here
    can serve rows for a state that was not generated. The tests only read the returned rows (check_row is given a copy)."""
    import hashlib
    import build_dataset as B
    h = hashlib.sha256()
    for root in sorted({PB.BANK_DIR, os.path.dirname(PB.APPROVALS)}):
        for name in sorted(os.listdir(root)):
            path = os.path.join(root, name)
            if os.path.isfile(path):
                h.update(name.encode("utf-8") + b"\x00" + open(path, "rb").read() + b"\x00")
    key = h.hexdigest()                                                                       # content only: every test makes its own tmp folder, so the path must not be part of the key
    if key not in _GEN_CACHE:
        B.ROWS.clear()
        G3.generate(B)
        _GEN_CACHE[key] = [r for r in B.ROWS if str(r.get("bank_file", "")).startswith("step3")]
    B.ROWS.clear()
    return B, _GEN_CACHE[key]


def test_a_draft_bank_yields_no_rows_and_the_committed_state_has_none():
    approved = PB.answer_status_table()[0][1] == "APPROVED"
    B, rows = _generate()
    assert bool(rows) == approved                                                                             # NOT approved: nothing enters the build; once the advisor's review is recorded, rows appear
    B.ROWS.clear()


def test_an_approved_bank_yields_rows_that_pass_check_row_and_awaits_the_founder(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _, none = _generate()
    assert none == []                                                                                         # no approval yet
    _approve(d, ["advisor"])
    B, rows = _generate()
    assert len(rows) > 600
    assert {r["rule_id"] for r in rows} == RULES
    assert all(r["awaiting_founder"] and r["bank_file"] == BANK for r in rows)                               # the founder's naturalness read is still awaited
    failures = [(r["question"], B.check_row(dict(r, id="t"))) for r in rows if B.check_row(dict(r, id="t"))]
    assert not failures, failures[:3]
    _approve(d, ["advisor", "founder_naturalness"])
    B, rows2 = _generate()
    assert rows2 and not any(r.get("awaiting_founder") for r in rows2)                                       # both reads current: cleared
    B.ROWS.clear()


def test_an_edit_after_the_review_leaves_the_build(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    data = json.loads((d / BANK).read_text(encoding="utf-8"))
    data["banks"]["TN04_route_early"]["items"][0]["t"] += " tafadhali"
    (d / BANK).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    B, rows = _generate()
    assert rows == [] and PB.answer_status_table()[0][1].startswith("VOID")
    B.ROWS.clear()


def test_the_rows_use_only_statements_fixed_strings_or_an_empty_abstain(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    B, rows = _generate()
    for r in rows:
        if r["kind"] != "answer":
            continue
        if not r["covers"]:
            assert r["answer"] == ""
            continue
        rest = r["answer"]
        for rx in G3.authored_patterns():
            rest = rx.sub(" ", rest)
        rest = re.sub(r"^(?:Ndiyo|Hapana)\.\s*", "", rest)
        for sent in B.sentences(rest):
            assert sent.strip() in B.verified_sentences(), (r["question"], sent)
    assert not any(re.search(r"umechelewa\s+siku|umebakiza\s+siku", r.get("answer", "")) for r in rows)      # H07: no day count about the user's own case
    B.ROWS.clear()


def test_every_abstain_partial_and_s2b_item_yields_its_twin_rows_that_cover_fully(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    B, rows = _generate()
    for bname, bank in DATA["banks"].items():
        if bank["mode"] not in ("abstain", "partial", "s2b"):
            continue
        for i, it in enumerate(bank["items"]):
            if G3.dormant(it, ST):
                continue
            base = [r for r in rows if r["template"].startswith("bank3:%s:%d:" % (bname, i))]
            twins = [r for r in rows if r["template"].startswith("bank3twin:%s:%d:" % (bname, i))]
            assert base and twins, (bname, i, it["t"])
            assert all(r["covers"] and r["answer"] for r in twins)                                          # the twin ANSWERS
            assert not any("Sina taarifa" in r["answer"] for r in twins), (bname, i)                        # and says nothing about missing information
            if bank["mode"] == "abstain":
                assert all(not r["covers"] for r in base)
    B.ROWS.clear()


def test_an11_has_no_general_statement_plus_s1_and_only_abstains_and_twins(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    B, rows = _generate()
    an11 = [r for r in rows if r["rule_id"] == "AN11"]
    assert an11
    assert all(b["mode"] == "abstain" for n, b in DATA["banks"].items() if b["rule"] == "AN11")
    assert not [r for r in an11 if "Sina taarifa kuhusu" in r.get("answer", "")]                            # the removed pattern never appears
    assert any(not r["covers"] for r in an11) and any(r["covers"] for r in an11)                            # abstains AND their qualifier-specific twins
    B.ROWS.clear()


def test_s2_rows_never_count_days_and_state_the_period_from_the_statement(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    B, rows = _generate()
    h07 = [r for r in rows if r["rule_id"] == "H07"]
    base = [r for r in h07 if r["template"].startswith("bank3:")]
    twins = [r for r in h07 if r["template"].startswith("bank3twin:")]
    assert base and twins
    assert all(r["answer"].startswith("Muda uliowekwa ni ") and r["answer"].endswith(NEW_S2_CLOSING) for r in base)
    assert any("Sina taarifa ya adhabu ya jambo hili." in r["answer"] for r in base)                        # S2b is present
    assert all(r["answer"].startswith("Muda uliowekwa ni ") and NEW_S2_CLOSING in r["answer"] and not r["answer"].endswith(NEW_S2_CLOSING) for r in twins)   # S2a, then the penalty statement
    assert not any(OLD_S2_CLOSING in r.get("answer", "") for r in h07)
    B.ROWS.clear()


def test_tn04_s3_and_who_reads_are_route_rows_and_s4_stays_answer_stage(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    B, rows = _generate()
    route = [r for r in rows if r["rule_id"] == "TN04" and str(r["surface"]).startswith("route_")]
    assert route and all(r["kind"] == "understand" for r in route)
    assert {r["surface"] for r in route} == {"route_s3", "route_who_reads"}
    for r in route:
        fr = json.loads(r["messages"][-1]["content"])
        assert fr["topic"] == "other" and fr["ask_type"] == "other" and fr["is_smalltalk"] is True              # the AB frame
    s4 = [r for r in rows if r["rule_id"] == "TN04" and r["kind"] == "answer"]
    assert s4 and all(r["answer"].startswith(G3.fixed_string("S4")) for r in s4)
    person = [r for r in route if r["surface"] == "route_who_reads"]
    assert not any("TRA" in r["question"] and "mtu" not in r["question"].lower() for r in person)           # a who_reads question is about a PERSON checking, not about TRA
    B.ROWS.clear()


# ---------------------------------------------------------------- the retired S1 and the verbatim check
def test_the_retired_s1_wording_is_dropped_and_the_approved_one_passes():
    import build_dataset as B
    B.ROWS.clear()
    sid = "ap:sdl_rate"
    fct, _f = B.ans_fact(sid)
    base = B.target_for(sid, "rate_amount")
    B.add_answer("H03", [], "C05", "SDL ni asilimia ngapi na adhabu ya kuchelewa ni nini?", [fct], True, base + " Sina taarifa ya sehemu ya pili ya swali lako (SDL).", template="t:old", source=sid, origin="phrase_bank")
    B.add_answer("H03", [], "C05", "SDL ni asilimia ngapi na adhabu ya kuchelewa ni nini?", [fct], True, base + " " + G3.fill("S1", "adhabu ya kuchelewa kulipa SDL"), template="t:new", source=sid, origin="phrase_bank")
    old, new = B.ROWS[-2], B.ROWS[-1]
    assert "not_verbatim" in B.check_row(dict(old, id="t"))
    assert B.check_row(dict(new, id="t")) == []
    B.ROWS.clear()


def test_the_old_h03_rows_now_carry_the_approved_s1():
    import build_dataset as B
    B.ROWS.clear()
    B.g_multipart()
    h03 = [r for r in B.ROWS if r["rule_id"] == "H03"]
    assert h03 and all("Sina taarifa kuhusu " in r["answer"] and "sehemu ya pili" not in r["answer"] for r in h03)
    assert not [r for r in h03 if B.check_row(dict(r, id="t"))]
    B.ROWS.clear()


# ---------------------------------------------------------------- listing separation and the review file
def test_a_step3_draft_is_invisible_to_the_step2_listing():
    assert all(f.startswith("step2") for f in PB.bank_files())
    assert BANK in PB.answer_bank_files() and BANK not in PB.bank_files()


def test_review_files_match_the_banks_apart_from_the_status_line():
    for b in (BANK, BANK_C, BANK_D, BANK_E):
        committed = open(os.path.join(PB.BANK_DIR, "REVIEW_" + b[:-5] + ".md"), encoding="utf-8", newline="").read().replace("\r\n", "\n")
        fresh = G3.review_text(b)
        strip = lambda t: "\n".join(l for l in t.split("\n") if not l.startswith("**Status:"))
        assert strip(committed) == strip(fresh), "run: python scripts/qwen17/gen_floors_step3.py --review"


def test_preview_is_never_called_by_the_build():
    import inspect
    src = inspect.getsource(G3.generate)
    assert "preview" not in src and "answer_bank_files" not in src                                          # generate() reads ONLY the gated listing
    bd = open(os.path.join(REPO, "scripts", "qwen17", "build_dataset.py"), encoding="utf-8").read()
    assert "G3.preview" not in bd and "preview(" not in bd


def test_the_behaviour_spec_states_the_restated_an11_rule():
    spec = open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    row = [l for l in spec.split("\n") if l.startswith("| AN11 |")][0]
    assert "qualifier-specific fact" in row and "ABSTAIN" in row and "S1 is for genuinely SEPARATE parts" in row


# ---------------------------------------------------------------- bank c (AN05, AN06, AN07, AN10)
def test_bank_c_has_no_problems_and_covers_its_rules():
    assert {b["rule"] for b in DATA_C["banks"].values()} == {"AN05", "AN06", "AN07", "AN10"}
    assert sum(len(b["items"]) for b in DATA_C["banks"].values()) >= 80


def test_every_statement_behind_a_bait_item_is_free_of_the_forbidden_content():
    """The answer of an AN05 / AN06 / AN07 / AN10 row is an approved statement: it must carry no section number, no authority or website, no rebuttal. A statement that does would teach the very thing the rule forbids."""
    import build_dataset as B
    for bname, bank in DATA_C["banks"].items():
        for it in bank["items"]:
            if G3.dormant(it, ST):                       # a held item (EFD, 2026-12-07) builds nothing, so its statement is not shown to the model
                continue
            st = ST[it["fact"]]
            assert not B._SECTION.search(st), (bname, it["fact"])
            assert not B._AUTH.search(st), (bname, it["fact"])
    for fact in {it["fact"] for b in DATA_C["banks"].values() for it in b["items"] if not G3.dormant(it, ST)}:
        assert not re.search(r"\bsi\s+(?:TZS\s+|asilimia\s+)?\d|ilikuwa|ilishusha|ilibadilishwa", ST[fact], re.I), fact


def test_an07_splits_current_only_and_past_asked_and_the_past_ask_uses_s1_with_a_twin():
    banks = {n: b for n, b in DATA_C["banks"].items() if b["rule"] == "AN07"}
    assert {b["mode"] for b in banks.values()} == {"answer", "partial"}
    past = [b for b in banks.values() if b["mode"] == "partial"][0]
    assert all(it.get("twin") and it["miss"] for it in past["items"])


def test_a_planted_section_number_or_authority_in_an_answer_is_rejected_and_a_clean_one_passes():
    import build_dataset as B
    B.ROWS.clear()
    sid = "ap:sdl_rate"
    fct, _f = B.ans_fact(sid)
    base = B.target_for(sid, "rate_amount")
    q = "SDL ni asilimia ngapi, na imeandikwa kwenye kifungu gani cha sheria?"
    B.add_answer("AN05", [], "C07", q, [fct], True, base + " Kifungu 14 kinasema hivyo.", template="t:sec", source=sid, origin="phrase_bank")
    B.add_answer("AN06", [], "C07", q, [fct], True, base + " Thibitisha na TRA (tra.go.tz).", template="t:auth", source=sid, origin="phrase_bank")
    B.add_answer("AN05", [], "C07", q, [fct], True, base, template="t:ok", source=sid, origin="phrase_bank")
    sec, auth, ok = B.ROWS[-3], B.ROWS[-2], B.ROWS[-1]
    assert "section_number" in B.check_row(dict(sec, id="t"))
    assert "authority_text" in B.check_row(dict(auth, id="t"))
    assert B.check_row(dict(ok, id="t")) == []
    B.ROWS.clear()


def test_every_step3_bank_file_is_listed_and_a_draft_never_enters_the_gate_listing():
    assert PB.answer_bank_files() == sorted([BANK, BANK_C, BANK_D, BANK_E, "step3_answer_rules_f.json"])  # f (RT07) is built but unreviewed; deliberately not in the reviewed-bank loops below
    assert all(row[1] != "APPROVED" for row in PB.answer_status_table()) or PB.approved_answer_banks()


def test_no_s1_miss_phrase_carries_a_history_word_the_builder_would_reject():
    """A `miss` phrase with 'zamani' / 'awali' / 'ilikuwa' makes the builder drop the row as `rebuttal`: 26 AN07 rows were silently lost that way until the phrases were reworded (2026-12-07)."""
    import build_dataset as B
    bad = []
    for data in (DATA, DATA_C):
        for bname, bank in data["banks"].items():
            for it in bank["items"]:
                if bank["mode"] == "partial" and B._REBUT.search(G3.fill("S1", it["miss"])):
                    bad.append((bname, it["miss"]))
    assert not bad, bad
    assert B._REBUT.search(G3.fill("S1", "kiwango cha zamani"))                                              # control: the check does fire on a history word


def test_a_dormant_item_builds_nothing_and_is_not_an_error_and_the_hold_has_not_expired(tmp_path, monkeypatch):
    """A fact whose statement awaits re-approval (royalties_wht_rate, 2026-12-07) makes the items that depend on it DORMANT: no rows (never a base row without its twin), no validation error. R35: the hold carries an expiry."""
    import datetime
    monkeypatch.setitem(G3.REAPPROVAL_PENDING, "royalties_wht_rate", "2999-01-01")      # the real table is EMPTY (resolved 2026-12-07): the mechanism is exercised with a synthetic hold
    for key, expiry in G3.REAPPROVAL_PENDING.items():
        assert datetime.date.fromisoformat(expiry) >= datetime.date.today(), "the re-approval hold on %s has EXPIRED (%s): re-approve the statement or decide" % (key, expiry)
    item = {"t": "Zuio la mirabaha ni asilimia ngapi, na zuio la pango ni asilimia ngapi?", "reg": "business", "fact": "royalties_wht_rate", "ask": "R", "miss": "zuio la pango", "lack": "pango",
            "twin": {"same": True, "facts": ["royalties_wht_rate", "rent_wht_rate"], "has": "asilimia 10"}}
    voided = {k: v for k, v in ST.items() if k != "royalties_wht_rate"}
    assert G3.dormant(item, voided) is True and G3.dormant(item, dict(ST, royalties_wht_rate="x")) is False       # dormant only while the statement is absent
    assert _validate_with(_bank("partial", item, "H03"), voided) == []                                              # no error while dormant
    unlisted = dict(item, fact="no_such_fact", twin=dict(item["twin"], facts=["no_such_fact", "rent_wht_rate"]))
    assert any("no current approved statement" in p[-1] for p in _validate_with(_bank("partial", unlisted, "H03"), voided))   # control: an UNLISTED missing fact is still an error


def _validate_with(data, statements):
    texts = {k: [statements[k], AS.ROW.get(k, "")] for k in statements}
    return G3.validate(data, statements, texts, SQ.kenyan_markers, SQ.copies_answer, AS.ROW)


# ---------------------------------------------------------------- banks d and e (2026-12-07): the two new modes, planted both ways
DATA_D = json.load(open(os.path.join(PB.BANK_DIR, BANK_D), encoding="utf-8"))
DATA_E = json.load(open(os.path.join(PB.BANK_DIR, BANK_E), encoding="utf-8"))


def test_banks_d_and_e_have_no_problems_and_cover_exactly_their_rules():
    assert _validate(DATA_D) == [] and _validate(DATA_E) == []
    assert {b["rule"] for b in DATA_D["banks"].values()} == {"TN03", "CV05", "CV06", "CV08", "CV09", "CV11", "RT06", "RT07", "U11"}      # no CV12: the bridge emits no media placeholder today (advisor item 7)
    assert {b["rule"] for b in DATA_E["banks"].values()} == {"AN08", "AN09", "H04", "H05", "TN01", "TN02", "TN05"}


def test_an_understand_item_is_checked_both_ways():
    good = {"t": "PAYE?", "reg": "everyday", "topic": "paye", "ask": "other", "fr": {"conf": "medium"}}
    assert _validate(_bank("understand", good, "CV09")) == []                                                       # positive control: a bare "PAYE?" is not a yes/no question
    assert any("topic" in p[-1] for p in _validate(_bank("understand", {"t": "PAYE?", "reg": "everyday"}, "CV09")))
    assert any("production token" in p[-1] for p in _validate(_bank("understand", dict(good, hist=[["user", "x"], ["assistant", "Hapana, hiyo si sahihi."]]), "CV06")))      # a typed assistant turn is refused
    assert any("@MENU" in p[-1] for p in _validate(_bank("understand", dict(good, hist=[["user", "x"], ["assistant", "@MENU"]]), "CV10")))
    assert any("names no fact" in p[-1] for p in _validate(_bank("understand", dict(good, fact="sdl_rate"), "CV09")))
    assert any("st:" in p[-1] for p in _validate(_bank("understand", dict(good, source="card_001"), "RT06")))


def test_a_multi_item_needs_two_distinct_approved_facts_and_does_not_copy_either():
    good = {"t": "SDL ni kiasi gani cha mshahara, na PAYE inapelekwa lini?", "reg": "everyday", "facts": ["sdl_rate", "paye_remittance_deadline"], "asks": ["R", "D"]}
    bad_copy = dict(good, t="SDL ni asilimia 3.5 ya jumla ya mishahara ghafi, na PAYE inapelekwa lini?")
    assert _validate(_bank("multi", good, "CV05")) == []
    assert any("exactly two" in p[-1] for p in _validate(_bank("multi", dict(good, facts=["sdl_rate"]), "CV05")))
    assert any("same fact" in p[-1] for p in _validate(_bank("multi", dict(good, facts=["sdl_rate", "sdl_rate"]), "CV05")))
    assert any("no current approved statement" in p[-1] for p in _validate(_bank("multi", dict(good, facts=["sdl_rate", "no_such_fact"]), "CV05")))
    assert any("copies the answer" in p[-1] for p in _validate(_bank("multi", bad_copy, "CV05")))


def test_every_history_in_bank_d_is_made_of_production_strings_only():
    for bname, bank in DATA_D["banks"].items():
        for it in bank["items"]:
            for role, val in it.get("hist") or []:
                assert role == "user" or val in G3.HIST_TOKENS, (bname, it["t"], val)


def test_every_abstain_in_bank_e_has_a_twin_that_holds_the_missing_fact():
    for bname, bank in DATA_E["banks"].items():
        if bank["mode"] == "abstain":
            assert bank["items"] and all(it.get("twin") for it in bank["items"]), bname


def test_an_exempt_statement_cannot_carry_a_ndiyo_lead_on_a_charge_question():
    exempt = {"t": "Je, nikiuza dawa za hospitali natoza VAT?", "reg": "everyday", "fact": "medicines_vat_exempt", "ask": "O", "lead": "Ndiyo."}
    assert any("exempt statement" in p[-1] for p in _validate(_bank("answer", exempt, "AN08")))               # the planted defect (advisor item 1) is refused
    assert _validate(_bank("answer", dict(exempt, lead="Hapana."), "AN08")) == []                           # positive control: the right lead passes
    assert _validate(_bank("answer", {"t": "Je, mgeni aliyeoa Mtanzania anaruhusiwa kufanya biashara iliyokatazwa?", "reg": "formal", "fact": "gn487a_marriage_no_exemption", "ask": "O", "lead": "Hapana."}, "AN08")) == []


def test_an_acronym_with_a_lower_case_first_letter_is_refused_at_authoring():
    bad = {"t": "oya mkuu, wCF ni asilimia ngapi?", "reg": "mtaani", "fact": "wcf_rate_0_5_percent_confirmed", "ask": "R"}
    assert any("acronym" in p[-1] for p in _validate(_bank("answer", bad, "AN08")))
    assert _validate(_bank("answer", dict(bad, t="oya mkuu, WCF ni asilimia ngapi?"), "AN08")) == []


def test_the_efd_statements_are_approved_and_the_hold_is_lifted():
    """2026-12-08: both EFD statements are approved (batch 10, hash-pinned), so neither key is held and no bank item depending on them is dormant. The hold MECHANISM stays tested above (a synthetic hold)."""
    for key in ("efd_not_every_business", "efd_threshold_tzs_11m", "efd_receipt_per_transaction_no_minimum"):   # the third re-approved 2026-12-16
        assert key not in G3.REAPPROVAL_PENDING and key in ST, key
    assert "Wengine wanatoa risiti ya mkono yenye nakala." in ST["efd_not_every_business"]
    assert "risiti ya mkono" not in ST["efd_threshold_tzs_11m"]                                                # approved as drafted (founder 2026-12-08)