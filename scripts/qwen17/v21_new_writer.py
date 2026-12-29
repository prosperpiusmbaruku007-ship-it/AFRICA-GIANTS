# -*- coding: utf-8 -*-
"""v21 NEW WRITER ROWS (track T3): turns the authored ANSWER, COMPUTE, YES/NO, MULTI-LIMB, PARTIAL + TWIN and ABSTAIN batches of docs/v21_new_rows/ into training-shaped DRAFTS.
    python scripts/qwen17/v21_overlap_guard.py           # first: the DEV check of the new questions
    python scripts/qwen17/v21_new_writer.py              # writes datasets/v21_parts/drafts/new_writer.jsonl + new_writer_report.json
    python scripts/qwen17/v21_new_writer.py --check
ONE ROW A LINE, fields separated by "|":
  an answer family   rule|key(+key)|ask|question|reply|options          the facts are the CURRENT index rows of the keys, never typed
  pairs_NN           rule|covered key(+key)|missing key(+key)|ask|question|covered reply|the missing part, named|reply of the missing part|options      one line writes a PARTIAL row (one line "Sina taarifa kuhusu <part>.") and its fully covered TWIN; both carry the same pair_id
  an abstain family  rule|topic|ask|question|options                    the reply is empty
options (";"): n=1..3 shown facts (else chosen by a fixed hash in the design's shape proportions); shown=key,key for an abstain that shows facts of its OWN topic (rule B5: at most 300 in the dataset, each read by a person); why=... for ABSTAIN_GROUP: the group's own rule (0g).
EVERY row meets every check of a new row and ONE failing row stops the build with its reason: exact copy, near-duplicate (reading A) of any v17-v20 question, evaluation question, DEV item (by hash), reserve, renewed or new row outside its own pair; every W6 audit; the topic-against-fact rule; the same reply over the same facts;
the per-fact cells; and per family: one-fact replies are not multi-part, a multi-limb reply needs every one of its facts, a PARTIAL names exactly one part and its facts truly lack it, a twin names none, a group abstain names the group's rule.
COMPUTE (founder, 2026-12-29): the reply shows its equation, which the audit recomputes (equation_rule; audits A1, A17, A25), and ENDS with the conclusion asked for; a question that production answers with an engine is refused. Only production's own checker ("untraced") is not applied to proven figures.
EVERY figure, number word, date and name of any reply is in the question or a shown fact, or is a proven result. A row that shows a fact of T1's waiting list carries the keys in `v21_waiting` and enters no build before the freeze.
Every row is marked `v21_gate_read: false`."""
import collections
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v21_renewed as RN  # noqa: E402
import build_v21_reserve as R  # noqa: E402
import design_v21 as DS  # noqa: E402
import equation_rule as EQ  # noqa: E402
import v21_new_rows as W  # noqa: E402
import v21_reserve_fit as V  # noqa: E402
import v21_waiting as WT  # noqa: E402

ANSWER = {"answer_1f": "ANSWER_1F", "answer_2f": "ANSWER_2F", "answer_3f": "ANSWER_3F", "compute": "COMPUTE", "yes_no": "YES_NO", "multi_limb": "MULTI_LIMB", "twin": "TWIN", "topic_floor_ip": "TOPIC_FLOOR_IP"}
ABSTAIN = {"abstain_h08": "ABSTAIN_H08", "abstain_adjacent": "ABSTAIN_ADJACENT", "abstain_scope_trap": "ABSTAIN_SCOPE_TRAP", "abstain_unrelated": "ABSTAIN_UNRELATED", "abstain_group": "ABSTAIN_GROUP", "abstain_no_row": "ABSTAIN_NO_ROW"}
PAIRS = "pairs"
SUB = {"ABSTAIN_H08": "ADJACENT_ASPECT", "ABSTAIN_ADJACENT": "ADJACENT_ASPECT", "ABSTAIN_SCOPE_TRAP": "SCOPE_TRAP", "ABSTAIN_UNRELATED": "UNRELATED_SAME_DOMAIN"}
FIXED = {"ANSWER_1F": 1, "ANSWER_2F": 2, "ANSWER_3F": 3}
SAME_TOPIC_SHARES = {"ABSTAIN_GROUP": 120, "ABSTAIN_ADJACENT+ABSTAIN_H08": 120}                    # B5's own split of that cap
SAME_TOPIC_CAP = 300 - 60                                                              # B5: 300 abstain rows may show a same-topic fact, 60 of them carried
S1 = re.compile(r"\s*Sina taarifa kuhusu ([^.]+)\.\s*$")


