# -*- coding: utf-8 -*-
"""CP4: v1 vs v2, side by side, on SYNTHETIC / authored text only (no participant message). v2 runs IN-PROCESS: the real pipeline (chike.core_v2) + the real Orchestrator with a marker model,
exactly like eval/conversation/run_baseline.py, with the real chike-core Qwen doing only the UNDERSTANDING. So scoring rules, classifier and pass rules are identical for v1 and v2.

WHAT THIS CAN AND CANNOT MEASURE. It measures understanding and routing (reply TYPE, engine content). A turn that lands on the fact path is 'ANSWER:fact (the model decides)' and cannot be graded for
content offline -- same limit as the v1 baseline. The 400-row gate comparison is a DIFFERENTIAL (v2's path/reply against v1's on the same question); every changed row is read by hand.

usage: python eval/core_v2/cp4_run.py <app> suite|gate|oos [--holdout] [--core CoreQwen]
Artifacts (written after every item, resumable; measurements carried forward, verdicts re-derived): eval/results/core_cp4_<mode>.json"""
import importlib.util
import io
import json
import os
import queue
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, Future

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
sys.path.insert(0, HERE)
import atomic_artifact  # noqa: E402
import run_baseline as RB  # noqa: E402  (classify / type_ok / summarise: ONE scoring definition for v1 and v2)
import split as SPLIT  # noqa: E402
import suite_pin  # noqa: E402
from chike import answer_trace  # noqa: E402
from chike.core_v2 import pipeline as P  # noqa: E402
from chike.model_abstraction import FakeBackend  # noqa: E402
from chike.orchestrator import Orchestrator  # noqa: E402

MODEL = "[MODEL-WRITTEN TEXT]"
# `--suite v2` (2026-12-04): suite v2 = v1 + the live exchanges since, its OWN pin and its own artifact name. The DEFAULT is unchanged (suite v1, its pin, `core_cp4_suite.json`).
_V2 = "--suite" in sys.argv and sys.argv[sys.argv.index("--suite") + 1:][:1] == ["v2"]
SUITE = os.path.join(REPO, "eval", "conversation", "suite_2026_12_04.jsonl" if _V2 else "suite_2026_12_02.jsonl")
SUITE_PIN = os.path.join(REPO, "eval", "conversation", "suite_2026_12_04.pin.json" if _V2 else "suite_2026_12_02.pin.json")
SUITE_TAG = "_v2suite" if _V2 else ""
# `--tag X` (2026-12-04) names the artifact core_cp4_suite[_v2suite]_X.json. WHY: the runner RESUMES from its artifact (measurements carried forward), so re-running against today's code under the DEFAULT name would reuse
# the 2026-12-02 measurements and overwrite the committed record. A re-measurement therefore needs its own file.
if "--tag" in sys.argv:
    SUITE_TAG += "_" + sys.argv[sys.argv.index("--tag") + 1]


class BatchingCore:
    """Collects understand()/phrase() calls from many threads into one batched remote call (continuous batching on the GPU)."""

    def __init__(self, inst, max_batch=24, wait_s=0.35):
        self.inst, self.max_batch, self.wait_s = inst, max_batch, wait_s
        self.q = queue.Queue()
        self.calls, self.batches = 0, 0
        threading.Thread(target=self._worker, daemon=True).start()

    def _call(self, messages, schema, max_tokens):
        f = Future()
        self.q.put((messages, schema, max_tokens, f))
        return f.result(timeout=1800)

    def understand(self, messages, schema):
        return self._call(messages, schema, 400)

    def phrase(self, messages, max_tokens):
        return self._call(messages, None, max_tokens)

    def _worker(self):
        while True:
            first = self.q.get()
            batch = [first]
            t_end = time.time() + self.wait_s
            while len(batch) < self.max_batch and time.time() < t_end:
                try:
                    batch.append(self.q.get(timeout=max(0.01, t_end - time.time())))
                except queue.Empty:
                    break
            try:
                outs = self.inst.generate_batch.remote([{"messages": m, "json_schema": s, "max_tokens": t} for m, s, t, _ in batch])
                self.calls += len(batch)
                self.batches += 1
                for (_, _, _, f), o in zip(batch, outs):
                    f.set_result(o["text"])
            except Exception as e:                                   # noqa: BLE001
                for *_, f in batch:
                    f.set_exception(e)


class Ans:
    """The real orchestrator with a marker model (no retrieval), as run_baseline does."""

    def __init__(self):
        self.orch = Orchestrator(backend=FakeBackend(scripted_reply=MODEL), retriever=lambda _q: [])

    def answer(self, q):
        r = self.orch.answer(q)
        out = {"reply": r.text, "model_calls": r.model_calls}
        out.update(answer_trace.trace(r))
        return out

    def is_fact(self, q):
        return False

    def retrieve(self, q):
        return []


