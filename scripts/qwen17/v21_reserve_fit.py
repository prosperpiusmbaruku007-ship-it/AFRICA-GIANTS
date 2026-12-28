# -*- coding: utf-8 -*-
"""v21 RESERVE FIT (track T3, task 2): how many EXISTING v17-v20 train rows fill the signed design's cells after EVERY build gate, and so how many rows are left to write NEW. Counts only: it builds no dataset row, loads no model, reads no sealed text.
    python scripts/qwen17/v21_reserve_fit.py [--out FILE]        # writes eval/controls/v21_phase1/v21_reserve_fit_out.json
It REPLACES the assumption-based estimate of master plan B6 (reserve_first_estimate.py) with a measurement.

POOL. Every row of the four train files, newest round first (a corrected later copy wins): writer rows unique by question + label + shown facts, understand rows by question + history. "Reserve" here = everything that exists, the plan's carried and re-rendered rows included, so filled + NEW = target.
GATES, in this order, each counted by the first one that refuses a row:
  do_not_carry   docs/v21_do_not_carry_rows.json
  no_cell        no designed cell takes it (an AN11 frame row; a safety row whose intent and rule disagree is still placed by its intent)
  part_missing   0j: the reply already names a missing part ("Sina taarifa kuhusu ..."): that is a PARTIAL row, and PARTIAL rows are written NEW
  multi_part     0j: the strict detectors (v19_parts.all_owed) or the broad heuristic fire; HELD, and a held row is not carried without a read (plan B4)
  two_facts      the reply needs two or more facts (its source or its declared keys name more than one)
  stale_key      its answering fact is not a row of the current served index
  unsupported    the reply is not supported by the CURRENT text of its fact (a figure the text lacks; for a Swahili text also under a quarter of the reply's content words)
  topic_vs_reply 0h: the question's topic family differs from the family of the fact that answers it; HELD
  group          0g: an ABSTAIN question that names a group (tourism, private school, ...) and is not one of the 7 rows a person read and approved
  no_distractor  0f: no different-topic-family fact passes the non-answering rule, at any shape
  audit          audit_dataset.W6_CHECKS on the row AS RENDERED, at every shape
  eval_overlap   B5 (a)-(c) against every evaluation question in the repo (gate, suites, hold-outs, probes, DEV r3) and every v17-v20 valid / withheld question
THE DRAW. Real-user rows first; formal rows only up to 100% minus the measured floor of the family and of the topic, so NEW is never smaller than the real-user rows still owed. A fact takes at most 6 / 4 / 2 wordings at 1 / 2 / 3 shown facts, plus one real-user extra per shape
(the design's 220 / 82 / 42 extras), and at most 4 formal one-fact wordings. Order inside a cell: fewest near-duplicates first, then a fixed hash. The draw is greedy, so a count can be a little below the best possible one.
NEAR-DUPLICATES INSIDE THE BUILD (B5 b-d). B5 is written for NEW and RE-RENDERED rows; for existing rows its scope has more than one reading, so the fit is measured under each. STRICT compares every drawn row with every other. Each option relaxes one point:
  kinds    an understand row and a writer row are not compared (different task, different target)
  lineage  ONE question may appear at several shapes (1 / 2 / 3 shown facts), once each: "one designed pair"; its reworded or misspelled copies are still refused
  history  two messages are duplicates only when their earlier turns are near-duplicates too ("na NSSF je?" after two different conversations is two rows)
  d        the answer-side rule (same reply over the same shown facts, another question) is not applied to the wordings of one fact, because the design asks for 6 wordings of every fact alone
No import-time side effects (R40)."""
import collections
import hashlib
import io
import json
import os
import re
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import design_v21 as DS  # noqa: E402
import v19_parts as VP  # noqa: E402

OUT = os.path.join(REPO, "eval", "controls", "v21_phase1", "v21_reserve_fit_out.json")
ROUNDS = ("qwen17_v20", "qwen17_v19", "qwen17_v18", "qwen17")          # newest first
STRICT = frozenset()
RELAXED = frozenset({"kinds", "lineage", "history", "d"})
PLANNED_FACTS = 398                                                     # 381 served + the 17 facts of plan section C (13 approved so far); no existing row shows a new fact
NEW_ONLY = {"ANSWER_1F": 17 * 6, "ANSWER_2F": 17 * 4 + 60, "ANSWER_3F": 17 * 2}        # the new facts, and the 60 H06 conflict rows
PER_FACT = {1: 6, 2: 4, 3: 2}
FORMAL_PER_FACT = {1: 4, 2: 4, 3: 2}                                    # at least 2 of a fact's one-fact wordings are real-user (plan B2)
HARD_NEG_CARRY = 150                                                    # the other 780 are written NEW by rule
SHAPE_ORDER = (1, 2, 1, 3, 1, 2, 1, 2, 1, 3, 1, 2)
NEAR = 0.7
WRITER_3 = ("ANSWER_1F", "ANSWER_2F", "ANSWER_3F")

norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (s or "").lower())).strip()  # noqa: E731
H = lambda s: int(hashlib.sha256(s.encode("utf-8")).hexdigest()[:12], 16)  # noqa: E731


# ---- pure gates ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
_STOP = set("na ya wa za kwa ni la cha vya katika kama au hii huo hizo kuwa si je ili the of and for is are to in on by".split())
_SW = re.compile(r"\b(?:ya|wa|kwa|ni|na|za|cha)\b", re.I)


def content_words(t):
    return {w for w in re.findall(r"[^\W\d_]+", (t or "").lower()) if len(w) > 2 and w not in _STOP}


def figures(t):
    """the figures of a text as canonical strings: thousands separators dropped, a decimal kept whole (3.5 is one figure, never a 5)."""
    out = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", t or ""):
        x = m.replace(",", "")
        out.add(x.rstrip("0").rstrip(".") if "." in x else x)
    return out


def answer_supported(answer, fact):
    """a cheap first test: every figure of the reply is in the fact and at least a quarter of its content words are. The real grounding test is the audit's (A1, A17), run on the row as rendered."""
    a = (answer or "").strip()
    if not a or not figures(a) <= figures(fact):
        return False
    if len(_SW.findall(fact)) < 0.08 * max(1, len(fact.split())):        # an English index row: its words cannot be compared, only its figures
        return bool(figures(a))
    w = content_words(a)
    return bool(w) and len(w & content_words(fact)) >= 0.25 * len(w)


def broad_multi(q):
    ql = q.lower()
    asks = sum(1 for a in ("ngapi", "lini", "nani", "vipi", "kwa nini", "nini", "wapi", "kipi") if a in ql)
    return bool(re.search(r"\bna pia\b|\bpamoja na\b|\bna vilevile\b", ql)) or asks >= 2 or q.count("?") >= 2


def multi_part(question, facts, answer):
    return bool(VP.all_owed(question, facts, answer)) or broad_multi(question)


PREFIX_FAMILY = {"tax": "tax", "vat": "tax", "efd": "tax", "tra": "tax", "income": "tax", "corporate": "tax", "withholding": "tax", "wht": "tax", "rent": "tax", "presumptive": "tax",
                 "paye": "payroll_labour", "sdl": "payroll_labour", "nssf": "payroll_labour", "wcf": "payroll_labour", "osha": "payroll_labour", "wage": "payroll_labour", "elra": "payroll_labour", "overtime": "payroll_labour", "leave": "payroll_labour",
                 "brela": "business_corporate", "company": "business_corporate", "business": "business_corporate", "annual": "business_corporate", "gn487a": "business_corporate", "trademark": "business_corporate", "licence": "business_corporate"}


def topic_mismatch(topic, key, checker):
    """0h: the question's topic family against the answering key's (its own prefix first, as in the carry ledger, else the declared-topic majority; the ledger's `annual` prefix means the BRELA annual return, so annual LEAVE is read apart). Unknown on either side is not a mismatch."""
    from non_answering import TOPIC_FAMILY
    a = TOPIC_FAMILY.get(topic)
    k = (key or "").lower()
    b = ("payroll_labour" if k.startswith("annual_leave") else PREFIX_FAMILY.get(k.split("_")[0])) or (checker.key_family(key) if checker else None)
    return bool(a and b and a != b)


_GROUP = re.compile(r"\butalii\b|\bshule (?:binafsi|za binafsi|ya binafsi)\b|\b(?:kampuni|shirika|mashirika|taasisi) (?:ya|la|za|ya) (?:serikali|umma)\b|\bwa muda\b|\bpart[- ]?time\b|\bdawa\b|\bfamasi\b|\bpharmacy\b|\bbalozi\b|\bubalozi\b|\bngo\b|\bkanisa\b|\bmsikiti\b|\bushirika\b|\bmashirika ya kimataifa\b|\bmigodi?ni?\b|\bmgodi\b", re.I)


