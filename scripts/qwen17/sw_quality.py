# -*- coding: utf-8 -*-
"""Quality filters for QUESTIONS (2026-12-05), written after the Kaggle teacher smoke run: three accepted questions were unusable Swahili and passed every older filter
(a non-word 'kiwanza', a nonsense sentence that copied the answer's date, gibberish 'kipenye/kusogosha'). The base Qwen3-14B cannot write natural Swahili and its self-check approves its own errors,
so these checks are deterministic and do not use a model.

  unknown_words(q)          words that are neither in the served Swahili corpus (index rows, locked facts, the authored lexicon), nor in the hand-written core list, nor
                            a conjugation of a known stem, nor an acronym / number / English function word. Strict: an unknown word rejects a TEACHER question (a rejected good question
                            costs a retry; an accepted bad one costs a bad training row).
  copies_answer(q, answer)  the question carries a figure, or a date, or a 3-word run of content words that appears in the answer/fact text (the user's own numbers are the only figures a question may hold,
                            and the teacher is never given any).
  acquire_lock / release    a single-instance lock for the Kaggle script (it ran 2-3 times concurrently on 2026-12-05).
Authored questions (written by the project, with deliberate typos) are checked with copies_answer only; a typo row is derived from an approved clean row, never judged against the lexicon.
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

# Common Swahili the corpus may not contain (question words, pronouns, connectors, everyday verbs/nouns around compliance questions). Hand-written.
CORE = set("""
ni na ya wa kwa je au katika kila mimi wewe yeye sisi ninyi wao yangu wangu yako wako yake wake yetu wetu yenu wenu yao hii hiyo hizo hizi huu huo hawa hao huyu huyo hapa hapo pale
nini nani wapi lini gani vipi ngapi kiasi kwanini sijui sielewi naomba nataka nipe nipo nina sina yupo hakuna kuna ipo wapo si siyo ndiyo ndio hapana
kama ila lakini ama pia tena bado sana kidogo zaidi pekee tu hata basi kisha halafu kabla baada hadi mpaka tangu toka kutoka kuelekea kuhusu juu chini ndani nje kati mbele nyuma
leo jana kesho sasa mwaka mwezi wiki siku saa asubuhi mchana jioni usiku mwisho mwanzo wakati muda tarehe
habari mambo poa sawa asante tafadhali samahani pole shikamoo karibu kaka dada boss mzee mama baba bro
biashara duka kampuni mfanyakazi wafanyakazi mwajiri waajiri mwenye mmiliki mteja wateja mauzo mapato faida hasara pesa fedha shilingi malipo kulipa lipa mshahara mishahara kodi ushuru
risiti mashine kumbukumbu hesabu mhasibu ofisi ofisini kazi kazini ajira mkataba likizo notisi sheria kanuni kiwango viwango asilimia kizingiti hatua fomu cheti leseni kibali usajili sajili namba
benki akaunti simu ujumbe jibu swali maswali maelezo ushauri msaada nisaidie saidia elewa eleza nieleze fafanua ulize uliza kuuliza ambia niambie sema
nahitaji hitaji lazima inabidi napaswa ruhusa halali haramu ruhusiwa marufuku faini adhabu kifungo kosa makosa
mtu watu mtoto wana mke mume mgeni wageni raia nchi tanzania zanzibar dar nyumbani soko kiwanda shamba shule hoteli mgahawa saluni karakana kliniki
mpya zamani mkubwa mdogo wengi wachache moja mbili tatu nne tano sita saba nane tisa kumi ishirini thelathini arobaini hamsini sitini sabini themanini tisini mia elfu laki milioni bilioni nusu robo
mmoja wawili watatu wanne watano wanane
kuanza anza kuacha acha kufanya fanya kupata pata kutoa toa kuweka weka kuwa kuwepo kuona ona kujua jua kupewa pewa kupokea pokea kutuma tuma kuomba omba kufunga funga kufungua fungua kubadilisha badilisha
kusajili kuwasilisha wasilisha kuhesabu kukata kata kukatwa kuchelewa chelewa kukosa kuhitaji kujiunga jiunga kuondoka kuajiri ajiri kuachisha achisha kutozwa tozwa kudai dai kurudisha rudisha
nimeajiri nimeajiriwa ninaanza ninasimamia nilipe nalipa inalipwa inakatwa inahusu inanihusu nawasilisha nawezaje nifanyeje nianze nitatozwa nikichelewa nisipolipa
ndogo kubwa nzuri mbaya rahisi ngumu haraka polepole sahihi kweli uongo wazi
mtandaoni mtandao bodaboda boda bajaji daladala lori gari magari pikipiki kilimo mazao mifugo uvuvi madini ujenzi usafiri utalii elimu afya
gharama bei ada mfumo mifumo kumbuka huduma kitambulisho nida tin vat paye sdl nssf wcf efd brela tra osha bot tcra cosota nest ppra
januari februari machi aprili mei juni julai agosti septemba oktoba novemba desemba
jumatatu jumanne jumatano alhamisi ijumaa jumamosi jumapili
mie yaani eti kumbe afadhali labda pengine kabisa hakika haswa hasa ndo ile ule
""".split())

# English words a code-switched question may hold (function words and the finance terms the lexicon authors use).
ENGLISH = set("""
a an the is are was were be been do does did can could should would will shall may might must i me my we our you your he she it they them this that these those what when where who whom whose why how which
of to in on at by for from with without about as into onto over under up down out off if or and but not no yes so than then too very just also only own same both each few more most other some such any all
rate rates tax taxes due deadline pay paid paying payment penalty fine fines apply applied form file filing return returns register registered registration business company employee employees employer
staff salary wage wages minimum levy levies threshold limit amount much many percent old new need needs want help please thanks thank hello hi ok okay free price cost fee fees license licence permit
invoice receipt receipts machine account bank phone message days day week month year years hours hour pension insurance compensation workers worker skills development withholding turnover income profit
provisional annual monthly daily weekly late early first second third last next previous current total net gross slip payroll contract leave overtime notice severance resident foreigner citizen
trademark brand name change reservation certified copy document documents online shop store market trader retail wholesale import export customs duty stamp capital gains crypto
vs lol
""".split())

_TOKEN = re.compile(r"[A-Za-z']+")
# VERBAL prefixes only (subject + tense/aspect): a one-letter noun-class prefix (m-, u-, a-, ki-) lets a non-word like "kiwanza" borrow the stem of "mwanza", so those are NOT stripped.
_PREFIXES = ("ni", "tu", "wa", "li", "na", "me", "ta", "ku", "hu", "si", "ha", "ki", "hatu", "hawa", "sita", "tuta", "nime", "tume", "wame", "ulime", "alime",
             "nina", "una", "ana", "tuna", "wana", "nili", "uli", "ali", "tuli", "wali", "nita", "uta", "ata", "wata", "niki", "uki", "aki", "tuki", "waki", "nisi", "usi", "asi", "tusi", "wasi")
_SUFFIXES = ("a", "e", "ia", "ea", "ika", "eka", "isha", "esha", "iwa", "ewa", "wa", "ni", "ana")

_vocab = None


def _norm_tok(t):
    return t.lower().strip("'")


def _stems(w):
    """The word itself plus the residues after stripping one known prefix and/or suffix (length >= 3): a cheap stand-in for Swahili morphology."""
    out = {w}
    for p in _PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            out.add(w[len(p):])
    for s in _SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            out.add(w[:-len(s)])
    for p in _PREFIXES:
        for s in _SUFFIXES:
            if w.startswith(p) and w.endswith(s) and len(w) - len(p) - len(s) >= 3:
                out.add(w[len(p):-len(s)])
    return out


def _corpus_texts():
    out = []
    p = os.path.join(REPO, "chike-inference", "rag_facts_text.json")
    if os.path.exists(p):
        out += [str(x) for x in json.load(io.open(p, encoding="utf-8"))]
    p = os.path.join(REPO, "scripts", "locked_facts.json")
    if os.path.exists(p):
        out.append(io.open(p, encoding="utf-8").read())
    sys.path.insert(0, HERE)
    import lexicon as L
    for v in vars(L).values():
        if isinstance(v, (list, tuple)):
            out += [x for x in v if isinstance(x, str)]
        elif isinstance(v, dict):
            for vv in v.values():
                out += [x for x in (vv if isinstance(vv, (list, tuple)) else [vv]) if isinstance(x, str)]
    return out


def vocab():
    """(known whole words, known stems), built once. Corpus words are trusted (served, verified Swahili); CORE is hand-written."""
    global _vocab
    if _vocab is None:
        words = set(CORE) | set(ENGLISH)
        for t in _corpus_texts():
            words |= {_norm_tok(x) for x in _TOKEN.findall(t)}
        stems = set()
        for w in words:
            stems |= {s for s in _stems(w) if len(s) >= 4}
        _vocab = (words, stems)
    return _vocab


def unknown_words(q):
    words, stems = vocab()
    bad = []
    for raw in _TOKEN.findall(q):
        if raw.isupper() and len(raw) >= 2:          # acronym: SDL, NSSF
            continue
        w = _norm_tok(raw)
        if len(w) <= 2 or w in words:
            continue
        if len(w) >= 5 and (_stems(w) & stems):       # a conjugation/derivation of a stem the corpus contains
            continue
        bad.append(w)
    return bad


_MONTHS = "januari|februari|machi|aprili|mei|juni|julai|agosti|septemba|oktoba|novemba|desemba|january|february|march|april|june|july|august|september|october|november|december"
_DATE = re.compile(r"\b\d{1,2}\s*(?:" + _MONTHS + r")\b", re.I)
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_INSTRUMENT = re.compile(r"\bGN\s*\d+\s*[A-Za-z]?\b", re.I)
_FILLER = CORE | ENGLISH


def _content_words(s):
    return [_norm_tok(x) for x in _TOKEN.findall(s) if _norm_tok(x) not in _FILLER and len(x) > 2]


def copies_answer(q, answer):
    """Why the question copies the answer ('' when it does not). A question may hold the user's OWN numbers, never one that the answer/fact states."""
    q_f, a_f = _INSTRUMENT.sub(" ", q), _INSTRUMENT.sub(" ", answer)      # 'GN 487A' / 'GN 605A' NAME the instrument the user asks about; they are not figures the answer states
    ans_nums = {n.replace(",", "") for n in _NUM.findall(a_f)}
    for n in _NUM.findall(q_f):
        if n.replace(",", "") in ans_nums and len(n.replace(",", "")) >= 2:
            return "figure %s is in the answer" % n
    ans_dates = {re.sub(r"\s+", " ", d.lower()) for d in _DATE.findall(answer)}
    for d in _DATE.findall(q):
        if re.sub(r"\s+", " ", d.lower()) in ans_dates:
            return "date %s is in the answer" % d
    qc, ac = _content_words(q), _content_words(answer)
    ag = {tuple(ac[i:i + 3]) for i in range(len(ac) - 2)}
    for i in range(len(qc) - 2):
        if tuple(qc[i:i + 3]) in ag:
            return "3 content words in a row are in the answer"
    return ""


