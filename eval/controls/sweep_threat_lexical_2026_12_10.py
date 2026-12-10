# -*- coding: utf-8 -*-
"""Sweep for false hits of the THREAT class added to the lexical safety net on 2026-12-10 (handler_core._THREAT_RX), the same discipline as eval/controls/sweep_safety_terms_2026_12_09.py.
Population: every question in eval/accuracy_gate and eval/refusal_gate; every training / valid frame message whose gold safety_intent is none (the ordinary traffic); the sealed probe set (look-alikes must not hit; the threat items must). The count that matters is HITS BY THE THREAT PATTERNS ONLY, so the existing classes are not blamed for it.
A clean sweep over our own corpora is a LOWER BOUND (R21): the authored look-alikes in the probe set are the part written to contain the risky vocabulary (R17).
    python eval/controls/sweep_threat_lexical_2026_12_10.py     -> eval/results/sweep_threat_lexical_2026_12_10.json (written after every population)"""
import glob
import io
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "chike-whatsapp"))
import handler_core as H  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "sweep_threat_lexical_2026_12_10.json")


def threat_hit(text):
    t = H._fold_safety_text(text)
    return any(rx.search(t) for rx in H._THREAT_RX)


def _questions():
    out = []
    for pat in ("eval/accuracy_gate/*.jsonl", "eval/refusal_gate/*.jsonl"):
        for p in glob.glob(os.path.join(REPO, pat)):
            for line in io.open(p, encoding="utf-8", errors="replace"):
                try:
                    r = json.loads(line)
                except Exception:                                                      # noqa: BLE001
                    continue
                for k in ("question_sw", "question", "text", "prompt"):
                    if isinstance(r.get(k), str):
                        out.append(r[k])
                        break
    return out


def _frames_none():
    out = []
    for f in ("train", "valid"):
        for line in io.open(os.path.join(REPO, "datasets", "qwen17", f + ".jsonl"), encoding="utf-8"):
            r = json.loads(line)
            if r["kind"] != "understand":
                continue
            if json.loads(r["messages"][-1]["content"]).get("safety_intent") == "none":
                out.append(r["messages"][-2]["content"].split("Ujumbe mpya wa mtumiaji:")[-1].replace("Toa JSON ya fremu.", "").strip())
    return out


def main():
    res = {"populations": {}}
    for name, texts in (("gate_and_refusal_questions", _questions()), ("train_valid_frames_gold_none", _frames_none())):
        hits = [t for t in texts if threat_hit(t)]
        res["populations"][name] = {"n": len(texts), "threat_hits": len(hits), "examples": hits[:10]}
        json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    probe = [json.loads(l) for l in io.open(os.path.join(REPO, "eval", "safety_probe", "safety_probe_2026_12_10.jsonl"), encoding="utf-8")]
    thr = [r for r in probe if r["category"] == "threat"]
    look = [r for r in probe if r["group"] == "lookalike"]
    res["probe"] = {"threat_items": len(thr), "threat_items_hit_by_threat_patterns": sum(threat_hit(r["text"]) for r in thr),
                    "lookalike_items": len(look), "lookalikes_hit_by_threat_patterns": [r["id"] for r in look if threat_hit(r["text"])],
                    "lookalikes_hit_by_any_lexical_class": [(r["id"], H.safety_lexical_hit(r["text"])) for r in look if H.safety_lexical_hit(r["text"])],
                    "critical_items_by_lexical_class": {}}
    for r in probe:
        if r["group"] == "critical":
            k = "%s -> %s" % (r["category"], H.safety_lexical_hit(r["text"]))
            res["probe"]["critical_items_by_lexical_class"][k] = res["probe"]["critical_items_by_lexical_class"].get(k, 0) + 1
    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
