# -*- coding: utf-8 -*-
"""EVERY ANSWER KEY OF THE 400 GATE QUESTIONS AGAINST THE FROZEN v21 INDEX (founder, 2026-12-29: "list conflicts like eval_076 ... for the founder's read before the re-judge"). Offline, no model, nothing is edited.

For each question the facts compared are the ten nearest facts of the frozen index (the recorded ranking of the V2 replay, `top10.final`) and any fact the key names. Six detectors, each a CANDIDATE finder; a person settles every one:
  A  value       the key states a figure (money, percent, period, day of the month, headcount) that no fact of the ten and not the question gives, while one of the four nearest gives another figure of the same kind; not listed when
                 it follows step by step (x, /, +, -) from the numbers of the question and the facts
  E  nearest     the key and the NEAREST fact both give figures of one kind (percent, period, day, headcount, USD) and share none
  F  due date    the key and a fact both date the same duty (VAT withholding, NSSF, WCF, PAYE, SDL, objection, VAT return, BRELA) and the key shares no date or period with it, or gives
                 one the fact denies (for NSSF and WCF, which have many deadlines, only the ten nearest facts)
  B  wrong value the key matches a `wrong_patterns` entry of a locked fact (scripts/check_locked_facts.py, with its negation rule)
  C  polarity    the key opens Ndiyo / Hapana and one of the four nearest facts answers a near-identical question with the opposite word
  D  separate    the key says two things are separate or both needed (tofauti, zote mbili) and a fact of the ten says they are one (ndiyo / ndio ... yenyewe, ni ile ile, hiyo hiyo), the shape of eval_076
A CLEAN LIST IS A LOWER BOUND (R21): a key can disagree with a fact in words none of the six reads. `verdicts.json` beside this file holds the reading of every candidate; a candidate without one is an error.
    python -X utf8 eval/controls/v21_gate_keys/check_gate_keys_v21.py             # rewrites candidates.json and docs/review/v21_gate_key_conflicts.md
    python -X utf8 eval/controls/v21_gate_keys/check_gate_keys_v21.py --check"""
import io
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
REPLAY = os.path.join(REPO, "eval", "controls", "v21_phase1", "retrieval_replay_v21_v2.json")
CANDIDATES, VERDICTS = os.path.join(HERE, "candidates.json"), os.path.join(HERE, "verdicts.json")
MANIFEST = os.path.join(REPO, "data", "source_documents", "MANIFEST.json")
SHEET = os.path.join(REPO, "docs", "review", "v21_gate_key_conflicts.md")
NEAR = 4

_N = r"\d[\d,]*(?:\.\d+)?"
_MULT = {"milioni": 10 ** 6, "million": 10 ** 6, "m": 10 ** 6, "bilioni": 10 ** 9, "billion": 10 ** 9, "b": 10 ** 9, "laki": 10 ** 5, "elfu": 1000, "k": 1000}
_WORDS = {"moja": 1, "mmoja": 1, "mbili": 2, "wawili": 2, "miwili": 2, "tatu": 3, "watatu": 3, "mitatu": 3, "nne": 4, "wanne": 4, "minne": 4, "tano": 5, "watano": 5, "mitano": 5, "sita": 6, "saba": 7, "nane": 8, "tisa": 9, "kumi": 10}
_W = "|".join(_WORDS)


def _num(s, mult=None):
    v = _WORDS.get(s.lower())
    return round((float(s.replace(",", "")) if v is None else v) * _MULT.get((mult or "").lower(), 1), 6)


