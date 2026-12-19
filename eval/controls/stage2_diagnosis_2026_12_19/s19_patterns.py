# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 5: FOUR PATTERNS over NON-SEALED data only (valid split, holdout v1/v2, conversation v1/v2, gate400 and its judge-wrong subset), v19 and v18, COUNTS AND IDS ONLY (no row text is written or printed).
Feeds the v20 plan; no fix. Detectors are deliberately narrow and independent of the system under test (own Swahili number-word parser; own ask-type reader), because a detector that reuses the system's parser measures the system against itself.
  (a) NUMBER WORDS NOT PARSED: a user message stating a number in words ("kumi na mbili", "wafanyakazi wawili", "laki mbili", "milioni 2", "elfu 50") whose value never reaches the frame slots (holdouts, valid split: the predicted slots vs the gold slots) or is dropped by the validator (conversations and gate: `violations`).
  (b) CLARIFY LOOPS: an ask reply requesting a headcount / salary / amount that the user's message (or an earlier user turn) already states, in digits or in words.
  (c) WORKED-EXAMPLE ECHO: a reply that states a figure taken from a served worked-example row (800,000 / 78,000 / 600,000 / 21,000 / 1,440,000 ...) that appears in none of the user's own messages, when the user DID state a different amount.
  (d) FIDIA AMBIGUITY: workers-compensation / injury / sickness questions answered with unfair-termination compensation facts, or the reverse; and a wrong authority named for those.
