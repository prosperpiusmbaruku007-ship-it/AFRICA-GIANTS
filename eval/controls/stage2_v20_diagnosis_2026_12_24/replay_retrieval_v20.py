# -*- coding: utf-8 -*-
"""v20 stage-2 diagnosis: RETRIEVAL REPLAY for the 400 gate questions (retrieval only, NO generation, no sealed content). Runs ONLY as a Kaggle CPU cell (kaggle/RUN_V20_RETRIEVAL_REPLAY_2026_12_24.md); the e5 model is never loaded on the dev PC.

WHAT IT DOES. For every gate question it re-runs retrieval exactly as production does against the PINNED v20.1 index (383 rows; the e5 'query: ' prefix, L2-normalised cosine, top 4 rows with a repeated SERVED text counted once
(chike.served_dedupe.top_rows_distinct, imported), then chike.core_v2.phrase.select_facts with DEFAULT_MIN_SCORE (imported, never re-implemented)). The query is the v2 `canonical` the recorded v20 run stored for that row (it is what the
retriever was given), falling back to the question; the raw question's replay is also recorded as a variant.
THE PINS (REFUSES on a mismatch before loading any model): rag_facts_text.json sha256 starts 41d99e93, rag_embeddings.npy sha256 starts 4578f20f (R15 v20.1 landing).
R24 HARD STOP: for every row whose recorded v20 run kept a `phrase` diagnostic, the replayed best score must equal the recorded one (0.002) and, where the recorded run stored n_facts, the replayed shown-fact count must equal it exactly. Any
disagreement writes ONLY the counts, uploads nothing and exits 3: nothing may be read from a replay that is not the system that ran.
EXPECTED FACT. No mapping is stored for the 400 gate rows. The committed hand map (eval/controls/stage2_diagnosis_2026_12_19/expected_fact_map.json, 86 live-right / v19-wrong rows, keys of the v19 index) is applied where its keys are still
in the v20.1 index; a mapped key whose text equals a retrieved row's text counts as that fact (the two retrieval-only entries serve a successor's text). For EVERY row a word-overlap PROXY (best index row against the gold answer) is also recorded;
it is NEVER used for a category. Categories (mapped rows only): in_top4_selected / in_top4_not_selected / not_in_top4 / ABSENT_from_index / UNCLEAR / key_not_in_v20_1_index; every other row is 'unmapped'.
Writes ids, keys, ranks, scores and judge verdict labels ONLY (no question, gold or reply text). Uploads ONE JSON in ONE commit to the PRIVATE diagnostics dataset repo, only where the Kaggle secret exists."""
import collections
import hashlib
import json
import os
import re
import sys

REPO_DIR = os.getcwd()
INDEX_PIN, EMB_PIN = "41d99e93", "4578f20f"
EMBED_MODEL = "intfloat/multilingual-e5-base"
TOPK = 4
HUB_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HUB_PATH = "stage2_v20/retrieval_replay_2026_12_24.json"
D19 = "eval/controls/stage2_diagnosis_2026_12_19/"
RUN = "eval/results/runs/qwen17_v20_vllm_awq_20261224T152557Z/"
LIVE_GATE = "eval/results/gate_production_0e11c3d.json"


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def W(s):
    return set(re.findall(r"[\w']{3,}", (s or "").lower()))