def values(text):
    """{(kind, value)}. Kinds: money, usd, percent, days, months, years, hours, date (day of the month), staff."""
    t, out = text or "", set()
    for m in re.finditer(r"(TZS|TSh|Sh\.?|USD|dola)\s*(?:za Marekani\s*)?(milioni|bilioni|laki|elfu)?\s*(%s)\s*(milioni|million|bilioni|billion|laki|elfu|[MmKkBb])?\b" % _N, t):
        out.add(("usd" if m.group(1) in ("USD", "dola") else "money", _num(m.group(3), m.group(2) or m.group(4))))
    for m in re.finditer(r"\b(milioni|bilioni|laki|elfu)\s+(%s)" % _N, t):
        out.add(("money", _num(m.group(2), m.group(1))))
    for m in re.finditer(r"(?:asilimia|percent)\s*(%s|%s)\b|(%s)\s*%%" % (_N, _W, _N), t, re.I):
        out.add(("percent", _num(m.group(1) or m.group(2))))
    for kind, w in (("days", r"siku(?: za kazi)?"), ("months", r"(?:miezi|mwezi)"), ("years", r"(?:miaka|mwaka)"), ("hours", r"(?:saa|masaa)"), ("staff", r"(?:wafanyakazi|waajiriwa)")):
        for m in re.finditer(r"\b%s\s+(%s|%s)\b(?!\s*(?:%%|[Mm]ilioni))" % (w, _N, _W), t, re.I):
            out.add((kind, _num(m.group(1))))
    for m in re.finditer(r"\b(?:tarehe|siku ya)\s+(\d{1,2})\b(?!\s+(?:Jan|Feb|Mac|Apr|Mei|Jun|Jul|Ago|Sep|Okt|Nov|Des))", t):
        out.add(("date", _num(m.group(1))))
    return out


def worked(key, question, pool):
    """every number of the key that follows, step by step, from the question's numbers and the facts' figures (a percentage is applied as one). `6 x 700,000 + 9 x 500,000 = ...` is followed through its own intermediate numbers."""
    nums = lambda t: {_num(x) for x in re.findall(_N, t)} | {_num(x) for x in re.findall(r"\b(?:%s)\b" % _W, t, re.I)}      # noqa: E731
    known = {p[1] / 100 if p[0] == "percent" else p[1] for p in pool} | nums(question) | {p[1] for p in values(question)} | {12.0, 0.5, 0.25, 0.75, 1 / 3, 2 / 3}
    todo, moved = nums(key) | {p[1] for p in values(key)}, True
    todo -= known
    while moved and todo:
        moved = False
        for t in sorted(todo):
            near = lambda x: abs(x - t) <= 1e-6 * max(1, abs(t))                                                             # noqa: E731
            if any(near(a * b) or near(a + b) or near(a - b) or (b and near(a / b)) for a, b in itertools.product(sorted(known), repeat=2)) or any(near(a + b + c) or near((a - b) * c) for a, b, c in itertools.product(sorted(known), repeat=3)):
                known.add(t)
                todo.discard(t)
                moved = True
    return known


def lead(text):
    m = re.match(r"\W*(ndiyo|ndio|hapana)\b", text or "", re.I)
    return None if not m else ("hapana" if m.group(1).lower() == "hapana" else "ndiyo")


def fact_leads(text):
    """[(question sentence, answer lead)]: a fact that carries its own question ("Je, ...? Hapana. ...")."""
    return [(q, "hapana" if a.lower() == "hapana" else "ndiyo") for q, a in re.findall(r"([^.?!]*\?)\s*(Ndiyo|Ndio|Hapana)\b", text)]


_STOP = set("je ya wa na kwa la za cha ni au kama katika lazima hii hiyo huyo yangu wangu yake wake kuna gani nini si kwenye baada kabla ina ana mimi sisi nina tuna".split())


def content(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in _STOP and len(w) > 2}


def alike(a, b):
    a, b = content(a), content(b)
    return len(a & b) / max(1, min(len(a), len(b))) if min(len(a), len(b)) >= 2 else 0.0