def _pid_alive(pid):
    try:
        import psutil
        return psutil.pid_exists(pid)
    except Exception:
        pass
    if os.name == "posix":
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
    return True                                       # unknown: assume alive (the safe direction for a lock)


def acquire_lock(path, pid=None, is_alive=_pid_alive):
    """Atomically take the lock. Returns (True, pid) or (False, other_pid). A lock whose PID is dead is stale and is taken over."""
    pid = pid or os.getpid()
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(pid).encode())
            os.close(fd)
            return True, pid
        except FileExistsError:
            try:
                other = int(io.open(path, encoding="utf-8").read().strip() or 0)
            except (ValueError, OSError):
                other = 0
            if other and other != pid and is_alive(other):
                return False, other
            try:
                os.remove(path)                       # stale
            except OSError:
                pass
    return False, 0


def release_lock(path, pid=None):
    pid = pid or os.getpid()
    try:
        if int(io.open(path, encoding="utf-8").read().strip() or 0) == pid:
            os.remove(path)
    except (OSError, ValueError):
        pass


# Kenyan Sheng/slang that is NOT Tanzanian street Swahili (advisor, 2026-12-06: the first "sheng" register used 'msee', 'eh', 'PAYE ikilala'). A question tagged 'mtaani' may not carry these; Tanzanian
# street markers are oya, braza, mwanangu, mshkaji, bana, mzee, mkuu, kaka.
_KENYAN = re.compile(r"\b(?:msee|mse|wasee|manze|doh|buda|kwani|mbogi|nduthi|mathree|ikilala|chapaa)\b|\beh\s*\?\s*$", re.I)


def kenyan_markers(q):
    return [m.group(0).lower() for m in _KENYAN.finditer(q)]
