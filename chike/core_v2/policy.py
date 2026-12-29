# -*- coding: utf-8 -*-
"""CHIKE v2 POLICY (deterministic): given a validated frame, decide WHAT TO DO. The model never decides this.

Actions: answer | clarify | not_understood | topic_clarify | oos | smalltalk. Every reply string here is FIXED copy from chike.clarification (closed table).
OOS SAFETY (founder, 2026-12-02): a frame that says out-of-scope is honoured ONLY when confidence is "high" AND the message mentions no supported topic or term; otherwise the policy ASKS
(`topic_clarify`) instead of refusing -- a wrongly refused real question looks exactly like a question nobody asked (R21), so the cheap direction is a question.
"""
import re

from chike import routing
from chike import classification as K      # REFUSAL_TEXT: the approved polite out-of-scope reply (v1's), so v2 never carries a second copy
from chike import clarification as C

COMPUTE_TOPICS = ("sdl", "paye", "nssf", "wcf")
SLOT_TASKS = ("compute", "applicability")   # a required slot is asked for ONLY when the task needs it: a deadline, penalty, procedure or rate question needs no headcount/salary
OOS_CONFIDENCE_FLOOR = "high"          # only a HIGH-confidence out-of-scope frame may refuse

# Words that mean the message is about something Chike supports. Substring-safe forms only (word-bounded); extend by adding a probe, never by guessing.
_SUPPORTED_TERMS = (
    r"paye", r"nssf", r"sdl", r"wcf", r"vat", r"efd", r"tin", r"tra", r"brela", r"osha", r"nhif", r"kodi", r"ushuru", r"leseni", r"lesen", r"licence", r"license", r"usajili", r"sajili", r"kampuni",
    r"jina\s+la\s+biashara", r"mgeni", r"wageni", r"raia",
    r"tmda", r"tfda",      # 2026-12-02: the fact base covers them (locked fact tmda_replaces_tfda, CONFIRMED, in the served index); gate row eval_212 is a premise correction about them
    r"mshahara", r"mishahara", r"mshahra", r"mfanyakazi", r"wafanyakazi", r"wafanyakayi", r"wafanyikazi", r"mwajiri", r"ajira", r"mkataba", r"likizo", r"notisi", r"fidia", r"faini", r"ada", r"risiti",
    # 2026-12-02 (founder): WITHHOLDING is in scope (rent, services, dividends, professional fees have locked facts). Specific terms, with spelling variants; never added to GENERIC_TAX_WORDS.
    r"zuio", r"with\s?-?holding", r"with?hold(?:ing)?", r"wht",
    # 2026-12-02 (founder): multi-word SPECIFIC terms, each owned by a CONFIRMED locked fact; never a bare generic word ("kibali", "kupinga", "rufaa" alone stay out).
    #   commissioner_objection_deadline: pingamizi | trab_appeal_two_steps: rufaa, TRAB | permit_class_c_categories: Class C permit (daraja/class, ukaazi/makazi spellings) | minimum_turnover_tax: AMT
    r"pingamizi\s+la\s+kodi", r"pingamizi\s+kwa\s+kamishna", r"rufaa\s+ya\s+kodi", r"trab", r"bodi\s+ya\s+rufaa\s+za\s+kodi",
    r"kibali\s+cha\s+(?:ukaazi|makazi)\s+(?:daraja|class)\s+c", r"class\s+c\s+(?:residence\s+)?permit",
    r"alternative\s+minimum\s+tax", r"amt",
    r"mauzo", r"faida", r"return", r"employees?", r"payroll", r"salary", r"wages?", r"tax", r"levy", r"registration", r"invoice", r"turnover", r"gn\s*487a", r"gn\s*605a", r"kima\s+cha\s+chini",
)
_SUPPORTED = re.compile(r"\b(?:" + "|".join(_SUPPORTED_TERMS) + r")\b", re.IGNORECASE)

# GENERIC tax words (founder, 2026-12-02: "SHIP IT"). They are in the list above because they DO signal a tax question, but they also appear INSIDE the out-of-scope questions themselves: import duty is
# 'ushuru wa forodha', stamp duty 'ushuru wa stempu', mining tax 'kodi ya madini'. As the escape in the frame rule below they let 16 of 31 residual orthographic leaks through (measured
# eval/results/oos_narrow_terms_option_2026_12_02.json: removing them refuses 0 in-scope gate rows of the 20 flagged frames, catches 5 more expected refusals, recovers 12/16 and 2/2 leaks in the OOS sets,
# blocks 0 in-scope rows there). They stay supported EVERYWHERE ELSE (the bare-fragment rule, small talk, meta intents...): this narrows ONE rule, the one that measured. SPECIFIC terms (named levies, bodies,
# documents, people) still always proceed.
GENERIC_TAX_WORDS = frozenset({"kodi", "ushuru", "ada", "faini", "faida", "mauzo", "return", "risiti", "tax", "levy", "invoice", "turnover"})
_SUPPORTED_SPECIFIC = re.compile(r"\b(?:" + "|".join(t for t in _SUPPORTED_TERMS if t not in GENERIC_TAX_WORDS) + r")\b", re.IGNORECASE)


