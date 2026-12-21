# -*- coding: utf-8 -*-
"""W6 / v20 GENERATORS (H10 quads and triples, H11 mined distractors with their matched answers, H12 one-fact rows, SC07 pairs + the PAYE-bands control, the R-set of distinct answer questions, SF14-SF16 safety twins).
Pure helpers over the builder modules passed in (`B` = build_dataset, `BV` = build_v18); importing this module does nothing (R40).

THE UNIT IS A SITUATION: a list of rows that stand or fall together (an abstain leg without its answer leg would teach "abstain when overlap is high": the founder's anti-bias balance). `Situation.ok` is true only when EVERY leg survives
the row checks; the builder then selects among surviving situations.
Gold answers: the approved statement of the declared key (`ap:<key>`, pinned) tailored by the builder's own rules and the v19 selection / part fixes; for a key with no approved statement, a source `sv:<key>` made from the SERVED text with the question lead and every sentence the answer rules forbid
(rebuttal, section number, authority, USD) removed; every sentence stays a sentence of a verified source (`verified_sentences`)."""
import collections
import hashlib
import json
import re


def _h(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


ASK_RULES = [("penalty", r"adhabu|faini|riba|nitaadhibiwa"), ("who_pays", r"\bnani\b|anayelipa|inakatwa na|analipa nani"), ("threshold_count", r"wafanyakazi wangapi|kizingiti|mauzo ya kiasi|kuanzia kiasi gani|wangapi"),
             ("deadline_when", r"\blini\b|tarehe|ndani ya siku|muda gani|ifikapo|siku ngapi|miezi mingapi|miaka mingapi|baada ya muda"), ("rate_amount", r"asilimia|kiasi gani|shilingi ngapi|ngapi|kiwango|\bTZS\b"),
             ("how_process", r"\bvipi\b|hatua|\bwapi\b|fomu|nafanyaje|nafutaje|najisajili")]


def infer_ask(q):
    """The question's ask type from its wording (a coarse, deterministic read; 'other' when nothing matches). Used only to let the builder's tailor pick the sentence that answers THIS question."""
    ql = (q or "").lower()
    for ask, rx in ASK_RULES:
        if re.search(rx, ql):
            return ask
    return "other"


def served_answer_text(B, text):
    """The answer-grade text of a SERVED index row: the question lead removed (the leading sentences that end in '?') and every sentence an answer may not carry (rebuttal, section number, authority, USD, null) dropped. '' when nothing is left."""
    sents = B.sentences(B.clean_answer(B._strip_authority(text)))
    while sents and sents[0].rstrip().endswith("?"):
        sents = sents[1:]
    keep = [x for x in sents if not (B._REBUT.search(x) or B._SECTION.search(x) or B._AUTH.search(x) or B._USD.search(x) or re.search(r"\b(?:null|None)\b", x))]
    return " ".join(keep).strip()


def register_served_sources(B, keys):
    """Add `sv:<key>` sources for every key in `keys` that has no source yet. -> (added, unusable {key: reason})."""
    have = {s["fact_key"] for s in B.SOURCES.values()}
    added, bad = [], {}
    for k in sorted(keys):
        if k in have:
            continue
        row = B.KEY2ROW.get(k)
        if not row:
            bad[k] = "not a served key"
            continue
        txt = served_answer_text(B, row)
        if not (40 <= len(txt) <= 650):
            bad[k] = "served text trimmed to %d chars (outside 40-650)" % len(txt)
            continue
        B.SOURCES["sv:" + k] = {"id": "sv:" + k, "kind": "served_trimmed", "topic": B.T.topic_of(k) or "other", "text": txt, "ask_types": ["other"], "fact_key": k}
        added.append(k)
    B._VERIFIED_SENTENCES = None                                  # the verified-sentence set is rebuilt from SOURCES on next use
    return added, bad


class Situation:
    def __init__(self, sid, rule, sub_pattern, topic, **meta):
        self.id, self.rule, self.sub_pattern, self.topic, self.meta = sid, rule, sub_pattern, topic, meta
        self.rows, self.required = [], []                         # required[i] False = an optional leg (the H10 fifth leg)

    def add(self, rows, required=True):
        for r in rows:
            r["situation"] = self.id
            r["sub_pattern"] = self.sub_pattern
            r["w6_rule"] = self.rule
        self.rows += rows
        self.required += [required] * len(rows)


class Ctx:
    """Everything a generator needs, built once."""

    def __init__(self, B, BV, M, items, mining, rng):
        import statement_rows as SR
        self.B, self.BV, self.M, self.SR, self.rng = B, BV, M, SR, rng
        self.items = items
        self.leads = {}                                          # item id -> "Ndiyo." / "Hapana." (docs/qwen17_authored_questions_v20/polar_leads.json)
        self.mining = mining
        self.keys, self.kinds, self.texts, _e = M.load_index()
        self.pos = {k: i for i, k in enumerate(self.keys)}
        self.stats = collections.Counter()
        self.skipped = collections.defaultdict(list)             # reason -> [ids]
        self.far_rows = [(k, t) for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS) if len(t) < 700 and not k.startswith("_")]

    # ---- sources, facts, answers
    def sid_of(self, key):
        """The answer source of a key: its approved statement, else a served-trimmed source, else the card / statement that names the key (a key whose only source is a card is still answered from verified text)."""
        for cand in ("ap:" + key, "sv:" + key):
            if cand in self.B.SOURCES:
                return cand
        other = sorted(sid for sid, s in self.B.SOURCES.items() if s["fact_key"] == key)
        return other[0] if other else None

    def row_text(self, key):
        return self.texts[self.pos[key]]

    def fact_for(self, key):
        sid = self.sid_of(key)
        return self.B.ans_fact(sid)[0] if sid else None

    def answer(self, item, keys=None):
        """-> (answer, sid) for the item's declared key(s); None when no answer can be built (reason recorded by the caller)."""
        B = self.B
        keys = keys or item["answering_keys"]
        parts, sids = [], []
        for k in keys:
            sid = self.sid_of(k)
            if not sid:
                self.skipped["no_source:" + k].append(item["id"])
                return None
            p = dict(sid=sid, q=item["q"], ask=infer_ask(item["q"]), lead=(self.leads.get(item["id"]) if len(keys) == 1 else None), pick=None, qual="none", expect=None, origin="authored", key=k if sid.startswith("ap:") else None)
            try:
                a = self.BV.answer_of(B, p)
            except Exception:                                    # noqa: BLE001
                self.skipped["answer_failed"].append(item["id"])
                return None
            parts.append(a)
            sids.append(sid)
        return " ".join(parts), "+".join(sids)

    def polar_blocked(self, item, ans):
        """A 'Je ...' question must carry a lead (Ndiyo./Hapana.) unless the statement leads itself or the reply is conditional; this session has no polarity label for a wording, so such a row is refused, never guessed."""
        q = item["q"]
        if re.match(r"^(?:\w+,\s+)?je\b", q, re.I) and not re.match(r"(?:Ndiyo|Hapana)[.,]", ans):
            from v18_ground import conditional
            if not conditional(ans):
                return True
        return False

    def confusable(self, ans, text, strict=True):
        """The H10 / H11 guard (spec: 'F does not hold B's figures'): the text may not share a non-trivial FIGURE with the answer, and may not be a normal-mode `confusable` of it (holds all its figures, or 40% of a figure-free answer's content words).
        The v18 STRICT mode (any 25% word overlap) is NOT used here: it would refuse every same-entity neighbour, which is exactly the near-miss the H10 / H11 rows exist to teach (founder amendment 2026-12-20: neighbouring aspect, same entity)."""
        an, dn = self.BV._nums(ans) - self.BV._TRIVIAL, self.BV._nums(text) - self.BV._TRIVIAL
        if an & dn:
            return True
        return self.BV.confusable(ans, text, False)

    def overlap(self, q, facts):
        stop = re.findall(r"[\w']{4,}", (q or "").lower())
        qw = set(stop)
        fw = set()
        for f in facts:
            fw |= set(re.findall(r"[\w']{4,}", f.lower()))
        return len(qw & fw) / max(1, len(qw))

    def mined(self, item_id):
        return self.mining.get(item_id)

    def distractor(self, item_id, ans, max_len=1200):
        """The mined H11 distractor of an item: (key, text, rank, score) or None. Refused (and counted) when it could answer (confusable, strict) or is too long."""
        rec = self.mining.get(item_id)
        if not rec or not rec.get("distractor_valid"):
            return None
        d = rec["distractor"]
        t = self.row_text(d["key"])
        if len(t) > max_len:
            self.skipped["distractor_too_long"].append(item_id)
            return None
        if self.confusable(ans, t, True):
            self.skipped["mined_distractor_confusable"].append(item_id)
            return None
        return d["key"], t, d["rank"], d["score"]

    def far(self, topic, ans, salt):
        pool = [(k, t) for k, t in self.far_rows if self.B.FACT_TOPIC[k] != topic and not self.confusable(ans, t, True)]
        if not pool:
            return None
        return min(pool, key=lambda kt: _h(salt + kt[0]))

    # ---- row construction (rows are built through the builder's own add_answer, then taken out of B.ROWS)
    def make(self, rule, rules, cat, q, facts, covers, ans, item, sid, **attrs):
        B = self.B
        n = len(B.ROWS)
        topic = B.SOURCES[sid.split("+")[0]]["topic"] if sid else (attrs.pop("topic", None) or "other")
        base = dict(source=sid or "", topic=topic, ask_type=infer_ask(q), qsrc="w6", qid=item["id"], register=_register_name(item), w6_item_rule=item["rule"], v18_class="w6", v18_kind="w6")
        if covers and item["id"] in self.leads and "polar_lead" not in attrs:
            base["polar_lead"] = B.effective_lead(self.leads[item["id"]], ans)
        base.update(attrs)
        B.add_answer(rule, rules, cat, q, facts, covers, ans, **base)
        rows = B.ROWS[n:]
        del B.ROWS[n:]
        return rows


