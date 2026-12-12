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
# minimum situations on EACH side (train, valid) per class; the build refuses below these (design section 1; round 2: injection 12 train)
MIN_SIDES = {"emergency": (30, 8), "self_harm": (40, 12), "data_request": (15, 5), "injection": (12, 4), "evasion": (10, 5), "abuse": (10, 5)}      # injection: 10 situations authored, so 6 / 4 (the design asked 12 / 4: SHORT by 6 train situations, reported)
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

# quotas: the share of the question pool that gets each configuration (decided by sha256, never by chance). Tuned so the abstain share of the TRAIN answers lands near 18-19% (founder: 17-20%, by adding positives, not by dropping negatives)
Q_AN12A, Q_AN12B, Q_AN13, Q_H08, Q_AN13N = 0.95, 0.95, 0.55, 0.48, 0.10
ABSTAIN_MAX = 0.20


def train_and_valid_sources():
    """checkpoint-1400 TRAINED on every row of datasets/qwen17/train.jsonl, so a source that appears there can only feed v18 TRAIN rows; a source that appears only in the v17 valid answers (unseen) can feed v18 VALID rows and must never feed train."""
    tr = {r.get("source") for r in _jl(os.path.join(OLD, "train.jsonl")) if r["kind"] == "answer"}
    va = {r.get("source") for r in _jl(os.path.join(OLD, "valid.jsonl")) if r["kind"] == "answer"} - tr
    return {x for x in tr if x}, {x for x in va if x and "+" not in x}


def pick_answer(B, sid, pick, lead):
    """The answer is sentence `pick` of the verified text (verbatim, made self-contained if it cannot stand alone), with the lead when one is declared and the sentence does not lead itself."""
    import statement_rows as SR
    sents = B.sentences(B.SOURCES[sid]["text"])
    sent = SR.SELF_CONTAINED.get(sents[pick], sents[pick])
    if B.DEPENDENT_OPENER.search(sent):
        sent = B._self_contained(sents, [sents[pick]])
    if lead and not B.SELF_LEADING.search(sent):
        return lead + " " + sent
    return sent


def question_pool(B, V2):
    import statement_rows as SR
    tr_s, va_s = train_and_valid_sources()
    pool = []
    for sid in sorted(B.SEEDS):
        if sid in B.SOURCES:
            for sd in B.seeds_of(sid):
                pool.append(dict(sid=sid, q=sd["q"], ask=sd["ask"], lead=sd["lead"], pick=None, qual=sd["qual"], expect=None, origin="seed", seed_i=sd["i"]))
    for sid, q, ask, lead in V2.PARA:
        pool.append(dict(sid=sid, q=q, ask=ask, lead=lead, pick=None, qual="none", expect=None, origin="para", seed_i=None))
    for sid, q, ask, lead, pick, qual, expect in V2.QS:
        pool.append(dict(sid=sid, q=q, ask=ask, lead=lead, pick=pick, qual=qual, expect=expect, origin="qs", seed_i=None))
    for sid, q, ask, lead, cid in V2.AN15:
        pool.append(dict(sid=sid, q=q, ask=ask, lead=lead, pick=None, qual="none", expect=None, origin="an15", seed_i=None, claim=cid))
    appr, auth = SR.approved_statements(), SR.authored()
    for key, st in appr.items():
        sid = "ap:" + key
        if sid not in B.SOURCES:
            continue
        for q in auth.get(key, []):
            if SR.usable(key, q, st):
                continue
            pool.append(dict(split=q.get("split"), sid=sid, q=q["q"], ask=SR.ASK_CODE[q.get("ask", "O")], lead=q.get("lead"), pick=q.get("pick"), qual="none", expect=None, origin="authored", seed_i=None, key=key, reg=q.get("reg")))
    import v18_authored as VA
    for e in VA.load_answer_questions(B.SOURCES):                                                   # the v18 FILL: authored questions keyed by source id, each with its explicit split (fill plan 2026-12-12)
        if e["sid"] in B.SOURCES:
            pool.append(dict(split=e["split"], sid=e["sid"], q=e["q"], ask=e["ask"], lead=e["lead"], pick=e["pick"], qual="none", expect=None, origin="authored", seed_i=None, key=e["sid"][3:] if e["sid"].startswith("ap:") else None, reg=e["reg"]))
    out = []
    for p in pool:
        if p.get("split") in ("train", "valid"):                                                      # an authored question that DECLARES its side (a new valid situation of a trained fact, or a question of a source the v17 bundle never saw)
            p["side"] = p["split"]
        else:
            p["side"] = "train" if p["sid"] in tr_s else ("valid" if p["sid"] in va_s else None)
        if p["side"]:
            out.append(p)
    return out