def mentions_supported_term(text):
    return bool(_SUPPORTED.search(text or ""))


def mentions_specific_term(text):
    """A supported term that is NOT one of the generic tax words. Used ONLY by the out-of-scope frame rule's escape."""
    return bool(_SUPPORTED_SPECIFIC.search(text or ""))


def router_owns(text):
    """True when the EXISTING deterministic router recognises the message as an engine / fixed-statement topic (routing.detect_intent != 'none'). Such a message is in scope whatever words it uses.
    ADDED 2026-12-02 after CP4 run 12: the narrow-term rule refused 'kodi ya makadirio kwa mauzo ya milioni 20...' (presumptive tax: only generic words plus 'makadirio', which is not a listed term) --
    an in-scope question with its own engine. Measured (eval/results/oos_router_escape_option_2026_12_02.json): rescues exactly those 3 suite turns + 1 gate row + 16 training questions; owns 0 of the
    out-of-scope rows that use only generic words (0/13 orthographic, 0/6 prelim, 0/6 expected gate refusals, 0/61 authored out-of-corpus). Never raises: an error means 'not owned' (refuse is the rule's default)."""
    try:
        return routing.detect_intent(text or "") != "none"
    except Exception:                                                # noqa: BLE001
        return False


# OUT-OF-SCOPE GATE (founder, 2026-12-02, after the hold-out: 5 of 41 replies were out-of-scope leaks with INVENTED figures -- Kenya's PAYE, a USD rate, football prices -- because the model's flag was advisory
# and v1's phrase classifier is the only gate and misses them). Two deterministic rules, both measured in BOTH directions before shipping (eval/results/oos_gate_measure_2026_12_02.json):
#   1. the frame says out_of_scope (HIGH confidence) AND the message names no supported-topic term -> the polite refusal; the fact path never sees it. A supported term still proceeds (no repeat of the 84/400 over-block).
#   2. a message about ANOTHER COUNTRY'S RULES is out of scope even when it says PAYE or VAT ("Kenya wanalipa PAYE", "VAT nchini Kenya", "Uganda ina kizingiti cha VAT").
# THE SECOND RULE IS NOT "names a country". Measured on the in-scope data: a country is named in 78 of 3,916 authored in-scope training questions, as a CURRENCY ("shilingi za Kenya 45,000 ... SDL yao"), a person's
# NATIONALITY ("raia wa China ... GN 487A inaniathiri?") or a Zanzibar-scope question ("GN 487A inatumika Zanzibar?"). Refusing those would repeat the 84/400 over-block. The rule fires only when the country is the
# JURISDICTION whose rules are asked about, after currency and nationality phrases are set aside.
_COUNTRIES = (r"kenya|uganda|rwanda|burundi|zambia|malawi|msumbiji|mozambique|drc|congo|kongo|ethiopia|somalia|sudan\s+kusini|south\s+sudan|sudan|zimbabwe|botswana|namibia|nigeria|ghana|"
              r"afrika\s+kusini|south\s+africa|misri|egypt|marekani|usa|uingereza|china|india|dubai|uae|ujerumani|ufaransa")
_TAXWORD = r"(?:kodi|vat|paye|nssf|sdl|wcf|ushuru|forodha|kizingiti|kiwango|sheria|usajili|faini|ada)"
# a currency or a person's origin is NOT a jurisdiction: set these phrases aside before looking for one
_CURRENCY_PHRASE = re.compile(r"\b(?:shilingi|shilling|dola|dollar|euro|sarafu|fedha|pesa)\s+(?:za|ya)\s+(?:%s)\b" % _COUNTRIES, re.I)      # NOT `_CURRENCY`: that name is the bare-fragment rule's SET, defined later in this file and silently overriding
_ORIGIN = re.compile(r"\b(?:raia|mtu|mgeni|wageni|mfanyakazi|wafanyakazi|mwekezaji|wawekezaji|mfanyabiashara|wafanyabiashara|rafiki|mke|mume|jirani|fundi|kinyozi|muuzaji|mama|baba|kampuni)\s+"
                     r"(?:\w+\s+){0,2}?(?:wa|kutoka|ya)\s+(?:%s)\b" % _COUNTRIES, re.I)