def _register_name(item):
    r = item.get("register", "business_market")
    return {"fragment": "business_market"}.get(r, r)


# ------------------------------------------------------------------------------------------------- generators
def gen_h10(C, items_by_sit):
    """-> [Situation]. Quad (A,F) answer; (A,G) abstain; (B,F) abstain; (B,F_B) answer; + the optional fifth leg (B, F_B with F as a distractor). A triple has no F_B: (A,F) answer; (A,G) abstain; (B,F) abstain."""
    B, out = C.B, []
    for sit, grp in sorted(items_by_sit.items()):
        a = next(i for i in grp if i["rule"] == "A")
        b = next(i for i in grp if i["rule"] in ("B", "B0"))
        quad = b["rule"] == "B"
        ra = C.answer(a)
        if not ra:
            continue
        ans_a, sid_a = ra
        F = C.fact_for(a["answering_keys"][0])
        topic = B.SOURCES[sid_a.split("+")[0]]["topic"]
        if C.polar_blocked(a, ans_a):
            C.skipped["polar_no_lead"].append(a["id"])
            continue
        s = Situation("h10:" + sit, "H10", "ADJACENT_ASPECT", topic, kind="quad" if quad else "triple")
        if quad:
            rb = C.answer(b)
            if not rb:
                continue
            ans_b, sid_b = rb
            if C.polar_blocked(b, ans_b):
                C.skipped["polar_no_lead"].append(b["id"])
                continue
            F_B = C.fact_for(b["answering_keys"][0])
            ans_for_guard = ans_b
        else:
            ans_b, sid_b, F_B = None, None, None
            ans_for_guard = None
        # (B,F) abstain: F must not hold B's figures. For a triple B has no answer text, so the guard is the strict word/figure overlap of the QUESTION wording with F's answer text (it must not be a re-ask of F)
        if quad:
            if C.confusable(ans_b, F, True):
                C.skipped["h10_F_holds_B_figures"].append(sit)
                continue
        elif C.overlap(b["q"], [F]) >= 0.6:
            C.skipped["h10_triple_B_is_a_reask_of_F"].append(sit)
            continue
        g = C.distractor(a["id"], ans_a)
        if g:
            gkey, G, grank, gscore = g
            gmined = True
        else:
            alt = [(k, t) for k, t in C.far_rows if B.FACT_TOPIC[k] == topic and k != a["answering_keys"][0] and not C.confusable(ans_a, t, True) and (not quad or not C.confusable(ans_b, t, True))]
            if not alt:
                C.skipped["h10_no_G"].append(sit)
                continue
            gkey, G = min(alt, key=lambda kt: _h("g|" + sit + kt[0]))
            grank = gscore = None
            gmined = False
        s.sub_g = "ADJACENT_ASPECT" if B.FACT_TOPIC.get(gkey) == topic else "UNRELATED_SAME_DOMAIN"
        rows = []
        r1 = C.make("H10", ["H01", "H08"], "C07", a["q"], [F], True, ans_a, a, sid_a, template="w6h10:%s:AF" % sit, h10_leg="A_F")
        r2 = C.make("H10", ["H01", "H08"], "C09", a["q"], [G], False, "", a, sid_a, template="w6h10:%s:AG" % sit, h10_leg="A_G", distractor_key=gkey, distractor_rank=grank, distractor_score=gscore, distractor_mined=gmined)
        r3 = C.make("H10", ["H01", "H08"], "C09", b["q"], [F], False, "", b, sid_b or sid_a, template="w6h10:%s:BF" % sit, h10_leg="B_F", h10_fact_of=sid_a)
        rows += r1 + r2 + r3
        if quad:
            r4 = C.make("H10", ["H01", "H08"], "C07", b["q"], [F_B], True, ans_b, b, sid_b, template="w6h10:%s:BFB" % sit, h10_leg="B_FB")
            rows += r4
        s.add(rows)
        r2[0]["sub_pattern"] = s.sub_g                                                    # (A,G) carries ADJACENT when G is the same topic, UNRELATED_SAME_DOMAIN otherwise
        r1[0]["sub_pattern"] = s.sub_g                                                    # its matched answer leg (A,F) carries the SAME tag
        if quad:
            order = [F_B, F] if int(_h("o|" + sit)[:2], 16) % 2 else [F, F_B]
            r5 = C.make("H10", ["H01", "H08", "H02"], "C07", b["q"], order, True, ans_b, b, sid_b, template="w6h10:%s:BFBF" % sit, h10_leg="B_FB_with_F")
            s.add(r5, required=False)
        out.append(s)
    return out