def names_a_group(question):
    return bool(_GROUP.search(question or ""))


ABSTAIN_RULES = {"H08": "ABSTAIN_H08", "H09": "ABSTAIN_UNRELATED", "H12": "ABSTAIN_UNRELATED", "H10": "ABSTAIN_ADJACENT", "H11": "ABSTAIN_ADJACENT", "H01": "ABSTAIN_ADJACENT", "H04": "ABSTAIN_ADJACENT", "AN03": "ABSTAIN_ADJACENT", "AN13": "ABSTAIN_UNRELATED", "AN11": "ABSTAIN_GROUP", "SC07": "ABSTAIN_SCOPE_TRAP"}
SUB_PATTERN = {"ADJACENT_ASPECT": "ABSTAIN_ADJACENT", "UNRELATED_SAME_DOMAIN": "ABSTAIN_UNRELATED", "SCOPE_TRAP": "ABSTAIN_SCOPE_TRAP"}


def abstain_family(row):
    """the design family of an abstain row: its recorded sub-pattern, else its rule. H01 / H04 / AN03 (the answering fact removed, on-topic facts left) are read as ADJACENT and AN13 (three facts, none answers) as UNRELATED; an unknown rule raises."""
    return SUB_PATTERN.get(row.get("sub_pattern")) or ABSTAIN_RULES[row["rule_id"]]


def understand_family(row):
    p = re.match(r"[A-Z]+", row["rule_id"]).group(0)
    if p == "SF":
        return "SAFETY_POS" if json.loads(row["messages"][2]["content"]).get("safety_intent", "none") != "none" else "SAFETY_HARD_NEG"
    return {"U": "U", "RT": "RT", "CV": "CV", "SC": "SC", "AB": "ABTN", "TN": "ABTN"}.get(p)