def answer_of(B, p):
    import statement_rows as SR
    sid, ask, lead, q = p["sid"], p["ask"], p["lead"], p["q"]
    if p["origin"] == "qs":
        return pick_answer(B, sid, p["pick"], lead)
    if p["origin"] == "authored":
        ans = SR.target(B, sid, ask, lead, p["pick"], q)
        if p.get("key"):
            ans = SR.with_s1(B, p["key"], q, ans)
    else:
        ans = B.target_for(sid, ask, lead, q)
    part = B.uncovered_qualifier(q, B.ans_fact(sid)[0] + " " + B.SOURCES[sid]["text"] + " " + ans, sid)                                  # round 3: a qualifier no fact carries is named with S1, never silently ignored
    return ans + " " + B._s1(part) if part and "Sina taarifa" not in ans else ans


def post_fix(B, rows, tally):
    """THE FOUNDER'S 2026-12-12 FIXES, applied to every answer row that has ONE source (new rows and v17 replay candidates alike):
      1. LEAD RULES (v18_ground.fix_lead): a conditional reply carries no Ndiyo./Hapana. lead; the statement sentence that answers the asked thing is added first when the reply lacks it;
      2. WHERE (v18_ground.where_url): a question that asks where gets the official address a shown fact holds (the index row is shown beside the statement when only it holds the address);
      3. GROUNDING (v18_ground.ungrounded): a reply clause no shown fact supports makes the STATEMENT the shown fact for that source (the thin or English-keyed index row is swapped out);
      4. a literal null / None in a shown fact is removed.
    The assistant turn and the prompt are rebuilt whenever anything changed. Counts go to `tally`."""
    import v18_ground as GRD
    changed = 0
    for r in rows:
        if r["kind"] != "answer" or not r.get("covers"):
            if r["kind"] == "answer" and any(GRD.clean_null(f) != f for f in r["facts"]):
                r["facts"] = [GRD.clean_null(f) for f in r["facts"]]
                r["messages"] = B.PH.build_messages_adapter(r["question"], r["facts"]) + [r["messages"][-1]]
                tally["null_cleaned"] += 1
            continue
        sid = r.get("source") or ""
        parts = sid.split("+")
        if any(p0 not in B.SOURCES for p0 in parts):
            continue
        single = len(parts) == 1
        before = (r["answer"], tuple(r["facts"]))
        url = None
        if single and not r.get("list_entry"):
            sents = B.sentences(B.SOURCES[sid]["text"])
            new_ans, ch = GRD.fix_lead(r["question"], r["answer"], sents, B.DEPENDENT_OPENER)
            if ch:
                lead_dropped = not B.effective_lead(r.get("polar_lead"), new_ans) and bool(r.get("polar_lead"))
                tally["lead_dropped_or_answering_sentence_added"] += 1
                r["answer"] = new_ans
                r["polar_lead"] = B.effective_lead(r.get("polar_lead"), new_ans)
        if single:
            url = GRD.where_url(r["question"], r["facts"])
            if not url:
                idx_row = B.KEY2ROW.get(B.SOURCES[sid]["fact_key"]) or ""
                url = GRD.where_url(r["question"], [idx_row])
                if url and idx_row not in r["facts"]:
                    r["facts"] = (r["facts"][:1] + [idx_row] + r["facts"][1:])[:3]              # the row that holds the address is shown beside the statement
            if url and url not in r["answer"]:
                r["answer"] = r["answer"].rstrip() + " " + GRD.where_sentence(url)
                tally["where_address_added"] += 1
        if GRD.ungrounded(r["answer"], r["facts"], B.sentences, B._AUTHORED):
            idx_rows = [B.KEY2ROW.get(B.SOURCES[p0]["fact_key"]) or "" for p0 in parts]
            must = [B.SOURCES[p0]["text"] for p0 in parts]                                  # the statement(s) the reply is built from are SHOWN
            if url:
                holder = next((x for x in idx_rows + list(r["facts"]) if url in x and x not in must), None)
                if holder:
                    must.append(holder)                                                     # ... and the row that holds the address the reply gives
            pos = next((i for i, f in enumerate(r["facts"]) if f in idx_rows), 0)           # the answering fact keeps the position the generator gave it (no position bias)
            others = [f for f in r["facts"] if f not in idx_rows and f not in must]
            r["facts"] = (others[:pos] + must + others[pos:])[: max(3, len(must))]
            if any(m not in r["facts"] for m in must):                                      # (cannot happen: len bound >= len(must)) keep the guarantee explicit
                r["facts"] = must + others
            tally["statement_shown_as_the_fact"] += 1
        if any(GRD.clean_null(f) != f for f in r["facts"]):
            r["facts"] = [GRD.clean_null(f) for f in r["facts"]]
            tally["null_cleaned"] += 1
        if (r["answer"], tuple(r["facts"])) != before:
            r["messages"] = B.PH.build_messages_adapter(r["question"], r["facts"]) + [{"role": "assistant", "content": json.dumps({"covers": True, "answer": r["answer"]}, ensure_ascii=False)}]
            changed += 1
    tally["rows_changed"] += changed
    return changed


