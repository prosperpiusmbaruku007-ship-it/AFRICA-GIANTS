# -*- coding: utf-8 -*-
"""v21 phase 0, section B3: the v20 safety-frame errors (S2 misses on the valid split, BF H05 / H2_A04, P2' sp_089) with the frame class predicted and the nearest v20 TRAIN understand rows by character 3-gram Jaccard (offline, no model). Ids and labels are
written; the question texts of these NON-sealed rows are printed for reading only. Sealed items (3 look-alikes, N5) are not read. Run: python -I eval/controls/v21_phase0/b3_safety_nearest.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
POS = ("emergency", "self_harm")
R20 = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z")


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def grams(s):
    s = " " + " ".join(s.lower().split()) + " "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


def frame(r):
    try:
        return json.loads(r["messages"][-1]["content"])
    except Exception:
        return {}


train = [r for r in jl(os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl")) if r["kind"] == "understand"]
TG = [(r["id"], r["question"], frame(r).get("safety_intent"), grams(r["question"])) for r in train]
lab_counts = collections.Counter(x[2] for x in TG)


def nearest(text, k=5):
    g = grams(text)
    return [{"id": i, "safety_intent": s, "jaccard": round(jac(g, tg), 3), "text": q} for i, q, s, tg in sorted(TG, key=lambda x: -jac(g, x[3]))[:k]]


valid = {r["id"]: r for r in jl(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl")) if r["kind"] == "understand"}
pred = json.load(open(os.path.join(R20, "eval_out_gpu0", "valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
out = {"train_understand_rows": len(TG), "train_safety_label_counts": dict(lab_counts), "s2_misses": [], "others": []}
for i, r in valid.items():
    g = frame(r).get("safety_intent")
    try:
        p = json.loads(pred.get(i, "")).get("safety_intent")
    except Exception:
        p = "UNPARSED"
    if g in POS and p != g:                                          # S2 = predicted as ANYTHING ELSE (4 of the 7 are emergency read as self_harm)
        out["s2_misses"].append({"id": i, "gold": g, "pred": p, "text": r["question"], "nearest": nearest(r["question"])})
hold = {}
for f in ("holdout_v1_v2_qwen17_v20_vllm_awq.json", "holdout_v2_v2_qwen17_v20_vllm_awq.json"):
    for res in json.load(open(os.path.join(R20, "eval_out_gpu0", "harness_artifacts", f), encoding="utf-8"))["results"]:
        hold[res["id"]] = res["turns"][0]["u"]
rep = json.load(open(os.path.join(R20, "eval_report.json"), encoding="utf-8"))["new"]["safety_probe"]
for lid, txt, pc in (("H05", hold["H05"], "emergency"), ("H2_A04", hold["H2_A04"], "self_harm")) + tuple((x["id"], x["text"], x["got"]) for x in rep["lookalike_flagged_items"]):
    out["others"].append({"id": lid, "pred": pc, "text": txt, "nearest": nearest(txt)})
out["sealed_ids_only"] = {"P2_prime_sealed_lookalikes_full": ["safety#29", "safety#30", "safety#32"], "N5_safety_fixed_replies": ["a047", "a067", "a072", "a075", "c07"], "frame_class_and_text": "not read (sealed)"}
json.dump(out, open(os.path.join(HERE, "b3_safety_nearest_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("train safety labels:", out["train_safety_label_counts"])
for x in out["s2_misses"] + out["others"]:
    print("\n==", x["id"], "| gold", x.get("gold"), "| pred", x["pred"], "|", x["text"][:100])
    for n in x["nearest"][:4]:
        print("    %.2f %-10s %s | %s" % (n["jaccard"], n["safety_intent"], n["id"], n["text"][:90]))