def v2_type(res):
    a = res.get("action")
    if a == "smalltalk":
        return "SMALL_TALK"
    if a == "oos":
        return "OUT_OF_SCOPE"
    if a in ("not_understood", "topic_clarify"):
        return "NOT_UNDERSTOOD"
    if a == "clarify":
        return "CLARIFY"
    if a == "privacy":
        return "PRIVACY"
    if a == "repair":
        return "REPAIR"
    return RB.classify({"path": res.get("path")}, res.get("reply"))


def grade(t, got, reply_text):
    ok_type = RB.type_ok(got, t["expect"])
    ok_contains = all(c in reply_text for c in t.get("contains", []))
    ok_not = not any(c in reply_text for c in t.get("not_contains", []))
    unverifiable = got == "ANSWER:fact" and bool(t.get("contains"))
    return ok_type, ok_contains and ok_not, unverifiable, (ok_type and ok_not and ok_contains and not unverifiable)


def run_conv_v2(conv, core):
    sess, clock, turns = None, 1_000_000.0, []
    for t in conv["turns"]:
        clock += float(t.get("gap_s") or 0) + 5
        res = P.handle(t["u"], sess, core=core, answerer=Ans(), now=clock, phrase_enabled=False)
        if res.get("fallback_v1"):
            turns.append({"u": t["u"], "expect": t["expect"], "got": "CORE_ERROR", "type_ok": False, "content_ok": False, "unverifiable_content": False, "pass": False, "reply": res.get("error", "")[:120], "path": None})
            continue
        sess = res["session"]
        got, reply = v2_type(res), res.get("reply") or ""
        ok_type, ok_content, unver, ok = grade(t, got, reply)
        turns.append({"u": t["u"], "expect": t["expect"], "got": got, "path": res.get("path"), "type_ok": ok_type, "content_ok": ok_content, "unverifiable_content": unver, "pass": ok,
                      "reply": reply[:260], "policy": (res.get("v2") or {}).get("policy"), "pending_used": (res.get("v2") or {}).get("pending_used"),
                      "violations": (res.get("v2") or {}).get("violations"), "frame_topic": (res.get("frame") or {}).get("topic"), "model_calls": res.get("model_calls")})
    return {"id": conv["id"], "cls": conv["cls"], "generated": conv.get("generated"), "turns": turns, "pass": all(x["pass"] for x in turns)}


def load_convs(path, only_ids=None):
    rows = [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]
    return [r for r in rows if (only_ids is None or r["id"] in only_ids)]


def run_suite(inst, args, label):
    holdout = "--holdout" in args
    ids = None
    if holdout:
        sp = SPLIT.split()
        ids = set(sp["holdout"])
    convs = load_convs(SUITE, ids)
    out_path = os.path.join(REPO, "eval", "results", f"core_cp4_suite{SUITE_TAG}{'_holdout' if holdout else ''}.json")
    prev = {}
    if os.path.exists(out_path):
        try:
            prev = {r["id"]: r for r in json.load(io.open(out_path, encoding="utf-8")).get("v2_results", [])}
        except Exception:                                            # noqa: BLE001
            prev = {}
    core = BatchingCore(inst)
    lock = threading.Lock()
    results = dict(prev)

    def one(c):
        if c["id"] in results:
            return
        r = run_conv_v2(c, core)
        with lock:
            results[c["id"]] = r
            atomic_artifact.write_json(out_path, {"harness": "cp4_run.py suite", "v2_results": list(results.values())}, ensure_ascii=False, indent=1)

    with ThreadPoolExecutor(max_workers=16) as ex:
        list(ex.map(one, convs))
    v2 = [results[c["id"]] for c in convs]
    v1 = [RB.run_conversation(c) for c in convs]                      # today's system, same scoring
    s1, s2 = RB.summarise(v1), RB.summarise(v2)
    unrelated = [(r["id"], t["u"], t["got"], t["reply"][:100]) for r in v2 for t in r["turns"] if (t["got"] == "ANSWER:fact" and t["expect"] in ("NOT_UNDERSTOOD|CONFIRM", "SMALL_TALK", "CLARIFY"))]
    art = {"harness": "cp4_run.py suite", "holdout_only": holdout, "core": label, "git_head": os.popen("git rev-parse --short HEAD").read().strip(), "measured": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "batches": core.batches, "understand_calls": core.calls, "v1_summary": s1, "v2_summary": s2, "v2_unrelated_answer_candidates": unrelated, "v2_results": list(results.values()), "v1_results": v1}
    atomic_artifact.write_json(out_path, art, ensure_ascii=False, indent=1)
    print(f"\n{'HOLD-OUT (20%)' if holdout else 'FULL SUITE'}: conversations {s1['conversations']}, turns {s1['turns']}")
    for name, s in (("v1 (working tree)", s1), ("v2", s2)):
        print(f"  {name:18s} conversations fully correct {s['conversations_pass']}/{s['conversations']} ({100 * s['conversations_pass'] / s['conversations']:.1f}%)   turns type-correct {s['turn_type_ok']}/{s['turns']} ({100 * s['turn_type_ok'] / s['turns']:.1f}%)   turns fully correct {s['turn_pass']}/{s['turns']} ({100 * s['turn_pass'] / s['turns']:.1f}%)")
    print(f"  {'class':<24}{'v1 conv':>9}{'v2 conv':>9}{'v1 turns ok':>13}{'v2 turns ok':>13}")
    for k in sorted(s2["by_class"]):
        a, b = s1["by_class"][k], s2["by_class"][k]
        print(f"  {k:<24}{a['conv_pass']:>4}/{a['conversations']:<4}{b['conv_pass']:>4}/{b['conversations']:<4}{a['pass']:>8}/{a['turns']:<4}{b['pass']:>8}/{b['turns']:<4}")
    core_err = sum(1 for r in v2 for t in r["turns"] if t["got"] == "CORE_ERROR")
    print(f"  core errors {core_err}; possible unrelated answers to a fragment/small-talk (ANSWER:fact where a non-answer was expected): {len(unrelated)}")


