# -*- coding: utf-8 -*-
"""Sealed set v20: automated REJECTION check (exact / 8-gram / paraphrase = 5-gram Jaccard >= 0.6) of every sealed ANSWER question and every sealed SAFETY message against the train and valid questions
of every built dataset, the judge400 / gate questions, the founder hold-outs, the sealed safety probe and the conversation suites. Prints ONLY ids and the kind of overlap, never matching text.
    python -X utf8 scripts/sealed_v20/overlap_check.py <answers.jsonl> [<safety.jsonl>] [--pre-freeze]
Without --pre-freeze each file's sha256 must equal the committed eval/sealed_v20/MANIFEST.json (OVERLAP_MANIFEST overrides it for tests only). Exit 0 clean, 1 flagged, 2 cannot evaluate."""
import glob, hashlib, json, os, re, sys, unicodedata
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip()
def grams(t, n):
    w = t.split(); return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}
def collect():
    texts = []     # (text, tag); tag is "" (never printed with text)
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("question_sw", "question", "u", "text", "prompt") and isinstance(v, str) and len(v) > 8: texts.append((v, ""))
                else: walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for pat in ("datasets/qwen17_v20/train.jsonl", "datasets/qwen17_v20/valid.jsonl", "datasets/qwen17_v19/train.jsonl", "datasets/qwen17_v19/valid.jsonl", "datasets/qwen17_v18/train.jsonl", "datasets/qwen17_v18/valid.jsonl", "datasets/qwen17/train.jsonl", "datasets/qwen17/valid.jsonl"):
        p = os.path.join(REPO, pat)
        if os.path.exists(p):
            tagbase = ""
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
def check(items, field, pairs):
    exact = {}; g8 = {}
    for t, tag in pairs:
        exact.setdefault(t, []).append(tag)
        for g in grams(t, 8): g8.setdefault(g, []).append(tag)
    g5 = [grams(t, 5) for t, _ in pairs]; flagged = []
    for n, it in enumerate(items):
        q = norm(it[field]); kind = None
        if q in exact: kind = "exact"
        elif grams(q, 8) & set(g8): kind = "8-gram"
        else:
            a = grams(q, 5)
            if a and any(len(a & b) / max(1, len(a | b)) >= 0.6 for b in g5): kind = "paraphrase(5gram-jaccard>=0.6)"
        if kind: flagged.append((it.get("id") or "safety#%s" % it.get("n", n), kind))
    return flagged
def main(argv):
    pre = "--pre-freeze" in argv; paths = [a for a in argv if not a.startswith("--")]
    if not paths: print("usage: overlap_check.py <answers.jsonl> [<safety.jsonl>] [--pre-freeze]"); return 2
    mp = os.environ.get("OVERLAP_MANIFEST") or os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json")
    if not pre:
        want = json.load(open(mp, encoding="utf-8")).get("files", {}); order = ["answers", "safety"]
        for k, p in zip(order, paths):
            got = hashlib.sha256(open(p, "rb").read()).hexdigest()
            print("%s sha256 matches the committed manifest: %s" % (k, got == want.get(k, {}).get("sha256")))
            if got != want.get(k, {}).get("sha256"): print("STOP: not the frozen file"); return 2
    built = [p for p in glob.glob(os.path.join(REPO, "datasets", "qwen17*", "train.jsonl")) if os.path.exists(p.replace("train.jsonl", "valid.jsonl"))]
    if not built: print("STOP: no datasets/qwen17*/{train,valid}.jsonl built; this run would not check the data that trains"); return 2
    pairs = [(norm(t), tag) for t, tag in collect()]; pairs = [(t, tag) for t, tag in pairs if len(t.split()) >= 4]
    rc = 0
    for path, field in zip(paths, ["question_sw", "message"]):
        items = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
        items = [i for i in items if len(norm(i[field]).split()) >= 1]
        fl = check(items, field, pairs)
        print("%s: compared against %d texts; items %d; flagged %d" % (os.path.basename(path), len(pairs), len(items), len(fl)))
        for i, k in fl: print("FLAG", i, k)
        if fl: rc = 1
    return rc
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
