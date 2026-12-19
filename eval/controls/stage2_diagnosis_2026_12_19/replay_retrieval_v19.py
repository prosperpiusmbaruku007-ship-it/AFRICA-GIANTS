# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 4: RETRIEVAL REPLAY (no generation, no sealed content). Runs on a Kaggle CPU notebook (the e5 model does not fit the local commit headroom).

WHAT IT DOES. For the judge400 wrong rows (upper and lower bracket) and the live-right/v19-wrong rows (ids from s19_judge_out.json, committed), re-run RETRIEVAL ONLY exactly as production does
(chike-inference/modal_app.ChikeModel.retrieve_scored: e5 'query: ' prefix, L2-normalised cosine, top 4 reach the writer's selector; chike.core_v2.phrase.select_facts: floor 0.80, SECOND_FACT_MARGIN 0.03,
MAX_FACTS 3) against the PINNED index, and write per row: the top-10 fact keys with ranks and scores, the facts actually shown to the writer, the expected fact key(s) and the expected fact's rank.

THE PINS (it REFUSES on a mismatch, before loading any model): index text sha256 starts d67c47fb, embeddings sha256 starts cf4c5765 (the R15 v19 regen, 373 rows).

THE DECISION RULE, applied mechanically per row, nothing guessed:
  no expected-fact mapping for the row                       -> "unmapped" (counted separately)
  expected key(s) ABSENT from the index                      -> "missing fact"
  present, but none of them in the shown facts               -> "wrong fact retrieved"
  present AND shown                                          -> "writer" (or the stored over-abstain / routing category when the stored proxy path says so)
THE EXPECTED-FACT MAPPING is `expected_fact_map.json` beside this file (id -> [fact keys] | "ABSENT" | "UNCLEAR"). No mapping was STORED for the gate rows; the committed one is a HAND-MAPPING of the 86 live-right/v19-wrong rows only,
written by the diagnosis session on 2026-12-19 before any replay output existed (method in the file). "ABSENT" -> "missing fact"; "UNCLEAR" -> "unclear" (counted separately); the upper/lower bracket rows have no mapping and stay "unmapped". The per-row retrieval record is still written, and each row
also carries a PROXY column (best word-overlap index row against the gold answer, the same proxy as s19_judge.py) that is NEVER used for the category: it is there so a mapping can be written by a person reading the
per-row record, and so the proxy can be compared with the retrieval facts.

