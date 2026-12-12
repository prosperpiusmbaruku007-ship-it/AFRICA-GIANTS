# -*- coding: utf-8 -*-
"""Claim-level grounding, lead support, where-address and the literal-null cleanup (founder verdict 2026-12-12 on the v18 sample, rows q18_08765, q18_08877, q18_04759). R26: every rule fires on the planted defect and stays quiet on the clean case;
the built dataset is re-scanned."""
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import v18_ground as G  # noqa: E402

SENT = lambda t: [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]    # noqa: E731


def test_row_q18_08765_the_reply_adds_what_the_shown_fact_never_said_and_the_statement_as_the_fact_supports_it():
    reply = "Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi."
    thin = ["penalty imprisonment non citizen: six months", "gn487a prohibited activity 15: Prohibited activity 15: Ownership and operation of micro and small industries"]
    assert G.ungrounded(reply, thin, SENT), "the clause is supported by no shown fact"
    assert G.ungrounded(reply, [reply] + thin[1:], SENT) == [], "the statement itself, shown, supports it"


def test_the_index_row_is_shown_only_when_it_supports_every_sentence_of_the_statement():
    import build_dataset as B
    key = "ap:penalty_imprisonment_non_citizen"
    assert B.ans_fact(key)[1] == "verified_text", "the thin 'six months' fragment must not be the shown fact any more"
    assert G.fact_grounds("SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara.", "SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi.", SENT)
    assert not G.fact_grounds("SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara.", "sdl payer: employer only", SENT)