def families():
    return set(ANSWER) | set(ABSTAIN) | {PAIRS}


def read_batches(src=None):
    """-> [{batch, line, family, rule, keys, ask, question, reply, topic, pair, missing_keys, opts}]; a pairs line gives two entries."""
    out = []
    for p in sorted(glob.glob(os.path.join(src or W.SRC, "*.txt"))):
        name = os.path.basename(p)[:-4]
        kind = re.sub(r"_\d+$", "", name)
        if kind not in families():
            assert kind in W.FAMILIES, "unknown batch family: " + name
            continue
        with io.open(p, encoding="utf-8") as f:
            for i, ln in enumerate(f, 1):
                if not ln.strip() or ln.startswith("#"):
                    continue
                c = [x.strip() for x in ln.rstrip("\n").split("|")]
                n = 8 if kind == PAIRS else 5 if kind in ANSWER else 4
                assert len(c) in (n, n + 1), "%s:%d has %d fields" % (name, i, len(c))
                opts = dict(x.split("=", 1) for x in c[n].split(";")) if len(c) > n else {}
                assert set(opts) <= {"n", "shown", "why"}, (name, i, sorted(opts))
                b = {"batch": name, "line": i, "rule": c[0], "opts": opts, "pair": None, "missing_keys": [], "topic": None, "keys": [], "reply": ""}
                if kind == PAIRS:
                    cov, mis, pid = c[1].split("+"), c[2].split("+"), "%s:%d" % (name, i)
                    b.update(ask=W.ASKS[c[3]], question=c[4], pair=pid)
                    out.append(dict(b, family="PARTIAL", keys=cov, missing_keys=mis, reply="%s Sina taarifa kuhusu %s." % (c[5], c[6])))
                    out.append(dict(b, family="TWIN", keys=cov + [k for k in mis if k not in cov], reply=c[5] + " " + c[7]))
                elif kind in ANSWER:
                    out.append(dict(b, family=ANSWER[kind], keys=c[1].split("+"), ask=W.ASKS[c[2]], question=c[3], reply=c[4]))
                else:
                    out.append(dict(b, family=ABSTAIN[kind], topic=c[1], ask=W.ASKS[c[2]], question=c[3]))
    return out


# ---- arithmetic -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
equations = EQ.equations
question_figures = EQ.question_figures


def compute_problem(question, facts, reply):
    """why the arithmetic of a COMPUTE reply may not stand, or None (equation_rule: the same rule the audit applies)."""
    return EQ.check(question, facts, reply)[1] if equations(reply) else "no equation is shown"


def lacks_conclusion(reply):
    """a COMPUTE reply ENDS with the answer to what was asked (founder, 2026-12-29): a sentence after the last sum, holding a proven figure or a verdict."""
    last = [m.end() for m in EQ.EQ.finditer(reply)][-1:]
    tail = reply[last[0]:].strip(" .") if last else ""
    return not (len(tail.split()) >= 3 and (EQ.figures(tail) or re.search(r"\b(?:hu|u|ha|a|m|ham|i|hai|wa|hawa)(?:ta|me|ja)(?:vuka|fika|fikia)\b|\bumezidi\b", tail)))


def engine_route(question, key=None, CH=None):
    """the engine that answers this question in production, or None. The writer never sees such a question (founder, 2026-12-29). Every part goes through the production router; a PAYE or SDL fact also counts, because the understanding step sends those topics to their engine when the router misses."""
    from chike import decomposition, routing
    for part in decomposition.decompose_query(question):
        x = routing.detect_intent(part)
        if x != "none":
            return x
    x = routing.detect_intent(question)
    if x != "none":
        return x
    topic = CH._key_topics().get(key) if CH and key else None
    return topic if topic in ("paye", "sdl") else None