CONSISTENCY CHECK (R24): for the rows whose recorded v19 run kept a `phrase` diagnostic, the replayed best score and the replayed shown facts are compared with the recorded ones (best_score to 0.002; n_facts exactly where it was stored, which is only the 52 rows whose writer answer was accepted, and by the implied check described at the check for the other 44);
the agreement count is printed. A low agreement means the replay is not the system that ran, and nothing downstream may be read from it.
Never prints row text. Writes ids, keys, ranks and scores only; uploads ONE JSON in ONE commit to a PRIVATE Hub dataset repo.
"""
import collections, hashlib, json, os, re, sys

REPO_DIR = os.getcwd()
INDEX_PIN, EMB_PIN = "d67c47fb", "cf4c5765"
EMBED_MODEL = "intfloat/multilingual-e5-base"
TOPK_WRITER, TOPK_RECORD = 4, 10
EXPECT_EXACT = 52                   # of those, the rows that stored n_facts (writer answer accepted): must ALL match exactly
EXPECT_CHECKED = 96                 # rows whose recorded v19 run kept a phrase diagnostic; ALL must agree
MIN_SCORE, SECOND_FACT_MARGIN, MAX_FACTS = 0.80, 0.03, 3
HUB_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HUB_PATH = "stage2_v19/retrieval_replay_2026_12_19.json"
D = "eval/controls/stage2_diagnosis_2026_12_19/"
RUN = "eval/results/runs/qwen17_v19_vllm_awq_20261219T064144Z/"
LIVE_GATE = "eval/results/gate_production_0e11c3d.json"


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def W(s):
    return set(re.findall(r"[\w']{3,}", (s or "").lower()))


def select_facts(scored):
    """THE PRODUCTION SELECTOR, imported, never re-implemented (2026-12-19: chike.core_v2.phrase.select_facts with the floor phrase.run uses, DEFAULT_MIN_SCORE)."""
    from chike.core_v2 import phrase as PH
    return PH.select_facts(scored, PH.DEFAULT_MIN_SCORE)


def main(enforce_agreement=True):
    """enforce_agreement=False exists ONLY for the offline stub test of the category code (tests/test_replay_retrieval_v19.py); the Kaggle cell calls main() with the stop enforced."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, REPO_DIR)
    # 1. THE PINS, before anything is loaded
    tp, ep = "kaggle/rag_facts_text.json", "kaggle/rag_embeddings.npy"
    ts, es = sha256_file(tp), sha256_file(ep)
    print("index text sha256 %s... | embeddings sha256 %s..." % (ts[:8], es[:8]))
    if not ts.startswith(INDEX_PIN) or not es.startswith(EMB_PIN):
        raise SystemExit("REFUSED: the index in this checkout is not the pinned R15 v19 index (text %s, embeddings %s); nothing was run" % (ts[:8], es[:8]))
    texts = json.load(open(tp, encoding="utf-8"))
    import numpy as np
    emb = np.load(ep)
    assert emb.shape == (len(texts), 768) and len(texts) == 373, "index shape %s / %d texts" % (emb.shape, len(texts))
    # 2. the fact key of every index row (the same builder the regen used); refuse if it does not reproduce the served texts
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _dropped = build_fact_texts()
    if list(bt) != list(texts):
        raise SystemExit("REFUSED: build_fact_texts() does not reproduce the pinned index text row for row; fact keys cannot be attached")
    keys = list(bk)
    assert len(keys) == len(texts)
    # constants against the repo copy
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC       # required: the replay calls the production code, so an import failure stops the run
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (MIN_SCORE, SECOND_FACT_MARGIN, MAX_FACTS), "selector constants differ from the repo"
    print("selector = chike.core_v2.phrase.select_facts (imported); constants %s" % ((PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS),))
    # 3. the rows
    J = json.load(open(D + "s19_judge_out.json", encoding="utf-8"))["v19"]
    R = J["row_ids"]
    wrong, queue = set(R["wrong"]), set(R["queue"])
    sets = {"judge_wrong_upper_bracket": sorted(wrong - queue), "judge_wrong_lower_bracket": sorted(wrong | queue), "live_right_v19_wrong": sorted(R["live_right_model_wrong"])}
    proxy_cat = {}
    for i, c in R["wrong"].items(): proxy_cat[i] = c[0]
    for i, c in R["queue"].items(): proxy_cat.setdefault(i, c[0])
    live = {r["id"]: r for r in json.load(open(LIVE_GATE, encoding="utf-8"))["rows"]}
    # the live-right set has no per-row proxy category in the committed file (counters only), so its rows carry stored_proxy_category null
    allids = sorted(set().union(*sets.values()))
    amap = json.load(open(D + "expected_fact_map.json", encoding="utf-8")) if os.path.exists(D + "expected_fact_map.json") else {}
    amap = {k: v for k, v in amap.items() if not k.startswith("_")}
    rec_rows = json.load(open(RUN + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    # 4. retrieval (CPU)
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBED_MODEL)
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    nf = emb / (norms + 1e-10)
    IW = [W(t) for t in texts]
    out, agree = {}, collections.Counter()
    for n, i in enumerate(allids):
        q = live[i]["question_sw"]
        qe = model.encode(["query: " + q])[0]
        sc = np.dot(nf, qe / (np.linalg.norm(qe) + 1e-10))
        order = list(np.argsort(sc)[::-1])
        top = [{"rank": r + 1, "row": int(j), "key": keys[j], "score": round(float(sc[j]), 4)} for r, j in enumerate(order[:TOPK_RECORD])]
        scored4 = [(int(j), float(sc[j])) for j in order[:TOPK_WRITER]]
        shown_txt, best = select_facts([(texts[j], s) for j, s in scored4])
        shown_rows = [j for j, _s in scored4 if texts[j] in shown_txt][:MAX_FACTS]
        rank_of = {int(j): r + 1 for r, j in enumerate(order)}
        exp = amap.get(i)
        rr = rec_rows.get(i) or {}
        pth, rep = str(rr.get("path") or ""), str(rr.get("reply") or "")
        stored_path = "routing" if (pth.startswith("fact:v2:card") or "clarif" in pth or "refus" in pth) else "over_abstain" if "Sina uhakika" in rep else None
        if exp is None:
            cat, exp_rank, exp = "unmapped", None, []
        elif exp == "ABSENT":
            cat, exp_rank, exp = "missing fact", "absent from index (hand-mapped)", []
        elif exp == "UNCLEAR":
            cat, exp_rank, exp = "unclear", None, []
        else:
            rows_of = {k: [j for j, kk in enumerate(keys) if kk == k] for k in exp}
            present = [j for js in rows_of.values() for j in js]
            if not present:
                cat, exp_rank = "missing fact", "absent from index"
            else:
                exp_rank = min(rank_of[j] for j in present)
                if not any(j in shown_rows for j in present):
                    cat = "wrong fact retrieved"
                else:
                    cat = stored_path if stored_path else "writer"
        gw = W(live[i]["correct_answer_sw"])
        ov = [(len(gw & IW[j]) / len(gw) if gw else 0.0) for j in range(len(texts))]
        pj = int(max(range(len(texts)), key=lambda j: ov[j]))
        rp = ((rec_rows.get(i) or {}).get("v2") or {}).get("phrase")
        chk = None
        if rp and "best_score" in rp:
            # n_facts is stored ONLY when the writer's answer was accepted (phrase.run: out("phrased", ..., n_facts=len(facts))); for the other recorded outcomes the count was never written. So:
            #   recorded n_facts  -> EXACT equality with the replayed count
            #   no recorded count -> IMPLIED check from the recorded outcome: the writer was reached (a `covers` verdict is stored), so the production path had >= 1 shown fact AND locality.coverage
            #                        (the production step between select_facts and the writer) passed on them; the replay must reproduce both.
            if "n_facts" in rp:
                kind, ok = "exact", rp["n_facts"] == len(shown_txt)
            else:
                kind = "implied"
                ok = bool(shown_txt) and ("covers" in rp) and bool(LOC.coverage(q, shown_txt)[0])
            chk = {"best_score_match": abs(float(rp["best_score"]) - best) <= 0.002, "n_facts_match": ok, "n_facts_check": kind}
            agree["checked"] += 1; agree["best_score_match"] += chk["best_score_match"]; agree["n_facts_match"] += ok
            agree["n_facts_%s_checked" % kind] += 1; agree["n_facts_%s_match" % kind] += ok
        out[i] = {"top10": top, "best_score": round(best, 4), "shown_rows": shown_rows, "shown_keys": [keys[j] for j in shown_rows], "expected_keys": exp, "expected_rank": exp_rank,
                  "category": cat, "stored_proxy_category": proxy_cat.get(i), "stored_path_class": stored_path, "proxy_best_gold_overlap": {"row": pj, "key": keys[pj], "overlap": round(ov[pj], 3), "rank": rank_of[pj], "shown": pj in shown_rows, "NOT_USED_FOR_CATEGORY": True},
                  "replay_vs_recorded": chk}
        if (n + 1) % 25 == 0: print("  %d / %d rows" % (n + 1, len(allids)))
    # 4b. THE HARD STOP (founder, 2026-12-19): the replay must reproduce the recorded run on every row that kept a phrase diagnostic, or nothing downstream may be read from it
    if enforce_agreement and not (agree["checked"] == EXPECT_CHECKED and agree["best_score_match"] == EXPECT_CHECKED and agree["n_facts_match"] == EXPECT_CHECKED and agree["n_facts_exact_checked"] == agree["n_facts_exact_match"] == EXPECT_EXACT):
        blob0 = json.dumps({"STOPPED": True, "agreement_with_recorded_run": dict(agree), "expected_checked": EXPECT_CHECKED}, indent=1)
        open("/kaggle/working/retrieval_replay_v19_STOPPED.json" if os.path.isdir("/kaggle/working") else "retrieval_replay_v19_STOPPED.json", "w", encoding="utf-8").write(blob0)
        print("=" * 100)
        print("STOP: THE REPLAY DOES NOT REPRODUCE THE RECORDED RUN. checked %d (expected %d), best_score_match %d, n_facts_match %d (each must equal %d); n_facts exact %d/%d (must be %d/%d), implied %d/%d." % (agree["checked"], EXPECT_CHECKED, agree["best_score_match"], agree["n_facts_match"], EXPECT_CHECKED, agree["n_facts_exact_match"], agree["n_facts_exact_checked"], EXPECT_EXACT, EXPECT_EXACT, agree["n_facts_implied_match"], agree["n_facts_implied_checked"]))
        print("Nothing was summarised and NOTHING was uploaded. Do not read any category from this run; report these four numbers.")
        print("=" * 100)
        raise SystemExit(3)
    # 5. summary
    print("\nreplay agreement with the recorded v19 run (rows that kept a phrase diagnostic): %s" % dict(agree))
    prox = {"judge_wrong_upper_bracket": J["categories_upper_bracket_failures"], "judge_wrong_lower_bracket": J["categories_lower_bracket_failures"], "live_right_v19_wrong": J["categories_live_right_model_wrong"]}
    summary = {}
    for name, ids in sets.items():
        c = collections.Counter(out[i]["category"] for i in ids)
        summary[name] = {"rows": len(ids), "replay_categories": dict(c), "word_overlap_proxy_categories": dict(prox[name]),
                         "proxy_best_row_shown": sum(1 for i in ids if out[i]["proxy_best_gold_overlap"]["shown"]), "proxy_best_row_top10_not_shown": sum(1 for i in ids if not out[i]["proxy_best_gold_overlap"]["shown"] and out[i]["proxy_best_gold_overlap"]["rank"] <= 10)}
        print("\n%s: %d rows | mechanical (mapping-based): %s | unmapped %d\n   word-overlap proxy: %s\n   PROXY best-gold-overlap row: shown %d, in top10 but not shown %d" % (name, len(ids), {k: v for k, v in c.items() if k != "unmapped"}, c.get("unmapped", 0), dict(prox[name]), summary[name]["proxy_best_row_shown"], summary[name]["proxy_best_row_top10_not_shown"]))
    payload = {"what": "v19 stage-2 retrieval replay, retrieval only, no generation, no row text", "index_text_sha256": ts, "embeddings_sha256": es, "head": os.popen("git rev-parse HEAD").read().strip(),
               "rule": "unmapped / missing fact / wrong fact retrieved / writer (or stored over-abstain, routing); mapping = expected_fact_map.json (empty: none stored)", "agreement_with_recorded_run": dict(agree), "summary": summary, "rows": out}
    blob = json.dumps(payload, ensure_ascii=False, indent=1)
    open("/kaggle/working/retrieval_replay_v19.json" if os.path.isdir("/kaggle/working") else "retrieval_replay_v19.json", "w", encoding="utf-8").write(blob)
    # 6. upload: ONE commit, private repo
    # UPLOAD ONLY ON KAGGLE (the AFRICA_GIANTS secret exists only there). No env-token fallback: a local run, or a dry run with a stub embedder, must never publish (2026-12-19: a stubbed dry run uploaded through HF_TOKEN).
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    print("[auth] token %s" % ("present" if tok else "MISSING"))
    if not tok:
        print("no Kaggle secret here: the JSON is written locally only, NOTHING uploaded"); return
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi(token=tok)
    api.create_repo(HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="v19 stage-2 retrieval replay (keys, ranks, scores only)")
    print("uploaded %s (%d bytes, sha256 %s...) in commit %s" % (HUB_PATH, len(blob.encode("utf-8")), hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))


if __name__ == "__main__":
    main()