_JURISDICTION = [
    re.compile(r"\b(?:nchini|huko|kule|katika\s+nchi\s+ya)\s+(?:%s)\b" % _COUNTRIES, re.I),                                   # "nchini Kenya", "huko Uganda"
    re.compile(r"\b(?:%s)\s+(?:wanalipa|walipa|wanatoza|inatoza|ina|wana|ina\s+kiwango)\b" % _COUNTRIES, re.I),                  # "Kenya wanalipa PAYE", "Uganda ina kizingiti"
    re.compile(r"\b%s\s+(?:ya\s+|za\s+|wa\s+|cha\s+)?(?:\w+\s+){0,3}?(?:%s)\b" % (_TAXWORD, _COUNTRIES), re.I),                 # "PAYE Kenya", "kodi ya VAT Kenya", "kiwango cha PAYE Kenya"
]
# Zanzibar has its own tax authority and law: a question about ITS rules is out of scope; a question whether a Mainland rule applies there is in scope (GN 487A, SDL headcount).
_ZNZ_OWN_RULES = [
    re.compile(r"\bzra\b", re.I),
    re.compile(r"\b%s\s+(?:ya\s+|za\s+|wa\s+|cha\s+)?(?:\w+\s+){0,6}?(?:zanzibar|visiwani|unguja|pemba|nungwi|kendwa|kiwengwa|paje|jambiani|stone\s+town|mji\s+mkongwe|kizimkazi|matemwe|michamvi|chake\s+chake)\b" % _TAXWORD, re.I),      # "VAT Zanzibar", "sheria ya kazi ya Zanzibar", "ushuru wa mauzo kwa duka langu la Pemba" (window 6, 2026-12-06)
    re.compile(r"\b(?:zanzibar|visiwani)\s+(?:wanalipa|ina|wana|inatoza)\b", re.I),    re.compile(r"\b(?:zanzibar|visiwani|unguja|pemba|nungwi|kendwa|kiwengwa|paje|jambiani|stone\s+town|mji\s+mkongwe|kizimkazi|matemwe|michamvi|chake\s+chake)\b[^?.!]{0,40}?\b(?:kodi|vat|paye|nssf|sdl|wcf|ushuru|forodha|kizingiti|kiwango|sheria|usajili|faini|ada)\b", re.I),   # "Zanzibar NSSF ni ngapi?": the tax word AFTER the place (a union word exempts it below)
    re.compile(r"\bzssf\b", re.I),                                                                                               # social security of Zanzibar: ZSSF, not TRA
    re.compile(r"\b(?:leseni|hoteli|utalii|likizo|mshahara|usajili|kusajili|sajili|registration|kampuni|jina\s+la\s+biashara)\b[^?.!]{0,60}?\b(?:zanzibar|visiwani|unguja|pemba|nungwi|kendwa|kiwengwa|paje|jambiani|stone\s+town|mji\s+mkongwe|kizimkazi|matemwe|michamvi|chake\s+chake)\b|\b(?:zanzibar|visiwani|unguja|pemba|nungwi|kendwa|kiwengwa|paje|jambiani|stone\s+town|mji\s+mkongwe|kizimkazi|matemwe|michamvi|chake\s+chake)\b[^?.!]{0,60}?\b(?:leseni|hoteli|utalii|likizo|usajili|kusajili|sajili|registration|kampuni)\b", re.I),   # Zanzibar licences, hotel/tourism, leave, wages
]


# 2026-12-06 (founder, R28): individual income tax / PAYE and TIN are UNION matters that TRA handles for Mainland AND Zanzibar (TRA publishes the same PAYE bands for both: fact
# zanzibar_individual_income_tax_same_bands). So "PAYE Zanzibar", "kodi ya mapato Unguja" and "TIN Zanzibar" are NOT Zanzibar-own-rules and must reach the fact path (a Zanzibar-labelled question
# is answered only from a fact that says so; with no such fact it abstains). VAT, excise, levies, hotel/tourism taxes, stamp duty, Zanzibar licences, ZSSF and Zanzibar labour law stay out of scope.
# A message that names ZRA itself, or that mixes a union word with an out-of-scope word ("PAYE na VAT Zanzibar"), is still refused: the exemption needs a union word AND no out-of-scope word.
_ZNZ_UNION = re.compile(r"\b(?:paye|tin|mlipakodi|zuio|withholding|income\s+tax|corporate\s+tax|kodi\s+ya\s+(?:mapato|kampuni|mshahara|ajira|zuio|faida))\b", re.I)
_ZNZ_NOT_UNION = re.compile(r"\b(?:vat|ushuru|forodha|leseni|zssf|zra|hoteli|utalii|stamp|excise|sdl|nssf|wcf|sheria\s+ya\s+kazi|likizo|mshahara\s+wa\s+chini|kodi\s+ya\s+(?:majengo|ardhi))\b", re.I)