# ---- names, dates, number words -----------------------------------------------------------------------------------------------------------------------------------------------------------------
_MONTHS = "januari februari machi aprili mei juni julai agosti septemba oktoba novemba desemba jumatatu jumanne jumatano alhamisi ijumaa jumamosi jumapili".split()
_WORDS = {"wili": "2", "mbili": "2", "tatu": "3", "nne": "4", "tano": "5", "sita": "6", "saba": "7", "nane": "8", "tisa": "9", "kumi": "10", "ishirini": "20", "thelathini": "30", "arobaini": "40", "hamsini": "50", "sitini": "60", "sabini": "70", "themanini": "80",
          "tisini": "90", "mia": "100", "elfu": "1000", "laki": "100000", "milioni": "1000000", "nusu": "0.5", "robo": "0.25"}
_WORD_RX = re.compile(r"\b(?:mi|ma|vi|wa|m)?(%s)\b" % "|".join(sorted(_WORDS, key=len, reverse=True)))


def from_nowhere(question, facts, reply):
    """the figures, number words, dates and names of a reply that neither the question nor a shown fact holds (founder, 2026-12-29); a proven equation result is allowed."""
    src = " ".join(list(facts) + [question])
    low, have = src.lower(), EQ.figures(src) | question_figures(question) | EQ.check(question, facts, reply)[0]
    out = ["figure " + x for x in sorted(EQ.figures(reply) - have)]
    heard = {m.group(1) for m in _WORD_RX.finditer(low)}
    out += ["number word " + m.group(0) for m in _WORD_RX.finditer(reply.lower()) if m.group(1) not in heard and _WORDS[m.group(1)] not in have]
    out += ["date " + x for x in re.findall(r"[a-z]+", reply.lower()) if x in _MONTHS and x not in low]
    words = set(re.findall(r"[a-z]+", low)) | {"tzs"}                                   # TZS is the currency sign of a figure, not a name
    for m in re.finditer(r"[A-Z][A-Za-z]+", reply):
        opens = not reply[:m.start()].strip() or reply[:m.start()].rstrip()[-1] in ".:;?!"
        if m.group(0).lower() not in words and not (opens and not m.group(0).isupper()):
            out.append("name " + m.group(0))
    return out


# ---- rows --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def shape(b, least):
    """the number of shown facts: the family's own, the author's, else a fixed hash in the design's proportions (the assembler may re-render a row at another shape to meet the exact 20.0%)."""
    if b["family"] in FIXED or "n" in b["opts"]:
        n = FIXED.get(b["family"]) or int(b["opts"]["n"])
        assert n >= least, (b["batch"], b["line"], "fewer shown facts than keys")
        return n
    p = DS.ABSTAIN_BY_SHAPE if not b["keys"] else DS.ANSWER_BY_SHAPE
    x, tot = V.H("shape|" + b["question"]) % sum(p.values()), 0
    for n in (1, 2, 3):
        tot += p[n]
        if x < tot:
            return max(n, least)


