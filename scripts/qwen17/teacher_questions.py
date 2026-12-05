# -*- coding: utf-8 -*-
"""QWEN17 TEACHER STAGE: QUESTION GENERATION ONLY (founder-approved 2026-12-05). The base model writes realistic user QUESTIONS for each fact; every candidate goes through the SAME checkers as the builder plus the
realism filter, an ANSWERABILITY re-check by the same model (does this fact answer this question, with this ask_type?) and the sealed-overlap guards. ANSWER TARGETS ARE NEVER WRITTEN HERE: they stay verified text only
(cards, statements, and the answer statements the founder approves).

Pure logic, no model import: `run()` takes a `generate(list_of_chat_messages) -> list_of_strings` callable and an `encode(list_of_str) -> ndarray` callable, so the same code runs on Kaggle (real model) and in tests (fakes).
Written after EVERY candidate batch and resumed on restart (R16). Entry point on Kaggle: scripts/qwen17/kaggle_teacher_questions.py."""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_dataset as B  # noqa: E402
import sw_quality as SQ  # noqa: E402

F = B.F
ASK_TYPES = [a for a in F.ASK_TYPES if a != "other"]
PERSONAS = [("formal", "a formal, complete sentence", "sentence"), ("business_market", "a short, casual message typed on a phone, as a market trader would write it", "short"),
            ("rural", "plain, simple Swahili with no English words, as someone outside the city would ask", "sentence")]
SKIP_KEYS = {"_unresolved_items", "brave_search_blocked_tanzania", "tmda_replaces_tfda", "stamp_duty_property_transfer"}   # internal / out-of-scope rows
SW_STOP = set("ni na ya wa kwa je au katika kila mimi nina naomba nilipe inalipwa ngapi lini gani yangu wangu kodi mwajiri mfanyakazi siku mwezi asilimia nini hii hiyo kuhusu pia nataka nawezaje kama lazima tafadhali "
              "ndani baada kabla hadi mpaka sana huu hizi hao wake wao yake zake nani wapi vipi kiasi wafanyakazi biashara nikichelewa nikilipa analipa inakatwa inahusu sheria".split())
_URL = re.compile(r"https?://|www\.|\.go\.tz|\.or\.tz|\.com\b", re.I)
_JSON = re.compile(r"\{.*\}", re.S)


def sw_share(q):
    toks = re.findall(r"[a-zA-Z']+", q.lower())
    return (sum(1 for t in toks if t in SW_STOP) / len(toks)) if toks else 0.0


def asks_for(topic, k=3):
    """The ask types realistic for a topic (the builder's compatibility matrix), in a stable per-topic order, at most k."""
    ok = [a for a in ASK_TYPES if topic in B.ASK_TOPICS.get(a, set())]
    ok.sort(key=lambda a: hashlib.sha256((topic + a).encode()).hexdigest())
    return ok[:k] or ["rate_amount"]


def plan(keys, texts, per_fact_asks=3, max_facts=None):
    """-> [{key, topic, text, ask, register, persona, length}]: per fact, per ask, one persona rotating so each fact gets all three registers across its asks."""
    out = []
    for i, (k, t) in enumerate(zip(keys, texts)):
        if k in SKIP_KEYS or k.startswith("gn487a_prohibited_activity_"):          # the 15 listed activities get hand-authored questions (an ask type does not fit a list item)
            continue
        topic = B.FACT_TOPIC.get(k) or B.T.topic_of(k)
        for j, a in enumerate(asks_for(topic, per_fact_asks)):
            reg, desc, length = PERSONAS[(i + j) % len(PERSONAS)]
            out.append({"key": k, "topic": topic, "text": t, "ask": a, "register": reg, "persona": desc, "length": length})
    if max_facts:
        keep = list(dict.fromkeys(p["key"] for p in out))[:max_facts]
        out = [p for p in out if p["key"] in keep]
    return out