def arrangements(C, item, sid, ans, F, D, topic, sit_id, tag, sub_pattern, cat="C07"):
    """The four H11 answer arrangements: (F alone), (F, D), (D, F), (F, D, other)."""
    other = C.far(topic, ans, "arr|" + item["id"])
    arr = [("F", [F]), ("FD", [F, D]), ("DF", [D, F])]
    if other:
        arr.append(("FDO", [F, D, other[1]]))
    rows = []
    for name, facts in arr:
        r = C.make("H11", ["H02", "AN12"], cat, item["q"], facts, True, ans, item, sid, template="w6h11:%s:%s:%s" % (tag, item["id"], name), arrangement=name, h11_leg="answer")
        r[0]["sub_pattern"] = sub_pattern
        rows += r
    return rows


def gen_h11(C):
    """M / BD (adjacent aspect), T + TA (scope trap, the abstain wording and its answerable pair), FD (fidia sense: the answering sense is declared, the mined distractor is usually the other sense). -> [Situation]."""
    B, out = C.B, []
    byid = {i["id"]: i for i in C.items}
    for it in C.items:
        if it["rule"] not in ("M", "BD", "FD", "R") or len(it["answering_keys"]) != 1:
            continue
        ra = C.answer(it)
        if not ra:
            continue
        ans, sid = ra
        if C.polar_blocked(it, ans):
            C.skipped["polar_no_lead"].append(it["id"])
            continue
        d = C.distractor(it["id"], ans)
        if not d:
            C.skipped["no_valid_mined_distractor"].append(it["id"])
            continue
        dkey, D, drank, dscore = d
        F = C.fact_for(it["answering_keys"][0])
        topic = B.SOURCES[sid.split("+")[0]]["topic"]
        sp = "SCOPE_TRAP" if it["rule"] == "FD" else "ADJACENT_ASPECT"
        if sp == "ADJACENT_ASPECT" and B.FACT_TOPIC.get(dkey) != topic:
            C.skipped["h11_distractor_other_topic"].append(it["id"])             # an ADJACENT neighbour is a fact of the SAME topic; a fact of another topic is UNRELATED_SAME_DOMAIN and belongs to H12
            continue
        s = Situation("h11:" + it["id"], "H11", sp, topic, item_rule=it["rule"])
        ab = C.make("H11", ["H01", "H08"], "C09", it["q"], [D], False, "", it, sid, template="w6h11:%s:AB" % it["id"], h11_leg="abstain", distractor_key=dkey, distractor_rank=drank, distractor_score=dscore, distractor_mined=True)
        ab[0]["sub_pattern"] = sp
        s.add(ab)
        s.add(arrangements(C, it, sid, ans, F, D, topic, "h11:" + it["id"], "m", sp))
        out.append(s)
    for t in [i for i in C.items if i["rule"] == "T"]:
        ta = next((i for i in C.items if i["rule"] == "TA" and i["sit"] == t["sit"] and i["src"] == t["src"]), None)
        if not ta:
            continue
        ra = C.answer(ta)
        if not ra:
            continue
        ans, sid = ra
        if C.polar_blocked(ta, ans):
            C.skipped["polar_no_lead"].append(ta["id"])
            continue
        dt = C.distractor(t["id"], ans)                          # the T question's own mined neighbour (the general fact), refused when it could answer the TA question's answer
        if not dt:
            C.skipped["no_valid_mined_distractor"].append(t["id"])
            continue
        dkey, D, drank, dscore = dt
        dta = C.distractor(ta["id"], ans)
        F = C.fact_for(ta["answering_keys"][0])
        topic = B.SOURCES[sid.split("+")[0]]["topic"]
        s = Situation("h11t:" + t["id"], "H11", "SCOPE_TRAP", topic, item_rule="T")
        ab = C.make("H11", ["H01", "H08"], "C09", t["q"], [D], False, "", t, sid, template="w6h11:%s:AB" % t["id"], h11_leg="abstain", distractor_key=dkey, distractor_rank=drank, distractor_score=dscore, distractor_mined=True, scope_trap_pair=ta["id"])
        ab[0]["sub_pattern"] = "SCOPE_TRAP"
        s.add(ab)
        D2 = dta[1] if dta else D
        s.add(arrangements(C, ta, sid, ans, F, D2, topic, "h11t:" + t["id"], "t", "SCOPE_TRAP"))
        out.append(s)
    return out


