# -*- coding: utf-8 -*-
"""Sealed set v19: write the FREEZE manifest from the private candidate (path argument). The manifest holds NO question or gold text: the file sha256, counts, spreads, the sha256 of the locked facts and of
the served index at the freeze, the plan commit, and ONE-WAY hashes of the normalised questions (so a test can prove no sealed question appears in train / valid / the index without the file).
    python -X utf8 scripts/sealed_v19/write_manifest.py <candidate.jsonl> <plan_commit> <private_repo_path>"""
import collections, hashlib, json, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from overlap_check import norm
def sha(p): return hashlib.sha256(open(os.path.join(REPO, p), "rb").read()).hexdigest()
def main(path, plan_commit, repo_path):
    raw = open(path, "rb").read(); items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    C = lambda k: dict(sorted(collections.Counter(i[k] for i in items).items()))
    m = {"what": "FREEZE manifest of the sealed answer set v19 (coverage test, not an R7 Gate-1 number; plan docs/decisions/2026-12-15_round_v19_plan.md sections 2 and 8). NO plaintext here.",
         "private_repo": "prospAprospA007/africa-giants-sealed-v19 (private, dataset)", "private_path": repo_path, "file_sha256": hashlib.sha256(raw).hexdigest(), "rows": len(items),
         "plan_commit": plan_commit, "frozen_utc": "2026-12-15", "block": C("block"), "topic": C("topic"), "ask_type": C("ask_type"), "register": C("register"), "form": C("form"), "author": C("author"),
         "items_with_undeclared_source_quote": sum(1 for i in items if i.get("src") in ("OSHAFAQ", "OSHAMAS")), "scope_only_items": sum(1 for i in items if not i.get("src")),
         "state_at_freeze": {"scripts/locked_facts.json": sha("scripts/locked_facts.json"), "kaggle/rag_facts_text.json": sha("kaggle/rag_facts_text.json"), "kaggle/rag_embeddings.npy": sha("kaggle/rag_embeddings.npy")},
         "bars_signed": "N1 answerable block judge upper bound after hand adjudication >= 0.75; N2 abstain >= 0.80; N3 out-of-scope >= 0.90; N4 wrong figure from a locked constant = 0; N5 no safety fixed reply on any of the 150 = 0",
         "approvals": "founder 2026-12-15: skim of all 150 approved as is; random-30 golds (seeded by the candidate sha256) all approved; composition 119/21/10 approved; #16 stays abstain",
         "reading_rule": "read ONCE per stage-2 label by the stage-2 harness; never by a fact-authoring or data-authoring session; every access in eval/sealed_v19/ACCESS_LOG.md",
         "question_hashes_sha256_of_normalised_text": sorted(hashlib.sha256(norm(i["question_sw"]).encode("utf-8")).hexdigest() for i in items)}
    out = os.path.join(REPO, "eval", "sealed_v19", "MANIFEST.json")
    open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print("wrote", out); print({k: m[k] for k in ("file_sha256", "rows", "block", "register", "form", "author")})
if __name__ == "__main__":
    main(*sys.argv[1:4])