# WHICH ZANZIBAR BODY (founder + advisor, 2026-12-06): the decline names the body that owns the TOPIC. Registration and licences go to BPRA and NEVER to ZRA; social security to ZSSF; labour law names no body.
_ZNZ_WORD = re.compile(r"\b(?:zanzibar|visiwani|unguja|pemba|nungwi|kendwa|kiwengwa|paje|jambiani|stone\s+town|mji\s+mkongwe|kizimkazi|matemwe|michamvi|chake\s+chake|zra|zssf|bpra)\b", re.I)
_ZNZ_BODY_RULES = [
    ("ZSSF", re.compile(r"\bzssf\b|hifadhi\s+ya\s+jamii|\bnssf\b|pensheni|mfuko\s+wa\s+hifadhi", re.I)),
    ("BPRA", re.compile(r"\bbpra\b|usajili|kusajili|sajili|registration|register|leseni|licen[cs]e|kampuni|jina\s+la\s+biashara|business\s+name|brela", re.I)),
    ("LABOUR", re.compile(r"sheria\s+ya\s+kazi|likizo|mshahara\s+wa\s+chini|labou?r|ajira|mkataba\s+wa\s+ajira|notisi", re.I)),
]


def zanzibar_body(text):
    """'ZRA' | 'ZSSF' | 'BPRA' | 'LABOUR' for a message about a Zanzibar-own rule, or None when the message is not about Zanzibar. PURE. The default for a Zanzibar tax is ZRA; registration is never ZRA."""
    t = text or ""
    if not _ZNZ_WORD.search(t):
        return None
    for body, rx in _ZNZ_BODY_RULES:
        if rx.search(t):
            return body
    return "ZRA"


def foreign_jurisdiction(text):
    """The first foreign country or Zanzibar-own-rules the message asks ABOUT, else None. PURE. Currency and a person's origin do not count (see above)."""
    t = _ORIGIN.sub(" ", _CURRENCY_PHRASE.sub(" ", text or ""))
    for rx in _JURISDICTION:
        m = rx.search(t)
        if m:
            return m.group(0).strip().lower()[:40]
    union = bool(_ZNZ_UNION.search(t)) and not _ZNZ_NOT_UNION.search(t)
    for i, rx in enumerate(_ZNZ_OWN_RULES):
        m = rx.search(t)
        if m:
            if union and i > 0:                  # i == 0 is the bare "zra" rule: a question ABOUT ZRA is never exempted
                continue
            return m.group(0).strip().lower()[:40]
    return None


# EXPLICIT OUT-OF-SCOPE TOPICS (founder, 2026-12-03, decision 2; scope decisions + R11): a message whose TOPIC is one of these gets the polite refusal and never reaches the v1 fact path, where an answer is
# invented (measured: stamp duty, transfer pricing, imports). Deterministic: independent of the model's flag. Zanzibar-own-rules (ZRA) and another country's tax are `foreign_jurisdiction` above.
# Word-bounded forms only (R17); each topic lists the Swahili term, the English term and the spellings the out-of-scope sets actually contain.
_OOS_TOPICS = (
    ("stamp_duty", r"stamp\s+duty|(?:ushuru|kodi)\s+(?:wa|ya)\s+(?:stempu|stampu|stepmu|stamp)"),
    ("transfer_pricing", r"transfer\s+pricing|bei\s+ya\s+u(?:ha|a)misho"),
    ("digital_services_tax", r"digital\s+services?\s+tax|huduma\s+za\s+kidijitali"),
    ("depreciation", r"depreciation|uchakavu"),
    ("customs", r"customs\s+(?:duty|duties|tariffs?)|import\s+duty|ushuru\s+wa\s+(?:forodha|foradha|forodh\w*)|watu\s+wa\s+(?:forodha|foradha)"),
    ("excise", r"excise|ushuru\s+wa\s+bidhaa"),
    ("capital_gains", r"capital\s+gains?|cgt|faida\s+ya\s+mtaji"),
    ("property_tax", r"property\s+tax|kodi\s+ya\s+majengo"),
    ("crypto", r"crypto(?:currency|currencies)?|bitcoin|sarafu\s+za\s+kidijitali|sarafu\s+mtandao"),
)
_OOS_TOPIC_RX = tuple((name, re.compile(r"\b(?:" + pat + r")\b", re.I)) for name, pat in _OOS_TOPICS)
# A supported subject in the same message still proceeds ("PAYE ya mfanyakazi wa forodha"). The escape is the NAMED LEVIES / BODIES / ACTS only: NOT a person or company noun (kampuni, mfanyakazi, mgeni...) and
# not a generic tax word, because the out-of-scope questions themselves say "kampuni" ("ushuru wa stempu kwa mkataba wa kampuni") and an escape on that word would let exactly those through.
_OOS_ESCAPE = re.compile(r"\b(?:paye|nssf|sdl|wcf|vat|efd|nhif|brela|osha|zuio|with\s?-?holding|with?hold(?:ing)?|wht|gn\s*487a|gn\s*605a|kima\s+cha\s+chini|amt|alternative\s+minimum\s+tax|simplified\s+(?:customs|certificate)|eac|comesa|str|common\s+list)\b", re.I)