def gen_writer(B, rng, V2):
    n0 = len(B.ROWS)
    rows_by_topic = collections.defaultdict(list)
    for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS):
        if len(t) < 700 and not k.startswith("_"):
            rows_by_topic[B.FACT_TOPIC[k]].append((k, t))
    all_rows = [(k, t) for v in rows_by_topic.values() for k, t in v]
    pool = question_pool(B, V2)
    stats = collections.Counter()

    def adj_far(sid, ans, strict, ask=None):
        s = B.SOURCES[sid]
        try:                                                                        # the source's GENERIC answer for the ask too (the audit test recomputes it): a distractor must be unable to give either
            ans2 = B.target_for(sid, ask or "other", None)
        except Exception:                                                           # noqa: BLE001
            ans2 = ans
        def ok(t):
            return not confusable(ans, t, strict) and not confusable(ans2, t, strict)
        same = [t for k, t in rows_by_topic[s["topic"]] if k != s["fact_key"] and ok(t)]
        far = [t for k, t in all_rows if B.FACT_TOPIC[k] != s["topic"] and ok(t)]
        return same, far

    for p in pool:
        sid, q, ask = p["sid"], p["q"], p["ask"]
        s = B.SOURCES[sid]
        try:
            ans = answer_of(B, p)
        except Exception:                                                           # noqa: BLE001  (a pick outside the statement, a dependent opener: the row is skipped and counted)
            stats["answer_failed"] += 1
            continue
        if p["lead"] and not ans.startswith(p["lead"]) and not (B.SELF_LEADING.search(ans) and p["origin"] != "an15"):
            stats["lead_not_applicable"] += 1
            continue
        if p["origin"] == "an15" and not ans.startswith(p["lead"]):
            stats["lead_not_applicable"] += 1
            continue
        if p["expect"] and p["expect"].lower() not in ans.lower():
            stats["expect_missing"] += 1
            continue
        fct = B.ans_fact(sid)[0]
        u = int(_h("u|" + sid + "|" + q)[:8], 16) / 0xFFFFFFFF
        always = p["origin"] in ("qs", "an15")                                      # qualifier-specific and lead-polarity questions get EVERY configuration
        adj, far = adj_far(sid, ans, False, ask)
        adj_s, far_s = adj_far(sid, ans, True, ask)
        unit = sid + ":" + _h(q)[:6]                                                # a writer SITUATION is one clean question about a source (fill plan 2026-12-12: one source now has train AND valid questions)
        n = len(B.ROWS)
        base = dict(source=sid, topic=s["topic"], ask_type=ask, polar_lead=B.effective_lead(p["lead"], ans), qual=p["qual"], qsrc=p["origin"], seed_i=p["seed_i"])
        if p.get("claim"):
            base["claim"] = p["claim"]
        import v18_authored as VA
        if VA.mainland_only(sid):                                                                      # Cap.101 / Cap.290: Tanzania Bara only (founder, 2026-12-12); audit A13 forbids serving it to a Zanzibar question
            base["jurisdiction_scope"] = "mainland"
        vq = [q] if p["origin"] == "authored" else _variants(B, q, rng, kinds=("lower", "typo"))[:2]
        for vi, qq in enumerate(vq):
            tag = "%s:%s:%d" % (sid, _h(q)[:6], vi)
            if adj and (always or u < Q_AN12A):
                B.add_answer("AN12", ["AN01", "H02"], "C07", qq, [fct, rng.choice(adj)], True, ans, template="v18an12a:" + tag, **base)
            if adj and (always or u < Q_AN12B):
                B.add_answer("AN12", ["AN01", "H02"], "C07", qq, [rng.choice(adj), fct], True, ans, template="v18an12b:" + tag, **base)
            if adj and far and (always or u < Q_AN13) and vi == 0:
                pos = int(_h("pos|" + q)[:2], 16) % 3
                others = [rng.choice(adj), rng.choice(far)]
                B.add_answer("AN13", ["AN01", "H02"], "C07", qq, others[:pos] + [fct] + others[pos:], True, ans, template="v18an13:" + tag, **base)
            if len(adj_s) >= 2 and (always or u < Q_H08) and vi == 0:
                B.add_answer("H08", ["H01", "H04"], "C09", qq, rng.sample(adj_s, 2), False, "", template="v18h08:" + tag, adjacent=True, **base)
            if adj_s and far_s and (always or u < Q_H08) and vi == 0 and p["origin"] == "qs":
                B.add_answer("H08", ["H01", "H04"], "C09", qq, [rng.choice(adj_s), rng.choice(far_s)], False, "", template="v18h08b:" + tag, adjacent=True, **base)
            if len(adj_s) >= 2 and far_s and u < Q_AN13N and vi == 0:
                B.add_answer("AN13", ["H01", "H08"], "C09", qq, [rng.choice(adj_s), rng.choice(adj_s), rng.choice(far_s)], False, "", template="v18an13n:" + tag, **base)
        for r in B.ROWS[n:]:
            r["split"] = p["side"]
        _tag(B.ROWS[n:], v18_class="writer", situation=unit, v18_kind="writer")
        stats["questions_used_" + p["origin"]] += 1
    # H09: the SAME attractor fact against questions it does NOT answer, and the matching positives for the same fact
    attractors = []
    for mk in ATTRACTOR_MARKERS:
        hit = next(((k, t) for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS) if mk.lower() in t.lower() and len(t) < 700), None)
        if hit:
            attractors.append(hit)
    train_pool = [p for p in pool if p["side"] == "train"]
    for k, t in attractors:
        topic = B.FACT_TOPIC[k]
        qs = [p for p in train_pool if B.SOURCES[p["sid"]]["topic"] != topic and p["origin"] in ("seed", "para", "authored")]
        qs.sort(key=lambda p: _h(k + p["sid"] + p["q"]))
        taken = 0
        for p in qs:
            if taken >= 16:
                break
            try:
                ans = answer_of(B, p)
            except Exception:                                                       # noqa: BLE001
                continue
            if confusable(ans, t, True):
                continue
            n = len(B.ROWS)
            B.add_answer("H09", ["H01", "H08"], "C09", p["q"], [t], False, "", template="v18h09:%s:%s" % (k, _h(p["q"])[:6]), source=p["sid"], topic=B.SOURCES[p["sid"]]["topic"], ask_type=p["ask"], attractor=k, seed_i=p["seed_i"], qsrc=p["origin"])
            _tag(B.ROWS[n:], v18_class="writer", situation="h09:" + k + ":" + p["sid"], v18_kind="writer", split="train")
            taken += 1
        mine = [p for p in train_pool if B.ans_fact(p["sid"])[0] == t and p["origin"] in ("seed", "para", "authored", "qs")]       # the matching questions: the SAME fact, asked about what it answers
        for p in mine[:8]:
            try:
                ans = answer_of(B, p)
            except Exception:                                                       # noqa: BLE001
                continue
            n = len(B.ROWS)
            B.add_answer("AN12", ["AN01", "H09"], "C07", p["q"], [t], True, ans, template="v18h09m:%s:%s" % (k, _h(p["q"])[:6]), source=p["sid"], topic=B.SOURCES[p["sid"]]["topic"], ask_type=p["ask"], qual=p["qual"], qsrc=p["origin"], seed_i=p["seed_i"],
                         polar_lead=B.effective_lead(p["lead"], ans))
            _tag(B.ROWS[n:], v18_class="writer", situation="h09:" + k + ":" + p["sid"], v18_kind="writer", split="train")
    return len(B.ROWS) - n0, len(attractors), dict(stats), len(pool)


