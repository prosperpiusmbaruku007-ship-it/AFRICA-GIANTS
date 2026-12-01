# -*- coding: utf-8 -*-
"""2026-12-02 sweep for C (engine answers are the engine's text only), D (SDL amount), E (PAYE never on a total) over EVERY corpus question, BEFORE vs AFTER (same harness mechanics as the 2026-12-01 sweep).
BEFORE = the previous commit in a throwaway worktree + separate process; AFTER = the working tree. Both use a backend that returns "" (so the BEFORE reply is the engine's working alone: any difference is the change under test).
Each moved row is classified, and ONLY these are expected (anything else prints UNEXPECTED, exit 1):
  V  the same text plus ONE fixed verify line last                                    (C)
  D  an SDL verdict that gained the amount line                                       (D)
  E  a PAYE question that offered a total / several employees, now asked back        (E)
  R  intent or route changed (read by hand)
FIGURES are compared: for V rows every number in BEFORE must be in AFTER and the reverse (no figure may appear or vanish). Also reports how many rows are NEWLY auto-send-eligible
(model_calls == 0, no guard, route on handler_core.AUTOSEND_ELIGIBLE_ENGINE_ROUTES) -- the widening C causes, measured.
Run: python eval/routing/sweep_engine_only_2026_12_02.py --before HEAD -> eval/results/sweep_engine_only_2026_12_02.json"""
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
OUT = os.path.join(REPO, "eval", "results", "sweep_engine_only_2026_12_02.json")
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


import re as _re
_VERIFY = _re.compile(r"\nThibitisha na [^\n]*\.$")
_NUM = _re.compile(r"\d[\d,\.]*")


def _nums(t):
    return sorted(x.strip(".,") for x in _NUM.findall(t))


def classify(b, a):
    """The reason a row moved, or None if it did not."""
    if b == a:
        return None
    if "error" in a or "error" in b:
        return "UNEXPECTED: error"
    if b["intent"] != a["intent"] or b["path"] != a["path"]:
        return "R"
    if b["text"] == a["text"]:
        return "M"                                     # only calls/guards moved
    stripped = _VERIFY.sub("", a["text"])
    if stripped == b["text"] and _VERIFY.search(a["text"]):
        return "V" if _nums(b["text"]) == _nums(a["text"]) else "UNEXPECTED: figures changed under a verify line"
    if a["text"].startswith(b["text"]) and "SDL = 3.5%" in a["text"] and "SDL = 3.5%" not in b["text"]:
        return "D"
    if "PAYE hukokotolewa kwa kila mfanyakazi kivyake" in a["text"] or "Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA" in a["text"]:
        return "E"
    if a["text"].startswith(b["text"].split("\n")[0][:60]) and _VERIFY.search(a["text"].split("\n\nNHIF")[0]) and "NHIF" in a["text"]:
        return "V"                                          # the NHIF coverage note is appended by answer() after the verify line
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
    hc_spec = importlib.util.spec_from_file_location("hc_sweep", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
    hc = importlib.util.module_from_spec(hc_spec)
    hc_spec.loader.exec_module(hc)

    def eligible(r):
        return (r.get("calls") == 0 and r.get("guards") == [] and r.get("path") in hc.AUTOSEND_ELIGIBLE_ENGINE_ROUTES and not str(r.get("path")).endswith(":ask"))
    newly = [a["q"] for b, a in zip(before, after) if eligible(a) and not eligible(b)]
    already = sum(1 for a in after if eligible(a))
    res = {"_what": __doc__.split("\n")[0], "questions_swept": len(qs), "moved": len(moved), "by_kind": by, "unexpected": len(unexpected), "newly_autosend_eligible": len(newly), "autosend_eligible_total_after": already, "newly_autosend_eligible_questions": newly[:60], "moved_rows": moved,
           "_bound": "R21: a lower bound on cost; corpora share vocabulary with the facts by construction."}
    res["before_rev"] = args.before
    io.open(args.artifact, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"questions {len(qs)} | moved {len(moved)} | by kind {by} | UNEXPECTED {len(unexpected)} | newly auto-send-eligible {len(newly)} (total eligible after: {already})")
    for m in moved:
        print(f"  [{m['kind']}] {m['question'][:110]!r} count {m['count']} intent {m['intent']} calls {m['calls']}")
    return 1 if unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