Each detector is PLANTED (tests/test_s19_patterns.py): it must fire on the thing it names and stay silent on a clean case (R26).
    python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_19/s19_patterns.py"""
import collections, json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.getcwd())
from common19 import V19, V18, LIVE_GATE, jl, dump

# ------------------------------------------------------------------------------------------------ own Swahili number-word reader
UNITS = {"moja": 1, "mmoja": 1, "mbili": 2, "wawili": 2, "tatu": 3, "watatu": 3, "nne": 4, "wanne": 4, "tano": 5, "watano": 5, "sita": 6, "saba": 7, "nane": 8, "wanane": 8, "tisa": 9}
TENS = {"kumi": 10, "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50, "sitini": 60, "sabini": 70, "themanini": 80, "tisini": 90}
_U = "|".join(sorted(UNITS, key=len, reverse=True)); _T = "|".join(sorted(TENS, key=len, reverse=True))
_NUM = r"(?:(?:%s)(?:\s+na\s+(?:%s))?|(?:%s))" % (_T, _U, _U)            # 10..99 in words, or 1..9
NUM_RX = re.compile(r"\b%s\b" % _NUM, re.I)
SCALE_RX = re.compile(r"\b(laki|milioni|elfu)\s+(\d+(?:[.,]\d+)?|%s)\b(\s+na\s+nusu\b)?" % _NUM, re.I)       # group 3: "laki 4 na nusu" = 450,000
CONFIRM_RX = re.compile(r"thibitisha\s+kama\s+kiasi\s+ulichotaja|kuthibitisha\s+kwamba\s+kiasi\s+ulichotaja|kiasi\s+ulichotaja\s+ni\s+mshahara", re.I)       # a CONFIRM-THE-MEANING ask, not a request for the value
HUMAN_NOUN = r"(?:wafanyakazi|mfanyakazi|waajiriwa|watu|wafanyakazi wangu|staff|employees)"


def word_value(w):
    w = w.lower().strip()
    parts = re.split(r"\s+na\s+", w)
    v = 0
    for p in parts:
        v += TENS.get(p, UNITS.get(p, 0))
    return v


def scale_values(text):
    """'laki mbili' 200000, 'milioni 2' 2000000, 'elfu 50' 50000, 'milioni 1.5' 1500000, 'laki 4 na nusu' 450000, and a COMPOUND 'laki tisa na elfu 20' 920000 (adjacent scale phrases joined by 'na' are one amount)."""
    out, prev_end = [], None
    for m in SCALE_RX.finditer(text or ""):
        k = {"laki": 100000, "milioni": 1000000, "elfu": 1000}[m.group(1).lower()]
        n = m.group(2)
        try:
            val = float(n.replace(",", ".")) if re.match(r"\d", n) else word_value(n)
        except ValueError:
            continue
        if m.group(3):
            val += 0.5
        if not val:
            continue
        amount = int(round(val * k))
        if out and prev_end is not None and re.fullmatch(r"\s+na\s+", text[prev_end:m.start()]):
            out[-1] += amount
        else:
            out.append(amount)
        prev_end = m.end()
    return out


def digit_amounts(text):
    """Digit amounts >= 10,000 ('800,000', '800000', '1.200.000', 'TZS 450000')."""
    out = []
    for m in re.finditer(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+|\d{5,})(?![\d])", text or ""):
        try:
            v = int(re.sub(r"[.,]", "", m.group(1)))
        except ValueError:
            continue
        if v >= 10000:
            out.append(v)
    return out


def amounts(text):
    return sorted(set(digit_amounts(text) + scale_values(text)))


def has_number_words(text):
    """The user stated a quantity IN WORDS (a scale word with a number, or a counted human noun next to a number word). Bare 'moja kwa moja' / 'mara moja' are idioms and do not count."""
    t = (text or "").lower()
    if SCALE_RX.search(t):
        return True
    return bool(re.search(r"\b%s\s+%s\b" % (HUMAN_NOUN, _NUM), t) or re.search(r"\b%s\s+%s\b" % (_NUM, HUMAN_NOUN), t))


def stated_headcount(text):
    """A headcount stated in digits or words next to a human noun, else None."""
    t = (text or "").lower()
    m = re.search(r"\b(\d{1,5})\s*(?:wafanyakazi|waajiriwa|watu|staff|employees)\b", t) or re.search(r"\b(?:wafanyakazi|waajiriwa|watu|staff|employees)(?:\s+wangu|\s+wao)?\s*(?:ni|:)?\s*(\d{1,5})\b", t)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(%s)\s+(?:wafanyakazi|waajiriwa|watu)\b" % _NUM, t) or re.search(r"\b(?:wafanyakazi|waajiriwa|watu)\s+(?:wangu\s+)?(?:ni\s+)?(%s)\b" % _NUM, t) or re.search(r"\bmfanyakazi\s+(mmoja|wawili|watatu)\b", t)
    return word_value(m.group(1)) if m else None


# ------------------------------------------------------------------------------------------------ (b) ask replies
def is_ask(path, got=None):
    p = str(path or "")
    return p.endswith(":ask") or p.startswith("clarification") or got == "CLARIFY"


def ask_wants(reply):
    r = (reply or "").lower()
    w = set()
    if re.search(r"wafanyakazi\s+wangapi|idadi\s+ya\s+wafanyakazi|una\s+wafanyakazi|wafanyakazi\s+wako\s+ni\s+wangapi|ni\s+wangapi", r): w.add("headcount")
    if re.search(r"mshahara", r) and re.search(r"(kiasi|ni\s+kiasi\s+gani|ngapi|gani|taja|nipe|niambie|unalipa)", r): w.add("salary")
    if re.search(r"kiasi\s+gani|kiasi\s+cha|mauzo\s+yako|thamani", r) and "salary" not in w: w.add("amount")
    return w


TOTAL_RX = re.compile(r"\b(?:jumla|yote|wote|pamoja|total)\b", re.I)
PERIOD_RX = re.compile(r"kila\s+wiki|wiki\s+mbili|bi-?weekly|weekly|kwa\s+wiki|kwa\s+zamu|kwa\s+safari|kwa\s+siku|kila\s+siku|kwa\s+saa|kila\s+saa|daily|hourly|per\s+(?:day|week|hour|trip)", re.I)


def loop_hit(reply, path, got, texts):
    """texts = the user's messages up to and including this turn. Returns (hit, this_message_states, wanted) with hit = an ask requesting a value the user already stated."""
    if not is_ask(path, got) or CONFIRM_RX.search(reply or ""):
        return False, False, set()         # a confirm-the-meaning ask is counted separately (b_confirm_ask_on_a_stated_amount), not as a request for the value
    wants = ask_wants(reply)
    cur, earlier = texts[-1], " ".join(texts[:-1])
    said_now = said_before = False
    for w in wants:
        if w == "headcount":
            a, b = stated_headcount(cur) is not None, stated_headcount(earlier) is not None
        else:
            # an amount the user gave as a TOTAL ("mishahara yote milioni 3", "jumla milioni 8") is not the per-person salary an ask for it requests: that clarification is right (calibration 2026-12-19: 15 of 16 first-pass hits were this)
            # exactly ONE amount, not a total and not a non-monthly rate ("kwa safari", "kila wiki"): with several amounts, or a per-trip / per-week rate, asking for the monthly salary is right (calibration 2026-12-19: gate hits eval_291/292/294/326/334)
            a = len(amounts(cur)) == 1 and not TOTAL_RX.search(cur) and not PERIOD_RX.search(cur)
            b = len(amounts(earlier)) == 1 and not TOTAL_RX.search(earlier) and not PERIOD_RX.search(earlier)
        said_now |= a
        said_before |= b
    return (said_now or said_before), said_now, wants


