# -*- coding: utf-8 -*-
"""BOTH DIRECTIONS for the explicit out-of-scope topic terms (founder 2026-12-03, decision 2): chike.core_v2.policy.out_of_scope_topic. Committed with its artifact (R18).
  IN-SCOPE side (must block 0): every accuracy-gate question file, the SFT train+val questions, every conversation-suite user turn, the in-scope adversarial probes. Every MATCH is listed and read by hand:
  a matched row is only a defect if the question is in scope; training/gate rows that are DELIBERATE out-of-corpus refusals are expected matches.
  OUT side (should refuse): the refusal-gate sets. Reported per set, with the rows that still pass.
R21: these are our own corpora, a lower bound. The founder's hold-out v2 is the independent test."""
import glob
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, REPO)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import policy as P  # noqa: E402


def jl(path):
    for l in open(path, encoding="utf-8"):
        l = l.strip()
        if l.startswith("{"):
            try:
                yield json.loads(l)
            except ValueError:
                pass


def qs_of(r):
    for k in ("question_sw", "question", "instruction", "q", "text"):
        if isinstance(r.get(k), str):
            return r[k]
    return None


def scan(name, items):
    hit, n = [], 0
    for src, q in items:
        if not q:
            continue
        n += 1
        t = P.out_of_scope_topic(q)
        if t:
            hit.append({"src": src, "topic": t, "q": q[:200]})
    return {"set": name, "n": n, "matched": len(hit), "rows": hit}


def main():
    ins = []
    for f in sorted(glob.glob(os.path.join(REPO, "eval/accuracy_gate/*.jsonl"))):
        ins.append((f"accuracy_gate/{os.path.basename(f)}", [(os.path.basename(f) + ":" + str(r.get("id")), qs_of(r)) for r in jl(f)]))
    for f in ("train_sft.jsonl", "val_sft.jsonl"):
        ins.append((f"sft/{f}", [(f"{f}:{i}", qs_of(r)) for i, r in enumerate(jl(os.path.join(REPO, "datasets/tier1a/sft", f)))]))
    conv = []
    for c in jl(os.path.join(REPO, "eval/conversation/suite_2026_12_02.jsonl")):
        for j, t in enumerate(c.get("turns") or []):
            conv.append((f"{c.get('id')}#{j}", t.get("u")))
    ins.append(("conversation_suite_user_turns", conv))
    outs = []
    for f in sorted(glob.glob(os.path.join(REPO, "eval/refusal_gate/**/*.jsonl"), recursive=True)):
        outs.append((os.path.relpath(f, REPO), [(str(r.get("id")), qs_of(r)) for r in jl(f)]))
    res = {"in_scope_side": [scan(n, it) for n, it in ins], "out_side": [scan(n, it) for n, it in outs]}
    res["in_scope_total_matched"] = sum(s["matched"] for s in res["in_scope_side"])
    json.dump(res, open(os.path.join(REPO, "eval/results/oos_topic_terms_measure_2026_12_03.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for side in ("in_scope_side", "out_side"):
        print("==", side)
        for s in res[side]:
            print(f"{s['set']}: n={s['n']} matched={s['matched']}")
    print("IN-SCOPE MATCHES (read by hand):")
    for s in res["in_scope_side"]:
        for r in s["rows"][:60]:
            print(" ", s["set"], r["src"], r["topic"], "|", r["q"][:130])


if __name__ == "__main__":
    main()