def make(J, BD, b):
    """-> (row, None) or (None, why no row can be made)."""
    T, CH, q = J.T, J.CH, b["question"]
    lost = [k for k in b["keys"] + b["missing_keys"] + b["opts"].get("shown", "").split(",") if k and k not in T]
    if lost:
        return None, "not a served fact: " + ",".join(lost)
    topic = b["topic"] or CH._key_topics().get(b["keys"][0])
    probe = {"id": V.norm(q), "question": q, "topic": topic, "qid": None, "source": "+".join(b["keys"] + b["missing_keys"])}
    waits = WT.load()
    avoid = set() if b["batch"].endswith("_01") else {k for k in T if R.sha(T[k]) in waits}           # from batch 02 on, no distractor is taken from T1's waiting list; the approved first batches keep the facts they were read with
    if b["keys"]:
        n = shape(b, len(b["keys"]))
        shown = list(b["keys"])
        for i, k in enumerate((CH.different_family_keys(probe, n - len(shown), "v21new", avoid) if n > len(shown) else []) or []):
            shown.insert(V.H("pos|%d|%s" % (i, q)) % (len(shown) + 1), k)
        if n > len(b["keys"]):
            r0 = V.H("rot|" + q) % n
            shown = shown[r0:] + shown[:r0]
    elif "shown" in b["opts"]:
        shown = b["opts"]["shown"].split(",")
        n = len(shown)
    else:
        n = shape(b, 1)
        shown = CH.different_family_keys(probe, n, "v21new", avoid) or []
    if len(shown) != n or len(set(shown)) != n:
        return None, "no different-topic distractor"
    facts, covers, count = [T[k] for k in shown], bool(b["keys"]), len(BD.ROWS)
    a = {"topic": topic, "ask_type": b["ask"], "source": "v21n:%s:%d" % (b["batch"], b["line"]), "template": "v21n:%s:%d" % (b["batch"], b["line"])}
    if b["family"] in SUB:
        a["sub_pattern"] = SUB[b["family"]]
    BD.add_answer(b["rule"], ["AN01", "AN02"] if covers else ["H01", "H04"], "C07" if covers else "C11" if b["family"] == "ABSTAIN_SCOPE_TRAP" else "C09", q, facts, covers, b["reply"], **a)
    row = BD.ROWS.pop()
    assert len(BD.ROWS) == count
    row.update(id="v21_" + R.sha("neww|%s|%s" % (b["family"], q))[:12], split="train", v21_family=b["family"], v21_origin="new", v21_from="%s:%d" % (b["batch"], b["line"]), v21_real_user=J.F.is_real_user(q, J.lex), v21_shape=n,
               v21_answering_key="+".join(b["keys"]) or None, v21_gate_read=False, fact_sha256=[R.sha(t) for t in facts])
    if b["pair"]:
        row["pair_id"] = b["pair"]
    row["v21_waiting"] = WT.keys_shown(row, waits)
    if not covers:
        fam = CH.row_family(probe)
        row["v21_same_topic_facts"] = [k for k in shown if CH.key_family(k) in (None, fam)]
    if "why" in b["opts"]:
        row["v21_group_rule"] = b["opts"]["why"]
    return row, None


def row_problems(J, BD, b, r):
    """the checks of one row alone."""
    q, rep, fam, T = b["question"], b["reply"], b["family"], J.T
    keyfacts = [T[k] for k in b["keys"]]
    # `not_verbatim` (every sentence is a sentence of an APPROVED STATEMENT) is the v17-v20 authoring rule; a v21 new reply is written against the shown index fact and must be GROUNDED in it (founder 2026-12-29, point 3: "still grounded, A17"). Every other row check stands.
    audits, why = J.why_not(r) + [x for x in BD.check_row(r) if x != "not_verbatim"], []
    if fam == "COMPUTE":
        p = compute_problem(q, r["facts"], rep)
        why += [p] if p else []
        if not p:                                                                       # "untraced" is production's checker and lists the figures the audit has just proved
            audits = [a for a in audits if not a.startswith("untraced:")]
        if lacks_conclusion(rep):
            why.append("the reply does not end with the conclusion asked for")
        e = engine_route(q, b["keys"][0], J.CH)
        if e:
            why.append("engine route: %s answers this question, the writer never sees it" % e)
    why += audits
    if rep:
        why += ["from nowhere: " + x for x in from_nowhere(q, r["facts"], rep)]
    if not b["keys"]:
        if rep:
            why.append("an abstain has no reply")
        if fam == "ABSTAIN_GROUP" and not b["opts"].get("why"):
            why.append("0g: the group's own rule is not named")
        if fam != "ABSTAIN_GROUP" and V.names_a_group(q):
            why.append("0g: the question names a group")
        for t in r["facts"]:
            fl = J.CH.set_flags(q, [t])["reasons"]
            if fl and J.key_of[t] in r["v21_same_topic_facts"]:
                why.append("a shown fact may answer (%s: %s)" % (J.key_of[t], ",".join(map(str, fl))))
        return why
    if any(V.topic_mismatch(r["topic"], k, J.CH) for k in b["keys"][:1]):
        why.append("topic_vs_reply")
    if fam in ("ANSWER_1F", "ANSWER_2F", "ANSWER_3F", "YES_NO", "TOPIC_FLOOR_IP") and len(b["keys"]) == 1 and V.multi_part(q, keyfacts, rep):
        why.append("multi_part")
    if fam == "YES_NO" and not re.match(r"(?:Ndiyo|Hapana)\b", rep):
        why.append("no yes/no lead")
    if fam == "PARTIAL":
        if len(re.findall("Sina taarifa", rep)) != 1 or not S1.search(rep):
            why.append("a PARTIAL carries exactly one missing-part line, at its end")
        body = S1.sub("", rep)
        if not body.strip():
            why.append("nothing is covered")
    elif "Sina taarifa" in rep:
        why.append("a missing-part line on a fully covered row")
    if fam in ("MULTI_LIMB", "TWIN") and len(b["keys"]) > 1:
        for k in b["keys"]:
            rest = [t for t in r["facts"] if t != T[k]]
            if rest and not lacks(J, BD, r, rep, rest):
                why.append("the reply does not need its fact " + k)
    return why


