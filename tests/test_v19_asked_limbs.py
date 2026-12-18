# -*- coding: utf-8 -*-
"""THE ASKED LIMB (founder verdict 2026-12-17, v19 sample row q19_03160, seed 3748411960; spec AN19). A reply that quotes only part of its statement must carry the sentence(s) the question asks for.
The 15 items below are the advisor's own list (every distinct question whose reply omitted the asked sentence, some returning the COMPLEMENT: q19_00419 'VAT return ... siku gani?' got the SDL/PAYE and company-return sentences and not the VAT 20th).
R26: the build's repair (v19_select.fix_reply rule e) and the audit (A24) are each shown to fire on the old reply and to be quiet on the right one. The statement texts are the approved ones (answer_statements.BATCH_*), never copied here."""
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


# (source key, the question as asked, the sentence indexes the advisor requires, the OLD wrong reply's indexes)
ITEMS = [
    ("tra_portal_login", "Nimesahau password ya Taxpayer Portal ya TRA, nifanyeje?", [1], [0, 2]),
    ("tra_portal_login", "kwenye mtandao wa TRA naingia kwa jina gani, na nikisahau nywila nafanyaje?", [0, 1], [1]),
    ("tra_portal_login", "Naomba maelezo ya jinsi ya kuingia kwenye mfumo wa TRA kwa mara ya kwanza.", [0], [2]),
    ("tra_portal_login", "nimepata TIN jana, naingiaje kwenye akaunti yangu ya kodi?", [0], [2]),
    ("tra_file_return_where", "nawezaje kuwasilisha ritani yangu ya kodi?", [0], [2]),
    ("tra_return_due_dates", "VAT return inatakiwa kuwa TRA siku gani ya mwezi?", [1], [0, 2]),                          # q19_00419: the complement
    ("tra_return_due_dates", "ritani ya VAT inatakiwa ifikapo tarehe ngapi?", [1], [0, 2]),
    ("tra_return_due_dates", "deadline ya return ya zuio", [0], [0, 2]),
    ("wcf_pay_contributions_channel", "Mwajiri anaruhusiwa kulipa michango ya WCF kwa njia zipi?", [0, 1], [2]),
    ("wcf_register_where", "Nasajili biashara yangu WCF wapi?", [0], [1]),
    ("tax_late_payment_interest", "nikipewa muda zaidi wa kulipa kodi, riba bado inaendelea?", [1], [0]),
    ("tax_false_statement_penalty", "ukidanganya kwa makusudi adhabu inaongezeka zaidi?", [0, 1], [1]),
    ("tax_late_payment_offence", "Mlipakodi asiyelipa kodi kwa wakati anaweza kuhukumiwa kifungo cha muda gani?", [1, 2], [1]),
    ("tax_late_payment_offence", "kifungo cha kutolipa kodi", [1, 2], [1]),
    ("tax_interest_current_percentage", "Riba ya TRA kwa sasa ni asilimia ngapi?", [0, 1], [0]),
    ("tax_interest_current_percentage", "asilimia ya riba ya kodi sasa", [0, 1], [0]),
    ("wcf_temporary_disablement_pay", "mshahara wangu ni mkubwa sana, malipo ya ulemavu wa muda yana kikomo?", [1], [0]),
    ("wcf_employer_pays_first_month", "baada ya mwezi wa kwanza malipo ya ulemavu wa muda yanatoka kwa nani?", [1], [0]),
    ("wcf_permanent_disablement_pension", "Nimepoteza kiungo kazini, nitapewa pesa kila mwezi au mara moja?", [0, 1, 2], [0]),
    ("wcf_permanent_disablement_pension", "ulemavu wangu ni wa nusu tu, pensheni inapunguzwa kulingana na kiwango?", [1], [0]),
    ("wcf_funeral_grant", "kiasi cha mazishi cha WCF kinabainishwa wapi?", [1], [0]),
    ("wcf_medical_aid_two_years", "Mkono wangu ulijeruhiwa kazini, hospitali nitalipiwa mpaka lini?", [0], [2]),
    ("nssf_maternity_claim_and_instalments", "nikijifungua nina siku ngapi kupeleka dai la fao la uzazi NSSF?", [1], [0]),
    ("nssf_maternity_claim_and_instalments", "dai la fao la uzazi NSSF", [0, 1], [0]),
    # found by reading every distinct partial reply (Step 5h)
    ("wcf_serious_misconduct_exception", "Nilikunywa pombe kazini nikaumia, bado nalipwa?", [0, 1], [1]),
    ("wcf_report_accident_channel", "Mfanyakazi wangu ameumia kazini, nampelekaje taarifa WCF?", [0, 1], [1]),
    ("wcf_report_accident_channel", "Taarifa ya ugonjwa au ajali ya kazini inawasilishwa kwa njia zipi?", [0, 1], [1]),
    ("wcf_report_accident_channel", "kuripoti ajali kazini WCF", [0, 1], [0]),
    # pinned as it was (the improved scorer alone would have moved it to the first sentence)
    ("tra_portal_login", "Nimepewa TIN lakini siwezi kuingia kwenye mtandao wa TRA, shida ni nini?", [2], [2]),
]