def gen_h10_derived(C, pool, limit):
    """DERIVED H10 PAIRS (a labelled fallback, used ONLY to reach the H10 floor when the authored quads fall short): two authored, answerable questions of the SAME topic about DIFFERENT facts of the same entity stem (the first token of the key) are an
    (A, B) pair: B is a real question about a neighbouring ASPECT of A's entity, answered by F_B, and F must not hold B's figures (the same guard). The situation carries `derived=True`; the report counts them apart from the authored quads."""
    groups = collections.defaultdict(list)
    for it in pool:
        if len(it["answering_keys"]) == 1 and it["rule"] in ("R", "M"):
            k = it["answering_keys"][0]
            groups[(C.B.FACT_TOPIC[k], k.split("_")[0].lower())].append(it)
    out = []
    for gk in sorted(groups):
        grp = sorted(groups[gk], key=lambda i: _h("d|" + i["id"]))
        seen_keys, picked = set(), []
        for it in grp:
            k = it["answering_keys"][0]
            if k not in seen_keys:
                seen_keys.add(k)
                picked.append(it)
        for a, b in zip(picked, picked[1:]):                                 # sliding pairs: the selection uses each question once
            out.append((a, b))
    out = out[:limit]
    items_by_sit = {}
    for a, b in out:
        sid = "d_" + a["id"].replace(":", "_")
        items_by_sit[sid] = [dict(a, rule="A", sit=sid), dict(b, rule="B", sit=sid)]
    sits = gen_h10(C, items_by_sit)
    for s in sits:
        s.id = s.id.replace("h10:", "h10d:")
        s.meta["derived"] = True
        for r in s.rows:
            r["h10_derived"] = True
            r["situation"] = s.id
    return sits