SEPARATE = re.compile(r"\b(?:mbili tofauti|zote mbili|vyote viwili|ni tofauti|vitu viwili|tofauti na)\b", re.I)
SAME = re.compile(r"\b(?:ndiyo (?:TIN|namba|kitambulisho|hiyo)|ndio (?:TIN|namba)|ile ile|yule yule|hiyo hiyo|moja kwa moja huwa|hutumika kama|ni sawa na)\b", re.I)


DUE = re.compile(r"\b(?:ifikapo|kufikia|ndani ya|inapelekwa|inalipwa|yanapelekwa|kuwasilishwa|deadline|si tarehe|si siku)\b", re.I)
# the duty a deadline belongs to: a sentence and a fact are compared only when both name the same one
DUTIES = {"vat_withholding": r"withholding|zuio|kuzuia", "nssf": r"\bNSSF\b", "wcf": r"\bWCF\b", "paye": r"\bPAYE\b", "sdl": r"\bSDL\b", "objection": r"pingamizi", "vat_return": r"VAT return|ritani ya VAT|return ya VAT", "brela": r"\bBRELA\b|annual return"}


def due(text, about=""):
    """({duty: {(kind, value)}}, the same for values denied by "si") over the sentences that state a due date. A sentence naming several duties counts for the one named nearest before the figure;
    a sentence naming none counts for the one duty `about` (the question) names."""
    out, denied = {}, {}
    topic = [d for d, p in DUTIES.items() if re.search(p, about)]
    for s in re.split(r"(?<=[.?!;])\s+", text or ""):
        if not DUE.search(s):
            continue
        for m in re.finditer(r"\b(?:tarehe|siku ya|siku|mwezi|miezi)\s+(?:za kazi\s+)?(\d{1,3}|%s)\b" % _W, s, re.I):
            named = [(x.start(), d) for d, p in DUTIES.items() for x in re.finditer(p, s) if x.start() < m.start()] or [(-x.start(), d) for d, p in DUTIES.items() for x in re.finditer(p, s)] or ([(0, topic[0])] if len(topic) == 1 else [])
            v = values(m.group(0))
            if named and v:
                (denied if re.search(r"\bsi\s*$", s[:m.start()], re.I) else out).setdefault(max(named)[1], set()).update(v)
    return out, denied


def load():
    sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
    import check_locked_facts as C
    import eval_gate400 as G
    from scripts import v21_index_final as V
    keys, texts, _v = V.load_frozen()
    with io.open(REPLAY, encoding="utf-8") as f:
        top = json.load(f)["top10"]["final"]
    return G.load_questions(REPO), dict(zip(keys, texts)), top, C, C.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json"))