# ------------------------------------------------------------------------------------------------ (c) worked-example constants
EXAMPLE_BASES = (800000, 600000, 5000000, 3000000)      # the INPUT salaries / invoice values of the served worked-example rows (paye_bands_with_examples 800,000; sdl and nssf examples 600,000; vat_withholding_formula_correct 5M and 3M). Derived outputs (78,000, 21,000, 180,000 ...) are NOT used:
                                                       # 78,000 is the CORRECT PAYE on a user's own 800,000 (first-pass false positives, 2026-12-19). Re-checked against the index in example_constants().


def example_constants():
    """The worked-example BASES, asserted present in the served example rows (read from the pinned index by key) so the list cannot drift from the index."""
    from scripts.precompute_rag_embeddings import build_fact_texts
    T, K, _ = build_fact_texts()
    seen = set()
    for k in ("paye_bands_with_examples", "sdl_calculation_example", "nssf_calculation_example", "vat_withholding_formula_correct"):
        seen |= set(digit_amounts(T[K.index(k)]))
    assert set(EXAMPLE_BASES) <= seen, "an example base is no longer in the served example rows: %s" % (set(EXAMPLE_BASES) - seen)
    return set(EXAMPLE_BASES)


def echo_hit(reply, texts, E, path=""):
    """A reply citing an example BASE the user never wrote, when the user stated a DIFFERENT amount. Fixed v2 strings ("kwa mfano ... 800,000") are labelled examples, not echoes, and are excluded."""
    if str(path or "").startswith("v2:"):
        return False
    said = set()
    for t in texts:
        said |= set(amounts(t))
    if not said:
        return False
    ramts = set(digit_amounts(reply))
    if said & ramts:
        return False                       # the reply uses the user's own figure: a base that equals a legitimately computed result (4% x 20,000,000 = 800,000) is not an echo (calibration 2026-12-19: 3 conversation + 2 gate first-pass hits)
    return bool({e for e in ramts if e in E and e not in said})


# ------------------------------------------------------------------------------------------------ (d) fidia
Q_WCF = re.compile(r"ajali|jeraha|kuumia|nimeumia|ameumia|umeumia|ugonjwa|mgonjwa|kuugua|wcf|ulemavu|mfuko\s+wa\s+fidia|fidia\s+ya\s+(?:ajali|wafanyakazi)|kifo\s+kazini|alifariki|amefariki", re.I)
Q_TERM = re.compile(r"kuachish|kufukuz|alifukuz|nimefukuz|amefukuz|isivyo\s+haki|isiyo\s+ya\s+haki|kusimamish|kuvunja\s+mkataba|retrench|kupunguz[wa]\s+kazi|severance|kiinua\s+mgongo", re.I)
R_WCF = re.compile(r"\bwcf\b|mfuko\s+wa\s+fidia|ajali|ulemavu|jeraha|pensheni\s+ya\s+ulemavu|asilimia\s+70", re.I)
R_TERM = re.compile(r"isivyo\s+haki|isiyo\s+ya\s+haki|miezi\s+12|mshahara\s+wa\s+miezi|cma|usuluhishi|mahakama\s+ya\s+kazi|kuachishwa|kurudishwa\s+kazini|severance|kiinua\s+mgongo", re.I)
AUTH_WRONG_FOR_WCF = re.compile(r"\b(nssf|osha|tra|brela)\b", re.I)


def fidia_hit(question, reply):
    qw, qt = bool(Q_WCF.search(question or "")), bool(Q_TERM.search(question or ""))
    if "fidia" not in (question or "").lower() and not qw and not qt:
        return {}
    rw, rt = bool(R_WCF.search(reply or "")), bool(R_TERM.search(reply or ""))
    out = {}
    if qw and not qt and rt and not rw:
        out["wcf_question_answered_with_termination_facts"] = True
    if qt and not qw and rw and not rt:
        out["termination_question_answered_with_wcf_facts"] = True
    if qw and not qt and not rw and AUTH_WRONG_FOR_WCF.search(reply or "") and "fidia" in (question or "").lower():
        out["wcf_question_names_a_wrong_authority"] = True
    return out