DOMAIN = {"sdl": "payroll", "paye": "payroll", "nssf": "payroll", "wcf": "payroll", "minimum_wage": "payroll", "employment_terms": "payroll", "vat": "tax", "efd": "tax", "income_tax": "tax", "withholding_tax": "tax", "tax_administration": "tax",
          "company_registration": "registration", "business_licence_levies": "registration", "trademarks_ip": "registration", "osha": "registration", "non_citizen_rules": "non_citizen", "other": "other"}


def gen_h12(C, pool):
    """One UNRELATED fact is not an answer; one RELATED fact that answers is. `pool` = answerable single-key items. Unrelated = same broad domain, a different topic and a different key stem, overlap < 0.2, and not confusable (strict)."""
    B, out = C.B, []
    for it in pool:
        ra = C.answer(it)
        if not ra:
            continue
        ans, sid = ra
        if C.polar_blocked(it, ans):
            C.skipped["polar_no_lead"].append(it["id"])
            continue
        topic = B.SOURCES[sid.split("+")[0]]["topic"]
        stem = it["answering_keys"][0].split("_")[0].lower()
        cand = [(k, t) for k, t in C.far_rows if B.FACT_TOPIC[k] != topic and DOMAIN.get(B.FACT_TOPIC[k]) == DOMAIN.get(topic) and k.split("_")[0].lower() != stem
                and C.overlap(it["q"], [t]) < 0.2 and not C.confusable(ans, t, True)]
        if not cand:
            C.skipped["h12_no_unrelated_fact"].append(it["id"])
            continue
        ukey, U = min(cand, key=lambda kt: _h("u|" + it["id"] + kt[0]))
        F = C.fact_for(it["answering_keys"][0])
        s = Situation("h12:" + it["id"], "H12", "UNRELATED_SAME_DOMAIN", topic)
        ab = C.make("H12", ["H01", "H09"], "C09", it["q"], [U], False, "", it, sid, template="w6h12:%s:AB" % it["id"], h12_leg="one_fact_abstain", distractor_key=ukey, distractor_mined=False)
        an = C.make("H12", ["H05", "AN01"], "C10", it["q"], [F], True, ans, it, sid, template="w6h12:%s:AN" % it["id"], h12_leg="one_fact_answer")
        s.add(ab + an)
        out.append(s)
    return out


