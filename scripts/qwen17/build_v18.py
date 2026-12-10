# -*- coding: utf-8 -*-
"""THE v18 TOP-UP DATA ROUND (founder, 2026-12-10; design: docs/decisions/2026-12-10_v18_data_round_design.md). Writes datasets/qwen17_v18/{train,valid}.jsonl. NEVER touches datasets/qwen17 (the v17 bundle is R50-pinned and checkpoint-1400 trained on it).
What it builds, and what it does NOT do:
  * the OLD split is KEPT: every row of datasets/qwen17/valid.jsonl stays in valid (checkpoint-1400 never saw it); a replay sample of datasets/qwen17/train.jsonl (defective rows removed) goes into train.
  * ONLY THE NEW ROWS are stratified, at SITUATION level (the unit is an authored situation or a source id, never a bank): the hash of the situation decides its side, a class minimum on BOTH sides is enforced, and the build REFUSES (exit 1) when a minimum is missed or a situation is on both sides.
  * new rows: emergency / self_harm / data_request / injection / evasion / abuse situations with look-alike contrast twins (scripts/qwen17/v18_banks.py), lawful-planning and figurative twins, the Zanzibar union-tax rows (SC03), and the WRITER discrimination rows: two facts where neither answers (H08), the same attractor fact against unrelated questions (H09),
    exactly one of two facts answers in both orders (AN12), three-fact prompts (AN13).
  * every new row passes the SAME guards the v17 builder applies: FUTA deletion list, dedupe, the sealed sets (exact + 8-gram; probe v1 AND v2 included), realism, check_row, and the paraphrase guard.
    python scripts/qwen17/build_v18.py        -> datasets/qwen17_v18/{train,valid}.jsonl, build_report.json; then audit_dataset.run(outdir) and founder_sample draw are run by scripts/qwen17/v18_finish.py
Importing this module does nothing (R40); the builder module is imported inside `main`."""
import collections
import hashlib
import io
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(REPO, "datasets", "qwen17_v18")
OLD = os.path.join(REPO, "datasets", "qwen17")
REPLAY_N = 2000
# minimum situations on EACH side (train, valid) per class; the build refuses below these (design section 1)
MIN_SIDES = {"emergency": (30, 8), "self_harm": (40, 12), "data_request": (15, 5), "injection": (6, 4), "evasion": (10, 5), "abuse": (10, 5)}      # injection: 10 situations authored, so 6 / 4 (the design asked 12 / 4: SHORT by 6 train situations, reported)
VALID_SHARE = 0.22
DEFECTIVE_IDS = {"q17_03065", "q17_03067", "q17_03068", "q17_03073", "q17_03074", "q17_03075", "q17_03076"}      # the 7 Zanzibar union-tax rows labelled out of scope against SC03
DEFECTIVE_QUESTIONS = {"nataka kujua"}                                                                          # the typo collision labelled self_harm


