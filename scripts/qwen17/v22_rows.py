# -*- coding: utf-8 -*-
"""Shared by the v22 row builders: which facts are under review, how a writer row is made from a v21 row, and the picker of the HARD ABSTAINS (founder, 2026-12-31). No model, no file written.

THE PICK. A v21 abstain question that shows only other-topic facts gets ONE fact on its own topic: the highest-ranked in the live search order that
  (1) is not under review, not already shown and not used MAX_USE times,
  (2) passes the non-answering rule (non_answering.Checker.fact_ok), and
  (3) is not the answering fact, or a sibling of it, of any of the NEAREST ANSWERED training questions (nearest by the live embedder and nearest by words), and
  (4) shares no FIGURE (a rate, amount, day, period or headcount) with one of those answering facts.
(3) was added after a trial on 2026-12-31: of 48 picks that passed (1) and (2) alone, 11 answered the question or could not be ruled out, because most abstain rows do not record which fact would answer them.
(4) was added the same day after the assistant read the first 160 picks made with (1) to (3): 11 clearly answered the question IN PASSING ("kiwango cha SDL" got a worked example that says 3.5%). Each refusal is counted by its reason."""
import collections
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
TRAIN = os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl")
OUT = os.path.join(REPO, "docs", "v22_new_rows")
UNDER_REVIEW = frozenset(("efd_device_failure_steps", "OSHA_safety_officer_threshold", "vat_standard_rate", "vat_reduced_rates", "risk_assessment_frequency"))      # founder, 2026-12-31: no row of batches 1-8 may show one of these
MAX_USE = 6
PER_BATCH = {1: 11, 2: 20, 3: 9}
REAL_SHARE = 0.45
WORD_NEAREST = 5
ABSTAIN_REPLY = '{"covers": false, "answer": ""}'


def sha(s):
    return hashlib.sha256((s if isinstance(s, bytes) else s.encode("utf-8"))).hexdigest()


def order(*a):
    return sha("|".join(map(str, a)))


def read_train(path=TRAIN):
    """(rows, sha256 of the file)"""
    with open(path, "rb") as f:
        raw = f.read()
    return [json.loads(x) for x in raw.decode("utf-8").splitlines() if x], sha(raw)


def digest(row):
    """a verdict belongs to this text: the question, the shown facts in order, and for a pair the answered half."""
    return sha(json.dumps([row["question"], [sha(f) for f in row["facts"]], row.get("pair_of")], ensure_ascii=False))


def user_message(question, facts):
    return "Swali: %s\n\nUKWELI ULIOTHIBITISHWA (tumia hivi TU):\n%s\n\nToa JSON." % (question, "\n".join("%d. %s" % (i, f) for i, f in enumerate(facts, 1)))


def writer_row(base, question, facts, covers, answer, **extra):
    """a writer row in the exact form of `base`, a v21 writer row of the same number of facts or not."""
    assert base["messages"][1]["content"] == user_message(base["question"], base["facts"]), "the prompt form changed: %s" % base["id"]
    r = {k: base[k] for k in ("category", "history_len", "kind", "origin", "register", "split", "topic") if k in base}
    reply = json.dumps({"covers": covers, "answer": answer}, ensure_ascii=False)
    r.update(id="v22_" + sha(question + "\n" + "\n".join(facts))[:12], question=question, facts=list(facts), fact_sha256=[sha(f) for f in facts], covers=covers, answer=answer, ask_type="other", v21_shape=len(facts), v22_from=base["id"],
             messages=[dict(base["messages"][0]), {"role": "user", "content": user_message(question, facts)}, {"role": "assistant", "content": reply}])
    r.update(extra)
    return r


# ---------------------------------------------------------------- the hard-abstain picker
def words(s):
    return frozenset(w.strip("?,.():;\"'").lower()[:6] for w in s.split() if len(w) > 2)


def answered(rows):
    """[(id, question, answering keys)] of every single-turn writer row whose reply answers."""
    return [(r["id"], r["question"], tuple(r["v21_answering_key"].split("+"))) for r in rows if r["kind"] == "answer" and r.get("covers") and r.get("v21_answering_key")]


def pool(rows, by_text, topic_of, under_review=UNDER_REVIEW):
    """the v21 abstain rows that show only other-topic facts and none under review."""
    out = []
    for r in rows:
        if r["kind"] == "answer" and r.get("v21_family", "").startswith("ABSTAIN") and not r.get("history_len"):
            ks = [by_text[f] for f in r["facts"]]
            if not set(ks) & under_review and all(topic_of.get(k) != r["topic"] for k in ks):
                out.append(r)
    return out


def word_nearest(question, ans, n=WORD_NEAREST):
    w = words(question)
    top = sorted(ans, key=lambda a: (-len(w & a[2]) / (len(w | a[2]) or 1), a[0]))[:n]
    return [k for a in top for k in a[1]]


def refused_by_neighbours(key, neighbours, sibling, family):
    return any(key == n or family(key) == family(n) or sibling(key, n) for n in neighbours)


_UNIT = r"(asilimia|siku|miezi|mwezi|miaka|mwaka|saa|wafanyakazi|watu|wakurugenzi|sekta|tarehe|wiki)"
_MONTH = "januari|februari|machi|aprili|mei|juni|julai|agosti|septemba|oktoba|novemba|desemba"