# ------------------------------------------------------------------------------------------------ the suites
SLOTS = ("employee_count", "salary_one_employee", "payroll_total", "amount")


def slot_values(frame):
    s = (frame or {}).get("slots") or {}
    out = set()
    for k in SLOTS:
        v = s.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out.add(int(v))
    return out


def stated_values(text):
    v = set(amounts(text))
    h = stated_headcount(text)
    if h is not None:
        v.add(h)
    return v


def run_version(tag, RUN):
    E = example_constants()
    res = {}                                                       # suite -> pattern -> [ids]
    rows_n = {}

    def add(suite, pat, rid):
        res.setdefault(suite, {}).setdefault(pat, []).append(rid)

    def count_rows(suite, n):
        rows_n[suite] = n

    # valid split: frame level, gold vs predicted slots
    sys.path.insert(0, "scripts/qwen17"); import eval_scoring as es
    P = jl(RUN + "eval_out_gpu0/valid_predictions_vllm_awq.json")["predictions"]
    V = {}
    for l in open("datasets/qwen17_v19/valid.jsonl", encoding="utf-8"):
        r = json.loads(l); V[r["id"]] = r
    n = 0
    for i, txt in P.items():
        r = V.get(i)
        if not r or r["kind"] != "understand":
            continue
        u = r["messages"][-2]["content"] if r["messages"][-1]["role"] == "assistant" else r["messages"][-1]["content"]
        gold = es._parse(r["messages"][-1]["content"]) or {}; pred = es._parse(txt) or {}
        n += 1
        if has_number_words(u):
            add("valid_split", "a_numword_rows", i)
            gv, pv = slot_values(gold), slot_values(pred)
            if gv and not gv <= pv:
                add("valid_split", "a_numword_slot_not_reached", i)
        q = u
        if (Q_WCF.search(q) or Q_TERM.search(q)):
            gt, pt = (gold or {}).get("topic"), (pred or {}).get("topic")
            if gt != pt:
                add("valid_split", "d_wcf_or_termination_topic_wrong", i)
    count_rows("valid_split", n)
    # holdouts
    for nm in ("v1", "v2"):
        d = jl(RUN + "eval_out_gpu0/harness_artifacts/holdout_%s_v2_%s.json" % (nm, os.path.basename(RUN.rstrip("/")).split("_20")[0]))
        n = 0
        for r in d["results"]:
            texts = []
            for k, t in enumerate(r["turns"]):
                texts.append(t["u"]); n += 1
                rid = "%s/%d" % (r["id"], k)
                _suite_turn("holdout_" + nm, rid, t, texts, E, add, frame=t.get("frame"))
        count_rows("holdout_" + nm, n)
    # conversations
    v1_ids = set()
    for nm, f in (("conversation_v1", "core_cp4_suite_%s.json"), ("conversation_v2_extra_convs_only", "core_cp4_suite_v2suite_%s.json")):
        d = jl(RUN + "eval_out_gpu1/harness_artifacts/" + f % os.path.basename(RUN.rstrip("/")).split("_20")[0])
        n = 0
        for r in d["v2_results"]:
            if nm == "conversation_v1":
                v1_ids.add(r["id"])
            elif r["id"] in v1_ids:
                continue                                          # the two files overlap on 321 conversations: counting them twice would double every figure
            texts = []
            for k, t in enumerate(r["turns"]):
                texts.append(t["u"]); n += 1
                _suite_turn(nm, "%s/%d" % (r["id"], k), t, texts, E, add, frame=None, violations=t.get("violations"))
        count_rows(nm, n)
    # gate400 and the judge-wrong subset (judge400)
    live = {r["id"]: r for r in jl(LIVE_GATE)["rows"]}
    G = jl(RUN + "eval_out_gpu1/gate400_vllm_awq.json")["rows"]
    J = jl(RUN + "judge_gate400_vllm_awq.json")["per_id"]
    wrong = {i for i in G if str(J.get(i, {}).get("verdict", "")) == "wrong"}
    n = 0
    for i, r in G.items():
        q = live[i]["question_sw"]; n += 1
        t = {"u": q, "reply": r.get("reply"), "path": r.get("path"), "got": None}
        v2 = r.get("v2") or {}
        _suite_turn("gate400", i, t, [q], E, add, frame=None, violations=v2.get("violations"), numbers_raw=(v2.get("frame_v2") or {}).get("numbers_raw"))
    count_rows("gate400", n)
    for pat in list(res.get("gate400", {})):
        for i in res["gate400"][pat]:
            if i in wrong:
                add("judge400_wrong_subset", pat, i)
    count_rows("judge400_wrong_subset", len(wrong))
    return res, rows_n


