# -*- coding: utf-8 -*-
"""v21 T2 (PC2-PC5) before/after sweep (R12c): route, clarify flag and reply text of every committed non-sealed eval question through the REAL Orchestrator with a silent backend. Offline, about four seconds.

  python eval/controls/v21_phase1/sweep_engine_routes.py snapshot OUT.json
  python eval/controls/v21_phase1/sweep_engine_routes.py diff BEFORE.json AFTER.json

A row that differs is the change's blast radius and is read by hand; every other row is an unchanged-route control. A fact-path reply is the constant 'MODEL' here: this measures code, never model wording (R24b).
Sealed, held-out and hold-out files are never opened."""
import glob
import io
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
_SKIP = ("seal", "heldout", "holdout", os.path.join("results", "runs"))


def questions():
    out = {}
    for f in sorted(glob.glob(os.path.join(REPO, "eval", "**", "*.jsonl"), recursive=True)):
        rel = os.path.relpath(f, REPO)
        if any(s in rel.lower() for s in _SKIP):
            continue
        for line in io.open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            texts = [r.get(k) for k in ("question_sw", "question", "q", "text", "u", "query")] + [t.get("u") for t in r.get("turns") or [] if isinstance(t, dict)]
            for q in texts:
                if isinstance(q, str) and 3 < len(q) < 900:
                    out.setdefault(q, rel)
    return out


def snapshot(path):
    sys.path.insert(0, REPO)
    from chike.model_abstraction import ModelBackend
    from chike.orchestrator import Orchestrator

    class Silent(ModelBackend):
        def generate(self, prompt, params=None):
            return "MODEL"
    qs = questions()
    assert len(qs) > 2000, f"only {len(qs)} questions found: the population is wrong"
    rows = {}
    for q, src in qs.items():
        r = Orchestrator(backend=Silent(), retriever=lambda *a, **k: ["x"], system_prompt="x").answer(q)
        rows[q] = {"route": "+".join(s.sub_question.computation_type or "fact" for s in r.sub_answers), "ask": r.needs_clarification, "text": r.text, "file": src}
    json.dump(rows, io.open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(rows), "questions")


def diff(a, b):
    x, y = (json.load(io.open(p, encoding="utf-8")) for p in (a, b))
    changed = [q for q in x if q in y and any(x[q][k] != y[q][k] for k in ("route", "ask", "text"))]
    for q in changed:
        print("*", q, f"<{y[q]['file']}>")
        for s, r in (("-", x[q]), ("+", y[q])):
            print("  ", s, r["route"], "ASK" if r["ask"] else "answer", r["text"][:300].replace("\n", " | "))
    print(f"{len(changed)} changed of {len(x)}; {sum(x[q]['ask'] and not y[q]['ask'] for q in changed)} asks became answers; {sum(not x[q]['ask'] and y[q]['ask'] for q in changed)} answers became asks")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    {"snapshot": snapshot, "diff": diff}[sys.argv[1]](*sys.argv[2:])


if __name__ == "__main__":
    main()
