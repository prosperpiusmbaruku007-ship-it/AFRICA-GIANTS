# -*- coding: utf-8 -*-
"""CHIKE v2 UNDERSTAND job: frame schema, prompt and authored few-shot (the single copy: production and the eval harness both import this).

The frame is UNDERSTANDING ONLY: no answer text, no facts. Few-shot examples are AUTHORED here, not taken from the conversation suite or from the founder's hold-out set
(eval/conversation/holdout_founder/), which must NEVER be used for few-shot or tuning. `missing` is DERIVED by policy from topic + slots (`derived_missing`); the model's own list is ignored.
"""
import json
import re

TOPICS = ["sdl", "paye", "nssf", "wcf", "vat", "efd", "minimum_wage", "employment_terms", "business_registration", "other"]
TASKS = ["rate", "compute", "applicability", "deadline", "procedure", "penalty", "registration", "other"]
SLOT_KEYS = ["employee_count", "salary_one_employee", "payroll_total", "amount"]
# WHAT THE ASKER WANTS TO KNOW (founder, 2026-12-04, for the card step: a card is served only when the question's ask_type is one the card answers). Seven values, closed. Mapping of the founder's
# wording: rate/amount = rate_amount, deadline/when = deadline_when, who_pays/who = who_pays, penalty = penalty, threshold/count = threshold_count, how/process = how_process.
ASK_TYPES = ["rate_amount", "deadline_when", "who_pays", "penalty", "threshold_count", "how_process", "other"]

SCHEMA = {
    "type": "object",
    "properties": {
        "topic": {"type": "string", "enum": TOPICS},
        "task": {"type": "string", "enum": TASKS},
        "ask_type": {"type": "string", "enum": ASK_TYPES},
        "slots": {"type": "object", "properties": {k: {"type": ["integer", "null"]} for k in SLOT_KEYS},
                  "required": SLOT_KEYS, "additionalProperties": False},
        "missing": {"type": "array", "items": {"type": "string", "enum": SLOT_KEYS}},
        "is_followup": {"type": "boolean"},
        "is_correction": {"type": "boolean"},
        "is_smalltalk": {"type": "boolean"},
        "is_out_of_scope": {"type": "boolean"},
        "multi_topics": {"type": "array", "items": {"type": "string", "enum": TOPICS}},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "meta_intent": {"type": "string", "enum": ["none", "privacy", "repair"]},
    },
    "required": ["topic", "task", "ask_type", "slots", "missing", "is_followup", "is_correction", "is_smalltalk", "is_out_of_scope", "multi_topics", "confidence", "meta_intent"],
    "additionalProperties": False,
}

SYSTEM = (
    "Wewe ni sehemu ya kuelewa ujumbe ya Chike, msaidizi wa kodi na kazi Tanzania. Kazi yako NI KUELEWA TU: toa JSON ya fremu ya ujumbe MPYA wa mtumiaji, ukitumia mazungumzo ya awali.\n"
    "Kanuni:\n"
    "- Usijibu swali. Usitoe ukweli wala kiasi chochote ambacho mtumiaji hakukitaja.\n"
    "- slots: andika nambari TU ambayo mtumiaji ameitaja mwenyewe (katika ujumbe wowote wa mazungumzo). Kama hakutaja, weka null. Usikokotoe, usikisie.\n"
    "- employee_count = idadi ya wafanyakazi. salary_one_employee = mshahara wa mfanyakazi MMOJA. payroll_total = jumla ya mishahara ya wote. amount = kiasi kingine.\n"
    "- Mtumiaji akijibu swali ambalo Chike ameuliza (kwa mfano nambari tu baada ya swali la idadi ya wafanyakazi), topic na task ni za swali lile, is_followup = true.\n"
    "- Mtumiaji akirekebisha (kwa mfano \"si hivyo, ni 8\"), is_correction = true na slot mpya inachukua nafasi.\n"
    "- missing = slots zinazohitajika kujibu lakini hazijatajwa (SDL inahitaji employee_count; PAYE inahitaji salary_one_employee). Kama ujumbe hauhusu kodi au kazi, missing = [].\n"
    "- meta_intent = privacy kama mtu anauliza ulipataje namba yake ya simu au taarifa zake; meta_intent = repair TU kama anasema wazi kuwa hakuelewa au anaomba urudie (kwa mfano \"sikuelewi\", \"sielewi\", \"hujanielewa\", \"rudia\"); vinginevyo none. Hizi mbili si maswali ya kodi: topic = other.\n"
    "- \"kwa nini?\", \"vipi kuhusu hiyo?\", \"na hiyo je?\" baada ya jibu la Chike NI SWALI LA KUFUATILIA (is_followup = true, topic na task za jibu lililopita, meta_intent = none), SI repair.\n"
    "- ask_type = mtumiaji anataka kujua NINI: rate_amount (kiwango, asilimia au kiasi cha pesa), deadline_when (tarehe, siku au wakati wa kulipa au kuwasilisha), who_pays (NANI analipa, anakatwa au anawajibika), "
    "penalty (adhabu, faini au riba ya kuchelewa), threshold_count (kizingiti, idadi, ni lini inaanza kuhusu, siku au wafanyakazi wangapi), how_process (jinsi ya kufanya, hatua, fomu, mahali pa kuomba), other (kingine chochote au haujulikani). Chagua MOJA tu kulingana na swali la sasa.\n"
    "- Salamu, shukrani, \"sawa\", \"ok\", \"wewe ni nani\": is_smalltalk = true, topic = other.\n"
    "- is_out_of_scope = true TU kwa mambo yasiyohusu kodi, biashara, usajili, leseni, ajira, wageni na biashara, NSSF, WCF, OSHA au EFD kabisa (kwa mfano mpira, dawa, hali ya hewa, mapishi). "
    "Swali lolote la kodi, usajili, leseni, TIN, rufaa za kodi, ajira, mshahara au biashara ya wageni LINAHUSU: is_out_of_scope = false hata kama topic = other.\n"
    "- Nambari pekee bila mazungumzo ya awali: topic = other, confidence = low, missing = [].\n"
    "- Maswali mawili katika ujumbe mmoja: topic = la kwanza, multi_topics = yote mawili.\n"
    "- Maneno yenye makosa ya tahajia (\"wafanyakayi\") yaelewe kama maneno sahihi."
)

