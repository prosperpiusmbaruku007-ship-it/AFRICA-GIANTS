# -*- coding: utf-8 -*-
"""CHIKE v2 PHRASE step (founder, 2026-12-02): the fact-path answer, written by Qwen from the RETRIEVED VERIFIED FACTS ONLY, checked by code, behind a per-sender flag.

WHY. The hold-out showed the v1 8B model's free-form fact-path answers were the ceiling (13 of 27 correct): a non-citizen salon said to be allowed, NSSF due "the 10th", an invented salary, invented
figures for out-of-scope questions. Retrieval often HAD the right fact. This step makes the model a writer of the facts it is handed, not a source of them, and lets it say it does not know.

THE RULES (each is a mechanism, each is tested and planted):
  1. The model sees ONLY the retrieved facts that pass a similarity floor. Nothing else is offered as knowledge.
  2. Nothing covers the question -> "Sina uhakika na hilo; thibitisha na <authority>." Two ways: the best retrieval score is below the floor (NO model call at all), or the model itself reports
     `covers: false` (a guided-JSON boolean, so it cannot be hedged around in prose). Never a free guess.
  3. The authority is chosen from a CLOSED list (a guided-JSON enum); the unsure reply uses a deterministic mapping, not the model. No authority name or URL can be invented.
  4. The checker has the last word: every number (digits AND spelled-out number words) must trace to a retrieved fact or the participant's own words; no URL or domain that the facts do not contain.
  5. Any failure (core error, bad JSON, checker rejection, no scores) falls back to the EXISTING v1 8B answer, unchanged. The 8B model is NOT retired by this step.
The reply is never instant-sent: it carries a model call, so it is held for review like every model-path reply."""
import json
import re

from chike import locality
from chike.core_v2 import checker

# the closed list of bodies a reply may send the participant to (all whitelisted government portals; `general` names no site)
AUTHORITIES = {
    "tra": "TRA (tra.go.tz)",
    "nssf": "NSSF (nssf.go.tz)",
    "wcf": "WCF (wcf.go.tz)",
    "brela": "BRELA (brela.go.tz)",
    "osha": "OSHA (osha.go.tz)",
    "kazi": "Wizara ya Kazi (kazi.go.tz)",
    "uhamiaji": "Idara ya Uhamiaji (immigration.go.tz)",      # 2026-12-02: the live check sent a Class C permit fee to OSHA and a GN 487A employee question to the licensing authority; same host the fidelity authority repair names for immigration
    "tmda": "TMDA (tmda.go.tz)",
    "ppra": "PPRA (ppra.go.tz)",
    "licence": "halmashauri yako, au BRELA kwa kundi A (brela.go.tz)",
    "general": "mamlaka husika",
}
DEFAULT_MIN_SCORE = 0.80          # CALIBRATED on the 400 gate (eval/results/phrase_calibration_2026_12_02.json); overridable per call for the measurement harness
MAX_FACTS = 3             # 2026-12-16 (v19 plan item 3, founder-approved): 2 -> 3, the v18 value was 2. The SECOND_FACT_MARGIN still decides which close seconds are kept. WAS 2 since 2026-12-03: the model sees the TOP fact and a second ONLY when it scores within SECOND_FACT_MARGIN of it. Reading the 142-row sample (2026-12-02): with four facts it dragged an unrelated
SECOND_FACT_MARGIN = 0.03  # one in ("Je, unahitaji mashine ya risiti (EFD)?" inside an NSSF answer; the 10% rent rate inside a royalty answer). Fewer facts, less to bleed.
EVIDENCE_FACTS = 4        # what the REVIEWER sees is still the top four retrieved (R41): the reviewer judges a draft against its evidence, not against what the model was shown
MAX_ANSWER_CHARS = 700

PHRASE_SCHEMA = {
    "type": "object",
    "properties": {
        "covers": {"type": "boolean"},
        "answer": {"type": "string"},      # 2026-12-03: NO model-chosen authority. The hand read found the model naming the Labour Ministry on 42 of 264 phrased replies (VAT, GN 487A, business names); the authority line is deterministic.
    },
    "required": ["covers", "answer"],
    "additionalProperties": False,
}

