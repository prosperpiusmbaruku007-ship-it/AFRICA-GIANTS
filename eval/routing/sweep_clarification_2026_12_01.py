# -*- coding: utf-8 -*-
"""2026-12-01 sweep for the clarification work (B headcount nouns, C deterministic-only count, D SDL rate line) over EVERY corpus question, BEFORE vs AFTER.

BEFORE = HEAD in a throwaway worktree and a SEPARATE PROCESS (never a module reload: R24b). AFTER = the working tree. Both run the REAL orchestrator with a backend that returns "" (no GPU), a fixed
retriever, and record per question: parse_count, detect_intent, the deterministic text, model_calls, path, guards. Population = the same loader the levy-party and statement-route sweeps use
(`sweep_levy_party_2026_10_10._load_corpora`), so "every corpus question" means the same thing in all of them; it includes the 400 gate rows.

Expected moves, and ONLY these (anything else is printed as UNEXPECTED and the exit code is 1):
  B   parse_count changed from None -> N because a noun variant (wafanyakayi/staff/...) now counts          (reads a headcount that was always stated)
  C   ONLY model_calls went down; route, parsed count and text are identical                               (the extractor's model fallback no longer runs for the SDL headcount)
  D   the text of an SDL below-threshold answer gained the rate line
  BC  a row whose route/text moved BECAUSE its count is now parsed
  R   intent none -> sdl/nssf/wcf from the 2026-12-01 routing cues (each diversion is READ, not counted)
R21: a lower bound. These corpora share vocabulary with the facts by construction.
Run: python eval/routing/sweep_clarification_2026_12_01.py     -> eval/results/sweep_clarification_2026_12_01.json"""
import argparse
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "eval", "results", "sweep_clarification_2026_12_01.json")
FIXED_FACTS = ("SDL: asilimia 3.5 ya jumla ya mishahara, kwa mwajiri mwenye wafanyakazi 10 au zaidi.",)