def lacks(J, BD, r, reply, facts):
    """does this set of facts fail to support the reply (a figure or a clause of it)?"""
    import v18_ground as GRD
    return not V.figures(reply) <= V.figures(" ".join(facts)) or bool(GRD.ungrounded(reply, facts, BD.sentences, BD._AUTHORED))


def problems(J, BD, batch, rows, others, answers=(), cells=()):
    """[(where, question, reason)]. `others` = every question outside these rows; `answers` = (facts, reply) of the rows already in the parts; `cells` = their (answering key, shape or 'Y')."""
    bad, texts = [], {V.norm(t) for t in others}
    mine = [V.norm(r["question"]) for r in rows]
    al = sorted(texts | set(mine))
    nb, ix = V.near_neighbours(al), {t: i for i, t in enumerate(al)}
    pairs, seen, per = collections.defaultdict(set), collections.defaultdict(list), collections.Counter(cells)
    for r, t in zip(rows, mine):
        pairs[t].add(r.get("pair_id") or r["id"])
    for f, a in answers:
        seen[frozenset(f)].append(RN.words(a))
    twin = {(r.get("pair_id"), r["v21_family"]): r for r in rows if r.get("pair_id")}
    for b, r, t in zip(batch, rows, mine):
        me = r.get("pair_id") or r["id"]
        near = [al[j] for j in nb.get(ix[t], ()) if al[j] in texts or pairs[al[j]] != {me}]
        why = (["exact_duplicate"] if t in texts or pairs[t] != {me} else []) + (["near_duplicate: " + min(near)] if near else [])
        why += (["eval_overlap"] if J.ev.hit(t) else []) + (["dev_overlap"] if V.qsha(t) in J.near_dev else []) + row_problems(J, BD, b, r)
        if b["keys"]:
            w, s = RN.words(b["reply"]), frozenset(r["facts"])
            if sum(V.jaccard(w, x) >= 0.8 for x in seen[s]) >= V.SAME_REPLY.get(len(s), 1):
                why.append("same_reply_same_facts")
            seen[s].append(w)
            if b["family"] in FIXED or b["family"] == "YES_NO":
                cell = (b["keys"][0], "Y" if b["family"] == "YES_NO" else r["v21_shape"])
                per[cell] += 1
                if len(b["keys"]) == 1 and per[cell] > (RN.YES_NO_PER_FACT if cell[1] == "Y" else V.PER_FACT[cell[1]]):
                    why.append("fact_cell_full")
        if b["family"] == "PARTIAL":
            full = twin.get((r["pair_id"], "TWIN"))
            rest = full["answer"][len(S1.sub("", b["reply"])):].strip() if full else ""
            if not rest or not lacks(J, BD, r, rest, r["facts"]):
                why.append("the shown facts do not lack the part it calls missing")
        if why:
            bad.append((r["v21_from"], r["question"], "; ".join(why)))
    return bad


def rows_of(name):
    with io.open(os.path.join(RN.DRAFTS, name), encoding="utf-8") as f:
        return [json.loads(ln) for ln in f]