ASK_GLOSS = {"rate_amount": "the rate, percentage or amount", "deadline_when": "the deadline or when something must be done", "who_pays": "who pays or who is responsible",
             "penalty": "the penalty or fine", "threshold_count": "the threshold or how many / how long", "how_process": "how to do it, which form or where to apply"}


def build_prompt(p):
    sys_ = ("You write realistic WhatsApp questions from small-business owners, employers and employees in Tanzania. Write ONLY in Swahili (a Swahili/English mix is allowed only for terms people really say, "
            "like SDL, PAYE, EFD). Output JSON only: {\"question\": \"...\"}.")
    user = (f"FACT (private; the person has NOT read it): {p['text'][:700]}\n\n"
            f"Write ONE question a real person could ask whose answer is in this fact. It must ask for {ASK_GLOSS.get(p['ask'], 'the answer')}. Style: {p['persona']}.\n"
            "Rules: do not copy sentences from the fact; do not include any ID, phone number or personal data; one question only; no explanation.\nJSON:")
    return [{"role": "system", "content": sys_}, {"role": "user", "content": user}]


def parse_question(s):
    m = _JSON.search(s or "")
    if not m:
        return None
    try:
        q = json.loads(m.group(0)).get("question")
    except Exception:                                                # noqa: BLE001
        return None
    return q.strip() if isinstance(q, str) and q.strip() else None


def answerable_messages(fact_text, question):
    return [{"role": "system", "content": "You check whether a fact answers a question. Output JSON only."},
            {"role": "user", "content": f"FACT: {fact_text[:700]}\n\nQUESTION: {question}\n\nDoes the FACT contain the answer to the QUESTION? What kind of thing does the question ask for? "
                                        f"Answer with JSON: {{\"answered\": true|false, \"ask_type\": one of {ASK_TYPES + ['other']}}}"}]


def parse_answerable(s):
    m = _JSON.search(s or "")
    if not m:
        return None
    try:
        o = json.loads(m.group(0))
    except Exception:                                                # noqa: BLE001
        return None
    return o if isinstance(o, dict) and isinstance(o.get("answered"), bool) else None


class Guards:
    """Sealed-overlap guards, built once: exact, 8-gram, and (optionally) paraphrase against the STRICT sealed set."""

    def __init__(self, sealed=None, strict_sealed=None, encode=None, strict_emb=None, threshold=0.95):
        self.sealed = sealed if sealed is not None else B.sealed_questions()
        self.ng = set()
        for q in self.sealed:
            self.ng |= B.ngrams(q)
        self.encode, self.strict_emb, self.threshold = encode, strict_emb, threshold
        self.accepted = set()

    def failures(self, q, fact_text):
        f = []
        n = len(q.split())
        if not (3 <= n <= 35):
            f.append("length")
        if sw_share(q) < 0.2:
            f.append("not_swahili")
        if re.search(r"\d{6,}", q) or _URL.search(q):
            f.append("id_or_url")
        if B._SECTION.search(q):
            f.append("section_number")
        if B.realism_reject(q):
            f.append("realism")
        if re.search(r"\b[a-z][A-Z]{2,}\b", q):
            f.append("acronym_casing")
        nq = B.norm(q)
        if nq in self.accepted:
            f.append("duplicate")
        if nq in self.sealed:
            f.append("sealed_exact")
        elif n >= 8 and B.ngrams(q) & self.ng:
            f.append("sealed_8gram")
        if B.ngrams(q, 6) & B.ngrams(fact_text, 6) and n >= 6:
            f.append("copies_fact")
        if SQ.unknown_words(q):
            f.append("unknown_word")             # not Swahili the corpus or the core list knows (2026-12-05 smoke: 'kiwanza', 'kipenye', 'kusogosha')
        if SQ.copies_answer(q, fact_text):
            f.append("copies_answer")            # a figure/date/3-word run from the answer (2026-12-05 smoke: '30 Januari')
        return f

    def paraphrase_bad(self, qs):
        if self.encode is None or self.strict_emb is None:
            return set()
        e = self.encode(qs)
        sims = (e @ self.strict_emb.T).max(axis=1)
        return {q for q, s in zip(qs, sims) if s >= self.threshold}