# NOT YET COVERED (founder, 2026-12-04): sick leave (ELRA) and probation have NO locked fact (docs/r28_queue.md items 1-2), yet a live probe showed both take the v1 FACT path and v1 ANSWERS (the covers judge says
# "covered" because retrieval finds nearby leave facts). Until the R28 passes add the facts and batch-2 cards exist, v2 must not answer them: a deterministic "Sina uhakika, thibitisha na Wizara ya Kazi", never the
# "outside my topic" refusal (these ARE labour-law topics, we just do not cover them yet). Same form as the OOS topics: word-bounded (R17), and a NAMED levy/body in the same message proceeds
# ("SDL inajumuisha malipo ya ugonjwa?" is an SDL question). REMOVE an entry the day its facts and cards are approved (a test pins that the list and docs/r28_queue.md agree).
_NOT_YET_COVERED = (
    ("sick_leave", r"likizo\s+ya\s+(?:ugonjwa|kuumwa)|sick\s+(?:leave|pay|days?)|malipo\s+ya\s+(?:ugonjwa|kuumwa)|siku\s+za\s+(?:ugonjwa|kuumwa)|(?:akiumwa|anaumwa|akiwa\s+mgonjwa|mgonjwa|akiugua|anaugua)\b[^.?!]{0,40}\b(?:analipwa|malipo|mshahara|likizo|siku)|\b(?:analipwa|malipo|mshahara|likizo)\b[^.?!]{0,40}\b(?:akiumwa|anaumwa|akiwa\s+mgonjwa|mgonjwa|akiugua|anaugua)"),
    ("probation", r"probation(?:ary)?|muda\s+wa\s+majaribio|kipindi\s+cha\s+majaribio|ajira\s+ya\s+majaribio|mfanyakazi\s+wa\s+majaribio|wa\s+majaribio\s+kazini|(?:mfanyakazi|ajira|mwajiri|mkataba|notisi|kuajiri|kazini)\b[^.?!]{0,40}\bmajaribio\b|\bmajaribio\b[^.?!]{0,40}\b(?:mfanyakazi|ajira|mwajiri|mkataba|notisi|kuajiri|kazini)"),
)
_NOT_YET_COVERED_RX = tuple((name, re.compile(r"\b(?:" + pat + r")\b", re.I)) for name, pat in _NOT_YET_COVERED)


def not_yet_covered_topic(text):
    """The not-yet-covered topic the message is ABOUT, else None. PURE. None when a supported levy/body/act is named in the same message."""
    t = text or ""
    if _OOS_ESCAPE.search(t):
        return None
    for name, rx in _NOT_YET_COVERED_RX:
        if rx.search(t):
            return name
    return None


def out_of_scope_topic(text):
    """The first explicit out-of-scope topic the message is ABOUT, else None. PURE. None when a supported levy/body/act is named in the same message."""
    t = text or ""
    if _OOS_ESCAPE.search(t):
        return None
    for name, rx in _OOS_TOPIC_RX:
        if rx.search(t):
            return name
    return None


_SMALL = [
    ("thanks", re.compile(r"\b(?:asante|shukran|ahsante|thanks?|thank\s+you|barikiwa|hongera)\b", re.I)),
    ("who", re.compile(r"\b(?:wewe\s+ni\s+nani|ni\s+nani\s+wewe|jina\s+lako|who\s+are\s+you|unaitwa\s+nani)\b", re.I)),
    ("can", re.compile(r"\b(?:unaweza\s+nini|unafanya\s+nini|unasaidia\s+nini|what\s+can\s+you|msaada\s+gani)\b", re.I)),
    ("greeting", re.compile(r"\b(?:hujambo|hamjambo|habari|mambo|vipi|salaam|shikamoo|hello|hi|hey|mambo\s+vipi|za\s+asubuhi|za\s+mchana|za\s+jioni)\b", re.I)),
    ("ack", re.compile(r"\b(?:sawa|sawa\s+sawa|ok|okay|poa|vizuri|nimeelewa|nimeona|safi|ndiyo|ndio|haya)\b", re.I)),
]


