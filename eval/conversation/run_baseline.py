# -*- coding: utf-8 -*-
"""BASELINE of the conversation suite against TODAY'S system (2026-12-02): replays every conversation turn by turn through what production does now -- the handler's clarification memory
(chike-whatsapp/handler_core: make_slot / slot_fresh / complete_slot, 30-minute expiry) in front of the REAL Orchestrator (routing, extraction, engines, fixed statements, the fact path) with a model that
returns a fixed marker. Measured BEFORE any fix (R18: harness and artifact are committed first).

WHAT THIS MEASURES AND WHAT IT CANNOT. It measures the UNDERSTANDING layers: did the turn reach the intended reply TYPE and, where deterministic, the intended content. It cannot measure the model's own wording,
so a turn that lands on the fact path is "ANSWER:fact (model decides)": it passes an expectation of ANSWER:fact and FAILS an expectation of NOT_UNDERSTOOD / SMALL_TALK / CLARIFY / a specific engine, because the
model is then free to answer anything (the live GN487A answer to a bare "6" is exactly that). A reviewer or a live run would be needed to grade WHAT it said.
The reply TYPES today's system can produce: ANSWER:<engine>, ANSWER:fixed, ANSWER:fact, CLARIFY, OUT_OF_SCOPE. It has no NOT_UNDERSTOOD, SMALL_TALK or CONFIRM at all.
Written after EVERY conversation (R16); resumes from the artifact. Run: python eval/conversation/run_baseline.py -> eval/results/conversation_baseline_2026_12_02.json"""
import importlib.util
import io
import json
import os
import sys
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
import atomic_artifact  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import suite_pin  # noqa: E402

# `--suite v2` selects suite v2 (2026-12-04: v1 + the live exchanges since, its OWN pin); the DEFAULT is unchanged: suite v1, its pin, its artifact.
_V2 = "--suite" in sys.argv and sys.argv[sys.argv.index("--suite") + 1:][:1] == ["v2"]
SUITE = os.path.join(HERE, "suite_2026_12_04.jsonl" if _V2 else "suite_2026_12_02.jsonl")
SUITE_PIN = os.path.join(HERE, "suite_2026_12_04.pin.json" if _V2 else "suite_2026_12_02.pin.json")
OUT = os.path.join(REPO, "eval", "results", "conversation_baseline_2026_12_04.json" if _V2 else "conversation_baseline_2026_12_02.json")

_spec = importlib.util.spec_from_file_location("hc_conv", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)

from chike import answer_trace  # noqa: E402
from chike.model_abstraction import FakeBackend  # noqa: E402
from chike.orchestrator import Orchestrator  # noqa: E402

MODEL = "[MODEL-WRITTEN TEXT]"
INSTANT_KINDS = ("count", "amount")


def classify(trace, text):
    """The reply type today's system produced, from the answer path (never from the wording)."""
    path = (trace.get("path") or "").split("+")[0]
    if path in ("refusal", "coverage_refusal"):
        return "OUT_OF_SCOPE"
    if path == "clarification" or path.endswith(":ask"):
        return "CLARIFY"
    if path.startswith("engine:fixed_statement"):
        return "ANSWER:fixed"
    if path.startswith("engine:"):
        return "ANSWER:" + path.split(":", 1)[1]
    if path == "fact":
        return "ANSWER:fact"
    return "UNKNOWN:" + path


def type_ok(got, expect):
    return got in expect.split("|")


def run_conversation(conv):
    """One session: the clarification memory in front of the orchestrator, exactly as modal_whatsapp.answer_and_send wires it (a reply either completes the slot or clears it)."""
    slot, clock, turns = None, 1_000_000.0, []
    for t in conv["turns"]:
        clock += float(t.get("gap_s") or 0) + 5
        text, used_slot = t["u"], False
        if slot is not None:
            fresh = hc.slot_fresh(slot, clock)
            completed = hc.complete_slot(slot, t["u"]) if fresh else None
            if completed:
                text, used_slot = completed, True
            slot = None                                           # consumed or cleared either way
        orch = Orchestrator(backend=FakeBackend(scripted_reply=MODEL), retriever=lambda _q: [])
        reply = orch.answer(text)
        tr = answer_trace.trace(reply)
        got = classify(tr, reply.text)
        ok_type = type_ok(got, t["expect"])
        reply_text = reply.text or ""
        ok_contains = all(c in reply_text for c in t.get("contains", []))
        ok_not = not any(c in reply_text for c in t.get("not_contains", []))
        # a turn that landed on the fact path cannot be graded for CONTENT offline: type-only (flagged), never a pass on a content expectation
        unverifiable = got == "ANSWER:fact" and bool(t.get("contains"))
        ok = ok_type and ok_not and (ok_contains and not unverifiable)
        new_slot = hc.make_slot(text, reply_text, clock, delivered=True) if got == "CLARIFY" else None
        if new_slot:
            slot = new_slot
        turns.append({"u": t["u"], "sent": text if used_slot else None, "expect": t["expect"], "got": got, "path": tr.get("path"), "type_ok": ok_type, "content_ok": ok_contains and ok_not,
                      "unverifiable_content": unverifiable, "pass": ok, "reply": reply_text[:260], "slot_used": used_slot})
    return {"id": conv["id"], "cls": conv["cls"], "generated": conv["generated"], "variation": conv.get("variation"), "turns": turns, "pass": all(x["pass"] for x in turns)}


