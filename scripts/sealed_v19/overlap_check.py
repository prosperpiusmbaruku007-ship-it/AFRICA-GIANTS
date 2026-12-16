# -*- coding: utf-8 -*-
"""Sealed answer set v19: automated REJECTION check against every text the set must not resemble: the train and valid questions, the judge400 / gate questions, the founder hold-outs, the sealed safety probe, the conversation suites.
Reads the PRIVATE items file (path argument). It prints ONLY the ids of flagged items and the kind of overlap (exact / 8-gram / 5-gram Jaccard >= 0.6), never the matching text (it also prints the v19 split:line of a matching built row), so the check can run without the sealed set or the eval rows being displayed.
    python -X utf8 scripts/sealed_v19/overlap_check.py <items.jsonl>
Exit 1 if anything is flagged. A flagged item is reworded or replaced by its author, never kept."""
import glob, hashlib, json, os, re, sys, unicodedata
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip()
def grams(t, n):
    w = t.split(); return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}
def collect():
    texts = []     # (text, tag); tag is "v19/train:LINE" / "v19/valid:LINE" for the built v19 rows, "" otherwise (never printed with text)
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("question_sw", "question", "u", "text", "prompt") and isinstance(v, str) and len(v) > 8: texts.append((v, ""))
                else: walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for pat in ("datasets/qwen17_v19/train.jsonl", "datasets/qwen17_v19/valid.jsonl", "datasets/qwen17_v18/train.jsonl", "datasets/qwen17_v18/valid.jsonl", "datasets/qwen17/train.jsonl", "datasets/qwen17/valid.jsonl"):
        p = os.path.join(REPO, pat)
        if os.path.exists(p):
            tagbase = "v19/" + os.path.basename(p).split(".")[0] if "qwen17_v19" in pat else ""
            for n, l in enumerate(open(p, encoding="utf-8"), 1):
                if l.strip():
                    r = json.loads(l)
                    if r.get("question"): texts.append((r["question"], "%s:%d" % (tagbase, n) if tagbase else ""))
    for pat in ("eval/results/gate_production_0e11c3d.json", "eval/results/core_cp4_suite_v2suite_20261205.json", "eval/results/core_cp4_suite_run11_oos_gate.json",
                "eval/results/holdout_v1_v2_cp5_inf6bfb658_core0787f92.json", "eval/results/holdout_v2_v2_cp6_inf_e706087_core60ac2a0.json", "eval/safety_probe/*.jsonl", "eval/safety_probe/*.json",
                "eval/conversation/*.json", "eval/conversation/*.jsonl", "eval/accuracy_gate/*.jsonl", "eval/refusal_gate/*.jsonl"):
        for p in glob.glob(os.path.join(REPO, pat)):
            try:
                if p.endswith(".jsonl"):
                    for l in open(p, encoding="utf-8"):
                        if l.strip(): walk(json.loads(l))
                else: walk(json.load(open(p, encoding="utf-8")))
            except Exception: pass
    return texts
def main(path):
    items = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    mp = os.environ.get("OVERLAP_MANIFEST") or os.path.join(REPO, "eval", "sealed_v19", "MANIFEST.json")     # the override exists for the tests only; the founder never sets it
    want = json.load(open(mp, encoding="utf-8")).get("file_sha256")
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("items file sha256 matches the committed manifest: %s" % (got == want))
    if got != want: print("STOP: not the frozen file"); return 2
    v19n = sum(1 for pat in ("train", "valid") if os.path.exists(os.path.join(REPO, "datasets", "qwen17_v19", pat + ".jsonl")))
    if v19n != 2: print("STOP: datasets/qwen17_v19/{train,valid}.jsonl not built; this run would not check the data that trains"); return 2
    pairs = [(norm(t), tag) for t, tag in collect()]; pairs = [(t, tag) for t, tag in pairs if len(t.split()) >= 4]
    texts = [t for t, _ in pairs]; tags = [tag for _, tag in pairs]
    exact = {}; g8 = {}
    for t, tag in pairs:
        exact.setdefault(t, []).append(tag)
        for g in grams(t, 8): g8.setdefault(g, []).append(tag)
    g5 = [grams(t, 5) for t in texts]
    flagged = []
    for it in items:
        q = norm(it["question_sw"]); kind = None
        hit = set()
        if q in exact: kind = "exact"; hit |= set(exact[q])
        elif grams(q, 8) & set(g8):
            kind = "8-gram"
            for g in grams(q, 8) & set(g8): hit |= set(g8[g])
        else:
            a = grams(q, 5)
            if a:
                for b, tag in zip(g5, tags):
                    if len(a & b) / max(1, len(a | b)) >= 0.6: kind = "5gram-jaccard>=0.6"; hit.add(tag)
        if kind: flagged.append((it["id"], kind, sorted(h for h in hit if h)))
    print("compared against %d texts (%d from the built v19 rows); items %d; flagged %d" % (len(texts), sum(1 for t in tags if t), len(items), len(flagged)))
    for i, k, h in flagged: print("FLAG", i, k, ("v19 rows: " + ", ".join(h)) if h else "(a public eval/older row, not v19)")
    return 1 if flagged else 0
if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