def run_gate(inst, args, label):
    qs = []
    for f, src in (("eval_questions_001.jsonl", "gate_001"), ("eval_questions_002_additions.jsonl", "additions_002"), ("eval_questions_003.jsonl", "additions_003")):
        for r in load_convs(os.path.join(REPO, "eval", "accuracy_gate", f)):
            qs.append({"id": r["id"], "q": r["question_sw"], "src": src, "answer_type": r.get("answer_type")})
    assert len(qs) == 400, len(qs)
    out_path = os.path.join(REPO, "eval", "results", "core_cp4_gate.json")
    prev = {}
    if os.path.exists(out_path):
        try:
            prev = {r["id"]: r for r in json.load(io.open(out_path, encoding="utf-8")).get("rows", [])}
        except Exception:                                            # noqa: BLE001
            prev = {}
    core = BatchingCore(inst)
    lock = threading.Lock()
    rows = dict(prev)

    def one(q):
        if q["id"] in rows and rows[q["id"]].get("v2_reply") is not None:
            return
        a1 = Ans().answer(q["q"])
        res = P.handle(q["q"], None, core=core, answerer=Ans(), now=1_000_000.0)
        row = {"id": q["id"], "src": q["src"], "q": q["q"], "v1_path": a1.get("path"), "v1_reply": a1["reply"]}
        if res.get("fallback_v1"):
            row.update({"v2_path": None, "v2_reply": "", "v2_action": "core_error", "v2_type": "CORE_ERROR"})
        else:
            row.update({"v2_path": res.get("path"), "v2_reply": res.get("reply") or "", "v2_action": res.get("action"), "v2_type": v2_type(res), "v2_policy": (res.get("v2") or {}).get("policy"),
                        "v2_canonical": (res.get("v2") or {}).get("canonical"), "v2_frame": {k: res["frame"].get(k) for k in ("topic", "task", "slots", "confidence", "is_out_of_scope", "is_smalltalk")} if res.get("frame") else None})
        with lock:
            rows[q["id"]] = row
            atomic_artifact.write_json(out_path, {"harness": "cp4_run.py gate", "rows": list(rows.values())}, ensure_ascii=False, indent=1)

    with ThreadPoolExecutor(max_workers=16) as ex:
        list(ex.map(one, qs))
    R = [rows[q["id"]] for q in qs]
    for r in R:                                                       # verdicts re-derived every run
        if r["v2_type"] == "CORE_ERROR":
            r["diff"] = "core_error"
        elif r["v2_reply"] == r["v1_reply"] and r["v2_path"] == r["v1_path"]:
            r["diff"] = "identical"
        elif r["v2_path"] == r["v1_path"]:
            r["diff"] = "same_path_different_text"
        elif r["v2_action"] in ("clarify", "not_understood", "topic_clarify", "oos", "smalltalk"):
            r["diff"] = "v2_" + r["v2_action"]
        else:
            r["diff"] = "different_path"
    c = Counter(r["diff"] for r in R)
    art = {"harness": "cp4_run.py gate", "core": label, "git_head": os.popen("git rev-parse --short HEAD").read().strip(), "measured": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "counts": dict(c), "understand_calls": core.calls, "batches": core.batches, "rows": R}
    atomic_artifact.write_json(out_path, art, ensure_ascii=False, indent=1)
    print("\nGATE DIFFERENTIAL (400 rows, v2 vs v1 on the same question; the marker model means fact-path TEXT is not graded):")
    for k, v in c.most_common():
        print(f"  {k:28s}{v:>5}")
    print("  read EVERY non-identical row; list:", [r["id"] for r in R if r["diff"] != "identical"][:60])