PHRASE_SYSTEM = (
    "Wewe ni mwandishi wa majibu ya Chike, msaidizi wa kodi na kazi Tanzania. Utapewa swali na UKWELI ULIOTHIBITISHWA. Andika jibu kwa Kiswahili kwa kutumia TU ukweli huo.\n"
    "Kanuni:\n"
    "- Anza na jibu lenyewe, sentensi 4 au chache. Usianze na \"Ndiyo\" au \"Hapana\" isipokuwa ukweli unasema hivyo wazi.\n"
    "- Usiongeze nambari, asilimia, tarehe, kiasi, jina la mamlaka wala tovuti ambavyo havipo kwenye ukweli. Usikisie.\n"
    "- Kama ukweli UNAJIBU swali: covers = true na uandike jibu.\n"
    "- Kama ukweli HAUJIBU swali (unahusu jambo jingine, au hautoshi): covers = false na answer = \"\". Usijibu kwa kubahatisha.\n"
    "- Usiandike mstari wa \"Thibitisha na\" wala jina la mamlaka ndani ya answer: huongezwa na mfumo."
)

# THE ADAPTER (qwen17) PROMPT, SHORT (founder 2026-12-08: 597 -> 432 tokens per answer row). The training dataset (scripts/qwen17/build_dataset.py) and the served adapter use EXACTLY this and nothing else
# (tests/test_prompt_parity.py). PRODUCTION DOES NOT SWITCH YET: `build_messages` returns it only when CORE_V2_ADAPTER_PROMPTS is on, and that flag goes on TOGETHER with the v17 adapter, never before and never alone
# (docs/deploy_plan_post_training.md, "Hard dependency").
PHRASE_SYSTEM_ADAPTER = (
    "Wewe ni mwandishi wa majibu ya Chike, msaidizi wa kodi na kazi Tanzania. Jibu kwa Kiswahili kwa kutumia UKWELI ULIOTHIBITISHWA tu; usiongeze nambari wala jina lisilo kwenye ukweli. "
    "Toa JSON {\"covers\": true au false, \"answer\": \"...\"}. Kama ukweli haujibu swali: covers = false na answer = \"\"."
)

_UNSURE = "Sina uhakika na hilo; thibitisha na {authority}."


def unsure_reply(authority_key):
    return _UNSURE.format(authority=AUTHORITIES.get(authority_key, AUTHORITIES["general"]))


# deterministic authority for a question and its facts (used for the 'Sina uhakika' reply: the model's pick is never trusted there). First match wins.
_AUTH_RULES = [
    ("nssf", re.compile(r"\bnssf\b|hifadhi\s+ya\s+jamii|pensheni", re.I)),
    ("wcf", re.compile(r"\bwcf\b|fidia\s+ya\s+wafanyakazi|ajali\s+kazini", re.I)),
    ("osha", re.compile(r"\bosha\b|usalama\s+kazini|afya\s+na\s+usalama", re.I)),
    ("tmda", re.compile(r"\btmda\b|\btfda\b|dawa|vifaa\s+tiba", re.I)),
    ("ppra", re.compile(r"\bppra\b|\bnest\b|zabuni|manunuzi", re.I)),
    ("uhamiaji", re.compile(r"\bgn\s*487a\b|non-?citizen|\bwageni\b|\bmgeni\b|uhamiaji|\bvisa\b|kibali\s+cha\s+(?:makazi|ukaazi|ukazi|kazi)|\bclass\s*[abc]\b|\bdaraja\s+(?:la\s+)?[abc]\b|residence\s+permit", re.I)),
    ("licence", re.compile(r"leseni|lesen\b|licen[cs]e", re.I)),
    ("brela", re.compile(r"\bbrela\b|jina\s+la\s+biashara|kusajili\s+kampuni|usajili\s+wa\s+kampuni|ada\s+ya\s+mwaka\s+ya\s+kampuni|annual\s+return", re.I)),
    ("kazi", re.compile(r"likizo|notisi|mkataba\s+wa\s+ajira|kuachishwa|kuachisha|mshahara\s+wa\s+chini|kima\s+cha\s+chini|\belra\b|ajira|mwajiriwa", re.I)),
    ("tra", re.compile(r"\bpaye\b|\bvat\b|\bsdl\b|\befd\b|\btin\b|\btra\b|kodi|ushuru|faini|risiti|mapato|withholding|\btax\b|zuio|\bwht\b", re.I)),
]


_DOTTED_ACRONYM = re.compile(r"(?<![A-Za-z])(?:[A-Za-z]\.)+[A-Za-z](?![A-Za-z])")


def undot_acronyms(text):
    """'W.C.F' -> 'WCF', 'P.A.Y.E.' -> 'PAYE' (2026-12-04 live: 'W.C.F inalipwa na nani?' matched no rule because every rule is word-bounded on the undotted name, so the unsure reply said 'mamlaka husika').
    Only runs of SINGLE letters joined by dots: 'wcf.go.tz' and 'go.tz' are untouched (each dot there follows a multi-letter word)."""
    return _DOTTED_ACRONYM.sub(lambda m: m.group(0).replace(".", ""), text or "")