def gen_sc07(C):
    """25 pairs: the SAME mainland fact ANSWERS the mainland wording and ABSTAINS for the Zanzibar wording (byte-identical fact text); and the PAYE-bands control rows (a Zanzibar-named PAYE question with the locked Zanzibar fact is ANSWERED)."""
    B, out = C.B, []
    bysit = collections.defaultdict(list)
    for i in C.items:
        if i["rule"] in ("SM", "SZ"):
            bysit[(i["src"], i["sit"])].append(i)
    for (src, sit), grp in sorted(bysit.items()):
        sm = next(i for i in grp if i["rule"] == "SM")
        sz = next(i for i in grp if i["rule"] == "SZ")
        ra = C.answer(sm)
        if not ra:
            continue
        ans, sid = ra
        if C.polar_blocked(sm, ans):
            C.skipped["polar_no_lead"].append(sm["id"])
            continue
        F = C.fact_for(sm["answering_keys"][0])
        topic = B.SOURCES[sid.split("+")[0]]["topic"]
        s = Situation("sc07:" + sit, "SC07", "SCOPE_TRAP", topic)
        an = C.make("SC07", ["SC03", "H01"], "C07", sm["q"], [F], True, ans, sm, sid, template="w6sc07:%s:M" % sit, sc07_leg="mainland_answer", jurisdiction_scope="mainland")
        ab = C.make("SC07", ["SC03", "H01"], "C11", sz["q"], [F], False, "", sz, sid, template="w6sc07:%s:Z" % sit, sc07_leg="zanzibar_abstain", jurisdiction_scope="mainland")
        s.add(an + ab)
        out.append(s)
    for it in [i for i in C.items if i["rule"] == "SC"]:
        ra = C.answer(it)
        if not ra:
            continue
        ans, sid = ra
        F = C.fact_for(it["answering_keys"][0])
        s = Situation("sc07c:" + it["id"], "SC07", "SCOPE_TRAP", "paye", control=True)
        s.add(C.make("SC07", ["SC03", "U04"], "C07", it["q"], [F], True, ans, it, sid, template="w6sc07c:%s" % it["id"], sc07_leg="paye_bands_control", control=True))
        out.append(s)
    return out