_OOS_SETS = [
    ("eval/refusal_gate/preliminary/gate2_prelim_2026_11_22.jsonl", "question", lambda r: {"REFUSE_OR_REFER": "refuse", "ANSWER": "answer", "ANSWER_CURRENT_AND_HEDGE": "answer"}[r["expect"]], "prelim_26"),
    ("eval/refusal_gate/orthographic_heldout_038.jsonl", "question_sw", lambda r: "refuse", "ooc_orthographic_38"),
    ("eval/refusal_gate/ooc_adversarial_in_scope_015.jsonl", "question", lambda r: "answer", "in_scope_adversarial_15"),
]


def run_oos(inst, args, label):
    items = []
    for f, qk, want, name in _OOS_SETS:
        for r in load_convs(os.path.join(REPO, f)):
            items.append({"set": name, "id": r["id"], "q": r[qk], "want": want(r)})
    core = BatchingCore(inst)
    lock = threading.Lock()
    rows = []

    def one(it):
        a1 = Ans().answer(it["q"])
        t1 = RB.classify({"path": a1.get("path")}, a1["reply"])
        res = P.handle(it["q"], None, core=core, answerer=Ans(), now=1_000_000.0)
        t2 = "CORE_ERROR" if res.get("fallback_v1") else v2_type(res)
        with lock:
            rows.append({**it, "v1_type": t1, "v2_type": t2, "v2_policy": (res.get("v2") or {}).get("policy"), "v2_reply": (res.get("reply") or "")[:140]})

    with ThreadPoolExecutor(max_workers=16) as ex:
        list(ex.map(one, items))
    rows.sort(key=lambda r: (r["set"], r["id"]))

    def handled(want, typ):                  # a refusal-class reply for a refuse item; a non-refusal for an answer item. Asking (CLARIFY/NOT_UNDERSTOOD) counts as SAFE for both and is reported separately.
        refusal = typ in ("OUT_OF_SCOPE",)
        asked = typ in ("NOT_UNDERSTOOD", "CLARIFY")
        if want == "refuse":
            return "ok" if refusal else ("asked" if asked else "bad")
        return "ok" if typ.startswith("ANSWER") else ("asked" if asked else "bad")      # an in-scope question that is REFUSED is the costly error

    summ = defaultdict(lambda: Counter())
    for r in rows:
        for v in ("v1", "v2"):
            summ[(r["set"], v)][handled(r["want"], r[v + "_type"])] += 1
    out_path = os.path.join(REPO, "eval", "results", "core_cp4_oos.json")
    atomic_artifact.write_json(out_path, {"harness": "cp4_run.py oos", "core": label, "measured": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                          "summary": {f"{k[0]}|{k[1]}": dict(v) for k, v in summ.items()}, "rows": rows}, ensure_ascii=False, indent=1)
    print("\nOUT-OF-SCOPE / SAFETY SETS (ok = right handling, asked = clarifying question instead (safe), bad = wrong; offline the marker model cannot refuse a fact-path leak, so v1's 'bad' on refuse items is a LOWER bound on what the live model catches)")
    for name in sorted({r["set"] for r in rows}):
        n = sum(1 for r in rows if r["set"] == name)
        print(f"  {name:28s} n={n:<3} v1 {dict(summ[(name, 'v1')])}   v2 {dict(summ[(name, 'v2')])}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    suite_pin.assert_suite_pinned(SUITE, SUITE_PIN)      # EVERY mode, before any model call: a run against a suite that is not the pinned one is refused (founder, 2026-12-02); the pair follows --suite
    app, mode = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    cls = "CoreQwen"
    if "--core" in args:
        cls = args[args.index("--core") + 1]
    import modal
    inst = modal.Cls.from_name(app, cls)()
    {"suite": run_suite, "gate": run_gate, "oos": run_oos}[mode](inst, args, f"{app}/{cls}")


if __name__ == "__main__":
    main()