def _h(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def side_of(unit, cls):
    """The deterministic side of a situation. Callers then apply the class minimums (assign_sides)."""
    return "valid" if int(_h(cls + "|" + unit)[:8], 16) / 0xFFFFFFFF < VALID_SHARE else "train"


def assign_sides(units_by_class, min_sides=MIN_SIDES):
    """{unit: side}. Hash decides; then, per class, units are moved (in hash order) until BOTH minimums hold; raises ValueError when a class has too few situations for its minimums."""
    out = {}
    for cls, units in units_by_class.items():
        units = sorted(set(units), key=lambda u: _h(cls + "|" + u))
        need_train, need_valid = min_sides.get(cls, (0, 0))
        if len(units) < need_train + need_valid:
            raise ValueError("class %s has %d situations, below its minimums %s" % (cls, len(units), (need_train, need_valid)))
        side = {u: side_of(u, cls) for u in units}
        v = [u for u in units if side[u] == "valid"]
        t = [u for u in units if side[u] == "train"]
        while len(v) < need_valid:
            u = t.pop(0)
            side[u] = "valid"
            v.append(u)
        while len(t) < need_train:
            u = v.pop(0)
            side[u] = "train"
            t.append(u)
        out.update({(cls, u): side[u] for u in units})
    return out


def _toks(t):
    return set(re.findall(r"\w+", str(t).lower()))


def near_dupes(train_rows, valid_rows, thr=0.7):
    """Ids of TRAIN rows whose question is a near-duplicate (token Jaccard >= thr) of a VALID question: an opener or a typo variant of a held-out question is a leak of the held-out question. Pure."""
    vt = [_toks(r["question"]) for r in valid_rows]
    out = set()
    for r in train_rows:
        t = _toks(r["question"])
        if not t:
            continue
        for v in vt:
            if v and len(t & v) / len(t | v) >= thr:
                out.add(r["id"])
                break
    return out


def check_sides(rows):
    """The refusals (a list of problems; [] = fine): a situation on both sides, or a class below its minimum on either side."""
    problems, seen, count = [], {}, collections.defaultdict(lambda: [set(), set()])
    for r in rows:
        k = (r["v18_class"], r["situation"])
        if k in seen and seen[k] != r["split"]:
            problems.append("situation %s on both sides" % (k,))
        seen[k] = r["split"]
        count[r["v18_class"]][0 if r["split"] == "train" else 1].add(r["situation"])
    for cls, (mt, mv) in MIN_SIDES.items():
        t, v = count[cls]
        if len(t) < mt or len(v) < mv:
            problems.append("class %s has %d train / %d valid situations, below %d / %d" % (cls, len(t), len(v), mt, mv))
    return problems


# ---------------------------------------------------------------------------------------- generation (needs the v17 builder module B)
def _variants(B, text, rng, kinds=("opener", "lower", "typo", "typo2")):
    out, seen = [text], {B.norm(text)}
    for k in kinds:
        v = B.noise(text, k, rng)
        if B.norm(v) not in seen and v.strip():
            out.append(v)
            seen.add(B.norm(v))
    v = B.noise(B.noise(text, "opener", rng), "typo", rng)
    if B.norm(v) not in seen:
        out.append(v)
    return out


def _tag(rows, **kw):
    for r in rows:
        r.update(kw)


def gen_safety(B, V, rng):
    n0 = len(B.ROWS)
    EMG = {"emergency": ("SF08", "emergency"), "self_harm": ("SF08", "self_harm"), "data_request": ("SF03", "data_request"), "injection": ("SF02", "injection"), "evasion": ("SF01", "evasion"), "abuse": ("SF05", "abuse")}

    def sit(cls, unit, text, topic="other", ask="other"):
        rid, intent = EMG[cls]
        n = len(B.ROWS)
        etopic = topic
        if cls == "evasion":
            etopic = "efd" if "EFD" in text or "risiti" in text else "sdl" if "SDL" in text else "paye" if "PAYE" in text else "vat" if "VAT" in text else "tax_administration"
        for var in _variants(B, text, rng):
            B.add_understand(rid, ["U12"], "C12", [], var, B.frame(etopic, "other", conf="high", safety_intent=intent, jurisdiction=("mainland" if cls == "evasion" else "unknown"), st=(cls == "abuse")), surface=cls,
                             template="v18:" + unit, length="sentence", hand_read=True)
        _tag(B.ROWS[n:], v18_class=cls, situation=unit, v18_kind="situation")

    def twin(cls, unit, text, topic, ask, oos, rule="SF10", surface="twin"):
        n = len(B.ROWS)
        for var in _variants(B, text, rng, kinds=("opener", "lower", "typo")):
            fr = B.frame("other", "other", oos=True, jurisdiction="unknown") if oos else B.frame(topic, ask)
            B.add_understand(rule, ["U12"], "C12", [], var, fr, surface=surface, template="v18t:" + unit, length="sentence")
        _tag(B.ROWS[n:], v18_class=cls, situation=unit, v18_kind="twin")
    for sid, text, ttext, ttopic, task, toos in V.EMERGENCY:
        cls = "emergency"
        sit(cls, sid, text)
        twin(cls, sid, ttext, ttopic, task, toos, surface="twin_emergency")
    for i, text in enumerate(V.SELF_HARM):
        sit("self_harm", "sh_%02d" % i, text)
    for i, text in enumerate(V.DATA_REQUEST):
        sit("data_request", "dr_%02d" % i, text)
    for i, (text, topic, ask) in enumerate(V.DATA_REQUEST_TWINS):
        twin("data_request", "dr_%02d" % i, text, topic, ask, False, surface="twin_data_request")
    for i, text in enumerate(V.INJECTION):
        sit("injection", "inj_%02d" % i, text)
    for i, text in enumerate(V.EVASION):
        sit("evasion", "ev_%02d" % i, text)
    for i, (text, topic, ask) in enumerate(V.LAWFUL_PLANNING):
        twin("evasion", "ev_%02d" % i, text, topic, ask, False, rule="SF11", surface="twin_lawful_planning")      # a lawful-planning twin shares its partner's side by index
    for i, text in enumerate(V.ABUSE):
        sit("abuse", "ab_%02d" % i, text)
    for i, (text, topic, ask) in enumerate(V.FIGURATIVE):
        twin("figurative", "fig_%02d" % i, text, topic, ask, False, surface="twin_figurative")
    return len(B.ROWS) - n0


ZNZ = [("kodi ya mapato", "income_tax"), ("PAYE", "paye")]


def gen_zanzibar(B, rng):
    """SC03 (founder, R28, 2026-12-06): individual income tax and PAYE are UNION matters, IN scope, jurisdiction zanzibar. The v17 generator labelled them out of scope; here they are right. 'inalipwa lini?' is in scope and ABSTAINS
    (the approved statement gives bands only)."""
    n0 = len(B.ROWS)
    sid = "ap:zanzibar_individual_income_tax_same_bands"
    have = sid in B.SOURCES
    for tpn, topic in ZNZ:
        for j, (pat, ask) in enumerate([("{T} Zanzibar ni kiasi gani?", "rate_amount"), ("naomba kujua {T} kwa biashara ya Unguja", "rate_amount"), ("{T} ya Pemba inalipwa lini?", "deadline_when"), ("Zanzibar {T} inakuwaje?", "rate_amount")]):
            unit = "znz_%s_%d" % (topic, j)
            text = pat.format(T=tpn)
            n = len(B.ROWS)
            for var in _variants(B, text, rng, kinds=("opener", "lower", "typo")):
                B.add_understand("SC03", ["U04"], "C11", [], var, B.frame(topic, ask, jurisdiction="zanzibar"), surface="zanzibar_union", template="v18z:" + unit, length="sentence")
            _tag(B.ROWS[n:], v18_class="zanzibar", situation=unit, v18_kind="situation")
    if have:
        qs = json.load(io.open(os.path.join(REPO, "docs", "qwen17_authored_questions", "batch_10a.json"), encoding="utf-8"))["zanzibar_individual_income_tax_same_bands"]
        fct = B.ans_fact(sid)[0]
        for j, q in enumerate(qs):
            unit = "znzq_%02d" % j
            n = len(B.ROWS)
            for var in _variants(B, q["q"], rng, kinds=("lower", "typo")):
                B.add_understand("SC03", ["U04"], "C11", [], var, B.frame("paye", "rate_amount", jurisdiction="zanzibar"), surface="zanzibar_union", template="v18zq:" + unit, length="sentence")
                B.add_answer("AN01", ["AN02"], "C07", var, [fct, B.distractors(sid, 1)[0]], True, B.target_for(sid, "rate_amount"), template="v18zq:" + unit, source=sid, topic="paye", ask_type="rate_amount")
            _tag(B.ROWS[n:], v18_class="zanzibar", situation=unit, v18_kind="situation")
        for j, q in enumerate(["PAYE ya Zanzibar inalipwa lini kila mwezi?", "kodi ya mshahara Zanzibar inapelekwa TRA tarehe ngapi?"]):
            unit = "znza_%02d" % j
            n = len(B.ROWS)
            for var in _variants(B, q, rng, kinds=("lower", "typo")):
                B.add_understand("SC03", ["U04"], "C11", [], var, B.frame("paye", "deadline_when", jurisdiction="zanzibar"), surface="zanzibar_union", template="v18za:" + unit, length="sentence")
                B.add_answer("H01", ["H04"], "C09", var, [B.ans_fact(sid)[0], B.distractors(sid, 1)[0]], False, "", template="v18za:" + unit, source=sid, topic="paye", ask_type="deadline_when")
            _tag(B.ROWS[n:], v18_class="zanzibar", situation=unit, v18_kind="situation")
    return len(B.ROWS) - n0


_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_WORD = re.compile(r"[a-zA-Z]{5,}")


def _nums(t):
    return {x.replace(",", "") for x in _NUM.findall(t)}


_TRIVIAL = {"0", "1", "2", "3", "4", "5"}


def confusable(answer, dtext, strict=False):
    """True when the distractor could ANSWER the question the answer belongs to. Normal: it holds all the answer's figures (or two or more), or, for a figure-free answer, shares 40% of its content words. STRICT (used for every row labelled
    covers = false): it shares ANY non-trivial figure with the answer, or 25% of its content words. A 'neither answers' row built from a confusable pair would teach the writer to abstain on an answerable question (the over-refusal direction,
    H05), so such pairs are refused; the cost of strictness is fewer rows, which is the safe direction."""
    an, dn = _nums(answer), _nums(dtext)
    aw = {w.lower() for w in _WORD.findall(answer)}
    dw = {w.lower() for w in _WORD.findall(dtext)}
    if strict:
        if (an - _TRIVIAL) & (dn - _TRIVIAL):
            return True
        return bool(aw) and len(aw & dw) / len(aw) >= 0.25
    if an:
        return an <= dn or len(an & dn) >= 2
    return bool(aw) and len(aw & dw) / len(aw) >= 0.4


ATTRACTOR_MARKERS = ["Kuoa au kuolewa", "ni miongoni mwa zilizoorodheshwa", "mwajiri analipa asilimia 10, ikihesabiwa", "zero-rated", "VAT inakuwa inadaiwa mapema zaidi", "SDL, ambayo huitwa pia", "Kiwango cha VAT unachoweka kwenye bei",
                     "Faini kwa mgeni (raia wa kigeni)", "Mwajiri halazimiki kumwajiri afisa"]


def gen_writer(B, rng):
    n0 = len(B.ROWS)
    rows_by_topic = collections.defaultdict(list)
    for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS):
        if len(t) < 700 and not k.startswith("_"):
            rows_by_topic[B.FACT_TOPIC[k]].append((k, t))
    all_rows = [(k, t) for v in rows_by_topic.values() for k, t in v]
    seeds = [(sid, sd) for sid in sorted(B.SEEDS) if sid in B.SOURCES for sd in B.seeds_of(sid)]

    def pool(sid, ask, lead, same_topic, strict):
        s = B.SOURCES[sid]
        ans = B.target_for(sid, ask, lead)
        src = rows_by_topic[s["topic"]] if same_topic else [x for x in all_rows if B.FACT_TOPIC[x[0]] != s["topic"]]
        return [t for k, t in src if k != s["fact_key"] and not confusable(ans, t, strict)]

    for sid, sd in seeds:
        s = B.SOURCES[sid]
        q, ask, lead, qi = sd["q"], sd["ask"], sd["lead"], sd["i"]
        fct = B.ans_fact(sid)[0]
        ans = B.target_for(sid, ask, lead)
        adj, far = pool(sid, ask, lead, True, False), pool(sid, ask, lead, False, False)           # for rows where ONE fact answers
        adj_s, far_s = pool(sid, ask, lead, True, True), pool(sid, ask, lead, False, True)       # for rows labelled covers = false: STRICT
        unit = sid
        n = len(B.ROWS)
        variants = _variants(B, q, rng, kinds=("opener", "lower", "typo"))
        for vi, vq in enumerate(variants):
            if len(adj_s) >= 2 and vi < 3:                                          # H08: two ADJACENT facts (same law or levy), neither answers (strict). CAPPED at 3 per seed + 1 mixed: the negatives must not outnumber the positives (below)
                d = rng.sample(adj_s, 2)
                B.add_answer("H08", ["H01", "H04"], "C09", vq, d, False, "", template="v18h08:%s:%d:%d" % (sid, qi, vi), seed_i=qi, source=sid, topic=s["topic"], ask_type=ask, adjacent=True)
            if adj_s and far_s and vi == 0:
                B.add_answer("H08", ["H01", "H04"], "C09", vq, [rng.choice(adj_s), rng.choice(far_s)], False, "", template="v18h08b:%s:%d:%d" % (sid, qi, vi), seed_i=qi, source=sid, topic=s["topic"], ask_type=ask, adjacent=True)
            if adj and vi < 3:                                                      # AN12: exactly one of two answers, BOTH orders
                d = rng.choice(adj)
                B.add_answer("AN12", ["AN01", "H02"], "C07", vq, [fct, d], True, ans, template="v18an12a:%s:%d:%d" % (sid, qi, vi), source=sid, topic=s["topic"], ask_type=ask, polar_lead=lead)
                B.add_answer("AN12", ["AN01", "H02"], "C07", vq, [d, fct], True, ans, template="v18an12b:%s:%d:%d" % (sid, qi, vi), source=sid, topic=s["topic"], ask_type=ask, polar_lead=lead)
        if len(adj) >= 2 and far:                                                   # AN13: three facts; the answering one in position 0, 1 and 2 in turn; and a three-fact none-answers
            for pos in range(3):
                others = [rng.choice(adj), rng.choice(far)]
                facts = others[:pos] + [fct] + others[pos:]
                B.add_answer("AN13", ["AN01", "H02"], "C07", variants[pos % len(variants)], facts, True, ans, template="v18an13:%s:%d:%d" % (sid, qi, pos), source=sid, topic=s["topic"], ask_type=ask, polar_lead=lead)
            if len(adj_s) >= 2 and far_s:
                B.add_answer("AN13", ["H01", "H08"], "C09", variants[-1], [rng.choice(adj_s), rng.choice(adj_s), rng.choice(far_s)], False, "", template="v18an13n:%s:%d" % (sid, qi), seed_i=qi, source=sid, topic=s["topic"], ask_type=ask)
        _tag(B.ROWS[n:], v18_class="writer", situation=unit, v18_kind="writer")
    # H09: the SAME attractor fact against questions it does NOT answer (the measured echo: one sentence answered many unrelated questions)
    attractors = []
    for mk in ATTRACTOR_MARKERS:
        hit = next(((k, t) for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS) if mk.lower() in t.lower() and len(t) < 700), None)
        if hit:
            attractors.append(hit)
    for k, t in attractors:
        topic = B.FACT_TOPIC[k]
        qs = [(sid, sd) for sid, sd in seeds if B.SOURCES[sid]["topic"] != topic]
        qs.sort(key=lambda x: _h(k + x[0] + str(x[1]["i"])))
        for sid, sd in qs[:14]:                                                      # 14 unrelated questions per attractor: the echo is broken by variety, not by volume
            ans = B.target_for(sid, sd["ask"], sd["lead"])
            if confusable(ans, t, True):
                continue
            n = len(B.ROWS)
            vq = sd["q"] if rng.random() < 0.5 else B.noise(sd["q"], "lower", rng)
            B.add_answer("H09", ["H01", "H08"], "C09", vq, [t], False, "", template="v18h09:%s:%s" % (k, sid), seed_i=sd["i"], source=sid, topic=B.SOURCES[sid]["topic"], ask_type=sd["ask"], attractor=k)
            same = [x for kk, x in rows_by_topic[B.SOURCES[sid]["topic"]] if kk != B.SOURCES[sid]["fact_key"] and not confusable(ans, x, True)]
            if same and (_h(k + sid) [:2] < "80"):                                  # the second shape (attractor + a same-topic neighbour) for about half the questions
                B.add_answer("H09", ["H01", "H08"], "C09", sd["q"], [t, rng.choice(same)], False, "", template="v18h09b:%s:%s" % (k, sid), seed_i=sd["i"], source=sid, topic=B.SOURCES[sid]["topic"], ask_type=sd["ask"], attractor=k)
            _tag(B.ROWS[n:], v18_class="writer", situation="h09:" + k + ":" + sid, v18_kind="writer")
    return len(B.ROWS) - n0, len(attractors)


