# -*- coding: utf-8 -*-
"""CHIKE v2 SELECT step (founder, 2026-12-03): "SELECT, don't write". Qwen (guided JSON) PICKS which retrieved verified fact(s) answer the question, or says none. The reply is that fact's OWN
verified text plus the deterministic authority line. The model writes no sentence a participant reads.

WHY. The 2026-12-02 hand read of the phrase step (142 rows): degenerate Swahili, unrelated facts bleeding in, a wrong authority on 16% of replies. The common cause is that the model WRITES. Here it only
chooses an index, so none of those can occur; what it can still do is choose the wrong fact, and that is checked by the same coverage and locality rules everything else passes.

THE RULES (each is a mechanism, each is tested and planted):
  1. Candidates are the retrieved facts above the similarity floor (top four). Below the floor: NO model call, "Sina uhakika na hilo".
  2. Deterministic coverage (chike.locality.coverage) BEFORE any model call: a question naming a listed subject needs a candidate fact ABOUT it carrying the figure asked for.
  3. The model returns {covers, picks}: picks are 1-based indexes into the candidates (at most two, distinct, in range). covers=false or no picks -> "Sina uhakika na hilo".
  4. A picked fact is sent only if it is USER-FACING. 123 of the 224 index rows are English "key: value" rows written for the model, not for a participant; sending one verbatim would put English
     in front of a Swahili speaker. Such a pick is NOT sent: the reply is "Sina uhakika" and the diag says `picked_english_row` so the cost of that limit can be counted (it is the case for Swahili renderings).
  5. The text is the fact's own words, only trimmed: a leading question (an ask-aligned row opens with the question it answers) is dropped, and any "Thibitisha na ..." sentence inside it is dropped; the
     deterministic authority line is appended (never the model's).
  6. The locality trace runs on the final text against the question's subject facts (a pick of an unrelated row that carries a figure is blocked), then the caller passes the text through the production
     guard stage (chike.orchestrator.Orchestrator.guard_text), like every reply.
Any failure (core error, bad JSON, bad picks) is a 'fallback': the caller answers with v1, unchanged."""
import json
import re

from chike import locality
from chike.core_v2 import phrase as PH

DEFAULT_MIN_SCORE = PH.DEFAULT_MIN_SCORE
MAX_CANDIDATES = 4
MAX_PICKS = 2
MAX_BODY_CHARS = 900

# FLAT fields, string enums, NO array and NO uniqueItems: the first schema (picks: array of integer enum, uniqueItems) made the deployed chike-core raise ExecutionError on every call (live check 2026-12-03,
# 30f56b8: both fact questions fell back to v1). A fake core cannot reveal what the guided-decoding backend refuses, so the schema now uses only the constructs the PHRASE schema already proved live
# (object, boolean, string enum). "0" means no pick. Distinctness and range are checked in code.
_PICK_ENUM = [str(i) for i in range(0, MAX_CANDIDATES + 1)]
SELECT_SCHEMA = {
    "type": "object",
    "properties": {
        "covers": {"type": "boolean"},
        "first": {"type": "string", "enum": _PICK_ENUM},
        "second": {"type": "string", "enum": _PICK_ENUM},
    },
    "required": ["covers", "first", "second"],
    "additionalProperties": False,
}

SELECT_SYSTEM = (
    "Wewe ni mchaguzi wa ukweli kwa Chike, msaidizi wa kodi na kazi Tanzania. Utapewa swali na orodha ya UKWELI ULIOTHIBITISHWA uliopewa namba. HUANDIKI jibu. Unachagua tu namba.\n"
    "Kanuni:\n"
    "- Chagua ukweli (mmoja, au miwili kwa uchache) unaojibu swali LENYEWE moja kwa moja: covers = true na picks = namba zake.\n"
    "- Kama hakuna ukweli unaojibu swali hasa (vinahusu jambo jingine, au havitoshi): covers = false na picks = [].\n"
    "- Usichague ukweli kwa sababu tu una maneno yanayofanana na swali. Lazima ujibu kile kilichoulizwa (ada, kiwango, tarehe, adhabu, nani, lini)."
)

_KEY_ROW = re.compile(r"^[a-z0-9][a-z0-9 _\-/.()']{2,80}: ")
_THIBITISHA = re.compile(r"\bthibitisha\s+na\b", re.I)
_SENTENCE_SPLIT = re.compile(r"(?<=[.!])\s+")


def _raw_for_log(raw):
    """The raw guided-JSON output for a diagnostic, capped. PURE. Never the question or the facts."""
    return None if raw is None else str(raw)[:120]


def is_user_facing(fact):
    """False for an English "key: value" row (written for the model). PURE."""
    return not _KEY_ROW.match(fact or "")


def candidates(scored, min_score):
    """[(text, score)] -> (candidate fact texts above the floor, best score). Fails closed on a malformed value, like phrase.select_facts. PURE."""
    if not isinstance(scored, (list, tuple)) or not scored:
        return [], None
    pairs = []
    for it in scored:
        if not (isinstance(it, (list, tuple)) and len(it) == 2 and isinstance(it[0], str) and isinstance(it[1], (int, float)) and not isinstance(it[1], bool)):
            return [], None
        pairs.append((it[0], float(it[1])))
    best = max(s for _t, s in pairs)
    # a fact never fills two candidate slots (retrieval-only index entries, 2026-12-21); unchanged when no text repeats
    return [t for t, s in PH.distinct_by_text(sorted(pairs, key=lambda x: -x[1])) if s >= min_score][:MAX_CANDIDATES], best


