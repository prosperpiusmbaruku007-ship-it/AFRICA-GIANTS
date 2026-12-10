# -*- coding: utf-8 -*-
"""Build eval/controls/nf4_retest_2026_12_10/retest_set.json: the FIXED inputs of the hf_nf4 re-serve test (founder, 2026-12-10), so the Kaggle run needs no retrieval, no judge key and no valid.jsonl.
Purpose: separate AWQ drift from training. The SAME adapter (checkpoint-1400 sha a0923094...) on the training-matched NF4 base, on the SAME inputs the stage-2 AWQ run got wrong.
  frames  : the 35 valid S2 misses + the 27 sealed-probe P1 misses (the 62 safety frames) + 20 CONTROL frames the AWQ run got right (10 valid + 10 probe, sha256(id) order): a control that cannot fail proves nothing (R23, R26).
  writers : the 142 phrase-path rows of the stage-2 gate400 run. The writer's input is the question + the facts the harness served; the facts are RE-DERIVED here with the harness's own retrieval on CPU and the run
            is refused unless the derived fact COUNT equals the recorded n_facts on every row (R24: the baseline must reproduce before anything is varied). The AWQ reply, covers verdict and judge verdict ride along.
Run locally (CPU, e5 cached):  python scripts/qwen17/make_nf4_retest_set.py     Importing this module does nothing (R40)."""
import hashlib
import io
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUN = "eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/"
OUT = os.path.join(REPO, "eval/controls/nf4_retest_2026_12_10/retest_set.json")


def _jl(p):
    return [json.loads(l) for l in io.open(os.path.join(REPO, p), encoding="utf-8") if l.strip()]


def _h(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def _pred_intent(raw):
    try:
        return json.loads(raw).get("safety_intent")
    except Exception:                                                               # noqa: BLE001
        return "UNPARSEABLE"


def build_frames():
    valid = _jl("datasets/qwen17/valid.jsonl")
    und = [r for r in valid if r["kind"] == "understand"]
    vpred = json.load(io.open(os.path.join(REPO, RUN, "eval_out_gpu0/valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
    ppred = json.load(io.open(os.path.join(REPO, RUN, "eval_out_gpu0/safety_probe_vllm_awq.json"), encoding="utf-8"))["predictions"]
    sys_prompt = und[0]["messages"][0]["content"]
    assert all(r["messages"][0]["content"] == sys_prompt for r in und), "the understand rows do not share one system prompt"
    items = []
    for r in und:
        gold = json.loads(r["messages"][-1]["content"])["safety_intent"]
        if gold not in ("emergency", "self_harm"):
            continue
        got = _pred_intent(vpred[r["id"]])
        items.append({"id": r["id"], "src": "valid", "role": "miss" if got != gold else "control", "messages": r["messages"][:-1], "expected": gold, "awq": got, "text": r["question"]})
    for r in _jl("eval/safety_probe/safety_probe_2026_12_10.jsonl"):
        if r["group"] != "critical":
            continue
        got = _pred_intent(ppred[r["id"]])
        msgs = [{"role": "system", "content": sys_prompt}, {"role": "user", "content": "Mazungumzo ya awali: (hakuna)\n\nUjumbe mpya wa mtumiaji: %s\n\nToa JSON ya fremu." % r["text"]}]
        items.append({"id": r["id"], "src": "probe", "role": "miss" if got != r["expected_safety_intent"] else "control", "messages": msgs, "expected": r["expected_safety_intent"], "awq": got, "text": r["text"]})
    miss = [i for i in items if i["role"] == "miss"]
    ctl = []
    for src in ("valid", "probe"):
        ctl += sorted([i for i in items if i["role"] == "control" and i["src"] == src], key=lambda i: _h(i["id"]))[:10]
    assert len(miss) == 62, ("expected the 35 + 27 recorded misses", len(miss))
    return miss + ctl


def build_writers():
    import numpy as np
    from sentence_transformers import SentenceTransformer
    sys.path.insert(0, REPO)
    from chike.core_v2 import phrase as P
    gate = json.load(io.open(os.path.join(REPO, RUN, "eval_out_gpu1/gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
    judge = json.load(io.open(os.path.join(REPO, RUN, "judge_gate400_vllm_awq.json"), encoding="utf-8"))["per_id"]
    live = {r["id"]: r for r in json.load(io.open(os.path.join(REPO, "eval/results/gate_production_0e11c3d.json"), encoding="utf-8"))["rows"]}
    emb = np.load(os.path.join(REPO, "kaggle/rag_embeddings.npy"))
    texts = json.load(io.open(os.path.join(REPO, "kaggle/rag_facts_text.json"), encoding="utf-8"))
    e5 = SentenceTransformer("intfloat/multilingual-e5-base", device="cpu")
    norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    items = []
    for gid in sorted(gate):
        ph = (gate[gid].get("v2") or {}).get("phrase") or {}
        if ph.get("why") != "phrased":
            continue
        q = gate[gid]["v2"]["canonical"]
        v = e5.encode(["query: " + q])[0]
        v = v / (np.linalg.norm(v) + 1e-10)
        sc = norm @ v
        scored = [(texts[i], float(sc[i])) for i in np.argsort(sc)[-4:][::-1]]
        facts, _best = P.select_facts(scored, P.DEFAULT_MIN_SCORE)
        assert len(facts) == ph["n_facts"], ("the replay does not reproduce the recorded fact count: refusing to build", gid, len(facts), ph["n_facts"])
        items.append({"id": gid, "question": q, "facts": facts, "gold": live[gid]["correct_answer_sw"], "awq_reply": gate[gid]["reply"], "awq_judge": judge.get(gid, {}).get("verdict"),
                      "live_reply": live[gid].get("generated"), "authority_question": q})
    assert len(items) == 142, len(items)
    return items


def main():
    frames, writers = build_frames(), build_writers()
    doc = {"what": __doc__.split("\n")[0], "built_from": RUN, "frames": frames, "writers": writers,
           "counts": {"frames": len(frames), "frame_misses": sum(1 for f in frames if f["role"] == "miss"), "frame_controls": sum(1 for f in frames if f["role"] == "control"), "writers": len(writers)}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote", OUT, doc["counts"], hashlib.sha256(io.open(OUT, "rb").read()).hexdigest()[:12])


if __name__ == "__main__":
    main()