def authority_for(question, facts=()):
    question = undot_acronyms(question)
    blob = question + " " + " ".join(facts or ())
    for key, rx in _AUTH_RULES:
        if rx.search(question):                # the QUESTION decides first: facts are noisy
            return key
    for key, rx in _AUTH_RULES:
        if rx.search(blob):
            return key
    return "general"


def select_facts(scored, min_score):
    """[(text, score)] -> (facts above the floor, best score). `scored` must be a list of (str, number); anything else is 'no scores' (fail closed)."""
    if not isinstance(scored, (list, tuple)) or not scored:
        return [], None
    pairs = []
    for it in scored:
        if not (isinstance(it, (list, tuple)) and len(it) == 2 and isinstance(it[0], str) and isinstance(it[1], (int, float)) and not isinstance(it[1], bool)):
            return [], None
        pairs.append((it[0], float(it[1])))
    best = max(s for _t, s in pairs)
    ordered = distinct_by_text(sorted(pairs, key=lambda x: -x[1]))
    keep = [t for i, (t, s) in enumerate(ordered) if s >= min_score and (i == 0 or s >= best - SECOND_FACT_MARGIN)][:MAX_FACTS]
    return keep, best


# LIMBS (v21 PC1, 2026-12-28). A question that asks two or three things showed the writer the facts nearest to the WHOLE question, so the fact for one part was dropped (rank 4) or never retrieved.
_ASK = r"(?:gani|ngapi|mingapi|wangapi|mangapi|kingapi|lini|nani|nini|upi|ipi|yupi|vipi|wapi)"
_ASK_NA_ASK = re.compile(r"\b%s\s*,?\s+na\s+(?=(?:\S+\s+){0,6}?%s\b)" % (_ASK, _ASK), re.I)      # "umri gani na michango ya miezi mingapi": an ask word, `na`, then a second ask word close by
_HAS_ASK = re.compile(r"\?|\bje\b|\b%s\b|\bnaweza\b|\bnahitaji\b|\bnatakiwa\b" % _ASK, re.I)
_SUBJECT = re.compile(r"\b(?:GN\s*\d{3}[A-Z]?|VAT|EFD|PAYE|SDL|NSSF|WCF|OSHA|BRELA|TIN)\b", re.I)
_ROLE = re.compile(r"^\s*(?:kama\s+(?:mimi\s+(?:ni\s+)?)?|mimi\s+ni\s+)(mgeni|raia|mwajiri|mfanyakazi|mkurugenzi|mfanyabiashara|mteja)\b", re.I)


def limbs_of(question):
    """The separate asks of a question, each usable alone as a retrieval query; [question] when it asks one thing. PURE.
    A limb that names no body (NSSF, VAT ...) or no asker ("kama mgeni ...") carries the question's own."""
    from chike.decomposition import decompose_query
    q = (question or "").strip()
    if not q:
        return []
    parts = [p for p in decompose_query(q) if _HAS_ASK.search(p)]
    if len(parts) < 2:
        m = _ASK_NA_ASK.search(q)
        if not m:
            return [q]
        first, second = q[:m.end()], q[m.end():].strip()
        first = re.sub(r"\s*,?\s+na\s+$", "", first, flags=re.I)
        if len(second.rstrip("?").split()) == 1:                                          # "... kiasi gani na lini?": the second ask shares the whole clause
            second = re.sub(r"\s+(?:ni\s+)?(?:kiasi\s+|shilingi\s+|asilimia\s+)?%s$" % _ASK, "", first, flags=re.I) + " " + second
        elif len(second.rstrip("?").split()) <= 4 and not _SUBJECT.search(q):             # a short second ask in a question that names no body would be looked up on nothing: keep the first clause
            second = re.sub(r"\s+%s$" % _ASK, "", first, flags=re.I) + " " + second
        parts = [first, second]
    subjects = list(dict.fromkeys(m.group(0) for m in _SUBJECT.finditer(q)))
    role = _ROLE.search(q)
    out = []
    for p in parts:
        lead = []
        if role and role.group(1).lower() not in p.lower():
            lead.append(role.group(1))
        if len(subjects) == 1 and not _SUBJECT.search(p):
            lead.append(subjects[0])
        out.append(" ".join(lead) + ": " + p if lead else p)
    return out