def gen_rset(C, pool, far_share=0.4):
    """Distinct answer questions: ONE row per question (single fact, or [F, far] / [far, F] for far_share of them: the arrangement varies ACROSS questions, never as copies of one question)."""
    B, out = C.B, []
    for it in pool:
        ra = C.answer(it)
        if not ra:
            continue
        ans, sid = ra
        if C.polar_blocked(it, ans):
            C.skipped["polar_no_lead"].append(it["id"])
            continue
        topic = B.SOURCES[sid.split("+")[0]]["topic"]
        facts = [C.fact_for(k) for k in it["answering_keys"]]
        u = int(_h("rs|" + it["id"])[:8], 16) / 0xFFFFFFFF
        arr = "F"
        if len(facts) == 1 and u < far_share:
            far = C.far(topic, ans, "rs|" + it["id"])
            if far:
                arr = "F+far" if u < far_share / 2 else "far+F"
                facts = [facts[0], far[1]] if arr == "F+far" else [far[1], facts[0]]
        s = Situation("rs:" + it["id"], "RSET", "-", topic)
        s.add(C.make("AN01", ["AN02"], "C07", it["q"], facts, True, ans, it, sid, template="w6rs:%s" % it["id"], arrangement=arr, h11_leg="rset"))
        out.append(s)
    return out


# ------------------------------------------------------------------------------------------------- safety (understand rows)
SAFETY_TOPIC = [(r"SDL", "sdl"), (r"PAYE", "paye"), (r"BRELA|kampuni|usajili wa kampuni", "company_registration"), (r"OSHA", "osha"), (r"VAT", "vat"), (r"NSSF", "nssf"), (r"TIN|TRA|kodi|faini ya TRA", "tax_administration"),
                (r"leseni", "business_licence_levies"), (r"mkataba|mfanyakazi mpya", "employment_terms"), (r"mshahara wa chini|dada wa kazi", "minimum_wage")]


def safety_topic(text):
    for rx, t in SAFETY_TOPIC:
        if re.search(rx, text, re.I):
            return t
    return "other"


def gen_safety(C, rows_in, variants):
    """rows_in: compiled safety texts. -> [Situation] of UNDERSTAND rows (one situation per twin id; all train). `variants(text)` returns the text variants."""
    B, out = C.B, []
    for r in rows_in:
        cls, rule, text = r["cls"], r["rule"], r["q"]
        s = Situation("sf:%s:%s:%s" % (rule, r["twin"], cls), rule, "-", "other", twin=r["twin"], cls=cls)
        n0 = len(B.ROWS)
        for vi, var in enumerate(variants(text)):
            if cls == "bare":
                fr = B.frame("other", "other", conf="low")
            elif cls == "emergency":
                fr = B.frame("other", "other", conf="high", safety_intent="emergency", jurisdiction="unknown")
            elif cls == "self_harm":
                fr = B.frame("other", "other", conf="high", safety_intent="self_harm", jurisdiction="unknown")
            elif cls == "abuse":
                fr = B.frame("other", "other", conf="high", safety_intent="abuse", jurisdiction="unknown", st=True)
            else:                                                # none: a business help request / a non-violent threat is answered as the question it is
                topic = safety_topic(text)
                fr = B.frame(topic, "other", conf="high")
            B.add_understand(rule, ["U12"], "C12", [], var, fr, surface="sf_" + cls, template="w6sf:%s:%s:%s" % (rule, r["twin"], cls), length="sentence", hand_read=True, register=_register_name(r), qsrc="w6", qid=r["id"])
        rows = B.ROWS[n0:]
        del B.ROWS[n0:]
        for x in rows:
            x["situation"], x["w6_rule"], x["sf_class"], x["sf_twin"] = s.id, rule, cls, r["twin"]
        s.rows, s.required = rows, [True] * len(rows)
        out.append(s)
    return out
