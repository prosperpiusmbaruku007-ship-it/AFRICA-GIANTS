# -*- coding: utf-8 -*-
"""v20.1 POST-REGEN REPLAY on the SAVED index files (2026-12-21). CPU only, no generation, no sealed content, nothing landed or deployed.

Runs after `kaggle/regenerate_rag_e5.py` has verified, saved and uploaded the 383-row retrieval index (rag_facts_text.json: 383 served texts, 2 repeated; rag_embeddings.npy: (383, 768)). It measures THAT saved index:
  * the 44 new-row probes at rank <= 3 (a repeated served text counts once);
  * the b'' replay of the 243 controls and the 15 targets with the production phrase.select_facts (with the dedupe by served text);
and prints (a), b'' (the adjudicated items and the INTENDED REMOVALS listed separately, never counted) and a VERDICT. Bars as frozen 2026-12-21: (a) targets selected >= v19's 3; (b'') 0 controls selected under v19 drop out of the
selected set, after the founder-adjudicated eval_064 / eval_259 and the intended removals eval_079 / eval_194; plus 44/44 probes. Expected: all PASS, with the retrieval identical to the W3b run 3 arm because the regen's
reproduction gate required every vector to match its run-3 vector at cosine >= 0.9999.
R24 / stop rule (exit 3, read nothing): the saved files are the passage file's 383 served texts row for row; the v19 arm reproduces the recorded replay run; the landed v20 arm (git efc157e) reproduces the founder's uploaded W3b
run on every control. Prints ids, keys, ranks and scores only: no eval question or row text."""
import collections
import hashlib
import io
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "eval", "controls"))
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402
import w3b_selected_set_2026_12_21 as S  # noqa: E402
import w3b_v19vec_2026_12_21 as V  # noqa: E402
import w3b_v19vec_r_2026_12_21 as R  # noqa: E402

PASSAGES = "scripts/v20_retrieval_passages.json"
HUB_PATH = "w3b/replay_saved_v20_1_2026_12_21.json"


def replay_verdict(a_pass, real_lost, probes_ok, probes_n):
    """PURE. PASS only when (a) holds, b'' has no REAL loss and every probe is at rank <= 3."""
    ok = a_pass and real_lost == 0 and probes_ok == probes_n
    return ("PASS: VERIFIED SAVED INDEX (a) PASS, b'' 0 real, %d/%d probes" % (probes_ok, probes_n) if ok else
            "FAIL: (a) %s, b'' real losses %d, probes %d/%d" % ("PASS" if a_pass else "FAIL", real_lost, probes_ok, probes_n))