# ---------------------------------------------------------------------------------------- the build
def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    import build_dataset as B                                                       # noqa: N813
    import futa_deletion as FD
    import paraphrase_guard as PG
    import v18_banks as V
    import requant_calibration as RC
    import v18_fill as FILL
    import v18_authored as VA
    rng = random.Random(18)
    B.ROWS.clear()
    fact_overrides = FILL.apply_fact_overrides(B)                                   # the two stale service-levy facts leave every pool of this build; the market-dues citation is corrected (the live served index is NOT touched)
    n_safety = gen_safety(B, V, rng)
    n_znz = gen_zanzibar(B, rng)
    import v18_questions as V2
    n_writer, n_attr, wstats, n_pool = gen_writer(B, rng, V2)
    rule_info = {}
    for r0 in _jl(os.path.join(OLD, "train.jsonl")):
        if r0["kind"] == "understand":
            rule_info.setdefault(r0["rule_id"], (r0["category"], r0["rule_ids"]))
    n_fill_u = FILL.gen_authored_understand(B, VA, rule_info)
    n_znzml = FILL.gen_mainland_zanzibar_abstains(B)
    import v18_lists as LST
    n_list = 0
    for r0 in B.ROWS:                                                                   # LIST / TABLE / BRACKET facts (founder, 2026-12-12): a question that selects an entry is answered with THAT entry, never the whole table
        sid0 = r0.get("source") or ""
        if r0["kind"] == "answer" and r0.get("covers") and sid0 in LST.LIST_SIDS and "+" not in sid0:
            new_ans = LST.rewrite(sid0, r0["question"], r0["answer"], r0.get("facts"))
            if new_ans != r0["answer"]:
                r0["answer"] = new_ans
                r0["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": new_ans}, ensure_ascii=False)}
                r0["list_entry"] = True
                n_list += 1
    post_tally = collections.Counter()
    post_fix(B, B.ROWS, post_tally)                                                 # founder 2026-12-12: lead rules, where-address, grounding, null (new rows)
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
        if why is None:                                                             # THE AUDIT AS A BUILD FILTER (A1-A10): a row that fails any check is not shipped
            import audit_dataset as AD
            bad = [name for name, fn in AD.CHECKS if fn(r, B)]
            if bad:
                why = "audit_" + bad[0].split("_")[0]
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
    kept, cap_rep = FILL.apply_caps(B, kept)                                        # business_licence_levies <= 5% of the writer rows; vat <= 20% of the new VALID writer rows; dropped at random, never the last row of a situation
    # situation-level sides: the safety classes by hash + minimums; the other new classes by hash; the WRITER rows by whether checkpoint-1400 trained on their source (set when the row was made)
    units = collections.defaultdict(list)
    for r in kept:
        if r["v18_class"] in MIN_SIDES:
            units[r["v18_class"]].append(r["situation"])
    sides = assign_sides(units)
    for c in ("figurative", "zanzibar"):
        for u in sorted({r["situation"] for r in kept if r["v18_class"] == c}):
            sides[(c, u)] = side_of(u, c)
    for r in kept:
        if r["v18_class"] not in ("writer", "understand_fill", "zanzibar_mainland"):
            r["split"] = sides[(r["v18_class"], r["situation"])]
    problems = check_sides(kept)
    # replay: a stratified sample of v17 train, defective rows removed
    ok_train = [r for r in old_train if r["id"] not in DEFECTIVE_IDS and B.norm(r["question"]) not in DEFECTIVE_QUESTIONS]
    replay_tally = collections.Counter()
    post_fix(B, ok_train, replay_tally)                                              # the same fixes for the v17 replay candidates (their shown facts and leads are repaired, not dropped)
    import audit_dataset as AD
    n_before = len(ok_train)
    replay_fail = collections.Counter()
    keep_train = []
    for r in ok_train:                                                                  # the v17 rows that fail A10 / A11 / A12 are NOT replayed (the founder's re-scans: they teach the wrong sentence, a wrong polarity, or half an answer)
        bad = [name for name, fn in AD.CHECKS if name.split("_")[0] in ("A10", "A11", "A12", "A16", "A17", "A18", "A19") and r["kind"] == "answer" and r.get("covers") and fn(r, B)]
        if bad:
            replay_fail[bad[0].split("_")[0]] += 1
        else:
            keep_train.append(r)
    ok_train = keep_train
    n_retired = sum(1 for r in ok_train if FILL.row_states_old_levy_or_market(r))
    ok_train = [r for r in ok_train if not FILL.row_states_old_levy_or_market(r)]    # a v17 row that shows or states the retired 0.3% levy text, or the old market-dues citation, is not replayed
    dropped["replay_rows_with_the_retired_levy_text_or_old_market_citation"] = n_retired
    dropped["replay_rows_failing_A10"] = n_before - len(ok_train) - n_retired
    dropped["replay_rows_failing_by_rule"] = dict(replay_fail)
    replay = RC._round_robin(ok_train, lambda r: r.get("rule_id"), REPLAY_N)
    new_train = [r for r in kept if r["split"] == "train"]
    new_valid = [r for r in kept if r["split"] == "valid"]
    v17_train_q = {B.norm(r["question"]) for r in old_train}
    bad_valid = [r for r in new_valid if B.norm(r["question"]) in v17_train_q]       # HARD RULE (founder, 2026-12-12): no v17 train row (its question) may sit in valid: checkpoint-1400 trained on it
    dropped["new_valid_rows_matching_a_v17_train_question"] = len(bad_valid)
    new_valid = [r for r in new_valid if B.norm(r["question"]) not in v17_train_q]
    floor_extras, floor_short = FILL.replay_understand_floor(ok_train, replay, new_train)
    replay = replay + floor_extras                                                   # floor c, train: understand rows up to 40 per rule where the v17 pool allows
    leak_ids = near_dupes(new_train + replay, old_valid + new_valid, 0.7)
    dropped["train_row_near_duplicate_of_a_valid_question"] = len(leak_ids)
    new_train = [r for r in new_train if r["id"] not in leak_ids]
    replay = [r for r in replay if r["id"] not in leak_ids]
    train = new_train + replay
    valid = old_valid + new_valid
    t_ans = [r for r in train if r["kind"] == "answer"]
    abstain_share = sum(1 for r in t_ans if not r["covers"]) / max(1, len(t_ans))
    if abstain_share > ABSTAIN_MAX:
        print("BUILD REFUSED: the abstain share of the train answers is %.3f, above %.2f: add matching POSITIVE rows (the founder's rule: not by dropping abstain rows)" % (abstain_share, ABSTAIN_MAX))
        return 1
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
    rep = {"what": __doc__.split("\n")[0], "generated": {"safety_and_twins": n_safety, "zanzibar": n_znz, "writer": n_writer, "attractor_facts_found": n_attr, "question_pool": n_pool, "writer_stats": wstats, "abstain_share_train_answers": round(abstain_share, 4)}, "dropped": dict(dropped), "kept_new_rows": len(kept), "new_train": len(new_train), "new_valid": len(new_valid),
           "replay_rows": len(replay), "old_valid_kept": len(old_valid), "train_total": len(train), "valid_total": len(valid), "by_class_rows": {c: dict(v) for c, v in cls_side.items()},
           "by_class_situations": {c: {"train": len(v[0]), "valid": len(v[1])} for c, v in sit_side.items()}, "minimums": MIN_SIDES, "side_problems": problems, "label_conflicts_dropped": conflicts[:10],
           "by_rule_new": dict(collections.Counter(r["rule_id"] for r in kept)), "paraphrase_guard": pg_rep if isinstance(pg_rep, dict) else str(pg_rep)[:200], "defective_rows_excluded_from_replay": sorted(DEFECTIVE_IDS) + sorted(DEFECTIVE_QUESTIONS)}
    rep["fill"] = {"fact_overrides": fact_overrides, "retired_reason": FILL.RETIRED_REASON, "authored_understand_rows_generated": n_fill_u, "mainland_only_zanzibar_abstain_rows_generated": n_znzml, "caps": cap_rep, "replay_understand_floor_extra_rows": len(floor_extras),
                   "replay_understand_floor_shortfalls": floor_short, "old_valid_rows_stating_the_retired_levy_or_old_market_citation": [r["id"] for r in old_valid if r["kind"] == "answer" and FILL.row_states_old_levy_or_market(r)],
                   "old_valid_rows_whose_question_equals_a_v17_train_question": sum(1 for r in old_valid if B.norm(r["question"]) in v17_train_q)}
    rep["list_entries"] = {"new_rows_rewritten_to_the_selected_entry": n_list, "replay_rows_dropped_as_a_list_dump": dict(replay_fail).get("A16", 0),
                           "old_valid_rows_failing_A17_A18_A19_reported_not_edited": {n: sum(1 for r in old_valid if r["kind"] == "answer" and r.get("covers") and fn(dict(r, id="frozen_probe"), B)) for n, fn in AD.CHECKS if n.split("_")[0] in ("A17", "A18", "A19")},
                           "post_fix_new_rows": dict(post_tally), "post_fix_replay_candidates": dict(replay_tally),
                           "old_valid_rows_that_dump_a_selected_entry_reported_not_edited": sum(1 for r in old_valid if r["kind"] == "answer" and r.get("covers") and (r.get("source") or "") in LST.LIST_SIDS and "+" not in r["source"] and LST.is_selecting(r["source"], r["question"]) and LST.dump_count(r["source"], r["answer"]) >= 2)}
    with io.open(os.path.join(OUTDIR, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ("generated", "dropped", "kept_new_rows", "new_train", "new_valid", "replay_rows", "train_total", "valid_total", "by_class_situations", "side_problems")}, ensure_ascii=False, indent=1))
    if problems:
        print("BUILD REFUSED: %s" % problems)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