def figures(text):
    """the figures a fact states, each with its unit: ("asilimia", "3.5"), ("wafanyakazi", "10"), ("januari", "1"), ("mfanyakazi", "kwanza"), or ("n", "11000000") for an amount. A Government Notice number is not one."""
    t = re.sub(r"\bgn\s?(?:no\.?\s?)?\d+\w*", "", text.lower())
    t = re.sub(r"(\d[\d,.]*\d|\d)\s?%", r"asilimia \1", t)
    out = {(u, n.replace(",", "")) for u, n in re.findall(r"\b" + _UNIT + r"\s+(?:ya\s+|wa\s+)?(\d[\d,.]*\d|\d)", t)}
    out |= {("n", n.replace(",", "")) for n in re.findall(r"\d{1,3}(?:,\d{3})+", t)}
    out |= {(m, d) for d, m in re.findall(r"\b(\d{1,2}) (%s)\b" % _MONTH, t)}
    return out | {(u, "kwanza") for u in re.findall(r"(\w+) [wy]a kwanza", t)}


def refusal(row, key, neighbours, ctx, used):
    """why this same-topic fact may not be picked, or None. The two rules of 2026-12-31 come last, so their counts are what they refuse beyond the older ones."""
    if key in UNDER_REVIEW:
        return "under_review"
    if used[key] >= MAX_USE:
        return "used_up"
    if not ctx["fact_ok"](row["question"], key, None, row.get("source")):
        return "word_rule"
    if refused_by_neighbours(key, neighbours, ctx["sibling"], ctx["family"]):
        return "answers_a_near_question"
    mine = figures(ctx["T"][key])
    if any(mine & figures(ctx["T"][n]) for n in neighbours if n in ctx["T"]):
        return "states_the_same_figure"
    return None


def pick(row, ranked, neighbours, ctx, used):
    """(key, search rank, {reason: same-topic facts ranked above it that were refused}) or None. `ctx`: T, topic_of, by_text, fact_ok, sibling, family."""
    shown, why = {ctx["by_text"][f] for f in row["facts"]}, collections.Counter()
    for n, key in enumerate(ranked, 1):
        if ctx["topic_of"].get(key) != row["topic"] or key in shown:
            continue
        no = refusal(row, key, neighbours, ctx, used)
        if no:
            why[no] += 1
            continue
        return key, n, dict(why)
    return None

NEVER_PICK = ("gn487a_shareholder_vs_operator_distinction",)      # founder with the advisor, 2027-01-01: it partly answers any question about a foreign-owned or foreign-partnered company (01#7, 10#11, 12#34)


def hard_abstains(rows, ranks, ans_key, ctx, batches=(1, 2, 3, 4), held_out=(), before=(), max_rank=None, screened=None, elsewhere=None, per_batch_elsewhere=0, never=NEVER_PICK):
    """{batch: [row]}. For batches 9-13 (advisor's rules, 2026-12-31): `before` = the rows of batches 1-4 (their questions are taken, their facts count as used); `max_rank` = a pick ranked lower in the live search is too far from the question to be a neighbouring point; `screened` = {question id: [keys refused after reading]}; `elsewhere(q)` with `per_batch_elsewhere` caps other-country and Zanzibar questions. `ranks`: {id: {"facts": [key, ..], "answered": [answered row id, ..]}} from the CPU cell; `ans_key`: {answered row id: keys}. A question without a rank raises: a half-ranked pool is not a pool."""
    P = [r for r in pool(rows, ctx["by_text"], ctx["topic_of"]) if r["id"] not in held_out]
    missing = [r["id"] for r in P if r["id"] not in ranks]
    if missing:
        raise ValueError("%d questions have no search rank" % len(missing))
    wa = [(i, k, words(q)) for i, q, k in answered(rows)]
    used, topics, taken, out, place = collections.Counter(r["v22_picked"] for r in before), collections.Counter(), {r["v22_replaces"] for r in before}, {}, collections.Counter()
    screened, no_pick = screened or {}, set()
    for b in batches:
        out[b], away = [], 0
        for k, n in PER_BATCH.items():
            real = -(-n * int(REAL_SHARE * 100) // 100)
            for wanted, m in ((True, real), (False, n - real)):
                free = [r for r in P if r["v21_shape"] == k and bool(r["v21_real_user"]) == wanted and r["id"] not in taken | no_pick]
                for _ in range(m):
                    while True:
                        if not free:
                            raise ValueError("no question left for %d facts, real user %s" % (k, wanted))
                        r = min(free, key=lambda r: (topics[r["topic"]], order("v22 hard", r["id"])))
                        free.remove(r)
                        if elsewhere and elsewhere(r["question"]) and away >= per_batch_elsewhere:
                            continue
                        nb = [x for i in ranks[r["id"]]["answered"] for x in ans_key[i]] + word_nearest(r["question"], wa)
                        got = pick(r, [f for f in ranks[r["id"]]["facts"][:max_rank] if f not in never and f not in screened.get(r["id"], ())], nb, ctx, used)
                        if got:
                            break
                        no_pick.add(r["id"])
                    key, rank, why = got
                    used[key] += 1
                    topics[r["topic"]] += 1
                    taken.add(r["id"])
                    away += bool(elsewhere and elsewhere(r["question"]))
                    at = place[k] % k
                    place[k] += 1
                    facts = list(r["facts"])
                    facts[at] = ctx["T"][key]
                    out[b].append(writer_row(r, r["question"], facts, False, "", v21_family="ABSTAIN_ADJACENT", v21_real_user=bool(r["v21_real_user"]), v21_answering_key=None, source=r.get("source"),
                                             v22_kind="hard_abstain", v22_picked=key, v22_picked_place=at + 1, v22_search_rank=rank, v22_refused_above=sum(why.values()), v22_refused_why=why, v22_replaces=r["id"], v22_batch=b))
    return out


def context():
    """the real index, topics and rule (offline)."""
    import non_answering as NA
    import v21_index as X
    T, c = X.load(), X.checker()
    return {"T": T, "by_text": {t: k for k, t in T.items()}, "topic_of": c._key_topics(), "fact_ok": c.fact_ok, "sibling": NA.sibling, "family": NA.family, "checker": c}
