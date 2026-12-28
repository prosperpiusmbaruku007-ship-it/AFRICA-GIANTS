# -*- coding: utf-8 -*-
"""v21 PC7b (founder, 2026-12-28): does a question NAME what is sold, without saying how VAT treats it?

"nauza mahindi, mauzo milioni 250 kwa mwaka, nisajili VAT?" cannot get an unconditional "Ndiyo": exempt sales are outside the registration turnover, and the trader may not know that the goods are exempt.
BY DECISION there is NO list of goods here, exempt or not, and nothing classifies what is named. The words below are the opposite: the closed set of words that name NOTHING ("bidhaa", "biashara", "jumla", "kila"). A frame that
names something ("nauza X", "mauzo ya X", "duka la X", "nina X", "X yangu inaingiza") is read up to its first other word; if there is one, something is named, whatever it is. Pure, no model."""
import re

# words that can stand in a frame and name nothing sold
_NEUTRAL = frozenset("""bidhaa vitu kitu huduma biashara kampuni duka maduka kiwanda jumla rejareja reja kila kawaida mbalimbali tofauti nyingi mengi sana tu wote yote zote vyote wetu yetu zetu letu langu yangu zangu changu wangu vyangu
yake yao ndogo dogo kubwa mdogo mkubwa mpya mpia moja mmoja wa ya za la cha vya kwa na ni pia hii hiyo hizo hizi hayo haya huo huu lile hili halisi ghafi mfanyabiashara mjasiriamali mmiliki mwenye mtanzania raia mgeni swali maswali
tatizo shida mauzo mapato turnover revenue income sales mzunguko fedha pesa hela faida mtaji mkopo tin leseni cheti akaunti mshahara mishahara wafanyakazi mfanyakazi watu jina usajili uhakika haja muda mpango business company shop
store goods products product things items services service own small big new my our a an the of and at on in for to it them mostly only also wateja mteja wengi mwingi ziada zaidi kiasi kiwango tawi matawi eneo sehemu kidogo mtandaoni mitandaoni online sokoni dukani nyumbani ndani nje mwisho wastani karibu takriban wakati""".split())
# the frame ends here: a figure, a period, a verb of the question, a tax
_STOP = re.compile(r"\d|^(?:tzs|tsh|shs?|shilingi|milioni|bilioni|elfu|laki|million|billion|m|bn|mwaka|mwezi|miezi|miaka|wiki|siku|year|years|month|months|je|vat|efd|sdl|paye|nssf|wcf|tra|brela|kodi|lakini|ila|ingawa|kama|ikiwa|hivyo|sasa|leo|"
                   r"nataka|naomba|natakiwa|nahitaji|lazima|nisajili|nijisajili|mia|kumi|ishirini|thelathini|arobaini|hamsini|sitini|sabini|themanini|tisini|mbili|tatu|nne|tano|sita|saba|nane|tisa|is|are|was|were|per|do|does|i|we)$")
_PLACE = frozenset("kwa katika kutoka huko hapa pale hadi mpaka from".split())
_LINK = frozenset("ya za la wa cha vya".split())
_W = re.compile(r"[a-z0-9'’-]+|[.,;:?!()\n—–]")
# (frame, needs a link word directly before the named thing)
_FRAMES = [
    (re.compile(r"(?<![a-z])(?:na|nina|tuna|huwa\s+na|ni|tu|nime|tume|ina|ana|wana|nili|tuli|ku|hu)(?:ki)?uza(?![a-z])|(?<![a-z])(?:nauza|tunauza|muuzaji|wauzaji|muuza|wauza)(?![a-z])|(?<![a-z])(?:sell|selling|sells)(?![a-z])"), False),
    (re.compile(r"(?<![a-z])(?:mauzo|mapato|biashara|kampuni|duka|maduka|kiwanda|shamba|bidhaa|huduma|shughuli|kazi)(?![a-z])"), True),
    (re.compile(r"(?<![a-z])(?:nina|tuna|namiliki|tunamiliki|naendesha|tunaendesha|nafanya|tunafanya|natoa|tunatoa|natengeneza|tunatengeneza|nalima|tunalima|nafuga|tunafuga|mimi\s+ni|sisi\s+ni|i\s+(?:run|own|have|make|produce)|we\s+(?:run|own|have|make|produce))(?![a-z])"), False),
]
_SUBJECT = re.compile(r"(?<![a-z])([a-z]+)\s+(?:[wylzvkc]h?[ay]?(?:angu|etu))\s+(?:una|ina|lina|kina|zina|vina|una|ime|ina)[a-z]*(?![a-z])|(?<![a-z])(?:my|our)\s+([a-z]+)\s+(?:makes?|has|have|sells?|earns?|made|had)(?![a-z])")
# the named thing comes first: "mahindi yangu nimeuza ...", "je mahindi yanatozwa VAT?"
_BEFORE = re.compile(r"(?:(?<![a-z])([a-z]+)\s+[wylzvkc]h?[ay]?(?:angu|etu)|(?:^|[.?!]\s*)([a-z]+))\s+(?:nime|tume|nili|tuli|nina|tuna)uza(?![a-z])|(?<![a-z])([a-z]+)\s+(?:(?:yana|zina|ina|vina|una|hu)tozwa\s+(?:kodi\s+ya\s+)?vat)(?![a-z])")
_LONE_NAMING_VERB = re.compile(r"(?<![a-z])(?:nalima|tunalima|nafuga|tunafuga)(?![a-z])")
_ADJ_SHOP = re.compile(r"(?<![a-z])(?:my|our|a|an)\s+([a-z]+)\s+(?:business|shop|store|company|factory)(?![a-z])")


def _names_after(text, needs_link):
    """the first word after a frame that is not neutral, or None. A word after a place / manner preposition ("kwa mkopo", "kutoka Mwanza") names no goods."""
    prev, n = None, 0
    for m in _W.finditer(text):
        w = m.group(0)
        if not w[0].isalnum() or _STOP.search(w) or n > 8:
            return None
        n += 1
        if w in _PLACE:
            if text[m.end():].split()[:1] and text[m.end():].split()[0] in ("jumla", "rejareja"):
                prev = w
                continue
            return None
        if w not in _NEUTRAL:
            if needs_link and prev not in _LINK:
                return None
            return w
        prev = w
    return None


def named(text):
    """the first word that names what is sold or the kind of business, or None."""
    ql = re.sub(r"\b(biashara|bidhaa|duka)(\s+(?:yangu|yetu|zangu|zetu|langu|letu))?\s*:", r"\1 ya", text.lower().replace("’", "'"))      # "Biashara: maziwa"
    for rx, link in _FRAMES:
        for m in rx.finditer(ql):
            w = _names_after(ql[m.end():], link)
            if w:
                return w
    for rx in (_SUBJECT, _BEFORE, _ADJ_SHOP):
        for m in rx.finditer(ql):
            w = next(g for g in m.groups() if g)
            if w not in _NEUTRAL and not _STOP.search(w):
                return w
    m = _LONE_NAMING_VERB.search(ql)
    return m.group(0) if m else None
