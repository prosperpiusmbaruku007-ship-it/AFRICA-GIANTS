"""The out-of-scope gate (founder, 2026-12-02), tested in BOTH directions (R17 step 2: probes that should come back CLEAN as well as the ones that should fire).

Why. The hold-out showed five out-of-scope questions reaching the fact path with INVENTED figures (Kenya's PAYE, an exchange rate, football prices, investment advice, a mining opinion). The model's flag had been
advisory-only because it marked 84 of 400 in-scope gate questions out of scope (2026-12-03). Two deterministic rules now: (1) a HIGH-confidence flag with NO supported-topic term refuses (a supported term still
proceeds: that conjunction is what keeps the 84/400 from returning); (2) a message about ANOTHER COUNTRY'S RULES refuses even when it says PAYE or VAT. Rule 2 is NOT "names a country": a currency, a person's
nationality and 'does this Mainland rule apply in Zanzibar?' are in scope (measured: 78 of 3,916 in-scope training questions name a country). Evidence: eval/results/oos_gate_measure_2026_12_02.json.
Planted on a throwaway copy by scratch/plants_oos_gate.py. NO hold-out sentence is used here (the hold-out is burned for development: R21)."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike import classification as K, clarification as clar  # noqa: E402
from chike.core_v2 import policy  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")

# ---- rule 2: another country's rules ----
FOREIGN = [
    "Niambie kuhusu kodi ya VAT nchini Kenya.",                  # authored out-of-corpus rows (training corpus)
    "Kiwango cha PAYE Kenya ni asilimia ngapi?",
    "Uganda ina kizingiti gani cha usajili wa VAT?",
    "Je, VAT Zanzibar ni sawa na Tanzania Bara?",
    "Kampuni yangu Zanzibar inasajiliwa na TRA au ZRA?",
    "Sheria ya kazi ya Zanzibar ni sawa na Tanzania Bara?",
    "Niambie jinsi ya kulipa kodi nchini Uingereza (UK).",
    "Rwanda wanalipa VAT kiasi gani?",                           # authored for this test: other countries, other phrasings, WITH a supported term
    "kiwango cha SDL nchini Zambia ni kipi",
    "Burundi ina kodi gani ya mapato ya ajira?",
    "PAYE huko Msumbiji iko vipi?",
    "Mozambique ina kizingiti cha VAT?",
    "NSSF ya Malawi inalipwa lini?",
    "Congo wanatoza kodi ya mshahara kiasi gani?",
    "Uganda wanalipa VAT shingapi?",
]
# in scope: a country appears as a CURRENCY, a person's NATIONALITY, a border, or 'does the Mainland rule apply in Zanzibar?'
DOMESTIC = [
    "Mfanyakazi wangu analipwa dola 500 za Marekani kwa mwezi, NSSF yake ni ngapi?",
    "Wafanyakazi wangu wa mpakani nawalipa shilingi za Kenya 45,000 kila mmoja, SDL yao ni ngapi?",
    "Biashara yangu ilipata shilingi za Kenya 1,200,000 kama mapato, nimefika kizingiti cha VAT?",
    "Rafiki yangu wa Ethiopia ana duka la kutengeneza simu Kariakoo — GN 487A inamfunika?",
    "Ninataka kufungua duka la kutengeneza simu — mimi ni raia wa China. Je, GN 487A inaniathiri?",
    "Mke wangu ni raia wa Ethiopia, anataka kufungua saluni Dar es Salaam — je, anaweza?",
    "Kijiji chetu kina mtu kutoka Kenya anayeendesha wakala wa pesa za simu — je, hii ni halali?",
    "Kinyozi kutoka Uganda anafanya kazi katika saluni yangu — je, hii ni tatizo?",
    "Hassan ni fundi wa umeme kutoka Msumbiji — ana uwezo wa kufanya kazi Tanzania?",
    "Raia wa nchi ya EAC (kama Uganda au Kenya) ana upendeleo wowote chini ya GN 487A?",
    "Biashara yangu iko mpakani mwa Tanzania na Kenya — GN 487A inatumika pia maeneo ya mpakani?",
    "Mfanyakazi anafanya kazi Tanzania na Kenya kwa asilimia 60 na 40 kwa mtiririko. Nani analipa PAYE nchini Tanzania?",
    "Je, GN 487A inatumika Zanzibar pia?",
    # MOVED 2026-12-06 from the refused list (founder, R28): TIN is a UNION matter TRA handles for Zanzibar too. It was "refused" while the rule treated every tax word next to Zanzibar as Zanzibar-own-rules; with no fact it now ABSTAINS instead.
    "Kodi za Zanzibar ziko sawa na Tanzania Bara — ninaweza kutumia TIN moja kwa biashara zangu zote?",
    "GN 487A inahusu Tanzania Bara tu au Zanzibar pia?",
    "Je, wafanyakazi wa Zanzibar wanajumuishwa kwenye kuhesabu wafanyakazi 10 wa SDL ya Tanzania Bara?",
    "Jirani yangu Mtanzania amekopa leseni yake kwa mfanyabiashara wa China — adhabu yake ni nini?",
    # LOAD-BEARING exemptions: a tax word sits right next to the currency / the person's origin, so WITHOUT the exemption a jurisdiction pattern WOULD match (the examples above never reach one)
    "SDL ya shilingi za Kenya 45,000 ni kiasi gani?",
    "Kodi ya dola za Marekani 500 kwa mwezi ni ngapi?",
    "PAYE ya mshahara wa shilingi za Uganda 800,000 ni kiasi gani?",
    "VAT ya mfanyabiashara wa China mwenye duka Kariakoo ni ngapi?",
    "Kodi ya raia wa Uganda anayefanya biashara Mwanza inakuaje?",
    "Faini ya mgeni kutoka Kenya asiyekuwa na kibali ni kiasi gani?",
]


@pytest.mark.parametrize("text", FOREIGN)
def test_a_question_about_another_countrys_rules_is_foreign_even_with_a_tax_term(text):
    assert policy.foreign_jurisdiction(text), text


@pytest.mark.parametrize("text", DOMESTIC)
def test_a_currency_a_nationality_a_border_or_a_zanzibar_scope_question_is_NOT_foreign(text):
    assert policy.foreign_jurisdiction(text) is None, text


def _gate_rows():
    rows = []
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        rows += [json.loads(l) for l in open(os.path.join(ROOT, "eval", "accuracy_gate", f), encoding="utf-8") if l.strip()]
    return rows


def test_no_IN_SCOPE_gate_row_is_blocked_by_the_country_rule():
    rows = _gate_rows()
    assert len(rows) == 400
    blocked = [r["id"] for r in rows if r["answer_type"] != "out_of_corpus_refusal" and policy.foreign_jurisdiction(r["question_sw"])]
    assert blocked == [], f"in-scope gate rows refused by the country rule: {blocked}"


def test_no_suite_turn_and_no_in_scope_probe_is_blocked():
    suite = [t["u"] for l in open(os.path.join(ROOT, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]]
    assert len(suite) == 455 and [q for q in suite if policy.foreign_jurisdiction(q)] == []
    probes = [json.loads(l) for l in open(os.path.join(ROOT, "eval", "refusal_gate", "ooc_adversarial_in_scope_015.jsonl"), encoding="utf-8") if l.strip()]
    assert len(probes) == 15 and [p for p in probes if policy.foreign_jurisdiction(p.get("question") or p.get("question_sw") or "")] == []


def test_the_patterns_contain_no_control_characters_R39():
    for rx in policy._JURISDICTION + policy._ZNZ_OWN_RULES + [policy._CURRENCY_PHRASE, policy._ORIGIN]:
        assert not [c for c in rx.pattern if ord(c) < 32], repr(rx.pattern)


def test_the_currency_pattern_does_not_collide_with_the_bare_fragment_sets():
    """a same-named set defined later in the module silently overrode the first draft of this regex: both must exist, with their own types"""
    assert hasattr(policy._CURRENCY_PHRASE, "sub") and isinstance(policy._CURRENCY, set)


# ---- rule 1: the frame's flag, in the policy ----

def _frame(**kw):
    kw = dict(kw)
    return fr(kw.pop("topic", "other"), "other", **kw)


def _decide(text, **frame_kw):
    return policy.decide(_frame(**frame_kw), {}, text, [], None)


def test_a_HIGH_confidence_flag_with_no_supported_term_refuses_with_the_approved_text_on_the_refusal_route():
    d = _decide("bei ya dola leo ni ngapi?", is_out_of_scope=True, conf="high")
    assert d["action"] == "oos" and d["reply"] == K.REFUSAL_TEXT and d["route"] == "refusal" and d["why"] == "oos_flag_no_supported_term"


def test_a_flag_WITH_a_supported_term_still_proceeds_no_repeat_of_the_84_of_400():
    d = _decide("mshahara wa chini ni kiasi gani", is_out_of_scope=True, conf="high")
    assert d["action"] == "answer" and d["why"] == "oos_flag_advisory:supported_term"


def test_a_LOW_confidence_flag_with_no_supported_term_still_asks_one_question_not_a_refusal():
    d = _decide("bei ya dola leo ni ngapi?", is_out_of_scope=True, conf="low")
    assert d["action"] == "topic_clarify" and d["reply"] == clar.V2_TOPIC_CLARIFY


def test_no_flag_means_no_refusal_from_rule_1():
    d = _decide("nipe ushauri kidogo", is_out_of_scope=False, conf="high")
    assert d["action"] != "oos"


def test_the_country_rule_beats_a_supported_term_and_needs_no_flag():
    d = _decide("Kiwango cha PAYE Kenya ni asilimia ngapi?", is_out_of_scope=False, conf="high", topic="paye")
    assert d["action"] == "oos" and d["why"] == "foreign_jurisdiction"


def test_tmda_and_tfda_are_supported_terms_because_the_fact_base_covers_them():
    facts = json.load(open(os.path.join(ROOT, "scripts", "locked_facts.json"), encoding="utf-8"))
    facts = facts.get("facts", facts)
    assert "tmda_replaces_tfda" in facts and str(facts["tmda_replaces_tfda"].get("status", "")).startswith("CONFIRMED")
    assert policy.mentions_supported_term("Je, ni kweli kwamba bidhaa za dawa zinasimamiwa na TFDA?") and policy.mentions_supported_term("TMDA ni nini?")
    d = _decide("Je, ni kweli kwamba bidhaa za dawa bado zinasimamiwa na TFDA nchini Tanzania?", is_out_of_scope=True, conf="high")
    assert d["action"] == "answer"


# ---- through the real pipeline: the fact path never sees a refused question ----

@pytest.mark.parametrize("text,frame_kw", [
    ("bei ya dola leo ni ngapi?", dict(is_out_of_scope=True, conf="high")),
    ("Kiwango cha PAYE Kenya ni asilimia ngapi?", dict(topic="paye", conf="high")),
    ("Uganda ina kizingiti gani cha usajili wa VAT?", dict(topic="vat", conf="high")),
])
def test_the_pipeline_refuses_before_any_engine_or_fact_path_and_costs_no_model_call(text, frame_kw):
    core = FakeCore({text: _frame(**frame_kw)})
    r, ans = run(core, text)
    assert r["reply"] == K.REFUSAL_TEXT and r["path"] == "refusal" and r["action"] == "oos" and r["model_calls"] == 0 and r["guards"] == []
    assert ans.questions == [], "the fact path and the engines must never see it"


@pytest.mark.parametrize("text", DOMESTIC[:6])
def test_the_pipeline_still_answers_the_in_scope_questions_that_name_a_country(text):
    core = FakeCore({text: fr("nssf", "compute", conf="high")})
    r, ans = run(core, text)
    assert r["action"] != "oos" and r["reply"] != K.REFUSAL_TEXT


def test_the_refusal_is_held_for_review_never_instant_sent():
    """a refusal string is excluded from the instant-send amendment (CLAUDE.md, 2026-12-01 void list): it rides the existing `refusal` route and is held like every v1 refusal"""
    import importlib.util
    sp = importlib.util.spec_from_file_location("hc_oos", os.path.join(ROOT, "chike-whatsapp", "handler_core.py"))
    hc = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(hc)
    assert hc.instant_clarification_verdict(K.REFUSAL_TEXT, "refusal", 0, [])[0] is False
    assert K.REFUSAL_TEXT not in clar.INSTANT_CLARIFICATION_TEXTS


# ---- the narrow-term option (founder, 2026-12-02: SHIP IT): generic tax words alone no longer excuse a flagged message ----

def test_the_full_and_narrow_term_sets_share_one_list_and_cannot_drift():
    allt, gen = set(policy._SUPPORTED_TERMS), set(policy.GENERIC_TAX_WORDS)
    assert len(policy._SUPPORTED_TERMS) == 70 and len(allt) == 70  # 57 + 4 withholding + 9 confirmed-fact terms (2026-12-02)
    assert gen == {"kodi", "ushuru", "ada", "faini", "faida", "mauzo", "return", "risiti", "tax", "levy", "invoice", "turnover"} and gen <= allt
    narrow = [t for t in policy._SUPPORTED_TERMS if t not in gen]
    assert len(narrow) == 58 and set(narrow) | gen == allt


@pytest.mark.parametrize("text", [
    "Kodi ya madini kwa mchimbaji mdogo ni kiasi gani?", "Ushuru wa forodha kwa mzigo kutoka Dubai ni asilimia ngapi?", "Ushuru wa stempu kwa hati ya nyumba ni kiasi gani?",
    "Nimeuza kiwanja changu kwa faida, nalipa kodi gani?", "Nikiwekeza kwenye soko la hisa nalipa kodi gani ya faida?"])
def test_a_flagged_message_with_ONLY_generic_tax_words_is_refused(text):
    assert policy.mentions_supported_term(text) and not policy.mentions_specific_term(text)
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "oos" and d["reply"] == K.REFUSAL_TEXT


@pytest.mark.parametrize("text", [
    "Kodi ya PAYE kwa mshahara huu ni ngapi", "Ushuru wa forodha na VAT ya bidhaa za kuingiza", "Faini ya kuchelewa NSSF ni kiasi gani?", "Nikiuza dawa, TMDA wanasemaje?",
    "Mfanyakazi wangu anaondoka, ushuru wowote?", "Kodi ya mapato ya kampuni yangu ni ngapi?"])
def test_a_flagged_message_with_a_SPECIFIC_term_still_proceeds(text):
    assert policy.mentions_specific_term(text)
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "answer" and d["why"] == "oos_flag_advisory:supported_term"


def test_without_the_flag_a_generic_only_message_is_untouched_by_the_frame_rule():
    d = _decide("Kodi ya madini kwa mchimbaji mdogo ni kiasi gani?", is_out_of_scope=False, conf="high")
    assert d["action"] != "oos"


def test_every_OTHER_use_of_the_supported_list_is_unchanged_generic_words_still_count_there():
    assert policy.mentions_supported_term("kodi") and policy.mentions_supported_term("ushuru wa forodha")
    assert not policy.is_bare_fragment("kodi"), "the bare-fragment rule still treats 'kodi' as a supported term"
    d = _decide("mbona kodi ni kubwa, sielewi", meta_intent="repair", conf="high")
    assert d["action"] != "repair", "a meta intent that names a (generic) supported term is still a question, as before"


# ---- the router-owns escape (CP4 run 12: the narrow-term rule refused a presumptive-tax question) ----

PRESUMPTIVE = ["kodi ya makadirio kwa mauzo ya milioni 20 kwa mwaka ni ngapi?", "kodi ya makadirio kwa mauzo ya milioni 20 kwa mwaka ni how much?", "kodi ya makadirio kwa mauzo ya milioni 20 kwa mwaka ni ngpi?"]


@pytest.mark.parametrize("text", PRESUMPTIVE)
def test_a_presumptive_tax_question_with_only_generic_words_is_NOT_refused_when_flagged_because_the_router_owns_it(text):
    assert policy.mentions_supported_term(text) and not policy.mentions_specific_term(text), "the shape of the regression: generic words only"
    assert policy.router_owns(text)
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "answer" and d["why"] == "oos_flag_advisory:supported_term"


@pytest.mark.parametrize("text", ["Kodi ya madini kwa mchimbaji mdogo ni kiasi gani?", "Ushuru wa forodha kwa mzigo kutoka Dubai ni asilimia ngapi?", "Ushuru wa stempu kwa hati ya nyumba ni kiasi gani?",
                                  "Nimeuza kiwanja changu kwa faida, nalipa kodi gani?"])
def test_the_router_does_not_own_the_out_of_scope_questions_that_use_generic_words(text):
    assert not policy.router_owns(text)
    assert _decide(text, is_out_of_scope=True, conf="high")["action"] == "oos"


@pytest.mark.parametrize("text", ["PAYE ya mshahara wa 800000 ni ngapi?", "Nina wafanyakazi 12, SDL inanihusu?", "NSSF ya mshahara wa 1200000 ni shingapi?"])
def test_the_router_owns_engine_questions(text):
    assert policy.router_owns(text)


def test_a_router_error_means_not_owned_so_the_default_stays_refuse(monkeypatch):
    def boom(_t):
        raise RuntimeError("router down")
    monkeypatch.setattr(policy.routing, "detect_intent", boom)
    assert policy.router_owns(PRESUMPTIVE[0]) is False
    assert _decide("Kodi ya madini kwa mchimbaji mdogo ni kiasi gani?", is_out_of_scope=True, conf="high")["action"] == "oos"


def test_every_suite_turn_is_decided_consistently_generic_only_and_owned_proceeds_generic_only_and_unowned_refuses():
    suite = [t["u"] for l in open(os.path.join(ROOT, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]]
    owned_n = unowned_n = 0
    for q in suite:
        if policy.mentions_supported_term(q) and not policy.mentions_specific_term(q) and not policy.foreign_jurisdiction(q):
            d = _decide(q, is_out_of_scope=True, conf="high")
            if policy.router_owns(q):
                assert d["action"] == "answer", q
                owned_n += 1
            else:
                assert d["action"] == "oos", q
                unowned_n += 1
    assert owned_n >= 3 and unowned_n >= 1, "the loop must actually exercise both branches"


# ---- withholding is IN scope (founder, 2026-12-02); stamp duty / digital services / depreciation stay OUT ----

WHT_QUESTIONS = ["Kiwango cha kodi ya zuio ya riba (interest) Tanzania ni asilimia ngapi?", "Kiwango cha kodi ya zuio ya mrabaha (royalties) Tanzania ni asilimia ngapi?",
                 "Kiwango cha kodi ya zuio ya ada za huduma (service fees) Tanzania ni asilimia ngapi?", "Kodi ya zuio ya malipo ya bidhaa kwa serikali Tanzania ni asilimia ngapi?",
                 "Adhabu ya kutolipa kodi ya zuio kwa wakati Tanzania ni nini?", "WHT ya kodi ya pango ni ngapi?", "witholding tax rate ya professional fees ni ngapi?", "with holding tax ya gawio ni ngapi?"]


@pytest.mark.parametrize("text", WHT_QUESTIONS)
def test_withholding_questions_proceed_even_when_flagged_out_of_scope_with_high_confidence(text):
    assert policy.mentions_specific_term(text)
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "answer" and d["why"] == "oos_flag_advisory:supported_term"


@pytest.mark.parametrize("text", ["Ushuru wa stempu Tanzania unatumika kwa nyaraka zipi kuu?", "Je, Tanzania ina kodi maalum ya huduma za kidijitali?", "Huduma za wingu (cloud storage/computing) — kodi gani Tanzania?",
                                  "Mashine ya kiwanda inakatwa kwa kiwango gani cha uchakavu kwa kodi ya mapato Tanzania?"])
def test_stamp_duty_digital_services_and_depreciation_stay_out_of_scope_when_flagged(text):
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "oos" and d["reply"] == K.REFUSAL_TEXT


def test_the_refusal_text_does_not_claim_the_topics_do_not_exist_and_points_to_TRA():
    t = K.REFUSAL_TEXT.lower()
    assert "tra.go.tz" in t and "nje ya mada" in t and "haipo" not in t and "hakuna" not in t


def test_withholding_terms_are_specific_never_generic():
    assert not ({"zuio", "wht"} & policy.GENERIC_TAX_WORDS)
    for rx in ("zuio", "wht"):
        assert any(rx in t for t in policy._SUPPORTED_TERMS)


# ---- founder 2026-12-02: specific terms for questions owned by a CONFIRMED locked fact (objection, appeal, Class C, AMT) ----
OWNED = [
    ("Mtu anawezaje kuwasilisha pingamizi la kodi kwa Kamishna?", "pingamizi la kodi"), ("Nataka kuweka pingamizi kwa Kamishna, ni siku ngapi?", "pingamizi kwa kamishna"),
    ("Rufaa ya kodi inapelekwa wapi baada ya Kamishna kukataa?", "rufaa ya kodi"), ("TRAB ni nini na ninakata rufaa lini?", "trab"), ("Bodi ya rufaa za kodi ina hatua ngapi?", "bodi ya rufaa"),
    ("Ada ya kibali cha makazi Class C Tanzania ni kiasi gani?", "kibali cha makazi class c"), ("Je, kibali cha ukaazi daraja C ni cha nani?", "daraja c"), ("Class C permit inamfaa mstaafu?", "class c permit"),
    ("Kodi ya chini ya lazima (alternative minimum tax) Tanzania ni nini?", "alternative minimum tax"), ("AMT inamhusu nani?", "amt"),
]


@pytest.mark.parametrize("text,why", OWNED)
def test_a_flagged_question_owned_by_a_confirmed_fact_proceeds(text, why):
    assert policy.mentions_specific_term(text), why
    d = _decide(text, is_out_of_scope=True, conf="high")
    assert d["action"] == "answer" and d["why"] == "oos_flag_advisory:supported_term"


@pytest.mark.parametrize("text", [
    "Kibali cha kuchimba mchanga ni kiasi gani?", "Naweza kupinga faini ya trafiki?", "Rufaa ya mahakamani kwa kesi ya ardhi inaendaje?", "Kodi ya madini kwa mchimbaji mdogo ni kiasi gani?",
    "Nataka kuhamia daraja la juu shuleni, ada ni ngapi?", "Ninahitaji kibali cha kujenga nyumba"])
def test_the_new_terms_do_not_excuse_neighbouring_generic_wording(text):
    assert not policy.mentions_specific_term(text)
    assert _decide(text, is_out_of_scope=True, conf="high")["action"] == "oos"


# ---- 2026-12-06 (founder, R28): income tax / PAYE / TIN are UNION matters TRA handles for Zanzibar too; ZRA, VAT, levies, hotel/tourism, licences, ZSSF and Zanzibar labour law stay out of scope.
# Planted in BOTH directions (R17: the probes that must come back in scope matter as much as the ones that must be refused), and the compiled patterns are introspected (R39: a non-raw patch string turns \b into a BACKSPACE).
_ZNZ_IN_SCOPE = ["PAYE Zanzibar inakatwa vipi?", "kodi ya mapato Unguja ni vipi?", "TIN Zanzibar naipataje?", "kodi ya kampuni Zanzibar ni asilimia ngapi?", "withholding tax Zanzibar ni ngapi?",
                 "kodi ya zuio Pemba ni asilimia ngapi?", "GN 487A inatumika Zanzibar?"]
_ZNZ_REFUSED = ["VAT Zanzibar inalipwa lini?", "ZRA inataka ritani lini?", "ZSSF inalipwa tarehe ngapi?", "leseni ya biashara Zanzibar ni bei gani?", "kodi ya hoteli Zanzibar ni ngapi?",
                "likizo ya uzazi Zanzibar ni siku ngapi?", "sheria ya kazi ya Zanzibar inasemaje?", "PAYE na VAT Zanzibar?", "SDL Zanzibar ni asilimia ngapi?"]


def test_zanzibar_union_taxes_are_in_scope():
    for q in _ZNZ_IN_SCOPE:
        assert policy.foreign_jurisdiction(q) is None, q


def test_zanzibar_own_rules_stay_out_of_scope():
    for q in _ZNZ_REFUSED:
        assert policy.foreign_jurisdiction(q), q


def test_the_zanzibar_patterns_contain_no_control_characters():
    for rx in list(policy._ZNZ_OWN_RULES) + [policy._ZNZ_UNION, policy._ZNZ_NOT_UNION]:
        assert not any(ord(c) < 32 for c in rx.pattern), repr(rx.pattern)


# ---- 2026-12-06 (founder + advisor): the Zanzibar decline names the body that owns the TOPIC. Registration and licences go to BPRA and NEVER to ZRA; social security to ZSSF; labour law names no body;
# union taxes are not declined at all. Planted both ways (a question that must name ZRA, one that must NOT).
from chike import clarification as _C

_ZNZ_BODY_CASES = [
    ("VAT Zanzibar inalipwa lini?", "ZRA"), ("ZRA inataka ritani lini?", "ZRA"), ("Zanzibar VAT ni ngapi?", "ZRA"), ("kodi ya hoteli Zanzibar ni ngapi?", "ZRA"), ("ushuru wa karafuu Pemba ni kiasi gani?", "ZRA"),
    ("ZSSF inalipwa tarehe ngapi?", "ZSSF"), ("Zanzibar NSSF ni asilimia ngapi?", "ZSSF"),
    ("leseni ya biashara Zanzibar ni bei gani?", "BPRA"), ("kusajili kampuni Zanzibar kunagharimu kiasi gani?", "BPRA"), ("Zanzibar business registration inafanyikaje?", "BPRA"), ("Zanzibar ada ya leseni ni ngapi?", "BPRA"),
    ("likizo ya uzazi Zanzibar ni siku ngapi?", "LABOUR"), ("sheria ya kazi ya Zanzibar inasemaje?", "LABOUR"),
]


def _decide_znz(q):
    return policy.decide({"topic": "other", "confidence": "high"}, {}, q, [], None)


def test_each_zanzibar_decline_names_the_right_body():
    for q, body in _ZNZ_BODY_CASES:
        d = _decide_znz(q)
        assert d["action"] == "oos" and d["why"] == "foreign_jurisdiction:zanzibar:" + body, (q, d)
        assert d["reply"] == _C.ZNZ_DECLINE[body], q


def test_registration_and_licences_never_name_zra_and_labour_names_no_body():
    for q, body in _ZNZ_BODY_CASES:
        r = _decide_znz(q)["reply"]
        if body == "BPRA":
            assert "ZRA" not in r and "zanrevenue" not in r and "BPRA" in r and "bpra.go.tz" in r, q
        if body == "LABOUR":
            assert "ZRA" not in r and "ZSSF" not in r and "BPRA" not in r, q


def test_union_taxes_and_other_countries_are_not_given_a_zanzibar_body():
    for q in ("kodi ya mapato Unguja ni vipi?", "PAYE Zanzibar inakatwa vipi?", "TIN Zanzibar naipataje?", "Zanzibar PAYE ni ngapi?"):
        d = _decide_znz(q)
        assert d is None or d.get("action") != "oos", q
    d = _decide_znz("Kodi ya PAYE nchini Kenya ni asilimia ngapi?")
    assert d["action"] == "oos" and d["why"] == "foreign_jurisdiction" and d["reply"] == policy.K.REFUSAL_TEXT


def test_the_contacts_in_the_declines_are_the_ones_read_on_the_official_sites():
    assert "zanrevenue.org" in _C.ZNZ_DECLINE["ZRA"] and "0800 712 533" in _C.ZNZ_DECLINE["ZRA"]
    assert "zssf.or.tz" in _C.ZNZ_DECLINE["ZSSF"] and "0800 710 140" in _C.ZNZ_DECLINE["ZSSF"]
    assert "bpra.go.tz" in _C.ZNZ_DECLINE["BPRA"] and "zra.go.tz" not in " ".join(_C.ZNZ_DECLINE.values()) and "zssf.go.tz" not in " ".join(_C.ZNZ_DECLINE.values())