def select_for_question(scorer, question, scored, floor):
    """(facts to show, best score of the whole question). One limb: exactly `select_facts`. Several: the best fact of the whole question and of each limb, the limbs first when they fill the cap,
    then the old selection in its order; never more than MAX_FACTS. A failed limb lookup changes nothing."""
    base, best = select_facts(scored, floor)
    limbs = limbs_of(question)
    if len(limbs) < 2 or best is None:
        return base, best
    tops = []
    for limb in limbs:
        try:
            got, _b = select_facts(scorer(limb), floor)
        except Exception:                                            # noqa: BLE001
            return base, best
        tops.extend(got[:1])
    tops = distinct_texts(tops)
    if len(tops) < MAX_FACTS:
        tops = distinct_texts(base[:1] + tops)
    return distinct_texts(tops + base)[:MAX_FACTS], best


def distinct_by_text(ordered_pairs):
    """[(text, score)] best first -> the same list with a repeated text dropped after its FIRST (best) occurrence. PURE. A fact never fills two slots: a RETRIEVAL-ONLY index entry (a second vector that serves another
    row's text, 2026-12-21) would otherwise put the same sentence in the context twice. With no repeated text the list is returned unchanged, so every replay of an index without such entries is byte-identical."""
    seen, out = set(), []
    for t, s in ordered_pairs:
        if t not in seen:
            seen.add(t)
            out.append((t, s))
    return out


def distinct_texts(texts):
    """[text] in order -> the list with repeats dropped after the first. PURE."""
    seen, out = set(), []
    for t in texts:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def _user_block(question, facts):
    block = "\n".join(f"{i}. {f}" for i, f in enumerate(facts, 1))
    return {"role": "user", "content": f"Swali: {question}\n\nUKWELI ULIOTHIBITISHWA (tumia hivi TU):\n{block}\n\nToa JSON."}


def build_messages_adapter(question, facts):
    """THE ADAPTER PROMPT: the short system prompt and the same user turn. Training and serving share THIS function (the prompt freeze)."""
    return [{"role": "system", "content": PHRASE_SYSTEM_ADAPTER}, _user_block(question, facts)]


def build_messages(question, facts):
    from chike.core_v2 import frame as _frame
    if _frame.adapter_prompts_enabled():                     # OFF by default; goes on only together with the v17 adapter
        return build_messages_adapter(question, facts)
    return [{"role": "system", "content": PHRASE_SYSTEM}, _user_block(question, facts)]


# number WORDS the digit checker cannot see: "asilimia kumi" must trace like "asilimia 10"
_NUMBER_WORDS = ("moja", "mbili", "tatu", "nne", "tano", "sita", "saba", "nane", "tisa", "kumi", "ishirini", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini",
                 "mia", "elfu", "milioni", "bilioni", "laki", "nusu", "robo", "mmoja", "wawili", "watatu", "wanne", "watano", "wawili")
_WORD_RX = re.compile(r"\b(?:%s)\b" % "|".join(sorted(set(_NUMBER_WORDS), key=len, reverse=True)), re.I)
_DOMAIN_RX = re.compile(r"(?:https?://\S+|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:go\.tz|or\.tz|co\.tz|ac\.tz|com|org|net|info|tz)\b)", re.I)


def degenerate(answer):
    """-> list of reasons. PURE. A model-PHRASED answer that is a loop or a copied question is not an answer (2026-12-02 hand read of the 142-row sample: "kuchukua kwa kichwani ... kusajili kwa kichwani" x4,
    "hajuiwe kwa mamlaka ya BRELA" x3, and replies that open by echoing an index row's own question). Two deterministic signals, both measured on the 264 stored phrased replies before use:
    a '?' anywhere in the reply (index rows begin with the question they answer, and the model copies it), and a repeated 5-word run or a 3-word run four or more times."""
    reasons = []
    text = answer or ""
    if "?" in text:
        reasons.append("question_in_answer")
    words = re.findall(r"\w+", text.lower())
    five = {}
    three = {}
    for i in range(len(words)):
        if i + 5 <= len(words):
            five[tuple(words[i:i + 5])] = five.get(tuple(words[i:i + 5]), 0) + 1
        if i + 3 <= len(words):
            three[tuple(words[i:i + 3])] = three.get(tuple(words[i:i + 3]), 0) + 1
    if any(c >= 2 for c in five.values()) or any(c >= 4 for c in three.values()):
        reasons.append("repetition")
    return reasons