def main(texts_path="rag_facts_text.json", emb_path="rag_embeddings.npy"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import numpy as np
    sys.path.insert(0, W.REPO_DIR)
    pf = json.load(open(PASSAGES, encoding="utf-8"))
    keys = [r["key"] for r in pf["rows"]]
    served = [r["served_text"] for r in pf["rows"]]
    texts = json.load(open(texts_path, encoding="utf-8"))
    emb = np.load(emb_path)
    print("SAVED INDEX: %d texts (%d repeated), embeddings %s, rag_facts_text sha256 %s..., embeddings sha256 %s..." %
          (len(texts), len(texts) - len(set(texts)), emb.shape, hashlib.sha256(open(texts_path, "rb").read()).hexdigest()[:8], hashlib.sha256(open(emb_path, "rb").read()).hexdigest()[:8]))
    if texts != served or emb.shape != (383, 768):
        print("STOP: the saved files are not the passage file's 383 served texts row for row. Read nothing.")
        raise SystemExit(3)
    g = lambda commit, p: subprocess.run(["git", "show", commit + ":" + p], cwd=W.REPO_DIR, check=True, capture_output=True).stdout
    tb, eb = g(W.V19_COMMIT, "kaggle/rag_facts_text.json"), g(W.V19_COMMIT, "kaggle/rag_embeddings.npy")
    t20b, e20b = g("efc157e", "kaggle/rag_facts_text.json"), g("efc157e", "kaggle/rag_embeddings.npy")
    if not hashlib.sha256(tb).hexdigest().startswith(W.V19_PINS[0]) or not hashlib.sha256(eb).hexdigest().startswith(W.V19_PINS[1]) or \
            not hashlib.sha256(t20b).hexdigest().startswith(W.V20_PINS[0]) or not hashlib.sha256(e20b).hexdigest().startswith(W.V20_PINS[1]):
        raise SystemExit("REFUSED: a frozen v19 / landed v20 reference does not match its pinned sha256")
    old = W.v19_keys_from_archive()
    if list(old["texts"]) != json.loads(tb.decode("utf-8")):
        raise SystemExit("REFUSED: builder at v19 does not reproduce the v19 text")
    import scripts.precompute_rag_embeddings as P
    bt, bk, _ = P.build_fact_texts()
    t20 = json.loads(t20b.decode("utf-8"))
    if list(bt) != t20:
        raise SystemExit("REFUSED: builder does not reproduce the landed v20 text")
    new_keys = list(json.load(open("scripts/v20_index_rows.json", encoding="utf-8"))["new_rows"])
    EN = json.load(open(R.ENTRIES_FILE, encoding="utf-8"))
    adjudicated = EN["adjudicated_not_losses"]
    ref = json.load(open(S.UPLOADED_RUN, encoding="utf-8"))
    live = {r["id"]: r for r in json.load(open(W.LIVE_GATE, encoding="utf-8"))["rows"]}
    tgt = json.load(open(W.TARGET_FILE, encoding="utf-8"))["rows"]
    probes = {}
    for fn in R.PROBE_FILES:
        probes.update(json.load(open("docs/answer_statements/" + fn, encoding="utf-8"))["probes"])
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3)
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(W.EMBED_MODEL)
    A19 = W.load_arm("v19", old["texts"], np.load(io.BytesIO(eb)), list(old["keys"]), W.V19_PINS)
    A20 = W.load_arm("v20", t20, np.load(io.BytesIO(e20b)), list(bk), W.V20_PINS)
    ASV = W.load_arm("v20_1_saved", texts, emb, keys, (None, None, 383))
    arms = {"v19": A19, "v20": A20, "v20_1_saved": ASV}
    ctrl_ids = sorted(ref["controls"])
    J = json.load(open(W.D + "s19_judge_out.json", encoding="utf-8"))["v19"]["row_ids"]
    replay_ids = sorted(set(J["wrong"]) | set(J["queue"]) | set(J["live_right_model_wrong"]))
    allq = sorted(set(ctrl_ids) | set(tgt) | set(replay_ids))
    qv = model.encode(["query: " + live[i]["question_sw"] for i in allq], show_progress_bar=False)
    QE = {i: V._unit(qv[n]) for n, i in enumerate(allq)}
    cache = {}

    def retrieve(label, qid):
        k = (label, qid)
        if k not in cache:
            arm = arms[label]
            sc = np.dot(arm["nf"], QE[qid])
            order = [int(j) for j in np.argsort(sc)[::-1]]
            scored4 = [(j, float(sc[j])) for j in order[:W.TOPK_WRITER]]
            shown_txt, best = PH.select_facts([(arm["texts"][j], s) for j, s in scored4], PH.DEFAULT_MIN_SCORE)
            cache[k] = {"order": order, "shown_rows": R.shown_rows_of([j for j, _s in scored4], arm["texts"], shown_txt), "shown_txt": shown_txt, "best": best}
        return cache[k]

    rec_rows = json.load(open(W.RUN + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    agree = collections.Counter()
    for i in replay_ids:
        rp = ((rec_rows.get(i) or {}).get("v2") or {}).get("phrase")
        if not (rp and "best_score" in rp):
            continue
        r = retrieve("v19", i)
        agree["checked"] += 1
        agree["best_score_match"] += abs(float(rp["best_score"]) - r["best"]) <= 0.002
        if "n_facts" in rp:
            ok = rp["n_facts"] == len(r["shown_txt"]); agree["exact_checked"] += 1; agree["exact_match"] += ok
        else:
            ok = bool(r["shown_txt"]) and ("covers" in rp) and bool(LOC.coverage(live[i]["question_sw"], r["shown_txt"])[0])
        agree["n_facts_match"] += ok
    print("R24 v19 arm vs the recorded v19 run (production select_facts WITH the dedupe): %s" % dict(agree))
    if not (agree["checked"] == W.EXPECT_CHECKED and agree["best_score_match"] == W.EXPECT_CHECKED and agree["n_facts_match"] == W.EXPECT_CHECKED and agree["exact_checked"] == agree["exact_match"] == W.EXPECT_EXACT):
        print("STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN. Read nothing.")
        raise SystemExit(3)
    bad, k1_of = [], {}
    for i in ctrl_ids:
        r19 = retrieve("v19", i)
        k1 = A19["keys"][r19["order"][0]]
        k1_of[i] = k1
        sc20 = np.dot(A20["nf"], QE[i])
        o20 = [int(j) for j in np.argsort(sc20)[::-1]]
        rank20 = {j: n + 1 for n, j in enumerate(o20)}
        best20 = min((rank20[j] for j in W.resolve_rows(k1, A20["keys"])), default=None)
        c = ref["controls"][i]
        if k1 != c["v19_rank1_key"] or best20 != c["v20_rank_of_that_key"] or A20["keys"][o20[0]] != c["v20_rank1_key"]:
            bad.append(i)
    print("R24 landed v20 arm (git efc157e) vs the founder's uploaded run: %d of %d controls reproduce" % (len(ctrl_ids) - len(bad), len(ctrl_ids)))
    if bad:
        print("STOP: THE LANDED v20 ARM DOES NOT REPRODUCE THE FOUNDER'S RUN on %s. Read nothing." % bad[:10])
        raise SystemExit(3)
    # ---- the saved index
    label = "v20_1_saved"
    arm = arms[label]
    ctr, tsel = {}, {}
    for i in ctrl_ids:
        r = retrieve(label, i)
        sel, rank1 = S.classify_control(k1_of[i], arm["keys"], r["shown_rows"], r["order"])
        ctr[i] = {"selected": sel, "rank1": rank1, "rank1_key": arm["keys"][r["order"][0]], "shown_keys": [arm["keys"][j] for j in r["shown_rows"]]}
    for i in sorted(tgt):
        r = retrieve(label, i)
        tsel[i] = any(j in r["shown_rows"] for k in tgt[i]["expected_keys"] for j in W.resolve_rows(k, arm["keys"]))
    a19 = sum(1 for i in sorted(tgt) if any(j in retrieve("v19", i)["shown_rows"] for k in tgt[i]["expected_keys"] for j in W.resolve_rows(k, A19["keys"])))
    asel = sum(tsel.values())
    sel19 = {i: S.classify_control(k1_of[i], A19["keys"], retrieve("v19", i)["shown_rows"], retrieve("v19", i)["order"])[0] for i in ctrl_ids}
    bp = V.bar_b_double_prime(sel19, {i: c["selected"] for i, c in ctr.items()}, k1_of)
    adj = sorted(i for i in bp["lost_ids"] if i in adjudicated)
    real = sorted(i for i in bp["lost_ids"] if i not in adjudicated)
    strict = sorted(i for i, c in ctr.items() if not c["rank1"])
    probe_bad, n_probe = [], 0
    for k in new_keys:
        for q in probes[k]:
            sc = np.dot(ASV["nf"], V._unit(model.encode(["query: " + q])[0]))
            order = [int(j) for j in np.argsort(sc)[::-1]]
            rank = R.distinct_rank(order, ASV["texts"], ASV["keys"].index(k))
            n_probe += 1
            if rank is None or rank > 3:
                probe_bad.append((k, rank))
    print("\nV20.1 NEW-ROW PROBES on the SAVED index: %d of %d at rank <= 3 (distinct served text); failing %s" % (n_probe - len(probe_bad), n_probe, probe_bad))
    print("(a) targets selected %d (v19 %d) -> %s" % (asel, a19, "PASS" if asel >= a19 else "FAIL"))
    print("(b'') %d lost: adjudicated NOT losses %s, REAL %s | strict rank-1 loss (old bar b, information): %d" % (bp["lost"], adj, real, len(strict)))
    print("INTENDED REMOVALS (not counted): %s | not selected under v19 itself: %s" % (json.dumps(bp["intended_removals"]), bp["never_selected_under_v19"]))
    for i in bp["lost_ids"]:
        c = ctr[i]
        print("   %-9s lost %-48s taken by %-48s %s%s" % (i, k1_of[i], c["rank1_key"], "SELF" if c["rank1_key"] == k1_of[i] else V.classify_key(c["rank1_key"], set(new_keys)), "  [ADJUDICATED: not a loss]" if i in adjudicated else ""))
    print("ENTRY CHECK: eval_317 selected=%s, eval_342 selected=%s" % (ctr["eval_317"]["selected"], ctr["eval_342"]["selected"]))
    v = replay_verdict(asel >= a19, len(real), n_probe - len(probe_bad), n_probe)
    print("VERDICT: " + v)
    out = {"verdict": v, "a": {"v19": a19, "saved": asel}, "b_double_prime": bp, "b_adjudicated": adj, "b_real": real, "strict_rank1_loss": len(strict), "probes": {"n": n_probe, "failing": probe_bad}}
    blob = json.dumps(out, ensure_ascii=False, indent=1)
    open(("/kaggle/working/" if os.path.isdir("/kaggle/working") else "") + "w3b_replay_saved.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        commit = HfApi(token=tok).create_commit(W.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="v20.1 replay on the saved index (keys, ranks only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(commit.oid)[:10]))
    else:
        print("no Kaggle secret: written locally only, NOTHING uploaded")
    return 0 if v.startswith("PASS") else 1


if __name__ == "__main__":
    sys.exit(main())