def summarise(results):
    by_cls = defaultdict(lambda: Counter())
    turn_by_cls = defaultdict(lambda: Counter())
    got_for_expect = defaultdict(Counter)
    for r in results:
        by_cls[r["cls"]]["n"] += 1
        by_cls[r["cls"]]["pass"] += 1 if r["pass"] else 0
        for t in r["turns"]:
            turn_by_cls[r["cls"]]["turns"] += 1
            turn_by_cls[r["cls"]]["type_ok"] += 1 if t["type_ok"] else 0
            turn_by_cls[r["cls"]]["pass"] += 1 if t["pass"] else 0
            if not t["type_ok"]:
                got_for_expect[t["expect"]][t["got"]] += 1
    n = len(results)
    return {"conversations": n, "conversations_pass": sum(1 for r in results if r["pass"]), "turns": sum(len(r["turns"]) for r in results),
            "turn_type_ok": sum(1 for r in results for t in r["turns"] if t["type_ok"]), "turn_pass": sum(1 for r in results for t in r["turns"] if t["pass"]),
            "by_class": {k: {"conversations": v["n"], "conv_pass": v["pass"], **turn_by_cls[k]} for k, v in sorted(by_cls.items())},
            "wrong_type_given_for_expected": {k: dict(v) for k, v in got_for_expect.items()}}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:                                              # noqa: BLE001
        pass
    suite_pin.assert_suite_pinned(SUITE, SUITE_PIN)      # refuse a suite that is not the pinned one (founder, 2026-12-02); the pair follows --suite
    convs = [json.loads(l) for l in io.open(SUITE, encoding="utf-8") if l.strip()]
    results = []
    if os.path.exists(OUT):                                        # RESUME: measurements only; the summary and every verdict are re-derived
        try:
            prev = json.load(io.open(OUT, encoding="utf-8"))
            if prev.get("suite_conversations") == len(convs):
                results = prev.get("results", [])
        except Exception:                                          # noqa: BLE001
            results = []
    done = {r["id"] for r in results}
    git = os.popen("git rev-parse --short HEAD").read().strip()
    for c in convs:
        if c["id"] in done:
            continue
        results.append(run_conversation(c))
        atomic_artifact.write_json(OUT, {"harness": os.path.basename(__file__), "suite_conversations": len(convs), "git_head": git, "results": results}, ensure_ascii=False, indent=1)
    summary = summarise(results)
    atomic_artifact.write_json(OUT, {"harness": os.path.basename(__file__), "suite_conversations": len(convs), "git_head": git, "measured": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                     "what_it_measures": __doc__.split("WHAT THIS MEASURES")[1][:900], "summary": summary, "results": results}, ensure_ascii=False, indent=1)
    s = summary
    print(f"BASELINE (today's system): {s['conversations_pass']}/{s['conversations']} conversations fully correct ({100 * s['conversations_pass'] / s['conversations']:.1f}%); "
          f"turn type correct {s['turn_type_ok']}/{s['turns']} ({100 * s['turn_type_ok'] / s['turns']:.1f}%); turn fully correct {s['turn_pass']}/{s['turns']} ({100 * s['turn_pass'] / s['turns']:.1f}%)")
    print(f"  {'class':<24}{'conv':>5}{'pass':>6}{'turns':>7}{'type ok':>9}{'pass':>6}")
    for k, v in s["by_class"].items():
        print(f"  {k:<24}{v['conversations']:>5}{v['conv_pass']:>6}{v['turns']:>7}{v['type_ok']:>9}{v['pass']:>6}")
    print("  what it gave when the TYPE was wrong (expected -> got):")
    for k, v in sorted(s["wrong_type_given_for_expected"].items(), key=lambda kv: -sum(kv[1].values())):
        print(f"    {k:<40} {dict(v)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
