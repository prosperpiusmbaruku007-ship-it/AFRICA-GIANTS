# -*- coding: utf-8 -*-
"""THE ADVISOR'S RULES FOR BATCHES 9-17 (founder, 2026-12-31), beside the A -> B share rule in v22_pair_shares.py. The builders call them; a batch or a new reply that breaks one stops the build.
 a. In a hard-abstain batch at most 10% of the questions are about another country or Zanzibar (batches 1-4 had 40 of 160: easy refusals).
 b. A reply written new for v22 opens with the conclusion for the person's case, then the rule. The writer names that opening in `conclusion`.
 c. A reply about risk assessment carries the condition (hazardous activities, equipment or chemicals; not every workplace) unless the question itself names a hazard."""
import re

ELSEWHERE_SHARE = 0.10
_PLACES = """zanzibar unguja pemba paje jambiani nungwi fumba bpra zssf zra kenya nairobi mombasa kisumu eldoret thika nakuru kra uganda kampala kabale jinja ura rwanda kigali burundi bujumbura zambia lusaka ndola kitwe malawi karonga lilongwe blantyre
msumbiji mozambique maputo namibia windhoek botswana gaborone zimbabwe harare durban johannesburg nigeria lagos abuja ghana accra ethiopia sudan kongo congo drc lubumbashi goma misri egypt ushelisheli seychelles mauritius morisi komoro comoro comoros madagascar somalia angola
oman muscat dubai deira uae qatar doha saudi china guangzhou india mumbai kolkata japan marekani usa america uingereza uk london hmrc canada ujerumani germany ufaransa ulaya europe uturuki turkey australia eac sadc comesa
kwacha naira rupee paundi pound euro rand dollar dola pula birr shekel""".split()
_ELSE = re.compile(r"\b(?:%s|afrika kusini|south africa|nchi (?:nyingine|jirani)|jumuiya ya afrika mashariki)\b" % "|".join(_PLACES), re.I)
_HAZARD = re.compile(r"\bhatari|hatarishi|hazard|kemikali|chemical|kiwanda|kiwandani|factory|mgodi|migodi|mashine kubwa|gesi|rangi", re.I)
_CONDITION = re.compile(r"hatarishi")
_POLAR = re.compile(r"^\s*je,?\s(?!.*\b(?:nani|nini|lini|wapi|ngapi|gani|vipi|ipi|zipi|yupi|upi)\b)|\b(?:ni lazima|naruhusiwa|inaruhusiwa|ni sawa|ni kweli|au hapana|au la)\b", re.I)


def elsewhere(q):
    """the question is about another country or Zanzibar (a place, a foreign body or a foreign currency). A foreigner in mainland Tanzania is not."""
    return bool(_ELSE.search(q))


def hard_batch_problems(questions):
    n = sum(map(elsewhere, questions))
    return ["%d of %d questions are about another country or Zanzibar (at most %d%%)" % (n, len(questions), 100 * ELSEWHERE_SHARE)] if n > ELSEWHERE_SHARE * len(questions) else []


def new_reply_problems(question, answer, conclusion, keys):
    """`keys`: the facts the reply rests on"""
    bad = []
    if not conclusion or not answer.startswith(conclusion) or len(conclusion) < 3:
        bad.append("the reply does not open with its named conclusion")
    elif _POLAR.search(question) and not re.match(r"(?:Ndiyo|Hapana|Si )", conclusion):
        bad.append("a yes/no question must open with the yes or the no")
    if "risk_assessment_frequency" in keys and not _HAZARD.search(question) and not _CONDITION.search(answer):
        bad.append("a risk-assessment reply without its condition")
    return bad