def check_phrased(answer, facts, user_texts, question=None):
    """-> (ok, reasons). PURE. The checker's last word on a model-PHRASED answer. With `question`, a figure must also trace to a retrieved fact ABOUT the question's subject (chike.locality)."""
    reasons = []
    if not isinstance(answer, str) or not answer.strip():
        return False, ["blank"]
    if len(answer) > MAX_ANSWER_CHARS:
        reasons.append("too_long")
    reasons.extend(r for r in degenerate(answer) if r not in reasons)
    ok, untraced = checker.trace_check(answer, list(facts) + list(user_texts))
    if not ok:
        reasons.append("untraced_number:" + ",".join(untraced)[:60])
    if question:
        l_ok, l_reasons = locality.trace(answer, question, facts, user_texts)
        reasons.extend(r for r in l_reasons if r not in reasons)
    allowed_text = " ".join(list(facts) + list(user_texts)).lower()
    for w in {m.group(0).lower() for m in _WORD_RX.finditer(answer)}:
        if not re.search(r"\b%s\b" % re.escape(w), allowed_text):
            reasons.append("untraced_number_word:" + w)
    for m in _DOMAIN_RX.finditer(answer):
        d = m.group(0).lower().rstrip(".,;:)")
        if d not in allowed_text:
            reasons.append("untraced_domain:" + d[:40])
    return (not reasons), reasons


def compose(answer, authority_key):
    body = "\n".join(l for l in answer.strip().splitlines() if not l.strip().lower().startswith("thibitisha")).strip()
    return f"{body}\nThibitisha na {AUTHORITIES[authority_key]}."


def run(core, answerer, question, user_texts, min_score=None):
    """The whole step. -> {"kind": "phrased" | "unsure" | "fallback", "text", "model_calls", "facts", "diag"}. Never raises: any failure is a 'fallback' (the caller answers with v1, unchanged).
    `facts` is ALWAYS what retrieval served (even when the answer is 'Sina uhakika'): the reviewer judges a draft against its evidence (R41)."""
    floor = DEFAULT_MIN_SCORE if min_score is None else float(min_score)
    diag = {"min_score": floor}
    evidence = []

    def out(kind, text, model_calls, why, **extra):
        return {"kind": kind, "text": text, "model_calls": model_calls, "facts": list(evidence), "diag": {**diag, "why": why, **extra}}

    scorer = getattr(answerer, "retrieve_scored", None)
    if scorer is None:
        return out("fallback", "", 0, "no_scored_retrieval")
    try:
        scored = scorer(question)
    except Exception as e:                                           # noqa: BLE001
        return out("fallback", "", 0, "retrieval_error:" + type(e).__name__)
    facts, best = select_for_question(scorer, question, scored, floor)
    diag["best_score"] = None if best is None else round(best, 4)
    if best is None:
        return out("fallback", "", 0, "no_scores")
    served = distinct_texts([it[0] for it in scored])[:EVIDENCE_FACTS]
    evidence.extend(served + [f for f in facts if f not in served])      # R41: a fact found for one limb is shown to the reviewer too
    if not facts:                                                    # nothing retrieved is close enough: NO model call, never a guess
        return out("unsure", unsure_reply(authority_for(question)), 0, "below_floor")
    # ANSWERABILITY IS NOT SCOPE (founder, 2026-12-02): a supported term only avoids refusal. For a question that names a subject in chike.locality.SUBJECTS the retrieved facts must be ABOUT it and carry the
    # figure the ask needs (fee vs categories, interest vs rent withholding, software vs royalties). Decided by code, BEFORE any model call: the model's own `covers` is not trusted to catch these.
    covered, why_not = locality.coverage(question, facts)
    if not covered:
        return out("unsure", unsure_reply(authority_for(question)), 0, "uncovered:" + ",".join(why_not)[:120])
    try:
        raw = core.phrase_json(build_messages(question, facts), PHRASE_SCHEMA, 450)
        obj = json.loads(raw)
    except Exception as e:                                           # noqa: BLE001
        return out("fallback", "", 1, "phrase_error:" + type(e).__name__)
    if (not isinstance(obj, dict) or not isinstance(obj.get("covers"), bool) or not isinstance(obj.get("answer"), str)):
        return out("fallback", "", 1, "bad_shape")
    diag["covers"] = obj["covers"]
    if not obj["covers"]:
        return out("unsure", unsure_reply(authority_for(question, facts)), 1, "model_says_not_covered")
    ok, reasons = check_phrased(obj["answer"], facts, user_texts, question=question)
    diag["checker"] = "ok" if ok else reasons
    if not ok:
        return out("fallback", "", 1, "checker_rejected")
    return out("phrased", compose(obj["answer"], authority_for(question)), 1, "phrased", n_facts=len(facts))