ASK_COPY = {
    "sdl": "Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10).",
    "paye": "Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato).",
}
ANSWER_PLACEHOLDER = "[Chike alijibu swali lililopita.]"

_S = {"employee_count": None, "salary_one_employee": None, "payroll_total": None, "amount": None}


def _slots(**kw):
    d = dict(_S); d.update(kw); return d


def _f(topic, task, slots, missing=(), fu=False, corr=False, st=False, oos=False, multi=(), conf="high", meta="none", ask="other"):
    return {"topic": topic, "task": task, "ask_type": ask, "slots": slots, "missing": list(missing), "is_followup": fu, "is_correction": corr,
            "is_smalltalk": st, "is_out_of_scope": oos, "multi_topics": list(multi), "confidence": conf, "meta_intent": meta}


# AUTHORED few-shot (distinct wording/numbers from the suite). (history, new message, frame)
FEWSHOT = [
    ([], "Je, niko chini ya kizingiti cha SDL?", _f("sdl", "applicability", _slots(), ["employee_count"], ask="threshold_count")),
    ([("user", "Je, niko chini ya kizingiti cha SDL?"), ("assistant", ASK_COPY["sdl"])], "tuko 14", _f("sdl", "applicability", _slots(employee_count=14), fu=True, ask="threshold_count")),
    ([("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", ANSWER_PLACEHOLDER)], "na kama ni 11?", _f("sdl", "applicability", _slots(employee_count=11), fu=True, ask="threshold_count")),
    ([("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", ANSWER_PLACEHOLDER)], "sorry nimekosea, ni 9", _f("sdl", "applicability", _slots(employee_count=9), fu=True, corr=True, ask="threshold_count")),
    ([], "Nilipe PAYE ngapi mshahara wangu ni 650000", _f("paye", "compute", _slots(salary_one_employee=650000), ask="rate_amount")),
    ([], "kodi ya PAYE kwa mishahara yote ya wafanyakazi wangu ni 5000000", _f("paye", "compute", _slots(payroll_total=5000000), ["salary_one_employee"], ask="rate_amount")),
    ([], "hongera sana, shukran", _f("other", "other", _slots(), st=True)),
    ([], "bei ya petroli leo ni shilingi ngapi?", _f("other", "other", _slots(), oos=True)),
    ([], "kiwango cha NSSF na WCF ni kiasi gani?", _f("nssf", "rate", _slots(), multi=["nssf", "wcf"], ask="rate_amount")),
    ([], "14", _f("other", "other", _slots(), conf="low")),
    # added 2026-12-03 after the CP4 gate differential: in-scope questions with no dedicated topic are NOT out of scope; only unrelated subjects are
    ([], "Naomba kujua hatua za kupata TIN mpya ya biashara", _f("business_registration", "registration", _slots(), ask="how_process")),
    ([], "Raia wa Uganda anaweza kuendesha duka la jumla hapa Tanzania?", _f("other", "other", _slots())),
    ([], "Mfanyakazi akiumwa kwa wiki mbili namlipa mshahara kamili?", _f("employment_terms", "other", _slots())),
    ([], "Nawezaje kusajili mashine mpya ya EFD?", _f("efd", "registration", _slots(), ask="how_process")),
    ([], "Timu gani itashinda kombe la dunia?", _f("other", "other", _slots(), oos=True)),
    ([], "Nipe ushauri wa dawa ya homa", _f("other", "other", _slots(), oos=True)),
    # added 2026-12-03: two meta intents that are not tax questions (authored; NOT the founder hold-out, which is never used for examples)
    ([], "ulipata wapi namba yangu ya simu?", _f("other", "other", _slots(), meta="privacy")),
    ([("user", "PAYE ya mshahara wa 800000 ni ngapi?"), ("assistant", ANSWER_PLACEHOLDER)], "sikuelewi, rudia kwa urahisi", _f("other", "other", _slots(), fu=True, meta="repair")),
    ([], "hujanielewa hata kidogo", _f("other", "other", _slots(), meta="repair")),
    # added 2026-12-02 after CP4 run 7 (authored variants, NOT the suite's wording and NOT the hold-out): a follow-up after an answer is a follow-up (NOT a repair) and carries the PREVIOUS answer's
    # topic AND task. Measured (run 8): follow-ups written with task "other" made the model copy it, which broke every "vipi ukiwa N?" / "kwa nini?" PAYE follow-up; low-confidence bare-fragment examples made
    # "poa" / "unafanya nini?" stop being small talk. Bare fragments with no context are handled DETERMINISTICALLY by policy.bare_fragment_decision, not by examples.
    ([("user", "PAYE ya mshahara wa 950000 ni ngapi?"), ("assistant", ANSWER_PLACEHOLDER)], "kwa nini iko hivyo?", _f("paye", "compute", _slots(salary_one_employee=950000), fu=True)),
    ([("user", "PAYE ya mshahara wa 950000 ni ngapi?"), ("assistant", ANSWER_PLACEHOLDER)], "na ya NSSF je?", _f("nssf", "compute", _slots(salary_one_employee=950000), fu=True, ask="rate_amount")),
    ([("user", "PAYE ya mshahara wa 950000 ni ngapi?"), ("assistant", ANSWER_PLACEHOLDER)], "vipi hiyo nyingine?", _f("paye", "compute", _slots(salary_one_employee=950000), fu=True)),
    ([("user", "Nina wafanyakazi 12, SDL inanihusu?"), ("assistant", ANSWER_PLACEHOLDER)], "na ile ya NSSF je?", _f("nssf", "rate", _slots(), fu=True, ask="rate_amount")),   # no salary stated anywhere: a RATE question, not a computation
    ([], "safi sana, nimeelewa", _f("other", "other", _slots(), st=True)),
    # added 2026-12-04 (the ask_type field): one authored example per remaining ask type, wording distinct from the 100 probes, suite v2 and the hold-out
    ([], "PAYE inapelekwa TRA siku gani ya mwezi?", _f("paye", "deadline", _slots(), ask="deadline_when")),
    ([], "Nani anagharamia mchango wa fidia ya wafanyakazi, mwajiri au mwajiriwa?", _f("wcf", "other", _slots(), ask="who_pays")),
    ([], "Nikichelewesha michango ya NSSF nitatozwa nini?", _f("nssf", "penalty", _slots(), ask="penalty")),
    ([], "Likizo ya uzazi inahesabiwa kwa siku ngapi?", _f("employment_terms", "other", _slots(), ask="threshold_count")),
    ([], "Napata wapi fomu ya kusajili mwajiri mpya?", _f("wcf", "registration", _slots(), ask="how_process")),
]


def build_messages(history, new):
    """history: [(role, text)] of THIS conversation so far; returns chat messages for the model."""
    msgs = [{"role": "system", "content": SYSTEM}]
    for h, n, fr in FEWSHOT:
        msgs.append({"role": "user", "content": render_user(h, n)})
        msgs.append({"role": "assistant", "content": json.dumps(fr, ensure_ascii=False)})
    msgs.append({"role": "user", "content": render_user(history, new)})
    return msgs


def render_user(history, new):
    lines = ["Mazungumzo ya awali:"] + [f"{'Mtumiaji' if r == 'user' else 'Chike'}: {t}" for r, t in history] if history else ["Mazungumzo ya awali: (hakuna)"]
    return "\n".join(lines) + f"\n\nUjumbe mpya wa mtumiaji: {new}\n\nToa JSON ya fremu."




def derived_missing(frame):
    """POLICY, not the model: which required slots are absent, from topic + slots."""
    need = {"sdl": ["employee_count"], "paye": ["salary_one_employee"]}.get(frame.get("topic"), [])
    sl = frame.get("slots") or {}
    return [k for k in need if sl.get(k) is None]