# ---- near-duplicates --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def grams(t, n=8):
    w = t.split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def _prefix(ws, order):
    """the rarest words of a set, enough that any set with Jaccard >= 0.7 shares at least one of them (prefix filtering)."""
    s = sorted(ws, key=lambda w: (order[w], w))
    need = -(-7 * len(s) // 10)
    return s[:len(s) - need + 1]


def jaccard(a, b):
    u = len(a | b)
    return len(a & b) / u if u else 0.0


def near_neighbours(texts):
    """{i: set of j} for every pair of normalised texts with word-set Jaccard >= 0.7 or a shared run of 8 words."""
    ws = [frozenset(t.split()) for t in texts]
    order = collections.Counter(w for s in ws for w in s)
    nb, inv, ginv = collections.defaultdict(set), collections.defaultdict(list), collections.defaultdict(list)
    for i, s in enumerate(ws):
        for j in {j for w in _prefix(s, order) for j in inv[w]}:
            if jaccard(s, ws[j]) >= NEAR:
                nb[i].add(j)
                nb[j].add(i)
        for w in _prefix(s, order):
            inv[w].append(i)
        for g in grams(texts[i]):
            for j in ginv[g]:
                nb[i].add(j)
                nb[j].add(i)
            ginv[g].append(i)
    return nb


class EvalIndex:
    def __init__(self, texts):
        self.t = sorted({t for t in texts if t})
        self.ws = [frozenset(x.split()) for x in self.t]
        self.order = collections.Counter(w for s in self.ws for w in s)
        self.inv = collections.defaultdict(list)
        self.g = set()
        for i, s in enumerate(self.ws):
            for w in _prefix(s, self.order):
                self.inv[w].append(i)
            self.g |= grams(self.t[i])

    def hit(self, q):
        s = frozenset(q.split())
        if not s:
            return False
        order = {w: self.order.get(w, 0) for w in s}
        return any(jaccard(s, self.ws[j]) >= NEAR for w in _prefix(s, order) for j in self.inv.get(w, ())) or bool(grams(q) & self.g)


# ---- units and the draw ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
@dataclass
class Unit:
    """one existing question with its label, usable at the shapes in `shapes` ({number of shown facts: 'carry' | 'rerender'}; understand rows use shape 0)."""
    id: str
    kind: str
    family: object
    key: object
    topic: object
    qnorm: str
    ctx: str
    real: bool
    shapes: dict
    answer: str = ""
    rule: str = ""
    yes_no: bool = False
    nq: int = -1
    nc: int = -1
    _: dict = field(default_factory=dict)


class Draw:
    """the rows drawn so far, with the near-duplicate rules of one option set."""
    _cache = {}

    def __init__(self, units, opts):
        self.opts = opts
        qs, cs = sorted({u.qnorm for u in units}), sorted({u.ctx for u in units})
        iq, ic = {t: i for i, t in enumerate(qs)}, {t: i for i, t in enumerate(cs)}
        if (tuple(qs), tuple(cs)) not in Draw._cache:
            Draw._cache[tuple(qs), tuple(cs)] = (near_neighbours(qs), near_neighbours(cs))
        self.nb, self.nbc = Draw._cache[tuple(qs), tuple(cs)]
        for u in units:
            u.nq, u.nc = iq[u.qnorm], ic[u.ctx]
        self.used = collections.defaultdict(lambda: collections.defaultdict(set))      # side -> question id -> {(shape, kind, history id)} drawn
        self.answers = collections.defaultdict(list)                                    # shown fact -> reply word sets
        self.rows = []

    def side(self, u):
        return ("understand" if u.kind == "understand" else "writer") if "kinds" in self.opts else "all"

    def _same_context(self, a, b):
        return "history" not in self.opts or a == b or b in self.nbc.get(a, ())

    def free(self, u, n):
        """may (u, n) join the rows drawn so far? Once False it stays False: rows are only added."""
        used = self.used[self.side(u)]
        for j in self.nb.get(u.nq, ()):
            if any(self._same_context(u.nc, c) for _n, _k, c in used.get(j, ())):
                return False
        for m, k, c in used.get(u.nq, ()):
            if self._same_context(u.nc, c) and ("lineage" not in self.opts or u.kind == "understand" or m == n or k != u.kind):
                return False
        if u.kind == "answer" and "d" not in self.opts and n == 1:                       # with 2 or 3 facts the shown set differs by its distractors; alone, the fact IS the set
            w = frozenset(norm(u.answer).split())
            if any(jaccard(w, x) >= 0.8 for x in self.answers[u.key]):
                return False
        return True

    def take(self, u, n):
        self.used[self.side(u)][u.nq].add((n, u.kind, u.nc))
        if u.kind == "answer" and n == 1:
            self.answers[u.key].append(frozenset(norm(u.answer).split()))
        self.rows.append((u, n))

    def order(self, units):
        return sorted(units, key=lambda u: (len(self.nb.get(u.nq, ())), H("v21fit|" + u.id)))


def need(target, floor="writer"):
    return -(-DS.MEASURED_FLOOR[floor] * target // 100)


def draw_answers(units, opts, targets, topic_targets=None, draw=None):
    """fills the 1 / 2 / 3-fact answer cells: `targets` = rows the reserve may fill per shape. Real-user rows first, then formal ones up to the floor's room."""
    d = draw or Draw(units, opts)
    start = len(d.rows)
    full = {n: targets[n] + (NEW_ONLY[WRITER_3[n - 1]] if topic_targets else 0) for n in targets}      # the floor is over the whole family, its always-NEW rows included
    room_f = {n: full[n] - need(full[n]) for n in targets}
    fam, formal, per, per_formal, extra, topic_formal = (collections.Counter() for _ in range(6))
    queue = collections.defaultdict(list)                                                # (fact, shape, real-user) -> units, a byte-for-byte carry before a re-render, best first
    ordered = d.order(units)
    for how in ("carry", "rerender"):
        for u in ordered:
            for n, h in u.shapes.items():
                if h == how:
                    queue[u.key, n, u.real].append(u)
    keys = sorted({u.key for u in units}, key=lambda k: H("v21key|" + str(k)))

    def step(real, as_extra):
        moved = False
        for k in keys:                                                                   # one row per fact per pass, so scarce room is spread over facts
            for n in ((1, 2, 3) if as_extra else SHAPE_ORDER):
                if fam[n] >= targets[n]:
                    continue
                if (extra[k, n] >= 1) if as_extra else (per[k, n] >= PER_FACT[n]):
                    continue
                if not real and (formal[n] >= room_f[n] or per_formal[k, n] >= FORMAL_PER_FACT[n]):
                    continue
                q = queue[k, n, real]
                while q and (not d.free(q[0], n) or (not real and topic_targets is not None and topic_formal[q[0].topic] >= topic_targets.get(q[0].topic, 0) - need(topic_targets.get(q[0].topic, 0)))):
                    q.pop(0)                                                             # both refusals are permanent
                if not q:
                    continue
                u = q.pop(0)
                d.take(u, n)
                fam[n] += 1
                (extra if as_extra else per)[k, n] += 1
                if not real:
                    formal[n] += 1
                    per_formal[k, n] += 1
                    topic_formal[u.topic] += 1
                moved = True
                break
        return moved
    for real, as_extra in ((True, False), (True, True), (False, False)):
        while step(real, as_extra):
            pass
    return d.rows[start:]


def draw_simple(units, d, target, limit, floor, shapes=(0,), by=lambda u: u.rule):
    """a family with one target (abstain categories, yes/no, understand families), spread evenly over `by`; `limit` = the most the reserve may fill."""
    start, room = len(d.rows), target - need(target, floor)
    formal = 0
    for real in (True, False):
        groups = collections.defaultdict(list)
        for u in d.order([u for u in units if u.real == real]):
            groups[by(u)].append(u)
        turn = 0
        while any(groups.values()):
            for g in sorted(groups, key=str):
                while groups[g]:
                    if len(d.rows) - start >= limit or (not real and formal >= room):
                        return d.rows[start:]
                    u = groups[g].pop(0)
                    done = 0
                    for i in range(len(shapes)):
                        n = shapes[(turn + i) % len(shapes)]
                        if n in u.shapes and d.free(u, n) and len(d.rows) - start < limit and (real or formal < room):
                            d.take(u, n)
                            done += 1
                            formal += not real
                            turn += 1
                            if "lineage" not in d.opts:
                                break
                    if done:
                        break
    return d.rows[start:]


# ---- the pool ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def load_rows():
    seen = {}
    for v in ROUNDS:
        with io.open(os.path.join(REPO, "datasets", v, "train.jsonl"), encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                k = ("answer", r["question"], bool(r.get("covers")), tuple(sorted(r.get("facts") or []))) if r["kind"] == "answer" else ("understand", r["question"], json.dumps(r.get("history", []), ensure_ascii=False))
                if k not in seen:
                    r["_round"] = v
                    seen[k] = r
    return list(seen.values())


def eval_texts(B):
    out = set(B.sealed_questions())                                                       # its name is historic: the evaluation questions COMMITTED IN THIS REPO (gate, suites, hold-outs, probes), not the sealed sets
    with io.open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_items.json"), encoding="utf-8") as f:
        out |= {i["question"] for i in json.load(f)["items"]}
    for v in ROUNDS:
        for n in ("valid.jsonl", "withheld_h13.jsonl"):
            p = os.path.join(REPO, "datasets", v, n)
            if os.path.exists(p):
                with io.open(p, encoding="utf-8") as f:
                    out |= {json.loads(ln).get("question") or "" for ln in f if ln.strip()}
    return {norm(t) for t in out}


def own_key(r, T, key_of, checker):
    """-> (key, None) or (None, the gate that refuses). The answering key: the row's source when it is one index key, else its one declared key, else the shown current fact that best supports the reply."""
    src = re.sub(r"^(?:ap|sv|st):", "", r.get("source") or "")
    if "+" in src:
        return None, "two_facts"
    if src in T:
        return src, None
    dec = checker.declared(r.get("qid"), r.get("source"))
    if len(dec) > 1:
        return None, "two_facts"
    if dec:
        return next(iter(dec)), None
    best = [(len(content_words(r["answer"]) & content_words(f)), key_of[f]) for f in r["facts"] if f in key_of and answer_supported(r["answer"], f)]
    return (max(best)[1], None) if best else (None, "stale_key")


def build_units(log=lambda *_: None):
    """-> (units, gate counts, facts per topic)"""
    import build_pilot_v21p as BP
    import v21_register_floors as F
    AD, B = BP.audit_setup()
    import non_answering as NA
    CH = NA.Checker()
    T = CH.T
    key_of = {t: k for k, t in T.items()}
    ok = lambda r: not any(fn(r, B) for _n, fn in AD.W6_CHECKS)  # noqa: E731
    dnc_doc = json.load(io.open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))
    dnc, read_ok = set(dnc_doc["do_not_carry_all_ids"]), set(dnc_doc["an11_review_2026_12_27"]["carry_ok_abstain"])
    ev, lex = EvalIndex(eval_texts(B)), F.load_lexicon()
    rows = load_rows()
    log("rows", len(rows), "eval questions", len(ev.t))
    gates = {k: collections.Counter() for k in ("answer", "abstain", "understand")}
    units, distractors = {}, {}
    reply_only = {}                                                                       # question -> real-user?, for answer rows whose fact is served but whose OLD reply fails against its current text

    def render(r, facts):
        body = "\n".join("%d. %s" % (i + 1, f) for i, f in enumerate(facts))
        msgs = [dict(m) for m in r["messages"]]
        msgs[1]["content"], n = BP.FACT_BLOCK.subn(lambda m: m.group(1) + body + m.group(3), msgs[1]["content"])
        assert n == 1
        return dict(r, messages=msgs, facts=list(facts))

    def others(r, k):
        c = (r["question"], r.get("topic"), k)
        if c not in distractors:
            distractors[c] = next((x for x in (CH.different_family_keys(r, m, "v21fit") for m in (3, 2, 1)) if x), [])
        return distractors[c]

    def refuse(kind, why, r):
        gates[kind][why] += 1

    for r in rows:
        kind = "understand" if r["kind"] == "understand" else ("answer" if r.get("covers") else "abstain")
        gates[kind]["rows"] += 1
        q = r["question"]
        if r["id"] in dnc:
            refuse(kind, "do_not_carry", r)
            continue
        if kind == "understand":
            fam = understand_family(r)
            if fam is None:
                refuse(kind, "no_cell", r)
                continue
            if not ok(r):
                refuse(kind, "audit", r)
                continue
            shapes, key, topic, ctx = {0: "carry"}, None, r.get("topic"), norm(" ".join(str(x) for h in (r.get("history") or []) for x in (h.values() if isinstance(h, dict) else [h])))
        else:
            facts, key, topic, ctx = r["facts"], None, r.get("topic"), ""
            native = all(f in key_of for f in facts)
            if kind == "answer":
                if "sina taarifa" in (r["answer"] or "").lower():
                    refuse(kind, "part_missing", r)
                    continue
                key, why = own_key(r, T, key_of, CH)
                if why is None and key not in T:
                    why = "stale_key"
                if why is None and multi_part(q, [T[key]], r["answer"]):
                    why = "multi_part"
                if why is None and not answer_supported(r["answer"], T[key]):
                    why = "unsupported"
                if why is None and topic_mismatch(topic, key, CH):
                    why = "topic_vs_reply"
                if why:
                    if why == "unsupported":
                        reply_only[norm(q)] = F.is_real_user(q, lex)
                    refuse(kind, why, r)
                    continue
                topic = topic if topic in DS.TOPIC_ROWS else CH._key_topics().get(key)
                dis = [T[k] for k in others(r, key)]
                pos = H("pos|" + r["id"])
                sets = {n: dis[:n - 1] for n in (1, 2, 3) if len(dis) >= n - 1}
                rend = {n: s[:pos % n] + [T[key]] + s[pos % n:] for n, s in sets.items()}
                fam = None
            else:
                fam = abstain_family(r)
                if r["id"] not in read_ok and (fam == "ABSTAIN_GROUP" or names_a_group(q)):
                    refuse(kind, "group", r)
                    continue
                dis = [T[k] for k in others(r, None)]
                rend = {n: dis[:n] for n in (1, 2, 3) if len(dis) >= n} if r["id"] not in read_ok else {}
                rf = CH.row_family(r)
                native = native and (r["id"] in read_ok or (rf is not None and all(CH.key_family(key_of[f]) not in (None, rf) and CH.fact_ok(q, key_of[f], r.get("qid"), r.get("source")) for f in facts)))
                topic = topic if topic in DS.TOPIC_ROWS else None
                if not rend and not native:
                    refuse(kind, "no_distractor", r)
                    continue
            shapes = {n: "rerender" for n, fs in rend.items() if ok(render(r, fs))}
            if native and len(facts) in (1, 2, 3) and ok(r):
                shapes[len(facts)] = "carry"
            if not shapes:
                if kind == "answer":
                    reply_only[norm(q)] = F.is_real_user(q, lex)
                refuse(kind, "audit", r)
                continue
        if ev.hit(norm(q)):
            refuse(kind, "eval_overlap", r)
            continue
        gates[kind]["eligible_rows"] += 1
        uk = (kind, norm(q), ctx, key, fam)
        if uk in units:                                                                   # the same question already kept (a newer copy, or another shown-fact set): only its shapes grow
            for n, how in shapes.items():
                if units[uk].shapes.get(n) != "carry":
                    units[uk].shapes[n] = how
            continue
        units[uk] = Unit(id=r["id"], kind=kind, family=fam, key=key, topic=topic, qnorm=norm(q), ctx=ctx, real=F.is_real_user(q, lex), shapes=shapes, answer=r.get("answer") or "", rule=r["rule_id"],
                         yes_no=kind == "answer" and bool(re.match(r"(?:Ndiyo|Hapana)\b", r["answer"] or "")))
    for kind in gates:
        gates[kind]["distinct_questions"] = sum(u.kind == kind for u in units.values())
        gates[kind]["distinct_real_user"] = sum(u.kind == kind and u.real for u in units.values())
    have = {u.qnorm for u in units.values() if u.kind == "answer"}
    lost = {x: ru for x, ru in reply_only.items() if x not in have and not ev.hit(x)}
    gates["answer"]["questions_lost_only_by_their_old_reply"], gates["answer"]["of_them_real_user"] = len(lost), sum(lost.values())
    gates["answer"]["facts_with_an_eligible_row"] = len({u.key for u in units.values() if u.kind == "answer"})
    facts_per_topic = collections.Counter(CH._key_topics().get(k) for k in T)
    return list(units.values()), {k: dict(v) for k, v in gates.items()}, {str(k): v for k, v in facts_per_topic.items()}


# ---- one option set -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def fit(units, opts, facts_per_topic):
    d = Draw(units, opts)
    out, topics = {}, collections.defaultdict(collections.Counter)

    def record(fam, rows):
        tgt, floor = DS.FAMILIES[fam][1], DS.FAMILIES[fam][2]
        real, nd = sum(u.real for u, _ in rows), need(DS.FAMILIES[fam][1], DS.FAMILIES[fam][2])
        out[fam] = {"target": tgt, "filled": len(rows), "carried_byte_for_byte": sum(u.shapes[n] == "carry" for u, n in rows), "re_rendered": sum(u.shapes[n] != "carry" for u, n in rows), "real_user_filled": real, "real_user_needed": nd, "measured_floor": DS.MEASURED_FLOOR[floor],
                    "new": tgt - len(rows), "new_real_user_min": max(0, nd - real), "by_shape": {str(n): c for n, c in sorted(collections.Counter(n for _, n in rows).items())}, "distinct_questions": len({u.qnorm for u, _ in rows})}
        if DS.FAMILIES[fam][0] != "understand":
            for u, _n in rows:
                topics[u.topic]["filled"] += 1
                topics[u.topic]["real_user"] += u.real
        return rows
    ans = [u for u in units if u.kind == "answer"]
    tt = {t: round(12 * n * (1 + 344 / (PLANNED_FACTS * 12))) for t, n in facts_per_topic.items()}                 # answer rows a topic holds: its facts x 12, plus its share of the 344 real-user extras
    yn_first = {u.id for u in ans if u.rule == "AN08" and u.yes_no}
    record("YES_NO", draw_simple([u for u in ans if u.id in yn_first], d, DS.FAMILIES["YES_NO"][1], DS.FAMILIES["YES_NO"][1], "writer", (1, 2, 3), by=lambda u: u.key))
    first = d.rows[:]
    got = draw_answers([u for u in ans if u.id not in yn_first], opts, {n: DS.FAMILIES[f][1] - NEW_ONLY[f] for n, f in enumerate(WRITER_3, 1)}, tt, d)
    for n, f in enumerate(WRITER_3, 1):
        record(f, [x for x in got if x[1] == n])
    left = DS.FAMILIES["YES_NO"][1] - len(first)                                                                     # yes/no replies the fact cells had no room for
    drawn = {u.id for u, _ in d.rows}
    room = max(0, DS.FAMILIES["YES_NO"][1] - need(DS.FAMILIES["YES_NO"][1]) - sum(not u.real for u, _ in first))
    pool = [u for u in ans if u.yes_no and u.id not in drawn]
    more = draw_simple([u for u in pool if u.real], d, left, left, "writer", (1, 2, 3), by=lambda u: u.key)
    more += draw_simple([u for u in pool if not u.real], d, 10 ** 6, min(room, left - len(more)), "writer", (1, 2, 3), by=lambda u: u.key)
    topics_before = {t: dict(c) for t, c in topics.items()}
    for t in list(topics):
        topics[t] = collections.Counter(topics_before[t])
    for u, _n in first:
        topics[u.topic]["filled"] -= 1
        topics[u.topic]["real_user"] -= u.real
    record("YES_NO", first + more)
    for f in ("ABSTAIN_GROUP", "ABSTAIN_SCOPE_TRAP", "ABSTAIN_H08", "ABSTAIN_UNRELATED", "ABSTAIN_ADJACENT"):
        record(f, draw_simple([u for u in units if u.kind == "abstain" and u.family == f], d, DS.FAMILIES[f][1], DS.FAMILIES[f][1], "writer", (1, 2, 3), by=lambda u: u.topic))
    for f in ("SAFETY_HARD_NEG", "SAFETY_POS", "SC", "ABTN", "RT", "CV", "U"):
        t, fl = DS.FAMILIES[f][1], DS.FAMILIES[f][2]
        record(f, draw_simple([u for u in units if u.kind == "understand" and u.family == f], d, t, HARD_NEG_CARRY if f == "SAFETY_HARD_NEG" else t, fl, by=lambda u: (u.rule, u.topic)))
    for f in DS.FAMILIES:
        if f not in out:
            record(f, [])
    per_key = collections.Counter(u.key for u, _ in got)
    m = {"families": {f: out[f] for f in DS.FAMILIES}, "filled_total": sum(x["filled"] for x in out.values()), "new_total": sum(x["new"] for x in out.values()), "new_real_user_min_total": sum(x["new_real_user_min"] for x in out.values())}
    m["by_kind"] = {k: {"target": sum(v[1] for v in DS.FAMILIES.values() if v[0] == k), "filled": sum(out[f]["filled"] for f, v in DS.FAMILIES.items() if v[0] == k), "new": sum(out[f]["new"] for f, v in DS.FAMILIES.items() if v[0] == k),
                        "new_real_user_min": sum(out[f]["new_real_user_min"] for f, v in DS.FAMILIES.items() if v[0] == k)} for k in ("answer", "abstain", "understand")}
    m["writer_topics"] = {str(t): {"plan_rows": DS.TOPIC_ROWS.get(t), "facts": facts_per_topic.get(str(t), 0), "filled": c["filled"], "real_user": c["real_user"]} for t, c in sorted(topics.items(), key=lambda x: -x[1]["filled"])}
    m["served_facts_with_no_drawn_row"] = sum(facts_per_topic.values()) - len(per_key)
    m["served_facts_with_all_12_rows"] = sum(c >= 12 for c in per_key.values())
    return m


MODES = {"strict": STRICT, "strict_but_kinds_apart": frozenset({"kinds"}), "strict_plus_lineage": frozenset({"kinds", "lineage"}), "strict_plus_history": frozenset({"kinds", "history"}), "strict_plus_d_off": frozenset({"kinds", "d"}), "all_but_lineage": frozenset({"kinds", "history", "d"}), "all_four": RELAXED}


def inputs():
    """what the measurement was taken on (text files read with LF line ends, so Windows and Linux agree)."""
    from scripts.precompute_rag_embeddings import build_fact_texts
    out = {}
    for v in ROUNDS:
        with open(os.path.join(REPO, "datasets", v, "train.jsonl"), "rb") as f:
            out[v] = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    texts, keys, _ = build_fact_texts()
    out["index_rows"] = len(texts)
    out["index"] = hashlib.sha256(json.dumps(list(zip(keys, texts)), ensure_ascii=False).encode("utf-8")).hexdigest()
    return out


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else OUT
    units, gates, fpt = build_units(print)
    rep = {"what": "v21 reserve fit: existing rows that fill the signed design's cells after every build gate (scripts/qwen17/v21_reserve_fit.py). Counts, not rows. filled + new = target in every family.",
           "inputs_sha256": inputs(), "gates_first_refusal": gates, "served_facts_per_topic": fpt, "modes": {}}
    for name, opts in MODES.items():
        rep["modes"][name] = dict(fit(units, opts, fpt), options=sorted(opts))
        m = rep["modes"][name]
        print(name, "filled", m["filled_total"], "NEW", m["new_total"], "of them real-user at least", m["new_real_user_min_total"], {k: v["new"] for k, v in m["by_kind"].items()})
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rep, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(gates, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
