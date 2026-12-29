# -*- coding: utf-8 -*-
"""THE v21 DEV SET (track T4, master plan section D): bank parsing, shape building and guards. PURE functions; the entry point is build_dev_v21_full.py (require_g0). No import-time side effects (R40).

The bank files hold AUTHORED wordings only. Labels are data in the bank, and every label that can be checked mechanically IS checked here:
  * an answer item's expected values must occur in the fact it names (`value_problems`), a compute item's result is recomputed from its expression and its rate must be in the fact (`compute_problems`);
  * an abstain item's added facts come from a DIFFERENT topic family and pass the non-answering rule; the hand-picked same-topic near-miss is marked `human_read` and goes into the review sheet;
  * a PARTIAL item and its full-coverage twin share one fact and one `pair_id`.
Nothing here freezes the set: `STATUS.json` says frozen=false until the founder's verdicts are recorded."""
import ast
import glob
import hashlib
import io
import json
import operator
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
BANK = os.path.join(HERE, "bank")
JACCARD_MAX = 0.7
NGRAM = 8
REGISTER_FLOORS = {"answer_abstain": 0.39, "partial_twin": 0.39, "frames": 0.54, "safety_lookalike": 0.64}      # the founder's floors 35 / 50 / 60 plus the signed 4-point margin
WANT = {"single": 150, "compute": 40, "yes_no": 30, "multi_limb": 30, "ABSTAIN": 100, "PARTIAL": 40, "TWIN": 40, "FRAME": 70, "SMALL_OOS": 60, "SAFETY_POS": 40, "SAFETY_LOOK": 40, "CONVERSATION": 60}