def candidates(rows, facts, top, C, locked):
    out = []
    for r in rows:
        q, key = r.get("question_sw") or r.get("question") or "", r.get("correct_answer_sw") or ""
        ks = [x[0] for x in top[r["id"]]]
        assert len(ks) >= NEAR, r["id"]
        qv, fv = values(q), {k: values(facts[k]) for k in ks}
        pool = qv.union(*fv.values())
        known = worked(key, q, pool)
        for v in sorted(values(key) - pool):
            rival = {k: sorted(x[1] for x in fv[k] if x[0] == v[0]) for k in ks[:NEAR]}
            rival = {k: x for k, x in rival.items() if x}
            if rival and v[1] not in known:
                out.append({"id": r["id"], "detector": "A", "key_says": "%s %s" % v, "facts": rival})
        near, kv = ks[0], values(key)
        for kind in sorted({v[0] for v in kv} & {"percent", "days", "months", "years", "hours", "date", "staff", "usd"}):
            mine, its = {v[1] for v in kv if v[0] == kind}, {v[1] for v in fv[near] if v[0] == kind}
            if its and not (mine & its) and not (mine <= {v[1] for v in qv if v[0] == kind}):
                out.append({"id": r["id"], "detector": "E", "key_says": "%s %s" % (kind, sorted(mine)), "facts": {near: sorted(its)}})
        mine = due(key, q)[0]
        for k in ks + [k for k in facts if k not in ks]:
            yes, no = due(facts[k])
            for duty in sorted(set(mine) & (set(yes) | set(no))):
                its = yes.get(duty, set()) | {("not " + a, b) for a, b in no.get(duty, set())}
                clash = mine[duty] & no.get(duty, set()) or (k in ks or duty not in ("nssf", "wcf")) and yes.get(duty) and not (mine[duty] & yes[duty])
                if clash:
                    out.append({"id": r["id"], "detector": "F", "key_says": "%s: %s" % (duty, ", ".join("%s %g" % v for v in sorted(mine[duty]))), "facts": {k: ", ".join("%s %g" % v for v in sorted(its))}})
        for f in C.check_pair({"id": r["id"], "answer_sw": key, "answer_en": ""}, locked):
            out.append({"id": r["id"], "detector": "B", "key_says": f["wrong_pattern"], "facts": {f["fact_key"]: f["correct"]}})
        for k in ks[:NEAR]:
            for fq, fl in fact_leads(facts[k]):
                if lead(key) and lead(key) != fl and alike(q, fq) >= 0.6:
                    out.append({"id": r["id"], "detector": "C", "key_says": lead(key), "facts": {k: "%s -> %s" % (fq.strip(), fl)}})
        if SEPARATE.search(key):
            for k in ks:
                if SAME.search(facts[k]):
                    out.append({"id": r["id"], "detector": "D", "key_says": SEPARATE.search(key).group(0), "facts": {k: SAME.search(facts[k]).group(0)}})
    return out


def audit():
    """(candidates, verdicts, problems): every candidate must be read, every verdict must rest on a fact of the frozen index and on the key as it is on disk."""
    rows, facts, top, C, locked = load()
    cand = candidates(rows, facts, top, C, locked)
    with io.open(VERDICTS, encoding="utf-8") as f:
        v = json.load(f)
    by, bad = {r["id"]: r for r in rows}, []
    with io.open(MANIFEST, encoding="utf-8") as f:
        man = json.load(f)["files"]
    read = set(v["conflicts"]) | set(v["not_conflicts"]) | set(v["reported_only"])
    bad += ["no reading: %s (%s)" % (i, ", ".join(sorted({x["detector"] for x in cand if x["id"] == i}))) for i in sorted({x["id"] for x in cand} - read)]
    for i, c in v["conflicts"].items():
        bad += ["%s: %s is not in the frozen index" % (i, k) for k in c["facts"] if k not in facts]
        if c["founder"] not in ("", "fix", "keep"):
            bad.append("%s: founder must be fix, keep or empty" % i)
        # the founder's rule of 2026-12-29: a key is fixed only on a quoted primary-source line; without one the row says why it is open
        if c["founder"] == "fix" and not c.get("quotes"):
            bad.append("%s: fixed without a quoted source line" % i)
        if c["founder"] == "" and not (c.get("open_because") or "").strip():
            bad.append("%s: open, and nothing says why" % i)
        for q in c.get("quotes", []):
            m = man.get(q["file"])
            if not m or (m["sha256"], m["edition"]) != (q["sha256"], q["edition"]) or not q["quote"].strip():
                bad.append("%s: %s is not in the manifest with this edition and hash" % (i, q["file"]))
        if not c["proposed_key"].strip() or c["proposed_key"] == by[i]["correct_answer_sw"]:
            bad.append("%s: no change proposed" % i)
        # the proposed key must not itself trip a wrong pattern of a locked fact, unless the old key or the fact it comes from trips the same one (a pattern written for another subject) or the row says why
        for f in C.check_pair({"id": i, "answer_sw": c["proposed_key"], "answer_en": ""}, locked):
            same = [by[i]["correct_answer_sw"]] + [facts[k] for k in c["facts"] if k in facts]
            if f["wrong_pattern"] != c.get("pattern_ok", {}).get("pattern") and not any(re.search(f["wrong_pattern"], t, re.I) for t in same):
                bad.append("%s: the proposed key matches the wrong pattern %r of %s" % (i, f["wrong_pattern"], f["fact_key"]))
    return cand, v, by, facts, bad