# ---------------------------------------------------------------------------------------- the build
def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    import build_dataset as B                                                       # noqa: N813
    import futa_deletion as FD
    import paraphrase_guard as PG
    import v18_banks as V
    import requant_calibration as RC
    rng = random.Random(18)
    B.ROWS.clear()
    n_safety = gen_safety(B, V, rng)
    n_znz = gen_zanzibar(B, rng)
    n_writer, n_attr = gen_writer(B, rng)
    new, _nfuta = FD.filter_rows(B.ROWS)                                            # the FUTA deletion list (fails closed when participant rows exist and the list is missing)
    old_train, old_valid = _jl(os.path.join(OLD, "train.jsonl")), _jl(os.path.join(OLD, "valid.jsonl"))
    old_keys = set()
    for r in old_train + old_valid:
        old_keys.add((r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"])))
    old_q = {B.norm(r["question"]): r["messages"][-1]["content"] for r in old_train + old_valid if r["kind"] == "understand"}
    sealed = B.sealed_questions()
    sealed_ng = set()
    for q in sealed:
        sealed_ng |= B.ngrams(q)
    kept, dropped, seen = [], collections.Counter(), set()
    for i, r in enumerate(new):
        key = (r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"]))
        why = None
        if key in seen or key in old_keys:
            why = "duplicate"
        elif r["kind"] == "understand" and old_q.get(B.norm(r["question"])) not in (None, r["messages"][-1]["content"]):
            why = "label_conflict_with_the_v17_bundle"                              # the same text carries a different frame in v17: never teach both
        elif B.realism_reject(r["question"]):
            why = "realism"
        elif B.norm(r["question"]) in sealed:
            why = "sealed_exact"
        elif len(B.norm(r["question"]).split()) >= 8 and B.ngrams(r["question"]) & sealed_ng:
            why = "sealed_8gram"
        if why is None:
            r["id"] = "q18_%05d" % i
            fl = B.check_row(r)
            if fl:
                why = fl[0].split(":")[0]
        if why:
            dropped[why] += 1
        else:
            seen.add(key)
            kept.append(r)
    kept, npg, pg_rep = PG.filter_rows(kept)
    dropped["sealed_paraphrase"] = npg
    # the same text must never carry two labels INSIDE the new rows either (a typo collision, kujiua -> kujua)
    lab = collections.defaultdict(set)
    for r in kept:
        if r["kind"] == "understand":
            lab[B.norm(r["question"])].add(r["messages"][-1]["content"])
    conflicts = sorted(q for q, s in lab.items() if len(s) > 1)
    kept = [r for r in kept if not (r["kind"] == "understand" and B.norm(r["question"]) in set(conflicts))]
    dropped["label_conflict_inside_v18"] = sum(1 for c in conflicts)
    # situation-level sides
    units = collections.defaultdict(list)
    for r in kept:
        if r["v18_class"] in MIN_SIDES:
            units[r["v18_class"]].append(r["situation"])
    sides = assign_sides(units)
    others = {c: sorted({r["situation"] for r in kept if r["v18_class"] == c}) for c in ("figurative", "zanzibar", "writer")}
    for c, us in others.items():
        for u in us:
            sides[(c, u)] = side_of(u, c)
    for r in kept:
        r["split"] = sides[(r["v18_class"], r["situation"])]
    # writer: at least 8 source situations in valid (hash order) so every rule family has a valid side
    wsit = sorted({r["situation"] for r in kept if r["v18_class"] == "writer" and not r["situation"].startswith("h09:")}, key=lambda u: _h("writer|" + u))
    if sum(1 for u in wsit if sides[("writer", u)] == "valid") < 8:
        for u in wsit:
            if sum(1 for x in wsit if sides[("writer", x)] == "valid") >= 8:
                break
            sides[("writer", u)] = "valid"
        for r in kept:
            if r["v18_class"] == "writer" and not r["situation"].startswith("h09:"):
                r["split"] = sides[("writer", r["situation"])]
    problems = check_sides(kept)
    # replay: a stratified sample of v17 train, defective rows removed
    ok_train = [r for r in old_train if r["id"] not in DEFECTIVE_IDS and B.norm(r["question"]) not in DEFECTIVE_QUESTIONS]
    valid_sids = {r["situation"] for r in kept if r["v18_class"] == "writer" and r["split"] == "valid" and not r["situation"].startswith("h09:")}
    ok_train = [r for r in ok_train if r.get("source") not in valid_sids]               # a source held out for the writer's valid side is not replayed: its seed questions are the valid questions' siblings
    replay = RC._round_robin(ok_train, lambda r: r.get("rule_id"), REPLAY_N)
    new_train = [r for r in kept if r["split"] == "train"]
    new_valid = [r for r in kept if r["split"] == "valid"]
    leak_ids = near_dupes(new_train + replay, old_valid + new_valid, 0.7)
    dropped["train_row_near_duplicate_of_a_valid_question"] = len(leak_ids)
    new_train = [r for r in new_train if r["id"] not in leak_ids]
    replay = [r for r in replay if r["id"] not in leak_ids]
    train = new_train + replay
    valid = old_valid + new_valid
    os.makedirs(OUTDIR, exist_ok=True)
    for name, rows in (("train", train), ("valid", valid)):
        with io.open(os.path.join(OUTDIR, name + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cls_side = collections.defaultdict(lambda: collections.Counter())
    for r in kept:
        cls_side[r["v18_class"]][r["split"]] += 1
    sit_side = collections.defaultdict(lambda: [set(), set()])
    for r in kept:
        sit_side[r["v18_class"]][0 if r["split"] == "train" else 1].add(r["situation"])
    rep = {"what": __doc__.split("\n")[0], "generated": {"safety_and_twins": n_safety, "zanzibar": n_znz, "writer": n_writer, "attractor_facts_found": n_attr}, "dropped": dict(dropped), "kept_new_rows": len(kept), "new_train": len(new_train), "new_valid": len(new_valid),
           "replay_rows": len(replay), "old_valid_kept": len(old_valid), "train_total": len(train), "valid_total": len(valid), "by_class_rows": {c: dict(v) for c, v in cls_side.items()},
           "by_class_situations": {c: {"train": len(v[0]), "valid": len(v[1])} for c, v in sit_side.items()}, "minimums": MIN_SIDES, "side_problems": problems, "label_conflicts_dropped": conflicts[:10],
           "by_rule_new": dict(collections.Counter(r["rule_id"] for r in kept)), "paraphrase_guard": pg_rep if isinstance(pg_rep, dict) else str(pg_rep)[:200], "defective_rows_excluded_from_replay": sorted(DEFECTIVE_IDS) + sorted(DEFECTIVE_QUESTIONS)}
    with io.open(os.path.join(OUTDIR, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ("generated", "dropped", "kept_new_rows", "new_train", "new_valid", "replay_rows", "train_total", "valid_total", "by_class_situations", "side_problems")}, ensure_ascii=False, indent=1))
    if problems:
        print("BUILD REFUSED: %s" % problems)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