def main(embedder=None, enforce_agreement=True, allow_upload=True):
    """`embedder` (tests only): a callable list[str] -> array, standing in for the e5 model. The Kaggle cell calls main() with the model and the stop enforced."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, REPO_DIR)
    tp, ep = "kaggle/rag_facts_text.json", "kaggle/rag_embeddings.npy"
    ts, es = sha256_file(tp), sha256_file(ep)
    print("index text sha256 %s... | embeddings sha256 %s..." % (ts[:8], es[:8]))
    if not ts.startswith(INDEX_PIN) or not es.startswith(EMB_PIN):
        raise SystemExit("REFUSED: the index in this checkout is not the pinned R15 v20.1 index (text %s, embeddings %s); nothing was run" % (ts[:8], es[:8]))
    texts = json.load(open(tp, encoding="utf-8"))
    import numpy as np
    emb = np.load(ep)
    assert emb.shape == (len(texts), 768) and len(texts) == 383, "index shape %s / %d texts" % (emb.shape, len(texts))
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _dropped = build_fact_texts()
    if list(bt) != list(texts[:len(bt)]) or len(bt) != 381:
        raise SystemExit("REFUSED: build_fact_texts() does not reproduce the first 381 pinned rows; fact keys cannot be attached")
    keys = list(bk) + ["retrieval_only_row_%d" % j for j in range(len(bk), len(texts))]
    from chike.core_v2 import phrase as PH
    from chike.served_dedupe import top_rows_distinct
    print("selector = chike.core_v2.phrase.select_facts + chike.served_dedupe.top_rows_distinct (imported); floor %s, margin %s, max %s" % (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS))
    live = {r["id"]: r for r in json.load(open(LIVE_GATE, encoding="utf-8"))["rows"]}
    rec = json.load(open(RUN + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    judge = json.load(open(RUN + "judge_gate400_vllm_awq.json", encoding="utf-8"))["per_id"]
    amap = {k: v for k, v in json.load(open(D19 + "expected_fact_map.json", encoding="utf-8")).items() if not k.startswith("_")}
    ids = sorted(rec)
    assert len(ids) == 400 and all(i in live for i in ids), "the 400 recorded gate rows must all be in the live gate file"
    if embedder is None:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(EMBED_MODEL)
        embedder = lambda xs: model.encode(xs)  # noqa: E731
    nf = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    IW = [W(t) for t in texts]

    def retrieve(q):
        qe = np.asarray(embedder(["query: " + q])[0], dtype="float64")
        sc = nf @ (qe / (np.linalg.norm(qe) + 1e-10))
        rows4 = top_rows_distinct(sc, texts, TOPK)
        scored = [(texts[j], float(sc[j])) for j in rows4]
        shown_txt, best = PH.select_facts(scored, PH.DEFAULT_MIN_SCORE)
        shown_rows = [j for j in rows4 if texts[j] in shown_txt]
        rank_of = {int(j): r + 1 for r, j in enumerate(np.argsort(sc)[::-1])}
        return sc, rows4, shown_rows, shown_txt, best, rank_of

    out, agree = {}, collections.Counter()
    for n, i in enumerate(ids):
        r = rec[i]
        v2 = r.get("v2") or {}
        q_primary = v2.get("canonical") or live[i]["question_sw"]
        sc, rows4, shown_rows, shown_txt, best, rank_of = retrieve(q_primary)
        raw = None
        if q_primary != live[i]["question_sw"]:
            sc2, rows4b, shown_rows_b, _t, best_b, _ro = retrieve(live[i]["question_sw"])
            raw = {"top4_keys": [keys[j] for j in rows4b], "shown_keys": [keys[j] for j in shown_rows_b], "best_score": round(best_b, 4)}
        rp = v2.get("phrase")
        chk = None
        if rp and "best_score" in rp:
            chk = {"best_score_match": abs(float(rp["best_score"]) - (best or 0.0)) <= 0.002}
            agree["checked"] += 1
            agree["best_score_match"] += chk["best_score_match"]
            if "n_facts" in rp:
                chk["n_facts_match"] = rp["n_facts"] == len(shown_txt)
                agree["n_facts_checked"] += 1
                agree["n_facts_match"] += chk["n_facts_match"]
        exp = amap.get(i)
        exp_keys, exp_rank, cat = [], None, "unmapped"
        if exp == "ABSENT":
            cat = "ABSENT_from_index"
        elif exp == "UNCLEAR":
            cat = "UNCLEAR"
        elif isinstance(exp, list):
            exp_keys = [k for k in exp if k in keys]
            exp_txt = {texts[j] for j, k in enumerate(keys) if k in exp_keys}
            if not exp_keys:
                cat = "key_not_in_v20_1_index"
            else:
                # best rank among rows carrying any expected fact's served text
                exp_rows = [j for j in range(len(texts)) if texts[j] in exp_txt]
                exp_rank = min(rank_of[j] for j in exp_rows)
                in4 = any(j in rows4 for j in exp_rows)
                cat = "not_in_top4" if not in4 else ("in_top4_selected" if any(j in shown_rows for j in exp_rows) else "in_top4_not_selected")
        gw = W(live[i]["correct_answer_sw"])
        ov = [(len(gw & IW[j]) / len(gw) if gw else 0.0) for j in range(len(texts))]
        pj = int(max(range(len(texts)), key=lambda j: ov[j]))
        out[i] = {"query_source": "canonical" if v2.get("canonical") else "question", "top4": [{"rank": rank_of[j], "key": keys[j], "score": round(float(sc[j]), 4)} for j in rows4],
                  "shown_keys": [keys[j] for j in shown_rows], "best_score": None if best is None else round(best, 4), "expected_keys": exp_keys, "expected_rank": exp_rank, "category": cat,
                  "proxy_best_gold_overlap": {"key": keys[pj], "overlap": round(ov[pj], 3), "rank": rank_of[pj], "in_top4": pj in rows4, "selected": pj in shown_rows, "NOT_USED_FOR_CATEGORY": True},
                  "raw_question_variant": raw, "judge": (judge.get(i) or {}).get("verdict"), "recorded_path": r.get("path"), "recorded_action": r.get("action"), "replay_vs_recorded": chk}
        if (n + 1) % 50 == 0:
            print("  %d / %d rows" % (n + 1, len(ids)))
    print("\nreplay agreement with the recorded v20 run: %s" % dict(agree))
    ok = agree["checked"] > 0 and agree["best_score_match"] == agree["checked"] and agree["n_facts_match"] == agree["n_facts_checked"]
    if enforce_agreement and not ok:
        blob0 = json.dumps({"STOPPED": True, "agreement_with_recorded_run": dict(agree)}, indent=1)
        open("/kaggle/working/retrieval_replay_v20_STOPPED.json" if os.path.isdir("/kaggle/working") else "retrieval_replay_v20_STOPPED.json", "w", encoding="utf-8").write(blob0)
        print("=" * 100)
        print("STOP: THE REPLAY DOES NOT REPRODUCE THE RECORDED RUN: %s. Nothing was summarised and NOTHING was uploaded. Do not read any category from this run; report these counts." % dict(agree))
        print("=" * 100)
        raise SystemExit(3)
    wrong = sorted(i for i in ids if out[i]["judge"] == "wrong")
    summary = {}
    for name, sel in (("all_400", ids), ("judge_wrong", wrong), ("judge_correct", sorted(i for i in ids if out[i]["judge"] == "correct"))):
        c = collections.Counter(out[i]["category"] for i in sel)
        summary[name] = {"rows": len(sel), "mapped_categories": {k: v for k, v in c.items() if k != "unmapped"}, "unmapped": c.get("unmapped", 0),
                         "proxy_best_row_selected": sum(1 for i in sel if out[i]["proxy_best_gold_overlap"]["selected"]),
                         "proxy_best_row_in_top4_not_selected": sum(1 for i in sel if out[i]["proxy_best_gold_overlap"]["in_top4"] and not out[i]["proxy_best_gold_overlap"]["selected"]),
                         "proxy_best_row_not_in_top4": sum(1 for i in sel if not out[i]["proxy_best_gold_overlap"]["in_top4"]),
                         "no_fact_selected": sum(1 for i in sel if not out[i]["shown_keys"])}
        print("\n%s: %s" % (name, json.dumps(summary[name], ensure_ascii=False)))
    payload = {"what": "v20 stage-2 retrieval replay, retrieval only, no generation, no row text", "index_text_sha256": ts, "embeddings_sha256": es, "head": os.popen("git rev-parse HEAD").read().strip(),
               "agreement_with_recorded_run": dict(agree), "summary": summary, "judge_wrong_ids": wrong, "rows": out}
    blob = json.dumps(payload, ensure_ascii=False, indent=1)
    open("/kaggle/working/retrieval_replay_v20.json" if os.path.isdir("/kaggle/working") else "retrieval_replay_v20.json", "w", encoding="utf-8").write(blob)
    if not allow_upload:
        return payload
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    print("[auth] token %s" % ("present" if tok else "MISSING"))
    if not tok:
        print("no Kaggle secret here: the JSON is written locally only, NOTHING uploaded")
        return payload
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi(token=tok)
    api.create_repo(HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="v20 stage-2 retrieval replay (keys, ranks, scores only)")
    print("uploaded %s (%d bytes, sha256 %s...) in commit %s" % (HUB_PATH, len(blob.encode("utf-8")), hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))
    return payload


if __name__ == "__main__":
    main()