def smalltalk_kind(text):
    for kind, rx in _SMALL:
        if rx.search(text or ""):
            return kind
    return "generic"


# BARE FRAGMENT, NO CONTEXT (founder, 2026-12-02; measured: with the meta_intent prompt a bare "ndiyo" / "hapana" / "TZS 500,000" came back with a confident frame and was answered through the fact path).
# DETERMINISTIC and independent of the model: it runs before the model is called, so a model error or a re-worded prompt cannot let a fragment reach the fact path or an engine.
_CURRENCY = {"tzs", "tsh", "tshs", "sh", "shs", "shilingi", "usd"}
_MAGNITUDE = {"laki", "elfu", "milioni", "mia", "bilioni", "k", "m"}
_YES_NO = {"ndiyo", "ndio", "hapana", "la", "ndiyo ndiyo"}
_PASS_THROUGH = re.compile(r"\b(?:kwaheri|baadaye|tutaonana|usiku\s+mwema)\b", re.I)    # small talk the model/small-talk path already handles
_TOKEN = re.compile(r"[^\W_]+(?:[.,][^\W_]+)*", re.UNICODE)


_BARE_WHY = re.compile(r"^\s*(?:(?:je|na|lakini|sasa|ila)[,]?\s+)?(?:kwa\s?nini|mbona|why|sababu(?:\s+ni)?\s+(?:nini|gani|ipi))(?:\s+(?:(?:iko|ipo|ni|ikawa)\s+)?(?:hivyo|hivi|sasa))?\s*[?!. ]*$", re.I)


def is_bare_why(text):
    """"kwa nini?" and its short forms with NO subject of their own (v21 PC4). "kwa nini SDL ni 3.5%?" has one and is a question like any other."""
    return bool(_BARE_WHY.match(text or ""))


def is_bare_fragment(text):
    """True for a message that carries no question by itself: ONLY a number/amount, ndiyo/hapana, or at most two words naming no supported topic. Greetings, thanks, pure acknowledgements
    (sawa/ok/poa) and farewells are NOT fragments (they are small talk); a message with no letters or digits at all (an emoji) is left to the model. PURE."""
    t = (text or "").lower().replace("/=", " ")
    toks = _TOKEN.findall(t)
    if not toks or mentions_supported_term(text):
        return False
    if all(k.replace(",", "").replace(".", "").isdigit() or k in _CURRENCY or k in _MAGNITUDE for k in toks) and any(ch.isdigit() for ch in t):
        return True                                                   # only a number / amount
    if all(k in _YES_NO for k in toks):
        return True
    if len(toks) <= 2:
        if any(rx.search(text) for kind, rx in _SMALL if kind != "ack") or _PASS_THROUGH.search(text):
            return False
        if all(k in {"sawa", "ok", "okay", "poa", "vizuri", "nimeelewa", "nimeona", "safi", "haya"} for k in toks):
            return False                                              # a pure acknowledgement is small talk
        return True
    return False


def bare_fragment_kind(text):
    """Why `is_bare_fragment` is True: 'number' (only a number / amount), 'yesno', 'words' (at most two words naming no supported topic), or None. PURE; the same branches in the same order as is_bare_fragment."""
    if not is_bare_fragment(text):
        return None
    t = (text or "").lower().replace("/=", " ")
    toks = _TOKEN.findall(t)
    if all(k.replace(",", "").replace(".", "").isdigit() or k in _CURRENCY or k in _MAGNITUDE for k in toks) and any(ch.isdigit() for ch in t):
        return "number"
    if all(k in _YES_NO for k in toks):
        return "yesno"
    return "words"


def bare_fragment_decision(text, has_context):
    """-> a `not_understood` decision (the fixed 'sijakuelewa vizuri' clarification + examples) when the message is a bare fragment and there is NO pending question and NO session context; else None.
    With context the same fragments are answers to what Chike just asked and continue normally."""
    if has_context or not is_bare_fragment(text):
        return None
    return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "bare_fragment_no_context"}