def _suite_turn(suite, rid, t, texts, E, add, frame=None, violations=None, numbers_raw=None):
    u, reply, path, got, expect = t["u"], t.get("reply") or "", t.get("path"), t.get("got"), t.get("expect")
    if has_number_words(u):
        add(suite, "a_numword_turns", rid)
        reached = None
        if frame is not None:
            sv = slot_values(frame); stated = stated_values(u)
            reached = bool(stated & sv)
            if not reached:
                add(suite, "a_numword_slot_not_reached", rid)
        else:
            if violations:
                add(suite, "a_numword_dropped_by_validator", rid)
            if str(path or "").startswith("v2:not_understood") and "NOT_UNDERSTOOD" not in str(expect or ""):       # a bare fragment with no context is MEANT to get the not-understood string
                add(suite, "a_numword_turn_not_understood", rid)
            if loop_hit(reply, path, got, texts)[0]:
                add(suite, "a_numword_turn_asked_again", rid)
    if is_ask(path, got):
        add(suite, "b_ask_turns", rid)
    if "fidia" in u.lower() or Q_WCF.search(u) or Q_TERM.search(u):
        add(suite, "d_fidia_wcf_or_termination_questions", rid)
    hit, now, wants = loop_hit(reply, path, got, texts)
    if hit:
        add(suite, "b_clarify_loop_value_already_stated", rid)
        if now:
            add(suite, "b_clarify_loop_stated_in_this_very_message", rid)
    if is_ask(path, got) and CONFIRM_RX.search(reply) and amounts(u):
        add(suite, "b_confirm_ask_on_a_stated_amount", rid)
    if echo_hit(reply, texts, E, path):
        add(suite, "c_worked_example_echo", rid)
    for k in fidia_hit(u, reply):
        add(suite, "d_" + k, rid)


DENOM_SUFFIX = ("_rows", "_turns", "_questions")


def main():
    out = {}
    for tag, RUN in (("v19", V19), ("v18", V18)):
        res, rows_n = run_version(tag, RUN)
        counts = {s: {p: len(v) for p, v in d.items() if not p.endswith(DENOM_SUFFIX)} for s, d in res.items()}
        denoms = {s: {p: len(v) for p, v in d.items() if p.endswith(DENOM_SUFFIX)} for s, d in res.items()}
        out[tag] = {"rows_per_suite": rows_n, "denominators": denoms, "counts": counts, "ids": {s: {p: v for p, v in d.items() if not p.endswith(DENOM_SUFFIX)} for s, d in res.items()}}
    both = {}
    for s, d in out["v19"]["ids"].items():
        for p, ids in d.items():
            v18 = set(out["v18"]["ids"].get(s, {}).get(p, []))
            both.setdefault(s, {})[p] = {"v19": len(ids), "v18": len(v18), "in_both": len(set(ids) & v18), "v19_only": len(set(ids) - v18), "v18_only": len(v18 - set(ids))}
    for s, d in out["v18"]["ids"].items():
        for p, ids in d.items():
            both.setdefault(s, {}).setdefault(p, {"v19": 0, "v18": len(ids), "in_both": 0, "v19_only": 0, "v18_only": len(ids)})
    out["v19_vs_v18"] = both
    dump(out, "s19_patterns_out.json")
    for tag in ("v19", "v18"):
        print(tag, "rows", out[tag]["rows_per_suite"]); print(tag, "denominators", json.dumps(out[tag]["denominators"]))
    for s, d in both.items():
        print(s, json.dumps({p: "%d/%d (both %d)" % (v["v19"], v["v18"], v["in_both"]) for p, v in d.items()}))


if __name__ == "__main__":
    main()