def test_no_shown_fact_or_built_index_row_carries_a_literal_null_or_none():
    import build_dataset as B
    bad = [k for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS) if re.search(r"\b(?:null|None)\b", t)]
    assert bad == [], bad
    facts = json.load(open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
    for k in ("penalty_imprisonment_non_citizen", "penalty_imprisonment_tanzanian_citizen", "unpaid_contribution_penalty_frequency"):
        assert not re.search(r"\b(?:null|None)\b", facts[k]["correct_value"]), k
    assert G.clean_null("penalty imprisonment non citizen: six months null") == "penalty imprisonment non citizen: six months"
    assert G.clean_null("a null hypothesis is not removed mid-sentence") == "a null hypothesis is not removed mid-sentence"
    row = {"kind": "answer", "question": "swali", "answer": "jibu", "facts": ["x: six months null"], "messages": [{"role": "system", "content": ""}, {"role": "user", "content": "u"}, {"role": "assistant", "content": json.dumps({"covers": True, "answer": "jibu"})}]}
    assert "null_in_fact" in B.check_row(dict(row, id="t")), "the build check fires on a planted null"
    assert "null_in_fact" not in B.check_row(dict(row, id="t", facts=["x: six months"]))


STMT = ("VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6). Marejesho ya pesa hupewa mwenye asilimia 50 au zaidi ya mauzo au pembejeo zake zinazohusu mauzo ya zero-rated, "
        "au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada.")


def test_row_q18_08877_a_conditional_refund_answer_has_no_lead_and_states_the_condition_then_the_default():
    q = "biashara yetu inauza nje na ina VAT ya ziada kila mwezi, tunarudishiwa pesa?"
    first, second = SENT(STMT)
    new, changed = G.fix_lead(q, "Ndiyo. " + first, SENT(STMT))
    assert changed and not new.startswith(("Ndiyo", "Hapana")), new
    assert new == second + " " + first, "the sentence answering 'kurudishiwa pesa' comes first, then the default (carry forward)"


def test_a_plain_supported_lead_and_a_restated_claim_lead_are_left_alone_and_a_conditional_reply_loses_its_lead():
    assert G.fix_lead("SDL inalipwa na mwajiri?", "Ndiyo. SDL inalipwa na mwajiri peke yake.", ["SDL inalipwa na mwajiri peke yake."]) == ("Ndiyo. SDL inalipwa na mwajiri peke yake.", False)
    assert G.fix_lead("Je, SDL si ya mwajiri?", "Ndiyo, ni ya mwajiri. SDL inalipwa na mwajiri peke yake.", ["SDL inalipwa na mwajiri peke yake."])[1] is False
    new, ch = G.fix_lead("mgeni anaweza kufungua saluni?", "Hapana. Saluni imekatazwa, isipokuwa kwa mwenye kibali.", ["Saluni imekatazwa, isipokuwa kwa mwenye kibali."])
    assert ch and new == "Saluni imekatazwa, isipokuwa kwa mwenye kibali."
    assert G.fix_lead("x?", "Ndiyo. Jibu. Sina taarifa kuhusu muda.", ["Jibu."])[0] == "Ndiyo. Jibu. Sina taarifa kuhusu muda."


def test_the_audit_rules_fire_on_the_planted_defects_and_stay_quiet_on_the_clean_rows():
    import audit_dataset as AD
    bad, good = AD.plant(None)
    for k in ("A17_reply_claims_grounded_in_shown_facts", "A18_yes_no_lead_supported_by_reply", "A19_where_question_gives_the_address"):
        assert bad[k] is True and good[k] is True, k


def test_where_questions_get_the_address_a_shown_fact_holds_tra_and_brela():
    f = ["efd approved supplier verification: check tra.go.tz/page/efd-vfd-suppliers, which publishes a list."]
    assert G.where_url("Where do I find the list ya EFD suppliers authorised na TRA?", f) == "tra.go.tz/page/efd-vfd-suppliers"
    assert G.where_sentence("tra.go.tz/page/efd-vfd-suppliers") == "Tazama tra.go.tz/page/efd-vfd-suppliers."
    assert G.WHERE_RX.search("Orodha iko hapa. Tazama tra.go.tz/page/efd-vfd-suppliers.")
    assert G.where_url("Nitapata wapi fomu ya kusajili kampuni?", ["usajili unafanywa kupitia brela.go.tz (ORS portal)"]) == "brela.go.tz"
    assert G.where_url("Ada ya BRELA ni kiasi gani?", f) is None, "not a where question"
    assert G.where_url("Nitapata wapi orodha?", ["hakuna anwani hapa"]) is None, "no shown address: nothing to add"


def _rows():
    out = []
    for sp in ("train", "valid"):
        p = os.path.join(REPO, "datasets", "qwen17_v18", sp + ".jsonl")
        if os.path.exists(p):
            out += [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]
    return out


def test_the_built_dataset_has_no_ungrounded_reply_no_unsupported_lead_no_missing_address_and_no_null_fact():
    import audit_dataset as AD
    import build_dataset as B
    rows = _rows()
    assert len(rows) > 10000
    AD.OUTDIR = os.path.join(REPO, "datasets", "qwen17_v18")
    bad = []
    old_valid = AD._old_valid_ids()
    frozen_null = 0
    for r in rows:
        if r["kind"] == "answer" and any(re.search(r"\b(?:null|None)\b", f) for f in r.get("facts", [])):
            if r["id"] in old_valid:
                frozen_null += 1                                       # the v17 valid file is the frozen yardstick: reported, never edited
            else:
                bad.append(("null", r["id"]))
        for fn in (AD.a17, AD.a18, AD.a19):
            if fn(r, B):
                bad.append((fn.__name__, r["id"]))
    assert bad == [], bad[:6]
    assert frozen_null <= 10, frozen_null
    r8 = [r for r in rows if r.get("source") == "ap:penalty_imprisonment_non_citizen" and r["kind"] == "answer" and r.get("covers")]
    assert r8 and all(any("kufutwa" in f or "visa" in f.lower() for f in r["facts"]) or "kufutwa" not in r["answer"] for r in r8), "a reply that mentions the visa revocation must have been shown it"
    where = [r for r in rows if r["kind"] == "answer" and r.get("covers") and r["id"].startswith("q18_") and G.where_url(r["question"], r["facts"])]
    assert where and all(G.where_url(r["question"], r["facts"]) in r["answer"] for r in where)
