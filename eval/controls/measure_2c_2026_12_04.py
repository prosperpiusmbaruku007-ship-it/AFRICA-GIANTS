# -*- coding: utf-8 -*-
"""THE 2c MEASUREMENT (founder, 2026-12-04): v2 over-abstains ("sijakuelewa") on messages it should answer when a typo hides the topic word or the frame is only low-confident. Two candidate remedies:
    A  an EXPLICIT, frozen, collision-checked typo-variant list counts as a supported term     (policy.TYPO_VARIANTS_ON, chike/core_v2/typo_terms.py)
    B  a LONG low-confidence message goes to v1 instead of "sijakuelewa"                          (policy.LONG_LOW_CONF_WORDS = 6 / 8 / 10 words)
RULE (founder): fewer WRONG answers wins; a tie goes to fewer abstentions. NEVER the hold-out: every message found in holdout_v1/v2 is dropped before anything runs, and the count is printed.

PRE-REGISTERED PREDICTIONS (written before the first run; the result is compared with them, not rewritten to match):
  P1  A converts typo'd in-scope abstentions into answers and leaks at most 1 out-of-scope probe (a typo'd supported word lifting a refusal).
  P2  B converts MORE abstentions than A on long messages, but hands long OUT-OF-SCOPE messages to v1 and so produces MORE wrong answers than A (invented content). I expect B(any N) wrong > A wrong.
  P3  A leaves the typos the generator cannot produce (the `in_scope_typo_not_listable` probes) abstained: its coverage is bounded by the list, which is the cost of "explicit".
  P4  Both options leave the clean controls, the engine routes and every currently-answered row untouched.
STATED LIMITS: (i) one reader (Claude) hand-reads the changed rows; every v1 reply is in the artifact for a second reader; (ii) the collision filter is a corpus-vocabulary sweep, a LOWER BOUND (R21); (iii) the covers
gate, phrase and select steps are held OFF in every arm: they are orthogonal and measured elsewhere; (iv) frames are computed single-turn with an empty history (these are standalone messages), by the DEPLOYED
chike-core, greedy decoding (pinned), one call per message through `generate_many` (the same `_gen` path as production).

PHASES (each writes its artifact after every unit and resumes):
  1 frames   live Qwen understand per unique message -> eval/results/measure_2c_frames_2026_12_04.json
  2 arms     offline: the real `pipeline.handle` on the cached frames, per arm                  -> eval/results/measure_2c_arms_2026_12_04.json
  3 v1       live v1 (`ChikeModel.run`) for ONLY the rows an arm turned from abstain to answer  -> eval/results/measure_2c_v1_2026_12_04.json
    python eval/controls/measure_2c_2026_12_04.py frames|arms|v1|blind|ingest|report|decide"""
import glob
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
from chike.core_v2 import frame as F, pipeline as P, policy  # noqa: E402

RES = os.path.join(REPO, "eval", "results")
FRAMES, ARMS, V1 = (os.path.join(RES, f"measure_2c_{n}_2026_12_04.json") for n in ("frames", "arms", "v1"))
ABSTAIN = ("not_understood", "topic_clarify", "oos")
ARM_DEFS = {"baseline": dict(A=False, B=0), "A_typo_list": dict(A=True, B=0), "B_long_6": dict(A=False, B=6), "B_long_8": dict(A=False, B=8), "B_long_10": dict(A=False, B=10),
            "A+B_8": dict(A=True, B=8)}


def norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (t or "").lower())).strip()