def run(generate, guards, plan_, out_path, n_candidates=4, batch=16, log=print):
    """Generate, check, answerability-check, write. Resumes from out_path (rows already written are skipped by (key, ask, register))."""
    done = set()
    if os.path.exists(out_path):
        for l in io.open(out_path, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                done.add((r["key"], r["ask_type"], r["register"]))
                guards.accepted.add(B.norm(r["question"]))
    stats = {"planned": len(plan_), "skipped_resume": 0, "candidates": 0, "rejected": {}, "accepted": 0}
    todo = [p for p in plan_ if (p["key"], p["ask"], p["register"]) not in done]
    stats["skipped_resume"] = len(plan_) - len(todo)
    fh = io.open(out_path, "a", encoding="utf-8", newline="\n")
    try:
        for i in range(0, len(todo), batch):
            chunk = todo[i:i + batch]
            msgs = [build_prompt(p) for p in chunk for _ in range(n_candidates)]
            outs = generate(msgs)
            cand = []
            for j, p in enumerate(chunk):
                for c in range(n_candidates):
                    q = parse_question(outs[j * n_candidates + c])
                    stats["candidates"] += 1
                    if q is None:
                        stats["rejected"]["unparseable"] = stats["rejected"].get("unparseable", 0) + 1
                        continue
                    fl = guards.failures(q, p["text"])
                    if fl:
                        stats["rejected"][fl[0]] = stats["rejected"].get(fl[0], 0) + 1
                        continue
                    cand.append((p, q))
            if cand:
                bad = guards.paraphrase_bad([q for _, q in cand])
                cand2 = []
                for p, q in cand:
                    if q in bad:
                        stats["rejected"]["sealed_paraphrase"] = stats["rejected"].get("sealed_paraphrase", 0) + 1
                    else:
                        cand2.append((p, q))
                verdicts = generate([answerable_messages(p["text"], q) for p, q in cand2]) if cand2 else []
                taken = set()
                for (p, q), v in zip(cand2, verdicts):
                    o = parse_answerable(v)
                    if not o or not o["answered"] or o.get("ask_type") != p["ask"]:
                        stats["rejected"]["not_answerable_or_wrong_ask"] = stats["rejected"].get("not_answerable_or_wrong_ask", 0) + 1
                        continue
                    k3 = (p["key"], p["ask"], p["register"])
                    nq = B.norm(q)
                    if k3 in taken or nq in guards.accepted:
                        continue                                   # one question per (fact, ask, register); near-identical repeats are not kept
                    taken.add(k3)
                    guards.accepted.add(nq)
                    fh.write(json.dumps({"key": p["key"], "topic": p["topic"], "ask_type": p["ask"], "register": p["register"], "length": p["length"], "question": q, "origin": "teacher_generated"}, ensure_ascii=False) + "\n")
                    stats["accepted"] += 1
            fh.flush()
            log(f"[teacher] {min(i + batch, len(todo))}/{len(todo)} planned, accepted {stats['accepted']}, rejected {sum(stats['rejected'].values())}")
    finally:
        fh.close()
    return stats


def coverage(keys, out_path, want=3):
    """Per fact: how many accepted questions; the facts below `want` are listed (they need another pass, never a patch)."""
    cnt = {k: 0 for k in keys if k not in SKIP_KEYS}
    if os.path.exists(out_path):
        for l in io.open(out_path, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                if r["key"] in cnt:
                    cnt[r["key"]] += 1
    return {"facts": len(cnt), "with_at_least_%d" % want: sum(1 for v in cnt.values() if v >= want), "below": sorted(k for k, v in cnt.items() if v < want)}