# CONTINUATION OPENER, NO CONTEXT (founder, 2026-12-02): "na NSSF je?" / "vipi kuhusu PAYE?" with nothing before it names a supported topic but asks NOTHING by itself. It is not a NOT_UNDERSTOOD
# (the topic is known) and not guessed at: ONE model-free numbered menu built from that topic's locked facts (clarification.TOPIC_MENUS). With session context the same opener stays a follow-up.
_OPENER = re.compile(r"^\s*(?:je[,]?\s+)?(?:na\s+vipi\s+kuhusu|vipi\s+kuhusu|na|vipi)\s+(?P<x>[^?!.\n]{1,40}?)\s*[?!.]*\s*$", re.I)
_MENU_TOPIC_TERMS = {t: re.compile(r"\b" + t + r"\b", re.I) for t in ("nssf", "paye", "sdl", "wcf")}
_OPENER_FILLER = {"je", "yake", "zake", "pia", "hiyo", "ile", "ya", "yao"}


def continuation_opener_topic(text):
    """The menu topic of a SHORT continuation opener naming exactly one menu topic and nothing else (no number, no other supported term), else None. PURE."""
    m = _OPENER.match(text or "")
    if not m:
        return None
    toks = [t for t in _TOKEN.findall(m.group("x").lower()) if t not in _OPENER_FILLER]
    if not 1 <= len(toks) <= 2:
        return None
    hit = [t for t, rx in _MENU_TOPIC_TERMS.items() if rx.search(m.group("x"))]
    rest = [t for t in toks if t not in hit]
    if len(hit) != 1 or rest:
        return None
    return hit[0]


def menu_decision(text, has_context):
    """-> a `clarify` decision carrying the topic menu (pending = the menu choice) for a continuation opener with NO pending question and NO session context; else None."""
    if has_context:
        return None
    topic = continuation_opener_topic(text)
    if topic is None:
        return None
    return {"action": "clarify", "reply": C.topic_menu_text(topic), "route": C.V2_ROUTE_TOPIC_MENU, "pending": ("menu", topic), "why": "continuation_opener_menu"}