def _corpora():
    spec = importlib.util.spec_from_file_location("sweep_levy_party", os.path.join(HERE, "sweep_levy_party_2026_10_10.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = m._load_corpora()
    return rows


def capture(tree, questions):
    sys.path.insert(0, tree)
    for mod in [m for m in list(sys.modules) if m == "chike" or m.startswith("chike.")]:
        del sys.modules[mod]
    from chike.model_abstraction import ModelBackend                       # noqa: PLC0415
    from chike.orchestrator import Orchestrator                            # noqa: PLC0415
    from chike import routing, answer_trace                                # noqa: PLC0415
    from chike import swahili_numbers as swn                               # noqa: PLC0415

    class _B(ModelBackend):
        def generate(self, prompt, params=None):
            return ""

    out = []
    for q in questions:
        orch = Orchestrator(_B(), retriever=lambda _q: list(FIXED_FACTS), ooc_phrases=[], in_scope_phrases=[])
        try:
            reply = orch.answer(q)
            t = answer_trace.trace(reply)
            rec = {"q": q, "text": reply.text or "", "path": t["path"], "calls": t["model_calls"], "guards": t["guards"]}
        except Exception as e:                                             # noqa: BLE001
            rec = {"q": q, "error": f"{type(e).__name__}: {e}"}
        rec["count"] = swn.parse_count(q)
        rec["intent"] = routing.detect_intent(q)
        out.append(rec)
    return out


def classify(b, a):
    """The reason a row moved, or None if it did not."""
    if b == a:
        return None
    if "error" in a or "error" in b:
        return "UNEXPECTED: error"
    count_moved = b["count"] != a["count"]
    text_moved = b["text"] != a["text"]
    route_moved = (b["path"], b["intent"]) != (a["path"], a["intent"])
    only_calls = (not text_moved and not route_moved and not count_moved and b["calls"] != a["calls"])
    # C: ONLY the model-call count moved, and it went DOWN (the SDL headcount no longer asks the model; the answer text, route and parsed count are identical)
    if only_calls and a["calls"] is not None and b["calls"] is not None and a["calls"] < b["calls"]:
        return "C"
    # R (2026-12-01, routing): a bare first-person applicability ask ("Natakiwa kulipa SDL?", "nalipa SDL?", "Nina wajibu wa kulipa SDL?") moved from the fact path (intent none) to a levy engine. EVERY one is read by hand.
    if b["intent"] == "none" and a["intent"] in ("sdl", "nssf", "wcf") and not count_moved:
        return "R"
    if count_moved and b["count"] is None:
        return "B" if not (text_moved or route_moved) else "BC"
    if text_moved and not route_moved and not count_moved and "SDL haihusiki" in a["text"] and a["text"].startswith(b["text"][:60]) \
            and "Ukifikia wafanyakazi 10 au zaidi, SDL ni asilimia" in a["text"] and "Ukifikia" not in b["text"]:
        return "D"
    if text_moved and "Ukifikia wafanyakazi 10 au zaidi, SDL ni asilimia" in a["text"] and "SDL haihusiki" in a["text"]:
        return "D"
    return "UNEXPECTED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", action="store_true")
    ap.add_argument("--tree", default=REPO)
    ap.add_argument("--questions")
    ap.add_argument("--out")
    ap.add_argument("--before", default="HEAD", help="the BEFORE revision (default HEAD)")
    ap.add_argument("--artifact", default=OUT, help="where the result is written")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:                                                      # noqa: BLE001
        pass
    if args.capture:
        qs = json.load(io.open(args.questions, encoding="utf-8"))
        io.open(args.out, "w", encoding="utf-8").write(json.dumps(capture(args.tree, qs), ensure_ascii=False))     # a FILE, never the console (R16)
        return 0

    corp = _corpora()
    seen, qs = set(), []
    for r in corp:
        q = r["q"]
        if q not in seen:
            seen.add(q)
            qs.append(q)
    assert len(qs) > 2000, f"population shrank to {len(qs)}: the loader broke"
    after = capture(REPO, qs)

    tmp = tempfile.mkdtemp(prefix="sweep_clar_before_")
    wt = os.path.join(tmp, "tree")
    try:
        r = subprocess.run(["git", "worktree", "add", "--detach", wt, args.before], cwd=REPO, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:300]
        qf = os.path.join(tmp, "q.json")
        io.open(qf, "w", encoding="utf-8").write(json.dumps(qs, ensure_ascii=False))
        of = os.path.join(tmp, "before.json")
        me = os.path.join(wt, "_sweep_capture.py")
        shutil.copy(os.path.abspath(__file__), me)
        # the capture needs the loader module only in main(); capture mode imports nothing else from eval/
        p = subprocess.run([sys.executable, me, "--capture", "--tree", wt, "--questions", qf, "--out", of], capture_output=True, cwd=wt)
        assert p.returncode == 0, (p.stderr or b"")[-500:]
        before = json.load(io.open(of, encoding="utf-8"))
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=REPO, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)

    assert len(before) == len(after) == len(qs)
    moved, by = [], {}
    for b, a in zip(before, after):
        k = classify(b, a)
        if k:
            by[k] = by.get(k, 0) + 1
            moved.append({"kind": k, "question": a["q"], "count": [b["count"], a["count"]], "intent": [b["intent"], a["intent"]], "path": [b["path"], a["path"]],
                          "calls": [b["calls"], a["calls"]], "text_before": b["text"][:400], "text_after": a["text"][:400]})
    unexpected = [m for m in moved if m["kind"].startswith("UNEXPECTED")]
    res = {"_what": __doc__.split("\n")[0], "questions_swept": len(qs), "moved": len(moved), "by_kind": by, "unexpected": len(unexpected), "moved_rows": moved,
           "_bound": "R21: a lower bound on cost; corpora share vocabulary with the facts by construction."}
    res["before_rev"] = args.before
    io.open(args.artifact, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"questions {len(qs)} | moved {len(moved)} | by kind {by} | UNEXPECTED {len(unexpected)}")
    for m in moved:
        print(f"  [{m['kind']}] {m['question'][:110]!r} count {m['count']} intent {m['intent']} calls {m['calls']}")
    return 1 if unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
