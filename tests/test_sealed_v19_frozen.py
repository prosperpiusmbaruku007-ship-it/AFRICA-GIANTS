# -*- coding: utf-8 -*-
"""The frozen sealed set v19 (manifest only in git): the manifest is internally consistent, pins its own sha, and NO sealed question (one-way normalised hash) appears in any train / valid question or served-index text.
Needs no private file. A change to the manifest's pinned numbers, or a sealed question leaking into training data, fails here."""
import hashlib, json, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v19"))
from overlap_check import norm
M = json.load(open(os.path.join(REPO, "eval", "sealed_v19", "MANIFEST.json"), encoding="utf-8"))
def test_manifest_shape():
    assert M["rows"] == 150 and len(M["question_hashes_sha256_of_normalised_text"]) == 150 == len(set(M["question_hashes_sha256_of_normalised_text"]))
    assert sum(M["block"].values()) == 150 and M["block"] == {"ABSTAIN": 21, "ANSWER": 119, "OUT_OF_SCOPE": 10}
    assert M["file_sha256"].startswith("b32709e834fe") and len(M["file_sha256"]) == 64
    assert "question_sw" not in json.dumps(M) and "gold" not in json.dumps({k: v for k, v in M.items() if k not in ("what", "approvals", "bars_signed", "reading_rule")})
def test_no_sealed_question_in_train_valid_or_index():
    H = set(M["question_hashes_sha256_of_normalised_text"]); seen = 0
    def hit(t): return hashlib.sha256(norm(t).encode("utf-8")).hexdigest() in H
    for rel in ("datasets/qwen17_v18/train.jsonl", "datasets/qwen17_v18/valid.jsonl", "datasets/qwen17/train.jsonl", "datasets/qwen17/valid.jsonl"):
        p = os.path.join(REPO, rel)
        if not os.path.exists(p): continue
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); seen += 1
                assert not hit(r.get("question") or ""), "a sealed question is in " + rel
    for t in json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8")):
        seen += 1; assert not hit(t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)), "a sealed question is in the served index"
    assert seen > 1000
def test_manifest_hash_function_fires():
    q = "swali la majaribio la hash"; H = hashlib.sha256(norm(q).encode("utf-8")).hexdigest()
    assert hashlib.sha256(norm("  Swali, la MAJARIBIO la hash! ").encode("utf-8")).hexdigest() == H
    assert hashlib.sha256(norm("swali jingine kabisa").encode("utf-8")).hexdigest() != H