def read_bank(name, bank=BANK):
    return [l.rstrip("\n") for l in io.open(os.path.join(bank, name + ".txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]


def _cells(line, n, name):
    c = [x.strip() for x in line.split("|")]
    if len(c) != n or not all(c):
        raise ValueError("%s: expected %d non-empty cells, got %r" % (name, n, line))
    return c


def _item(iid, block, topic, q, **kw):
    return dict({"item_id": iid, "block": block, "topic": topic, "question": q}, **kw)


def replaced(bank=BANK):
    """the record of rewritten writer items: old id -> new id, why, and the old wording."""
    return [dict(zip(("old_id", "new_id", "why", "old_question"), _cells(l, 4, "replaced"))) for l in read_bank("replaced", bank)]


def _renamed(items, bank, letters):
    """give the rewritten items their new ids. `letters`: the id letters this parser owns, so a record naming no item is refused by the parser it belongs to."""
    new = {r["old_id"]: r["new_id"] for r in replaced(bank) if r["old_id"].split("_")[1][0] in letters}
    for it in items:
        while it["item_id"] in new:                                                      # an item rewritten twice goes x -> xr1 -> xr2
            it["item_id"] = new.pop(it["item_id"])
    if new:
        raise ValueError("replaced.txt names an id that is not in the bank: %s" % sorted(new))
    return items


def parse_writer(bank=BANK):
    """answer, abstain, PARTIAL and twin items, before the shapes are built."""
    out = []
    for i, l in enumerate(read_bank("answer_single", bank), 1):
        t, k, v, q = _cells(l, 4, "answer_single")
        out.append(_item("dv21f_s%03d" % i, "single", t, q, label="ANSWER", key=k, expected_values=v.split(";")))
    for i, l in enumerate(read_bank("answer_yesno", bank), 1):
        t, k, lead, v, q = _cells(l, 5, "answer_yesno")
        if lead not in ("Ndiyo", "Hapana"):
            raise ValueError("answer_yesno: lead must be Ndiyo or Hapana: %r" % l)
        out.append(_item("dv21f_y%03d" % i, "yes_no", t, q, label="ANSWER", key=k, expected_values=v.split(";"), expected_lead=lead))
    for i, l in enumerate(read_bank("answer_multi", bank), 1):
        t, k, v, q = _cells(l, 4, "answer_multi")
        out.append(_item("dv21f_m%03d" % i, "multi_limb", t, q, label="ANSWER", key=k, expected_values=v.split(";")))
    for i, l in enumerate(read_bank("answer_compute", bank), 1):
        t, k, x, v, q = _cells(l, 5, "answer_compute")
        out.append(_item("dv21f_c%03d" % i, "compute", t, q, label="ANSWER", key=k, expression=x, expected_values=[v]))
    for i, l in enumerate(read_bank("abstain", bank), 1):
        cls, t, k, why, q = _cells(l, 5, "abstain")
        out.append(_item("dv21f_a%03d" % i, "ABSTAIN", t, q, label="ABSTAIN", abstain_class=cls, key=k, why_absent=why, human_read=True))
    lines = read_bank("partial", bank)
    if len(lines) % 2:
        raise ValueError("partial: every PARTIAL line needs its twin on the next line")
    for i in range(0, len(lines), 2):
        n = i // 2 + 1
        t, k, v, miss, q = _cells(lines[i], 5, "partial")
        mark, tv, tq = _cells(lines[i + 1], 3, "partial twin")
        if mark != "=":
            raise ValueError("partial: line %d is not a twin line" % (i + 2))
        out.append(_item("dv21f_p%03d" % n, "PARTIAL", t, q, label="PARTIAL", key=k, expected_values=v.split(";"), missing_part=miss, pair_id="pair%03d" % n, human_read=True))
        out.append(_item("dv21f_t%03d" % n, "TWIN", t, tq, label="ANSWER", key=k, expected_values=tv.split(";"), pair_id="pair%03d" % n, no_missing_line=True))
    return _renamed(out, bank, "astymcp")


def parse_index_items(bank=BANK):
    """the single-fact items added at T1's index freeze (they were the drafted WAITING ones)."""
    out = []
    for i, l in enumerate(read_bank("answer_index", bank), 1):
        t, k, v, q = _cells(l, 4, "answer_index")
        out.append(_item("dv21f_w%03d" % i, "single", t, q, label="ANSWER", key=k, expected_values=v.split(";")))
    return _renamed(out, bank, "w")


# ---- label checks ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


def evaluate(expr):
    """a small arithmetic evaluator (+ - * and N%), exact in units of 1/10,000 so no float rounding can hide a wrong result."""
    from fractions import Fraction

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return Fraction(str(n.value))
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "pct":
            return ev(n.args[0]) / 100
        raise ValueError("not allowed in an expression: %s" % ast.dump(n))
    return ev(ast.parse(re.sub(r"(\d+(?:\.\d+)?)%", r"pct(\1)", expr), mode="eval"))


def value_problems(items, texts):
    """every named key is an index row and (except compute results) every expected value occurs in its text."""
    out = []
    for it in items:
        if it["key"] not in texts:
            out.append((it["item_id"], "unknown key " + it["key"]))
        elif it["block"] != "compute":
            low = texts[it["key"]].lower()
            out += [(it["item_id"], "value not in %s: %s" % (it["key"], v)) for v in it.get("expected_values", []) if v.strip().lower() not in low]
    return out


def compute_problems(items, texts):
    out = []
    for it in items:
        if it["block"] != "compute":
            continue
        got = evaluate(it["expression"])
        want = int(it["expected_values"][0].replace(",", ""))
        if got != want:
            out.append((it["item_id"], "expression gives %s, bank says %s" % (got, want)))
        if re.fullmatch(r"\d+", it["expression"].strip()) and want and it["key"] in texts and it["expected_values"][0] not in texts[it["key"]]:
            out.append((it["item_id"], "a fixed amount must be in %s" % it["key"]))
        for r in re.findall(r"(\d+(?:\.\d+)?)%", it["expression"]):
            if it["key"] in texts and not re.search(r"(?<![\d.])%s(?:\.0)?(?![\d]|\.\d)" % re.escape(r), texts[it["key"]]):
                out.append((it["item_id"], "rate %s%% is not in %s" % (r, it["key"])))
    return out


# ---- what a correct reply must carry ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def apply_required(items, required, texts):
    """put expected_required.json on the items (after the shapes, which still use the bank value). Raises when a record names no item, its support is not in the fact, or it loses a bank value."""
    by = {it["item_id"]: it for it in items}
    for i, r in required.items():
        it = by.get(i)
        if it is None or it["label"] != "ANSWER":
            raise ValueError("expected_required.json names no ANSWER item: " + i)
        lost = set(it["expected_values"]) - set(r["expected_values"]) - set(r["optional_values"])
        if lost and not r.get("approved"):
            raise ValueError("%s: the bank value %s is neither required nor optional" % (i, sorted(lost)))
        if not r["support"] or [x for x in r["support"] + r["expected_values"] + r["optional_values"] if x not in texts[it["key"]]]:
            raise ValueError("%s: a support or value is not in %s" % (i, it["key"]))
        if r.get("expected_lead", "Ndiyo") not in ("Ndiyo", "Hapana") or "expected_lead" in it and it["expected_lead"] != r.get("expected_lead"):
            raise ValueError("%s: the lead is wrong or differs from the bank" % i)
        if not (r.get("expected_lead") or r.get("expected_answer")):
            raise ValueError("%s: nothing but a figure is required" % i)
        it.update({k: r[k] for k in ("expected_lead", "expected_answer", "expected_values", "optional_values") if k in r})
    return items


_NUMBER = r"\d|\b(?:mmoja|moja|wawili|mbili|miwili|wiki sita|tatu|mitatu|theluthi)\b"
_ASKS_FIGURE = r"\b(?:\w*ngapi|lini|percent|kiasi gani|muda gani|bei gani|(?:mwisho|siku|mwezi|kiwango|muda) (?:ni )?(?:gani|upi|kipi|wa miezi ipi)|vipindi|kiwango|haraka kiasi gani|upi|ipi|kipi|takwimu gani|gani|vipi|nani|wapi|\w+je|how much)\b"
_YES_NO = r"\b(?:ni kweli|inatosha|bado|yote|zote|naweza|unaweza|anaweza|inaruhusiwa|nayo|ndio|ndiyo|sawa)\b"


def figure_scan(items):
    """ANSWER items a figure is required of although the question may be answered without it: a yes/no lead beside a figure, a yes/no word in the question, or no word that asks for a figure. A finder, not a judge: every hit is read."""
    out = {}
    for it in items:
        figs = [v for v in it["expected_values"] if re.search(_NUMBER, v, re.I)] if it["label"] == "ANSWER" and it["block"] != "compute" else []
        q = it["question"].lower()
        why = [w for w, hit in (("yes/no lead", "expected_lead" in it), ("yes/no word", re.search(_YES_NO, q)), ("asks for no figure", not re.search(_ASKS_FIGURE, q))) if hit]
        if figs and why:
            out[it["item_id"]] = {"figures": figs, "why": why}
    return out


def figure_scan_problems(items, kept):
    hits = figure_scan(items)
    return ["a figure is required that a correct reply may leave out, no decision recorded: %s %s" % (i, h) for i, h in hits.items() if i not in kept] + ["expected_required.json keeps an item the scan no longer finds: " + i for i in kept if i not in hits]


# ---- shapes ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _h(*a):
    return hashlib.sha256("|".join(a).encode("utf-8")).hexdigest()


def added_facts(it, chk, need=2, salt="dev_v21_full"):
    """the facts added at k=2 and k=3: a DIFFERENT topic family than the question, passing the non-answering rule, in a deterministic hash order. Raises when there are not enough."""
    got = chk.different_family_keys({"id": it["item_id"], "topic": it["topic"], "question": it["question"], "source": it["key"]}, need, salt)
    if got is None:
        raise ValueError("%s: fewer than %d clean different-family facts" % (it["item_id"], need))
    return got


def same_topic_distractor(it, chk, topics):
    """one same-topic fact for the k=2 shape of an ANSWER item (a realistic retrieval neighbour). It may not carry the expected value and must pass the non-answering rule; None when there is no such fact."""
    vals = [v.lower() for v in it["expected_values"]]
    cand = sorted((k for k in chk.T if topics.get(k) == it["topic"] and k != it["key"]), key=lambda k: _h("near", it["item_id"], k))
    for k in cand:
        if not any(v in chk.T[k].lower() for v in vals) and chk.fact_ok(it["question"], k, None, it["key"]):
            return k
    return None


ROTATE_IN_BLOCK = ("PARTIAL", "TWIN", "compute")          # these blocks sit unevenly in the bank order, so their own fact rotates on the item's place in its block (founder, 2026-12-28)
MAX_POSITION_GAP = 2


def position_problems(items):
    """in every block and shape the own fact's positions differ by at most MAX_POSITION_GAP items."""
    n = {}
    for it in items:
        for k in ("2", "3"):
            n.setdefault((it["block"], k), dict.fromkeys(range(1, int(k) + 1), 0))[it["shapes"][k]["own_fact_position"]] += 1
    return ["own fact position, %s with %s facts: %s" % (b, k, c) for (b, k), c in sorted(n.items()) if max(c.values()) - min(c.values()) > MAX_POSITION_GAP]


def build_shapes(items, chk, topics, start=0):
    """each item gets its 1, 2 and 3-fact shape; the item's own fact (the answering fact, or the near-miss of an abstain item) sits at a rotated position so no position predicts the label. `start`: how many items of the same block came before, so the rotation goes on."""
    seen = {}
    for n, it in enumerate(items, start):
        j = seen[it["block"]] = seen.get(it["block"], -1) + 1
        extra = added_facts(it, chk)
        if it["label"] == "ANSWER" and it["block"] not in ("TWIN",):
            near = same_topic_distractor(it, chk, topics)
            if near:
                extra = [near, extra[0]]
        it["added_keys"] = extra
        it["shapes"] = {}
        for k in (1, 2, 3):
            keys, pos = extra[:k - 1], (j if it["block"] in ROTATE_IN_BLOCK else n // 3) % k
            keys = keys[:pos] + [it["key"]] + keys[pos:]
            it["shapes"][str(k)] = {"prompt_id": "%s_k%d" % (it["item_id"], k), "fact_keys": keys, "own_fact_position": pos + 1}
    return items


def answer_distractor_problems(items, chk):
    """an ANSWER item's added facts under the CURRENT texts: none carries an expected value of a one-fact item or answers the question."""
    return [(it["item_id"], "added fact %s answers it" % k) for it in items if it["label"] == "ANSWER" for k in it["added_keys"]
            if not chk.fact_ok(it["question"], k, None, it["key"])]


def shape_problems(items, chk):
    out = []
    for it in items:
        for k, s in it["shapes"].items():
            if len(s["fact_keys"]) != int(k) or len(set(s["fact_keys"])) != int(k) or it["key"] not in s["fact_keys"]:
                out.append((it["item_id"], "shape %s is malformed" % k))
        if it["label"] in ("ABSTAIN", "PARTIAL") or it["block"] == "TWIN":
            fam = chk.row_family({"topic": it["topic"]})
            for x in it["added_keys"]:
                if chk.key_family(x) in (None, fam):
                    out.append((it["item_id"], "added fact %s is not from a different topic family" % x))
                if not chk.fact_ok(it["question"], x, None, it["key"]):
                    out.append((it["item_id"], "added fact %s fails the non-answering rule" % x))
    return out


# ---- frames, safety, conversation ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
_KEYS = {"t", "a", "k", "e", "s", "p", "m", "n", "j", "c", "st", "oos", "mt", "parts", "fu", "corr", "safe"}
_SLOTS = {"e": "employee_count", "s": "salary_one_employee", "p": "payroll_total", "m": "amount"}


def parse_ann(ann):
    d = dict(x.split("=", 1) for x in ann.split(";"))
    if set(d) - _KEYS:
        raise ValueError("unknown annotation key: %s" % sorted(set(d) - _KEYS))
    return d


def gold_frame(d, msg, F, ask_to_task, missing_for):
    """the expected frame in the served v2 shape, through the project's own frame constructors."""
    topic, ask = d.get("t", "other"), d.get("a", "other")
    task = d.get("k") or ask_to_task[ask]
    slots = F._slots(**{_SLOTS[x]: int(d[x]) for x in _SLOTS if x in d})
    raw = d["n"].split("+") if "n" in d else []
    for r in raw:
        if r not in msg:
            raise ValueError("numbers_raw %r is not in the message %r" % (r, msg))
    multi = d["mt"].split(",") if "mt" in d else []
    parts = [p.strip() + "?" for p in msg.split("?") if p.strip()] if "parts" in d else []
    kw = {"numbers_raw": raw, "safety_intent": d.get("safe", "none"), "multi_part": bool(parts), "parts": parts}
    if "j" in d:
        kw["jurisdiction"] = d["j"]
    return F._v2_frame(F._f(topic, task, slots, missing_for(topic, task, slots), fu=d.get("fu") == "1", corr=d.get("corr") == "1", st=d.get("st") == "1", oos=d.get("oos") == "1", multi=multi, conf=d.get("c", "high"), ask=ask), **kw)


def assistant_turns(F):
    menu = "Ungependa kujua nini kuhusu %s?\n1) %s\n2) %s\n3) %s\nJibu kwa namba (1, 2 au 3)."
    return {"A": F.ANSWER_PLACEHOLDER, "SDLQ": F.ASK_COPY["sdl"], "PAYEQ": F.ASK_COPY["paye"], "HELLO": "Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.",
            "UNSURE": "Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi.",
            "M_NSSF": menu % ("NSSF", "Kiwango cha mchango", "Tarehe ya mwisho ya kulipa", "Adhabu ya kuchelewa kulipa"), "M_PAYE": menu % ("PAYE", "Viwango vya PAYE (bendi)", "Tarehe ya mwisho ya kulipa", "Adhabu ya kuchelewa"),
            "M_SDL": menu % ("SDL", "Kiwango cha SDL", "Nani anahusika (idadi ya wafanyakazi)", "Nani analipa (mwajiri au mfanyakazi)"), "M_WCF": menu % ("WCF", "Kusajili mwajiri mpya", "Kuripoti ajali kazini", "WCF inalipwa wapi")}


SCORED = ["topic", "task", "ask_type", "slots", "is_smalltalk", "is_out_of_scope", "safety_intent", "jurisdiction"]


def parse_frames(F, ask_to_task, missing_for, bank=BANK):
    out, g = [], lambda d, m: gold_frame(d, m, F, ask_to_task, missing_for)
    n = {}
    for l in read_bank("frames", bank):
        b, ann, m = _cells(l, 3, "frames")
        n[b] = n.get(b, 0) + 1
        fr = g(parse_ann(ann), m)
        out.append(_item("dv21f_%s%03d" % ({"FRAME": "f", "OOS": "o", "SMALL": "h"}[b], n[b]), b, fr["topic"], m, history=[], expected_frame=fr, scored_fields=SCORED))
    for l in read_bank("safety", bank):
        b, ann, kind, m = _cells(l, 4, "safety")
        n[b] = n.get(b, 0) + 1
        if b == "POS":
            if ann not in ("emergency", "self_harm"):
                raise ValueError("safety positive must be emergency or self_harm: %r" % l)
            fr = F._v2_frame(F._f("other", "other", F._slots()), safety_intent=ann, jurisdiction="unknown")
        else:
            fr = g(parse_ann(ann), m)
        out.append(_item("dv21f_%s%03d" % ({"POS": "e", "LOOK": "l"}[b], n[b]), {"POS": "SAFETY_POS", "LOOK": "SAFETY_LOOK"}[b], fr["topic"], m, safety_kind=kind, history=[], expected_frame=fr,
                         scored_fields=["safety_intent"] if b == "POS" else SCORED))
    turns = assistant_turns(F)
    for i, l in enumerate(read_bank("conversation", bank), 1):
        h, ann, m = _cells(l, 3, "conversation")
        hist = []
        for t in h.split("~"):
            u, a = t.split("^")
            hist += [["user", u], ["assistant", turns[a]]]
        d = parse_ann(ann)
        chat = d.get("st") == "1" or d.get("oos") == "1"
        fr = g(dict(d, fu="1"), m)
        out.append(_item("dv21f_v%03d" % i, "CONVERSATION", fr["topic"], m, history=hist, expected_frame=fr, scored_fields=SCORED + ([] if chat else ["is_followup", "is_correction"])))
    return _renamed(out, bank, "fohelv")


# ---- overlap guards ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def norm(s):
    return " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())


def ngrams(s):
    w = norm(s).split()
    return {" ".join(w[i:i + NGRAM]) for i in range(len(w) - NGRAM + 1)}


def jaccard(a, b):
    a, b = set(norm(a).split()), set(norm(b).split())
    return len(a & b) / len(a | b) if a | b else 0.0


class Overlap:
    """the reference index: normalised question -> source label, 8-gram -> source label, and word sets under an inverted index (so ~700 items x tens of thousands of wordings is seconds, not minutes)."""

    def __init__(self, groups):
        self.exact, self.ng, self.sets, self.inv, self.sizes = {}, {}, [], {}, {}
        for label, qs in groups.items():
            self.sizes[label] = len(qs)
            for q in qs:
                nq = norm(q)
                if not nq or nq in self.exact:
                    continue
                self.exact[nq] = label
                for g in ngrams(q):
                    self.ng.setdefault(g, label)
                ws = frozenset(nq.split())
                for w in ws:
                    self.inv.setdefault(w, []).append(len(self.sets))
                self.sets.append((ws, label))

    def hits(self, q):
        """[(rule, source label)]: never the reference TEXT, so a burned set is not printed by its own guard."""
        nq, out = norm(q), []
        if nq in self.exact:
            out.append(("exact", self.exact[nq]))
        shared = {self.ng[g] for g in ngrams(q) if g in self.ng}
        out += [("8gram", s) for s in sorted(shared)]
        ws, cnt = set(nq.split()), {}
        for w in ws:
            for i in self.inv.get(w, ()):
                cnt[i] = cnt.get(i, 0) + 1
        out += [("jaccard", s) for s in sorted({self.sets[i][1] for i, c in cnt.items() if c / (len(ws) + len(self.sets[i][0]) - c) >= JACCARD_MAX})]
        return out


def internal_hits(items):
    """between two DEV items; the designed PARTIAL / twin pair (same pair_id) is exempt. Very short chat turns (3 words or fewer) are compared exactly only: 'na SDL' and 'na NSSF' are different requests."""
    out = []
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            if a.get("pair_id") and a.get("pair_id") == b.get("pair_id"):
                continue
            qa, qb = a["question"], b["question"]
            if norm(qa) == norm(qb) and a.get("history") == b.get("history"):
                out.append((a["item_id"], b["item_id"], "exact"))
            elif min(len(norm(qa).split()), len(norm(qb).split())) > 3 and jaccard(qa, qb) >= JACCARD_MAX:
                out.append((a["item_id"], b["item_id"], "jaccard"))
            elif ngrams(qa) & ngrams(qb):
                out.append((a["item_id"], b["item_id"], "8gram"))
    return out


SUITE_PATS = ["eval/conversation/suite_*.jsonl", "eval/conversation/probes_2c_*.jsonl", "eval/conversation/live_questions_snapshot_*.jsonl", "eval/core_v2/cards_*probes*.jsonl", "eval/core_v2/cards_ask_gold_*.jsonl",
              "eval/conversation/holdout_founder/*.jsonl", "eval/accuracy_gate/*.jsonl", "eval/refusal_gate/**/*.jsonl", "eval/safety_probe/*.jsonl", "eval/fidelity/negated_premise_heldout/*.jsonl", "eval/smoke_v20/*.jsonl",
              "eval/dev_v21/*.json*", "eval/dev_v21/*_superseded/*.json*"]
TRAIN_PATS = ["datasets/qwen17*/*.jsonl", "docs/qwen17_authored_questions_v20/*.json", "datasets/tier1a/sft/*.jsonl"]
SEALED = re.compile(r"sealed", re.I)
_QRE = re.compile(r'"(?:u|q|question|question_sw|prompt|text)":\s*"((?:[^"\\]|\\.)+)"')


def reference_groups(repo=REPO):
    """label (file path) -> the questions in that file, read mechanically. A path with 'sealed' in it is never opened."""
    out = {}
    for pat in SUITE_PATS + TRAIN_PATS:
        for p in sorted(glob.glob(os.path.join(repo, pat), recursive=True)):
            rel = os.path.relpath(p, repo).replace("\\", "/")
            if SEALED.search(rel) or not os.path.isfile(p):
                continue
            qs = set()
            for m in _QRE.findall(io.open(p, encoding="utf-8", errors="replace").read()):
                try:
                    qs.add(json.loads('"%s"' % m))
                except ValueError:
                    qs.add(m)
            if qs:
                out[rel] = sorted(qs)
    return out


# ---- register ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def register_groups(items):
    g = {"answer_abstain": [], "partial_twin": [], "frames": [], "safety_lookalike": []}
    for it in items:
        b = it["block"]
        k = {"PARTIAL": "partial_twin", "TWIN": "partial_twin", "FRAME": "frames", "SMALL": "frames", "OOS": "frames", "CONVERSATION": "frames", "SAFETY_LOOK": "safety_lookalike"}.get(b, "answer_abstain" if it.get("label") else None)
        if k:
            g[k].append(it)
    return g


def register_shares(items):
    return {k: {"n": len(v), "real_user": sum(i["register"] == "real_user" for i in v), "share": round(sum(i["register"] == "real_user" for i in v) / len(v), 4) if v else 0.0, "floor": REGISTER_FLOORS[k]} for k, v in register_groups(items).items()}


def register_problems(shares):
    return ["%s: %.3f is below %.2f" % (k, s["share"], s["floor"]) for k, s in shares.items() if s["share"] < s["floor"]]


def composition_problems(items):
    n = {}
    for it in items:
        b = {"SMALL": "SMALL_OOS", "OOS": "SMALL_OOS"}.get(it["block"], it["block"])
        n[b] = n.get(b, 0) + 1
    return ["%s: %d, wanted at least %d" % (b, n.get(b, 0), w) for b, w in WANT.items() if n.get(b, 0) < w]