def over_same_topic_share(rows):
    """B5 divides the 300 same-topic abstains: 60 carried, 120 group-specific, 120 ADJACENT / H08. The total alone would let one family take another's share (2026-12-29: 145 ADJACENT / H08 rows passed under it)."""
    out = []
    for fams, cap in SAME_TOPIC_SHARES.items():
        n = sum(bool(r.get("v21_same_topic_facts")) and r["v21_family"] in fams.split("+") for r in rows)
        if n > cap:
            out.append("same-topic abstains of %s: %d > %d" % (fams, n, cap))
    return out


def build(src=None):
    J = V.Judge()
    import build_dataset as BD
    batch, rows, bad = read_batches(src), [], []
    assert batch, "no authored writer batch"
    for b in batch:
        r, why = make(J, BD, b)
        if why:
            bad.append(("%s:%d" % (b["batch"], b["line"]), b["question"], why))
        rows.append(r)
    keep = [i for i, r in enumerate(rows) if r]
    batch, rows = [batch[i] for i in keep], [rows[i] for i in keep]
    reserve, renewed, und = RN.load_reserve(), rows_of("renewed_writer.jsonl"), rows_of("new_understand.jsonl")
    prior = [r for r in reserve + renewed if r["kind"] == "answer" and r["covers"]]
    bad += problems(J, BD, batch, rows, [r["question"] for r in V.load_rows() + reserve + renewed + und], [(r["facts"], r["answer"]) for r in prior],
                    [(r["v21_answering_key"], "Y" if r["v21_family"] == "YES_NO" else r["v21_shape"]) for r in prior])
    same = sum(bool(r.get("v21_same_topic_facts")) for r in rows)
    bad += [("-", "-", x) for x in over_same_topic_share(rows)]
    if same > SAME_TOPIC_CAP:
        bad.append(("-", "-", "same-topic abstains %d > %d" % (same, SAME_TOPIC_CAP)))
    count = collections.Counter(r["v21_family"] for r in reserve + renewed + rows)
    bad += [("-", "-", "%s is overfilled: %d of %d" % (f, count[f], DS.FAMILIES[f][1])) for f in count if DS.FAMILIES[f][0] != "understand" and count[f] > DS.FAMILIES[f][1]]
    if bad:
        for x in bad:
            sys.stderr.write("REFUSED %s | %s | %s\n" % x)
        sys.stderr.write("%d refused of %d\n" % (len(bad), len(batch)))
        raise SystemExit(1)
    order = {f: i for i, f in enumerate(DS.FAMILIES)}
    rows.sort(key=lambda r: (order[r["v21_family"]], r["id"]))
    fams = {}
    for f in DS.FAMILIES:
        x = [r for r in rows if r["v21_family"] == f]
        if x:
            tgt = DS.FAMILIES[f][1]
            real = sum(r["v21_real_user"] for r in reserve + renewed + rows if r["v21_family"] == f)
            fams[f] = {"new_drafts": len(x), "real_user": sum(r["v21_real_user"] for r in x), "by_shape": dict(sorted(collections.Counter(r["v21_shape"] for r in x).items())), "still_to_write": tgt - count[f], "still_real_user_min": max(0, V.need(tgt) - real)}
    rep = {"what": "v21 NEW writer drafts (scripts/qwen17/v21_new_writer.py); not in any dataset until their gate read", "rows": len(rows), "same_topic_abstains_to_read": same, "same_topic_cap": SAME_TOPIC_CAP, "families": fams}
    return {"new_writer.jsonl": R.lines(rows), "new_writer_report.json": json.dumps(rep, ensure_ascii=False, indent=1) + "\n"}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    files = build()
    if "--check" in argv:
        bad = [n for n, t in files.items() if not os.path.exists(os.path.join(RN.DRAFTS, n)) or io.open(os.path.join(RN.DRAFTS, n), encoding="utf-8", newline="").read() != t]
        print("OK: the committed new writer drafts are what the code writes" if not bad else "STALE: %s" % bad)
        return 1 if bad else 0
    for n, t in files.items():
        with io.open(os.path.join(RN.DRAFTS, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(files["new_writer_report.json"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
