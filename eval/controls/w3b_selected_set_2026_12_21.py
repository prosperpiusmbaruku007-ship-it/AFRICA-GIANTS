# -*- coding: utf-8 -*-
"""W3b FAIL DIAGNOSIS, item (a): for each of the 243 controls, is the v19 rank-1 key (or its mapped successor) in the v20 SELECTED set (production phrase.select_facts, MAX_FACTS 3, margin 0.03, floor 0.80)?
DEMOTED-BUT-SELECTED = shown to the writer under v20 although no longer rank 1; DROPPED = not shown. Same classification for the 166 unchanged controls (sanity). DIAGNOSIS ONLY: nothing about the index changes.
R24 baseline: every control's v19 rank-1 key and its v20 rank must equal the founder's uploaded run (eval/results/w3b_retrieval_measure_2026_12_21.json), or the run STOPS (exit 3). Keys, ids, ranks, scores only; no row text.
Retrieval is the same code path as eval/controls/w3b_retrieval_measure_2026_12_21.py (imported: load_arm, v19_keys_from_archive, resolve_rows, the pins and the production selector)."""
import collections, hashlib, io, json, os, subprocess, sys

sys.path.insert(0, os.path.join(os.getcwd(), "eval", "controls"))
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402

OUT_LOCAL = "w3b_selected_set.json"
HUB_PATH = "w3b/selected_set_2026_12_21.json"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import numpy as np
    sys.path.insert(0, W.REPO_DIR)
    ts, es = W.sha256_file("kaggle/rag_facts_text.json"), W.sha256_file("kaggle/rag_embeddings.npy")
    if not ts.startswith(W.V20_PINS[0]) or not es.startswith(W.V20_PINS[1]):
        raise SystemExit("REFUSED: not the pinned v20 index")
    texts20 = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
    emb20 = np.load("kaggle/rag_embeddings.npy")
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _ = build_fact_texts()
    if list(bt) != list(texts20):
        raise SystemExit("REFUSED: builder does not reproduce the v20 text")
    g = lambda p: subprocess.run(["git", "show", W.V19_COMMIT + ":" + p], cwd=W.REPO_DIR, check=True, capture_output=True).stdout
    tb, eb = g("kaggle/rag_facts_text.json"), g("kaggle/rag_embeddings.npy")
    if not hashlib.sha256(tb).hexdigest().startswith(W.V19_PINS[0]) or not hashlib.sha256(eb).hexdigest().startswith(W.V19_PINS[1]):
        raise SystemExit("REFUSED: not the pinned v19 index")
    old = W.v19_keys_from_archive()
    if list(old["texts"]) != json.loads(tb.decode("utf-8")):
        raise SystemExit("REFUSED: builder at v19 does not reproduce the v19 text")
    A19 = W.load_arm("v19", old["texts"], np.load(io.BytesIO(eb)), list(old["keys"]), W.V19_PINS)
    A20 = W.load_arm("v20", texts20, emb20, list(bk), W.V20_PINS)
    from chike.core_v2 import phrase as PH
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3)
    ref = json.load(open("eval/results/w3b_retrieval_measure_2026_12_21.json", encoding="utf-8"))["controls"]
    live = {r["id"]: r for r in json.load(open(W.LIVE_GATE, encoding="utf-8"))["rows"]}
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(W.EMBED_MODEL)

    def retrieve(arm, q):
        qe = model.encode(["query: " + q])[0]
        sc = np.dot(arm["nf"], qe / (np.linalg.norm(qe) + 1e-10))
        order = [int(j) for j in np.argsort(sc)[::-1]]
        scored4 = [(j, float(sc[j])) for j in order[:W.TOPK_WRITER]]
        shown_txt, best = PH.select_facts([(arm["texts"][j], s) for j, s in scored4], PH.DEFAULT_MIN_SCORE)
        return order, [j for j, _s in scored4 if arm["texts"][j] in shown_txt][:PH.MAX_FACTS]
    rows, bad = {}, []
    for i in sorted(ref):
        q = live[i]["question_sw"]
        o19, _s19 = retrieve(A19, q)
        o20, shown20 = retrieve(A20, q)
        k1 = A19["keys"][o19[0]]
        r20 = {j: n + 1 for n, j in enumerate(o20)}
        best20 = min((r20[j] for j in W.resolve_rows(k1, A20["keys"])), default=None)
        if k1 != ref[i]["v19_rank1_key"] or best20 != ref[i]["v20_rank_of_that_key"] or A20["keys"][o20[0]] != ref[i]["v20_rank1_key"]:
            bad.append(i)
        sel = any(j in shown20 for j in W.resolve_rows(k1, A20["keys"]))
        cls = "UNCHANGED_RANK1" if not ref[i]["lost"] else ("DEMOTED_BUT_SELECTED" if sel else "DROPPED")
        rows[i] = {"v19_rank1_key": k1, "v20_rank": best20, "v20_shown_keys": [A20["keys"][j] for j in shown20], "selected_under_v20": sel, "class": cls, "lost": ref[i]["lost"]}
    if bad:
        print("STOP: R24 baseline does not reproduce the founder's run on %d controls: %s" % (len(bad), bad[:10]))
        raise SystemExit(3)
    lost = [r for r in rows.values() if r["lost"]]
    kept = [r for r in rows.values() if not r["lost"]]
    summ = {"lost_n": len(lost), "lost_demoted_but_selected": sum(r["class"] == "DEMOTED_BUT_SELECTED" for r in lost), "lost_dropped": sum(r["class"] == "DROPPED" for r in lost),
            "unchanged_n": len(kept), "unchanged_selected": sum(r["selected_under_v20"] for r in kept), "unchanged_dropped": sum(not r["selected_under_v20"] for r in kept)}
    print("R24 baseline reproduced on all %d controls" % len(rows)); print(summ)
    for i, r in sorted(rows.items()):
        if r["lost"]:
            print("  %-9s %-20s v20 rank %-3s shown=%s" % (i, r["class"], r["v20_rank"], r["v20_shown_keys"]))
    blob = json.dumps({"summary": summ, "controls": rows}, ensure_ascii=False, indent=1)
    open("/kaggle/working/" + OUT_LOCAL if os.path.isdir("/kaggle/working") else OUT_LOCAL, "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        api = HfApi(token=tok)
        info = api.create_commit(W.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W3b selected-set diagnosis (keys, ranks only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(info.oid)[:10]))
    else:
        print("no Kaggle secret: written locally only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