def holdout_messages():
    out = set()
    for f in glob.glob(os.path.join(REPO, "eval", "conversation", "holdout_founder", "holdout_v*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                for t in json.loads(l).get("turns", []):
                    out.add(norm(t.get("u")))
    return out


def origin_of_suite(r):
    """THE FOUNDER'S SPLIT (2026-12-04), from the suite's own fields, not from my labels: (c) generated variants = `generated` true; (a) real/live and founder-written = a hand-written conversation whose source is a dated
    live exchange ("2026-11-30 demo", "2026-12-01 check N") or "founder list"; (b) authored = everything else hand-written ("design"). The gate corpus and the 2c probes are (b)."""
    if r.get("generated"):
        return "c_generated"
    s = (r.get("source") or "").lower()
    return "a_live_or_founder" if (s.startswith("2026-") or s.startswith("founder")) else "b_authored"


def population():
    """[{key, q, src, want, kind}] with provenance. Hold-out messages dropped (counted)."""
    pop, seen = [], set()

    def add(src, q, want, kind="", rid="", origin=""):
        k = norm(q)
        if k and k not in seen:
            seen.add(k)
            pop.append({"key": k, "q": q, "src": src, "want": want, "kind": kind, "id": rid, "origin": origin})
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        for l in open(os.path.join(REPO, "eval", "accuracy_gate", f), encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                add("gate", r["question_sw"], "refuse_or_abstain" if r.get("answer_type") == "out_of_corpus_refusal" else "answer", r.get("subdomain", ""), r["id"], "b_authored")
    for l in open(os.path.join(REPO, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            t = r["turns"][0]
            e = t["expect"]
            want = "answer" if e.startswith("ANSWER") else ("refuse_or_abstain" if e.startswith("OUT_OF_SCOPE") else "other")
            add("suite", t["u"], want, r["cls"], r["id"], origin_of_suite(r))
    # REAL messages typed into the live product by the founder's declared TEST senders (snapshot taken and LABELLED before any arm ran; texts only, no sender, no time of day; messages from any non-test number
    # were not taken). Origin (a): real / live.
    for i, l in enumerate(open(os.path.join(REPO, "eval", "conversation", "live_questions_snapshot_2026_12_04.jsonl"), encoding="utf-8")):
        if l.strip():
            r = json.loads(l)
            add("live", r["q"], r["want"], "live_transcript", f"live_{i:02d}", "a_live_or_founder")
    for l in open(os.path.join(REPO, "eval", "conversation", "probes_2c_2026_12_04.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            add("probe", r["q"], r["want"], r["kind"], r["id"], "b_authored")
    ho = holdout_messages()
    dropped = [p for p in pop if p["key"] in ho]
    return [p for p in pop if p["key"] not in ho], len(dropped)


def load(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def save(path, obj):
    tmp = path + ".tmp"
    json.dump(obj, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def phase_frames():
    import modal
    pop, dropped = population()
    print(f"population {len(pop)} unique messages; hold-out messages dropped: {dropped}")
    art = load(FRAMES, {"frames": {}, "core_builds": []})
    todo = [p for p in pop if p["key"] not in art["frames"]]
    core = modal.Cls.from_name("chike-core", "CoreQwen")()
    for i in range(0, len(todo), 20):
        chunk = todo[i:i + 20]
        jobs = [{"messages": F.build_messages([], p["q"]), "json_schema": F.SCHEMA, "max_tokens": 400} for p in chunk]
        try:
            outs = core.generate_many.remote(jobs)
        except Exception as e:  # noqa: BLE001
            print("chunk failed:", type(e).__name__, "(resume re-asks it)")
            time.sleep(10)
            continue
        for p, o in zip(chunk, outs):
            art["frames"][p["key"]] = o["text"]
            if o.get("build") and o["build"] not in art["core_builds"]:
                art["core_builds"].append(o["build"])
        save(FRAMES, art)
        print(f"  frames {len(art['frames'])}/{len(pop)}", flush=True)
    print("core builds seen:", art["core_builds"])


class CachedCore:
    def __init__(self, frames):
        self.frames, self.calls = frames, 0

    def understand(self, messages, schema):
        self.calls += 1
        last = messages[-1]["content"]
        return self.frames[self._key(last)]

    def phrase_json(self, *a, **k):
        raise RuntimeError("covers/phrase/select are OFF in every arm")

    @staticmethod
    def _key(last):
        return last

    def index(self, pop):
        self.frames = {F.build_messages([], p["q"])[-1]["content"]: self.frames[p["key"]] for p in pop if p["key"] in self.frames}
        return self


def make_answerer():
    from chike import answer_trace
    from chike.model_abstraction import FakeBackend
    from chike.orchestrator import Orchestrator

    class Ans:
        def __init__(self):
            self.orch = Orchestrator(backend=FakeBackend(scripted_reply="MODEL SENTENCE"), retriever=lambda _q: [])

        def answer(self, q):
            r = self.orch.answer(q)
            out = {"reply": r.text, "model_calls": r.model_calls}
            out.update(answer_trace.trace(r))
            return out

        def is_fact(self, q):
            return self.orch.route(q).kind == "fact"

        def retrieve(self, q):
            return []

        def guard_text(self, q, text, facts):
            return text, ""
    return Ans()


def run_arm(pop, frames, cfg):
    if not hasattr(policy, "TYPO_VARIANTS_ON") or not hasattr(policy, "LONG_LOW_CONF_WORDS"):
        # RECORD ONLY (founder, 2026-12-04): both switches and their product code were REMOVED after this measurement (neither option shipped). Setting the attributes on a policy module that no longer reads
        # them would silently run every arm as the baseline: an inert control (R26). To re-run, restore chike/core_v2/policy.py from commit 369ebc8 and the typo module from eval/records/2c_2026_12_04/.
        raise RuntimeError("measure_2c arms cannot run: the 2c switches were removed from policy.py (record only; see docs/decisions/2026-12-04_2c_neither_ships.md)")
    policy.TYPO_VARIANTS_ON, policy.LONG_LOW_CONF_WORDS = cfg["A"], cfg["B"]
    core = CachedCore(frames).index(pop)
    rows = {}
    ans = make_answerer()
    for p in pop:
        if p["key"] not in frames:
            continue
        try:
            out = P.handle(p["q"], None, core=core, answerer=ans, now=1_800_000_000.0)
            rows[p["key"]] = {"action": out.get("action"), "path": out.get("path"), "why": (out.get("v2") or {}).get("policy"), "fallback_v1": bool(out.get("fallback_v1"))}
        except Exception as e:  # noqa: BLE001
            rows[p["key"]] = {"action": "ERROR", "path": type(e).__name__, "why": None, "fallback_v1": False}
    policy.TYPO_VARIANTS_ON, policy.LONG_LOW_CONF_WORDS = False, 0
    return rows


def phase_arms():
    pop, dropped = population()
    frames = load(FRAMES, {"frames": {}})["frames"]
    arms = {name: run_arm(pop, frames, cfg) for name, cfg in ARM_DEFS.items()}
    base = arms["baseline"]
    changed = sorted({k for name, a in arms.items() if name != "baseline" for k, r in a.items() if r["action"] != base[k]["action"] or r["path"] != base[k]["path"]})
    save(ARMS, {"dropped_holdout": dropped, "n": len(pop), "arms": arms, "changed_keys": changed, "pop": {p["key"]: p for p in pop}})
    print(f"arms done: {len(arms)} arms x {len(base)} rows; rows that changed in ANY arm: {len(changed)}")


def phase_v1():
    import modal
    art = load(ARMS, None)
    arms, base = art["arms"], art["arms"]["baseline"]
    need = sorted({k for name, a in arms.items() if name != "baseline" for k, r in a.items() if base[k]["action"] in ABSTAIN and r["action"] == "answer"})
    v1 = load(V1, {})
    m = modal.Cls.from_name("chike-inference", "ChikeModel")()
    print(f"rows turned abstain -> answer by some arm: {len(need)}; already read: {len([k for k in need if k in v1])}")
    for k in need:
        if k in v1:
            continue
        q = art["pop"][k]["q"]
        try:
            o = m.run.remote(q)
            v1[k] = {"reply": o.get("reply"), "path": o.get("path")}
        except Exception as e:  # noqa: BLE001
            v1[k] = {"error": type(e).__name__}
        save(V1, v1)
    print("v1 replies stored:", len(v1))


def looks_refusal(reply):
    cfg = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
    phrases = [p.lower() for p in cfg.get("REFUSAL_PHRASES", cfg.get("refusal_phrases", []))] + ["sina uhakika"]
    r = (reply or "").lower()
    return any(p in r for p in phrases)


HANDREAD = os.path.join(RES, "measure_2c_handread_2026_12_04.json")
ORIGINS = ("a_live_or_founder", "b_authored", "c_generated")


def report():
    """Per ORIGIN (the founder's split: (a) real/live + founder-written, (b) authored, (c) generated variants) and per ARM: n, abstentions, over-abstentions (want=answer but abstained), correct abstentions,
    rows turned abstain->answer, and WRONG answers among them (from the hand-read verdicts in HANDREAD: key -> right|wrong|acceptable; a converted row with no verdict is counted `unread`, never as right)."""
    art, v1 = load(ARMS, None), load(V1, {})
    hand = load(HANDREAD, {}).get("verdicts", {})              # key -> right | wrong | acceptable: the FINAL verdict (the blind reader's; mine only where it said unsure)
    arms, pop = art["arms"], art["pop"]
    base = arms["baseline"]
    out = {"dropped_holdout": art["dropped_holdout"], "n": art["n"], "per_origin": {}}
    print(f"dropped hold-out messages: {art['dropped_holdout']} | population {art['n']} | frames present {len(base)}")
    for o in ORIGINS:
        keys = [k for k in base if pop[k]["origin"] == o]
        by = {w: sum(1 for k in keys if pop[k]["want"] == w) for w in ("answer", "refuse_or_abstain", "other")}
        print(f"\n== ORIGIN {o}: n={len(keys)}  want answer={by['answer']} refuse={by['refuse_or_abstain']} other={by['other']}")
        print(f"{'arm':14} {'abstain':>8} {'over-abst':>9} {'corr-abst':>9} {'became-ans':>10} {'wrong':>6} {'right/ok':>8} {'unread':>7}")
        out["per_origin"][o] = {"n": len(keys), "want": by, "arms": {}}
        for name, a in arms.items():
            ab = [k for k in keys if a[k]["action"] in ABSTAIN]
            over = [k for k in ab if pop[k]["want"] == "answer"]
            corr = [k for k in ab if pop[k]["want"] == "refuse_or_abstain"]
            became = [k for k in keys if base[k]["action"] in ABSTAIN and a[k]["action"] == "answer"]
            wrong = [k for k in became if hand.get(k) == "wrong"]
            okk = [k for k in became if hand.get(k) in ("right", "acceptable")]
            unread = [k for k in became if k not in hand]
            out["per_origin"][o]["arms"][name] = {"abstain": len(ab), "over_abstain": len(over), "correct_abstain": len(corr), "became_answer": len(became), "wrong": len(wrong), "right_or_ok": len(okk), "unread": len(unread)}
            print(f"{name:14} {len(ab):8} {len(over):9} {len(corr):9} {len(became):10} {len(wrong):6} {len(okk):8} {len(unread):7}")
    save(os.path.join(RES, "measure_2c_report_2026_12_04.json"), out)
    print("\nCHANGED ROWS (abstain -> answer) with the v1 reply, for the hand read:")
    seen = set()
    for name, a in arms.items():
        if name == "baseline":
            continue
        for k, r in a.items():
            if base[k]["action"] in ABSTAIN and r["action"] == "answer":
                p = pop[k]
                tag = "" if k not in seen else " (repeat)"
                seen.add(k)
                if tag:
                    print(f"[{name}] {p['id']} (repeat of an earlier row)")
                    continue
                print(f"[{name}] {p['origin']} {p['src']}:{p['id']} want={p['want']} kind={p['kind']} why={r['why']} verdict={hand.get(k, 'UNREAD')}\n   Q: {p['q'][:150]}\n   v1: {((v1.get(k) or {}).get('reply') or '')[:280]}")


BLIND_IN = os.path.join(RES, "measure_2c_blind_input_2026_12_04.jsonl")
BLIND_MAP = os.path.join(RES, "measure_2c_blind_map_2026_12_04.json")


def gold_of(p):
    """The gate row's gold answer (the only source that has one), else ''. The blind reader sees it; it never sees arm, origin, id or source."""
    if p["src"] != "gate":
        return ""
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        for l in open(os.path.join(REPO, "eval", "accuracy_gate", f), encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                if r["id"] == p["id"]:
                    return r.get("correct_answer_sw", "")
    return ""


def phase_blind():
    """Export every converted row (abstain -> answer in ANY arm) SHUFFLED (seeded) with no arm name, origin, id or source: what a blind reader needs and nothing that says which option produced it."""
    import random
    art, v1 = load(ARMS, None), load(V1, {})
    base = art["arms"]["baseline"]
    keys = sorted({k for n, a in art["arms"].items() if n != "baseline" for k, r in a.items() if base[k]["action"] in ABSTAIN and r["action"] == "answer"})
    random.Random(20261204).shuffle(keys)
    rows, mp = [], {}
    for i, k in enumerate(keys):
        p = art["pop"][k]
        bid = f"r{i + 1:03d}"
        exp = {"answer": "the system should ANSWER this", "refuse_or_abstain": "the system should DECLINE (out of scope / not covered)"}.get(p["want"], "no expectation recorded")
        rows.append({"id": bid, "question": p["q"], "expected": exp, "gold_answer": gold_of(p), "reply": (v1.get(k) or {}).get("reply") or ""})
        mp[bid] = k
    with open(BLIND_IN, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    save(BLIND_MAP, mp)
    print(f"blind input: {len(rows)} rows -> {BLIND_IN}")


def phase_ingest():
    """python measure_2c ingest <blind_verdicts.json> [my_verdicts.json]: blind verdicts {rid: right|wrong|acceptable|unsure}; mine {rid: right|wrong|acceptable} used ONLY for rows the blind reader called unsure."""
    mp = load(BLIND_MAP, {})
    blind = json.load(open(sys.argv[2], encoding="utf-8"))
    mine = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
    verdicts, by, unresolved = {}, {}, []
    for rid, key in mp.items():
        v = blind.get(rid)
        if v in ("right", "wrong", "acceptable"):
            verdicts[key], by[key] = v, "blind"
        elif v == "unsure" and mine.get(rid) in ("right", "wrong", "acceptable"):
            verdicts[key], by[key] = mine[rid], "claude (blind reader said unsure)"
        else:
            unresolved.append(rid)
    save(HANDREAD, {"verdicts": verdicts, "by": by, "blind_raw": blind, "unresolved": unresolved})
    print(f"verdicts: {len(verdicts)} ({sum(1 for b in by.values() if b == 'blind')} blind, {sum(1 for b in by.values() if b != 'blind')} mine) | unresolved: {unresolved}")


def decide():
    """THE DECISION RULE (founder, 2026-12-04), executed, with its path printed:
      0 a candidate must convert >= 1 over-abstention into a right/acceptable answer, else it is no better than the baseline;
      1 SOURCE (a) first: if the candidate arms differ on (a) in (wrong, abstentions), A wins only if (wrong, abstentions) on (a) <= every B arm's, else the best B is the candidate;
      2 if (a) is NOT informative: decide on (b)+(c) COMBINED, lowest (weighted wrong, abstentions) wins, where a wrong answer on an OUT-OF-SCOPE message counts DOUBLE;
      3 a tie that remains -> SHIP NEITHER and keep the baseline ("a change with no measured gain is not worth the risk")."""
    art = load(ARMS, None)
    hand = load(HANDREAD, {}).get("verdicts", {})
    arms, pop = art["arms"], art["pop"]
    base = arms["baseline"]
    cand_all = [n for n in arms if n != "baseline"]

    def stats(name, origins):
        keys = [k for k in base if pop[k]["origin"] in origins]
        a = arms[name]
        became = [k for k in keys if base[k]["action"] in ABSTAIN and a[k]["action"] == "answer"]
        wrong = [k for k in became if hand.get(k) == "wrong"]
        w = sum(2 if pop[k]["want"] == "refuse_or_abstain" else 1 for k in wrong)
        gain = sum(1 for k in became if hand.get(k) in ("right", "acceptable") and pop[k]["want"] == "answer")
        unread = [k for k in became if k not in hand]
        ab = sum(1 for k in keys if a[k]["action"] in ABSTAIN)
        return {"wrong": len(wrong), "weighted_wrong": w, "abstain": ab, "gain": gain, "unread": len(unread)}
    path = []
    allo = ("a_live_or_founder", "b_authored", "c_generated")
    tot = {n: stats(n, allo) for n in cand_all}
    if any(v["unread"] for v in tot.values()):
        print("DECISION NOT POSSIBLE: converted rows are still unread")
        return None
    # STEP 0 FIRST: an arm that converts no over-abstention into a right answer IS the baseline; it is not a candidate and must not be ranked (a first draft ranked it and manufactured a false tie)
    cand = [n for n in cand_all if tot[n]["gain"] >= 1]
    path.append("step 0 candidates (gain >= 1): " + (", ".join(cand) if cand else "NONE") + "; no gain: " + (", ".join(n for n in cand_all if n not in cand) or "-"))
    if not cand:
        for line in path:
            print(line)
        print("DECISION: SHIP NEITHER (keep the baseline)")
        save(os.path.join(RES, "measure_2c_decision_2026_12_04.json"), {"path": path, "winner": None, "totals": tot})
        return None
    sa = {n: stats(n, ("a_live_or_founder",)) for n in cand}
    informative = len({(v["wrong"], v["abstain"]) for v in sa.values()}) > 1
    path.append(f"(a) informative: {informative}  " + "; ".join(f"{n}=(wrong {v['wrong']}, abst {v['abstain']})" for n, v in sa.items()))
    if informative:
        bs = [n for n in cand if n.startswith("B_")]
        if "A_typo_list" not in cand:
            winner = min(bs, key=lambda n: (sa[n]["wrong"], sa[n]["abstain"])) if bs else None
            path.append(f"step 1 on (a): A has no gain -> candidate {winner}")
        elif not bs:
            winner = "A_typo_list"
            path.append("step 1 on (a): no B arm has gain -> candidate A_typo_list")
        else:
            best_b = min(bs, key=lambda n: (sa[n]["wrong"], sa[n]["abstain"]))
            a_ok = (sa["A_typo_list"]["wrong"], sa["A_typo_list"]["abstain"]) <= (sa[best_b]["wrong"], sa[best_b]["abstain"])
            winner = "A_typo_list" if a_ok else best_b
            path.append(f"step 1 on (a): A {'is at least as good as' if a_ok else 'is WORSE than'} the best B ({best_b}) -> candidate {winner}")
    else:
        bc = {n: stats(n, ("b_authored", "c_generated")) for n in cand}
        ranked = sorted(cand, key=lambda n: (bc[n]["weighted_wrong"], bc[n]["abstain"]))
        path.append("step 2 on (b)+(c), OOS wrong counts double: " + "; ".join(f"{n}=(w{bc[n]['weighted_wrong']}, abst {bc[n]['abstain']})" for n in ranked))
        top = (bc[ranked[0]]["weighted_wrong"], bc[ranked[0]]["abstain"])
        tied = [n for n in ranked if (bc[n]["weighted_wrong"], bc[n]["abstain"]) == top]
        if len(tied) > 1:
            path.append(f"step 3: still tied ({', '.join(tied)}) -> SHIP NEITHER")
            winner = None
        else:
            winner = ranked[0]
    for line in path:
        print(line)
    print("DECISION:", winner or "SHIP NEITHER (keep the baseline)")
    save(os.path.join(RES, "measure_2c_decision_2026_12_04.json"), {"path": path, "winner": winner, "totals": tot})
    return winner


if __name__ == "__main__":
    {"frames": phase_frames, "arms": phase_arms, "v1": phase_v1, "blind": phase_blind, "ingest": phase_ingest, "report": report, "decide": decide}[sys.argv[1]]()
