# -*- coding: utf-8 -*-
"""CHIKE v2 UNDERSTAND job: frame schema, prompt, few-shot, and the gold derivation for the conversation suite (CP2, 2026-12-02).

The frame is UNDERSTANDING ONLY: no answer text, no facts. Few-shot examples are AUTHORED here (not taken from eval/conversation/suite_2026_12_02.jsonl), so the
suite is not leaked into the prompt. Gold is DERIVED MECHANICALLY from each turn's expectation (reply type, route, the 'wafanyakazi N' in `contains`); fields with no
determinate gold are not scored (reported as such), never guessed.
"""
import json
import re

TOPICS = ["sdl", "paye", "nssf", "wcf", "vat", "efd", "minimum_wage", "employment_terms", "business_registration", "other"]
TASKS = ["rate", "compute", "applicability", "deadline", "procedure", "penalty", "registration", "other"]
SLOT_KEYS = ["employee_count", "salary_one_employee", "payroll_total", "amount"]

SCHEMA = {
    "type": "object",
    "properties": {
        "topic": {"type": "string", "enum": TOPICS},
        "task": {"type": "string", "enum": TASKS},
        "slots": {"type": "object", "properties": {k: {"type": ["integer", "null"]} for k in SLOT_KEYS},
                  "required": SLOT_KEYS, "additionalProperties": False},
        "missing": {"type": "array", "items": {"type": "string", "enum": SLOT_KEYS}},
        "is_followup": {"type": "boolean"},
        "is_correction": {"type": "boolean"},
        "is_smalltalk": {"type": "boolean"},
        "is_out_of_scope": {"type": "boolean"},
        "multi_topics": {"type": "array", "items": {"type": "string", "enum": TOPICS}},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": ["topic", "task", "slots", "missing", "is_followup", "is_correction", "is_smalltalk", "is_out_of_scope", "multi_topics", "confidence"],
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
    "- Salamu, shukrani, \"sawa\", \"ok\", \"wewe ni nani\": is_smalltalk = true, topic = other.\n"
    "- Mambo nje ya kodi na kazi ya Tanzania (bei ya dola, hali ya hewa, n.k.): is_out_of_scope = true.\n"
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


def _f(topic, task, slots, missing=(), fu=False, corr=False, st=False, oos=False, multi=(), conf="high"):
    return {"topic": topic, "task": task, "slots": slots, "missing": list(missing), "is_followup": fu, "is_correction": corr,
            "is_smalltalk": st, "is_out_of_scope": oos, "multi_topics": list(multi), "confidence": conf}


# AUTHORED few-shot (distinct wording/numbers from the suite). (history, new message, frame)
FEWSHOT = [
    ([], "Je, niko chini ya kizingiti cha SDL?", _f("sdl", "applicability", _slots(), ["employee_count"])),
    ([("user", "Je, niko chini ya kizingiti cha SDL?"), ("assistant", ASK_COPY["sdl"])], "tuko 14", _f("sdl", "applicability", _slots(employee_count=14), fu=True)),
    ([("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", ANSWER_PLACEHOLDER)], "na kama ni 11?", _f("sdl", "applicability", _slots(employee_count=11), fu=True)),
    ([("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", ANSWER_PLACEHOLDER)], "sorry nimekosea, ni 9", _f("sdl", "applicability", _slots(employee_count=9), fu=True, corr=True)),
    ([], "Nilipe PAYE ngapi mshahara wangu ni 650000", _f("paye", "compute", _slots(salary_one_employee=650000))),
    ([], "kodi ya PAYE kwa mishahara yote ya wafanyakazi wangu ni 5000000", _f("paye", "compute", _slots(payroll_total=5000000), ["salary_one_employee"])),
    ([], "hongera sana, shukran", _f("other", "other", _slots(), st=True)),
    ([], "bei ya petroli leo ni shilingi ngapi?", _f("other", "other", _slots(), oos=True)),
    ([], "kiwango cha NSSF na WCF ni kiasi gani?", _f("nssf", "rate", _slots(), multi=["nssf", "wcf"])),
    ([], "14", _f("other", "other", _slots(), conf="low")),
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


# ---------------- gold derivation from the suite ----------------
_COUNT = re.compile(r"wafanyakazi\s+(\d+)")


def _route(expect):
    for part in expect.split("|"):
        if part.startswith("ANSWER:"):
            return part.split(":", 1)[1]
    return None


def conversation_topic(turns):
    for t in turns:
        r = _route(t["expect"])
        if r in ("sdl", "nssf", "wcf", "paye", "vat_registration", "efd_requirement"):
            return {"vat_registration": "vat", "efd_requirement": "efd"}.get(r, r)
    return None


_ROUTE_TOPIC = {"sdl": "sdl", "nssf": "nssf", "wcf": "wcf", "paye": "paye", "vat_registration": "vat", "efd_requirement": "efd"}


def turn_topic(turns, i):
    """The topic of THIS turn: its own ANSWER route; for a CLARIFY turn, the route of the next ANSWER turn. None when not determinate."""
    r = _route(turns[i]["expect"])
    if r in _ROUTE_TOPIC and "|" not in turns[i]["expect"]:
        return _ROUTE_TOPIC[r]
    if turns[i]["expect"].startswith("CLARIFY"):
        for t in turns[i + 1:]:
            r = _route(t["expect"])
            if r in _ROUTE_TOPIC and "|" not in t["expect"]:
                return _ROUTE_TOPIC[r]
    return None


def derived_missing(frame):
    """POLICY, not the model: which required slots are absent, from topic + slots."""
    need = {"sdl": ["employee_count"], "paye": ["salary_one_employee"]}.get(frame.get("topic"), [])
    sl = frame.get("slots") or {}
    return [k for k in need if sl.get(k) is None]


def gold_for_turn(turns, i):
    """Gold dict for turn i: only fields that are determinate are present."""
    t = turns[i]
    ex = t["expect"]
    g = {}
    g["is_smalltalk"] = ex == "SMALL_TALK"
    g["is_out_of_scope"] = ex == "OUT_OF_SCOPE"
    if ex == "SMALL_TALK":
        g["topic"] = "other"
    topic = turn_topic(turns, i)
    if topic and ex not in ("SMALL_TALK", "OUT_OF_SCOPE"):
        g["topic"] = topic
    texts = [x["u"] for x in turns[: i + 1]]
    m = None
    for c in t.get("contains", []):
        m = _COUNT.search(c) or m
    if m:
        g["employee_count"] = int(m.group(1))
    elif ex == "CLARIFY" and not any(re.search(r"\d", x) for x in texts) and topic == "sdl":
        g["employee_count"] = None
    # follow-up: a fragment answering a question, or a follow-up/correction turn
    cls = None
    return g


def class_flags(cls, i):
    """followup / correction gold from the class design (turn index i within the conversation)."""
    fu = (cls in ("A_fragment_after_ask", "C_followup", "D_correction") and i >= 1)
    corr = (cls == "D_correction" and i >= 1)
    return {"is_followup": fu, "is_correction": corr}
