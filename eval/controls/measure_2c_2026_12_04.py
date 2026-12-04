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
    python eval/controls/measure_2c_2026_12_04.py frames|arms|v1|report"""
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


def population():
    """[{key, q, src, want, kind}] with provenance. Hold-out messages dropped (counted)."""
    pop, seen = [], set()

    def add(src, q, want, kind="", rid=""):
        k = norm(q)
        if k and k not in seen:
            seen.add(k)
            pop.append({"key": k, "q": q, "src": src, "want": want, "kind": kind, "id": rid})
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        for l in open(os.path.join(REPO, "eval", "accuracy_gate", f), encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                add("gate", r["question_sw"], "refuse_or_abstain" if r.get("answer_type") == "out_of_corpus_refusal" else "answer", r.get("subdomain", ""), r["id"])
    for l in open(os.path.join(REPO, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            t = r["turns"][0]
            e = t["expect"]
            want = "answer" if e.startswith("ANSWER") else ("refuse_or_abstain" if e.startswith("OUT_OF_SCOPE") else "other")
            add("suite", t["u"], want, r["cls"], r["id"])
    for l in open(os.path.join(REPO, "eval", "conversation", "probes_2c_2026_12_04.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            add("probe", r["q"], r["want"], r["kind"], r["id"])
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


def report():
    art, v1 = load(ARMS, None), load(V1, {})
    arms, pop = art["arms"], art["pop"]
    base = arms["baseline"]
    print(f"dropped hold-out messages: {art['dropped_holdout']} | population {art['n']} | frames present {len(base)}")
    print(f"{'arm':14} {'abstain':>8} {'over-abst':>9} {'correct-abst':>12} {'became-answer':>13} {'oos->answered(proxy wrong)':>26}")
    for name, a in arms.items():
        ab = [k for k, r in a.items() if r["action"] in ABSTAIN]
        over = [k for k in ab if pop[k]["want"] == "answer"]
        corr = [k for k in ab if pop[k]["want"] == "refuse_or_abstain"]
        became = [k for k, r in a.items() if base[k]["action"] in ABSTAIN and r["action"] == "answer"]
        oos_ans = [k for k in became if pop[k]["want"] == "refuse_or_abstain" and not looks_refusal((v1.get(k) or {}).get("reply"))]
        print(f"{name:14} {len(ab):8} {len(over):9} {len(corr):12} {len(became):13} {len(oos_ans):26}")
    print("\nCHANGED ROWS (abstain -> answer) with the v1 reply, for the hand read:")
    for name, a in arms.items():
        if name == "baseline":
            continue
        for k, r in a.items():
            if base[k]["action"] in ABSTAIN and r["action"] == "answer":
                p = pop[k]
                print(f"[{name}] {p['src']}:{p['id']} want={p['want']} kind={p['kind']} why={r['why']}\n   Q: {p['q'][:150]}\n   v1: {((v1.get(k) or {}).get('reply') or '')[:260]}")


if __name__ == "__main__":
    {"frames": phase_frames, "arms": phase_arms, "v1": phase_v1, "report": report}[sys.argv[1]]()