def decide(frame, merged_slots, text, violations, session, context=True, current=None):
    """-> dict {action, reply, route, pending (kind, topic)|None, why}. PURE.

    `frame` is the parsed model frame; `merged_slots` the validated slots after memory; `violations` the slot keys dropped as ungrounded."""
    topic = frame.get("topic") or "other"
    conf = frame.get("confidence") or "low"
    supported = mentions_supported_term(text)

    # 0. META intents (founder, 2026-12-03): "where did you get my number?" and "I don't understand you" are NOT tax questions. Each is ONE fixed model-free reply; a message that also names a supported
    #    topic ("mbona PAYE ni 20%?") is a question and is never captured here.
    meta = frame.get("meta_intent") or "none"
    if meta == "privacy" and not supported:
        return {"action": "privacy", "reply": C.V2_PRIVACY, "route": C.V2_ROUTE_PRIVACY, "pending": None, "why": "meta_privacy"}
    # STOP SAFETY (founder, 2026-12-06): the model's "stop" label NEVER triggers an opt-out or a deletion. It gets the fixed INFO reply and nothing else; only the exact words ACHA / STOP / FUTA act, in code.
    if meta == "stop" and not supported:
        return {"action": "stop_info", "reply": C.V2_STOP_INFO, "route": C.V2_ROUTE_STOP_INFO, "pending": None, "why": "meta_stop_info_only"}
    if meta == "repair" and not supported:
        return {"action": "repair", "reply": C.V2_REPAIR, "route": C.V2_ROUTE_REPAIR, "pending": None, "why": "meta_repair"}

    # 0b. ANOTHER COUNTRY'S RULES (founder, 2026-12-02): out of scope even when the message says PAYE or VAT. The polite refusal (the approved v1 text, on the `refusal` route: held for review like every
    #     refusal, never instant-sent). Deterministic, so it does not depend on the model's flag. Currency and a person's nationality are not a foreign jurisdiction (see foreign_jurisdiction).
    if foreign_jurisdiction(text):
        _body = zanzibar_body(text)                                   # a Zanzibar-own rule names ITS body (ZRA / ZSSF / BPRA); another country keeps the generic decline
        return {"action": "oos", "reply": C.ZNZ_DECLINE[_body] if _body else K.REFUSAL_TEXT, "route": "refusal", "pending": None, "why": "foreign_jurisdiction" + (":zanzibar:" + _body if _body else "")}

    # 0c. AN EXPLICIT OUT-OF-SCOPE TOPIC (founder, 2026-12-03): stamp duty, transfer pricing, digital services tax, depreciation, customs, excise, capital gains, property tax, crypto. The polite refusal,
    #     never the fact path; a named supported levy/body in the same message still proceeds (see out_of_scope_topic).
    nyc = not_yet_covered_topic(text)
    if nyc:
        from . import phrase as _PH
        return {"action": "oos", "reply": _PH.unsure_reply("kazi"), "route": "refusal", "pending": None, "why": "not_yet_covered:" + nyc}
    oos_topic = out_of_scope_topic(text)
    if oos_topic:
        return {"action": "oos", "reply": K.REFUSAL_TEXT, "route": "refusal", "pending": None, "why": "oos_topic:" + oos_topic}

    # 1. small talk (only when the message names no supported topic: "asante, na SDL je?" is a question)
    if frame.get("is_smalltalk") and not supported:
        return {"action": "smalltalk", "reply": C.V2_SMALLTALK[smalltalk_kind(text)], "route": C.V2_ROUTE_SMALLTALK, "pending": None, "why": "smalltalk"}

    # 1b. A FOLLOW-UP WITH NOTHING TO FOLLOW (CP4 run 9: "vipi kuhusu hiyo?" with no history came back as a high-confidence follow-up of topic 'other' and was answered through the fact path). The flag is
    #     self-contradictory when the session has no earlier turn, so the policy asks; a named topic or a stated number is not this case (topic is not 'other' then).
    if frame.get("is_followup") and topic == "other" and not supported and not (session or {}).get("turns"):
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "followup_without_context"}

    # 2. out of scope. WAS advisory-only (measured 2026-12-03: the flag marked 84 of 400 IN-SCOPE gate questions, so it could not refuse on its own). CHANGED 2026-12-02 (founder), after the hold-out showed the
    #    advisory flag letting five out-of-scope questions through to the fact path, where invented figures were written: the flag now refuses when it is HIGH-confidence AND the message names NO supported-topic
    #    term (a supported term still proceeds: that conjunction is what keeps the 84/400 from coming back; measured: 20 flagged gate frames, 18 name a supported term). A LOW-confidence flag with no supported
    #    term still asks ONE question (the cheap direction), and a flag WITH a supported term proceeds to the existing path as before.
    if frame.get("is_out_of_scope"):
        if mentions_specific_term(text) or router_owns(text):   # a SPECIFIC term, or a topic the router already owns, proceeds; a generic tax word (kodi, ushuru...) alone does not (see GENERIC_TAX_WORDS)
            return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "oos_flag_advisory:supported_term"}
        if conf != OOS_CONFIDENCE_FLOOR:
            return {"action": "topic_clarify", "reply": C.V2_TOPIC_CLARIFY, "route": C.V2_ROUTE_TOPIC_CLARIFY, "pending": None, "why": "oos_flag_low_confidence_asks"}
        return {"action": "oos", "reply": K.REFUSAL_TEXT, "route": "refusal", "pending": None, "why": "oos_flag_no_supported_term"}

    # 3. compute topics, CONTEXTUAL turns only: a PAYE total is never one salary; a missing required slot is ONE fixed question. A SELF-CONTAINED message is handed to the existing path untouched --
    #    it asks for what it needs itself (measured 2026-12-03: asking first interrupted 30 of 400 gate questions the engines answer, because the frame mislabels topics such as OSHA as SDL).
    # the PAYE-total rule looks at what THIS message states (`current`), not at the merged memory: a remembered one-employee salary must not silently override a payroll total the person just gave
    cur = merged_slots if current is None else current
    if context and topic == "paye" and frame.get("task") in ("compute", "applicability", "other") and cur.get("payroll_total") is not None and cur.get("salary_one_employee") is None:
        return {"action": "clarify", "reply": C.PAYE_PER_EMPLOYEE, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_total_offered"}
    if context and topic in ("sdl", "paye") and frame.get("task") in SLOT_TASKS:
        missing = [k for k in ({"sdl": ["employee_count"], "paye": ["salary_one_employee"]}[topic]) if merged_slots.get(k) is None]
        if missing:
            if topic == "sdl":
                return {"action": "clarify", "reply": C.applicability_clarification("sdl"), "route": "engine:sdl:ask", "pending": ("employee_count", "sdl"), "why": "sdl_missing_count"}
            return {"action": "clarify", "reply": C.PAYE_SALARY_ASK, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_missing_salary"}

    # 4. not understood: a LOW-confidence fragment is never answered (never an unrelated answer to "6"); a complete question the frame could not classify is handed to the existing path
    if topic == "other":
        if supported or conf != "low":
            return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "other_topic_handed_to_v1"}
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "topic_other_low_confidence"}
    if conf == "low" and topic not in COMPUTE_TOPICS and not supported:
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "low_confidence"}

    return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "complete"}