def build_messages(question, cands):
    block = "\n".join(f"{i}. {f}" for i, f in enumerate(cands, 1))
    return [{"role": "system", "content": SELECT_SYSTEM},
            {"role": "user", "content": f"Swali: {question}\n\nUKWELI ULIOTHIBITISHWA:\n{block}\n\nToa JSON."}]


def trim(fact):
    """The fact's own words, trimmed: drop a leading question, drop any 'Thibitisha na ...' sentence. PURE. Never rewrites a word."""
    t = (fact or "").strip()
    if "?" in t:
        head, tail = t.split("?", 1)
        if tail.strip() and len(head) <= 240:
            t = tail.strip()
    kept = [s for s in _SENTENCE_SPLIT.split(t) if s.strip() and not _THIBITISHA.search(s)]
    return " ".join(kept).strip()


def _parse_picks(obj, n_cands):
    """-> list of DISTINCT 1-based picks (0, 1 or 2 of them) or None when the shape is bad. PURE. "0" is no pick; a second pick with no first, a non-digit or an out-of-range index is a bad shape.
    A REPEATED index is ONE pick, not a bad shape (2026-12-04, measured live): when the model has a single pick it often fills `second` with a copy of `first` (`{"first": "1", "second": "1"}`). Treating that as
    a bad shape made the covers gate return a fallback, and a fallback means v1's answer ships UNCHANGED: the gate failed OPEN on 18 of 62 fact turns."""
    if not isinstance(obj, dict):
        return None
    raw = []
    for k in ("first", "second"):
        v = obj.get(k)
        if not (isinstance(v, str) and v.isdigit()):
            return None
        raw.append(int(v))
    first, second = raw
    if any(i > n_cands for i in raw) or (first == 0 and second != 0):
        return None
    picks = []
    for i in raw:
        if i != 0 and i not in picks:
            picks.append(i)
    return picks


def run(core, answerer, question, user_texts, min_score=None, covers_only=False):
    """The whole step. -> {"kind": "picked" | "unsure" | "fallback" | "pass", "text", "model_calls", "facts", "diag"}. Never raises.
    covers_only (founder, 2026-12-03, decision 2): the COVERS GATE in front of the v1 fact path. Same candidates, same deterministic coverage, same model judgement; but a covering verdict returns kind "pass"
    (the caller lets v1 answer, with all its guards) and NO fact text is ever picked or sent from here. Only "unsure" produces a reply: the approved "Sina uhakika" line. `facts` is ALWAYS what retrieval served (R41)."""
    floor = DEFAULT_MIN_SCORE if min_score is None else float(min_score)
    diag = {"min_score": floor, "mode": "select"}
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
    cands, best = candidates(scored, floor)
    diag["best_score"] = None if best is None else round(best, 4)
    if best is None:
        return out("fallback", "", 0, "no_scores")
    evidence.extend([it[0] for it in scored][:PH.EVIDENCE_FACTS])
    unsure = PH.unsure_reply(PH.authority_for(question))
    if not cands:
        return out("unsure", unsure, 0, "below_floor")
    covered, why_not = locality.coverage(question, cands)
    if not covered:
        return out("unsure", unsure, 0, "uncovered:" + ",".join(why_not)[:120])
    raw = None
    try:
        raw = core.phrase_json(build_messages(question, cands), SELECT_SCHEMA, 40)
        obj = json.loads(raw)
    except Exception as e:                                           # noqa: BLE001
        return out("fallback", "", 1, "select_error:" + type(e).__name__, raw=_raw_for_log(raw))
    picks = _parse_picks(obj, len(cands))
    if picks is None or not isinstance(obj.get("covers"), bool):
        # founder 2026-12-03, decision 3: record WHY the shape was bad. The model's output is schema-constrained (a boolean and two digit strings), so it holds no participant text; the question and
        # the candidates are NOT logged here.
        return out("fallback", "", 1, "bad_shape", raw=_raw_for_log(raw), n_cands=len(cands))
    diag["covers"], diag["picks"] = obj["covers"], list(picks)
    if not obj["covers"] or not picks:
        return out("unsure", unsure, 1, "model_says_none")
    if covers_only:
        return out("pass", "", 1, "covered")
    chosen = [cands[i - 1] for i in picks]
    facing = [f for f in chosen if is_user_facing(f)]
    diag["english_pick"] = len(facing) < len(chosen)
    if not facing:
        return out("unsure", unsure, 1, "picked_english_row")
    body = " ".join(trim(f) for f in facing).strip()
    if not body or len(body) > MAX_BODY_CHARS:
        return out("unsure", unsure, 1, "unusable_text" if not body else "too_long")
    l_ok, l_reasons = locality.trace(body, question, cands, user_texts)
    if not l_ok:
        return out("unsure", unsure, 1, "locality:" + ",".join(l_reasons)[:80])
    return out("picked", PH.compose(body, PH.authority_for(question)), 1, "picked", picks=list(picks))