@pytest.mark.parametrize("key,q,need,old", ITEMS)
def test_the_pinned_sentences_are_asked_by_the_build_and_checked_by_the_audit(key, q, need, old):
    st = _sents(_stmt(key))
    sid = "ap:" + key
    assert VS.asked_limbs(sid, q, st) == need
    right = [st[i] for i in need]
    assert VS.limb_problem(sid, q, right, st) is None                                    # quiet on the right reply
    wrong = [st[i] for i in old]
    if wrong != right:
        assert VS.limb_problem(sid, q, wrong, st)                                        # fires on the old reply
        new, why = VS.fix_reply(q, sid, wrong, st)
        assert why == "e" and new == right                                               # and the repair is the pinned set, in statement order
    else:
        assert VS.fix_reply(q, sid, wrong, st) == (None, None)


def test_every_registry_prefix_identifies_exactly_one_sentence_of_a_real_statement_and_the_registry_is_not_empty():
    ents = VS.asked_entries()
    assert len(ents) >= 29
    for e in ents:
        st = _sents(_stmt(e["source"]))
        for pre in e["reply"]:
            assert len([s for s in st if s.strip().startswith(pre)]) == 1, (e["source"], pre)
        assert ("q_has" in e) != ("q_eq" in e), e


def test_a_pinned_prefix_that_matches_nothing_raises_instead_of_looking_like_an_unpinned_question():
    st = _sents(_stmt("tra_portal_login"))
    saved = VS._ASKED
    try:
        VS._ASKED = [{"source": "tra_portal_login", "q_has": "nimesahau", "reply": ["Sentensi isiyokuwepo"]}]
        with pytest.raises(ValueError):
            VS.asked_limbs("ap:tra_portal_login", "Nimesahau nywila", st)
    finally:
        VS._ASKED = saved


def test_an_unpinned_question_is_judged_by_the_improved_scorer_which_now_keeps_acronyms():
    st = _sents(_stmt("tra_return_due_dates"))
    q = "Ritani ya VAT inatakiwa lini kila mwezi?"                                       # not in the registry
    assert VS.asked_limbs("ap:tra_return_due_dates", q, st) is None
    assert VS.limb_problem("ap:tra_return_due_dates", q, [st[0]], st)                    # the SDL/PAYE sentence alone is the complement
    assert VS.limb_problem("ap:tra_return_due_dates", q, [st[1]], st) is None


def test_the_generic_heuristics_defer_to_a_pin_and_only_to_a_pin():
    """A4 (headline / figure), A10 (qualifier) and A12 (multipart) guess which sentences a question wants; for a pinned (statement, question) the advisor's read decides and A24 judges it exactly. Without this the build's audit filter DROPPED the
    pinned rows (first rebuild: three facts fell below the valid floor), so the repair was undone by the audit. Never for an unpinned question. Run in a subprocess: the v19 statements are writer sources only when CHIKE_V19_SOURCES is set BEFORE build_dataset is imported."""
    import subprocess
    code = r"""
import sys
sys.path.insert(0, 'scripts/qwen17')
import audit_dataset as AD, build_dataset as B
sid = 'ap:wcf_funeral_grant'
assert sid in B.SOURCES
st = AD._sent_split(B.SOURCES[sid]['text'])
row = lambda q, a: {'kind': 'answer', 'covers': True, 'answer': a, 'facts': [B.SOURCES[sid]['text']], 'question': q, 'id': 'p', 'source': sid, 'ask_type': 'other'}
pinned = row('kiasi cha mazishi cha WCF kinabainishwa wapi?', st[1])
assert AD._is_pinned_reply(pinned, B) and not AD.a10(pinned, B) and not AD.a4(pinned, B) and not AD.a24(pinned, B)
other = row('kiasi cha mazishi cha WCF ni kipi, kina mipaka?', st[1])
assert not AD._is_pinned_reply(other, B) and AD.a10(other, B)
print('OK')
"""
    env = dict(os.environ, CHIKE_V19_SOURCES="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True, timeout=300)
    assert p.returncode == 0 and "OK" in p.stdout, p.stdout[-400:] + p.stderr[-800:]