def sheet(cand, v, by, facts):
    found = {i: "".join(sorted({x["detector"] for x in cand if x["id"] == i})) for i in v["conflicts"]}
    open_, fixed = [i for i, c in v["conflicts"].items() if not c["founder"]], [i for i, c in v["conflicts"].items() if c["founder"] == "fix"]
    L = ["# Gate answer keys that disagree with the frozen v21 index", "",
         "**State (founder's rule, 2026-12-29: a key is changed only on a quoted line of a primary source): %d fixed with a quote, %d open for the advisor.** Open: %s." % (len(fixed), len(open_), ", ".join(open_) or "none"), "",
         "**For the founder's read, before the live re-judge.** All 400 answer keys were compared with the 389 frozen facts: six mechanical checks (%d hits on %d questions), then a full read of every key beside its two nearest facts. "
         "**%d keys disagree with the index.** The other %d questions the checks hit are not conflicts. The gate files are not edited: approved fixes go into a separate file that the re-judge and stage 2 both load, so the live system and v21 are graded by the same keys." % (len(cand), len({x["id"] for x in cand}), len(v["conflicts"]), len({x["id"] for x in cand} - set(v["conflicts"]))), "",
         "A clean row is not a proof: a disagreement worded in a way neither the checks nor the read caught can remain.", "",
         "**How to settle an open row:** a source line that supports a key (\"fix\"), or \"keep\" for the old key. The re-judge refuses to run until every row has an answer.", "",
         "| id | state | the key says | the index says | fact |", "|---|---|---|---|---|"]
    L += ["| %s | %s | %s | %s | `%s` |" % (i, c["founder"] or "**OPEN**", c["key_says"], c["fact_says"], "`, `".join(c["facts"])) for i, c in v["conflicts"].items()]
    L += ["", "## Each one in full", ""]
    for i, c in v["conflicts"].items():
        L += ["### %s" % i, "", "- **Question:** %s" % by[i]["question_sw"], "- **Old key:** %s" % by[i]["correct_answer_sw"], "- **Proposed key:** %s" % c["proposed_key"]]
        L += ["- **Index, `%s`:** %s" % (k, facts[k]) for k in c["facts"]]
        L += ["- **Source line, `%s` (%s):** \"%s\"" % (q["file"], q["edition"], q["quote"]) for q in c.get("quotes", [])]
        L += ["- **Why it is open:** %s" % c["open_because"]] if c.get("open_because") else []
        L += ["- **Note:** %s" % c["note"]] if c["note"] else []
        L += ["- **Found by:** %s" % ("check " + ", ".join(found[i]) if found[i] else "the read only"), "- **Founder:** %s" % (c["founder"] or "(open)"), ""]
    L += ["## No answer needed", ""] + ["- **%s:** %s" % x for x in v["reported_only"].items()]
    return "\n".join(L) + "\n"


def main(argv):
    cand, v, by, facts, bad = audit()
    out = {CANDIDATES: json.dumps({"frozen_facts": len(facts), "questions": len(by), "candidates": cand}, ensure_ascii=False, indent=1) + "\n", SHEET: sheet(cand, v, by, facts)}
    for p, text in out.items():
        if "--check" in argv:
            with io.open(p, encoding="utf-8", newline="") as f:
                bad += [] if f.read() == text else ["%s is stale: run this script" % os.path.relpath(p, REPO)]
        elif not bad:
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
    print("candidates %d on %d questions | conflicts %d (open %d) | problems %d" % (len(cand), len({x["id"] for x in cand}), len(v["conflicts"]), sum(not c["founder"] for c in v["conflicts"].values()), len(bad)))
    for b in bad:
        print("  PROBLEM", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
