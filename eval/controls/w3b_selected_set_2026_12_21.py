# -*- coding: utf-8 -*-
"""W3b THREE-ARM SELECTED-SET MEASUREMENT (2026-12-21), CPU only, no generation, no sealed content, NOT RUN. Diagnosis of the W3b FAIL (docs/decisions/2026-12-21_w3b_measure_FAIL.md) and the test of ONE candidate: the
v19 text of every rewritten row as a RETRIEVAL-ONLY alias. NOTHING is saved to the index, uploaded as an index, or landed; the candidate arm exists in memory only.

THREE ARMS, each must reproduce its recorded run first (exit 3 otherwise):
  v19         the frozen 373-row index (text sha256 d67c47fb): the recorded replay run of the stage 2 v19 diagnosis (96/96 best score, 52/52 exact n_facts, 96/96 n_facts agreement, R24).
  v20 LANDED  the 381-row index (text sha256 66cd74b5): every control reproduces the founder's uploaded 2026-12-21 W3b run (v19 rank-1 key, v20 rank of it, v20 rank-1 key).
  v20+ALIAS   built in memory: the served texts EXACTLY as landed; the passage strings are built by precompute_rag_embeddings.embed_passages (same E5 prefix, same alias header, same normalisation as the Kaggle regen)
              with the committed alias map (eval/controls/w3b_alias_candidate_2026_12_21.json) appended to the aliases of the 115 rewritten rows. R24 for this arm: the same build WITHOUT the candidate aliases must
              reproduce the landed embeddings (every row cosine >= 0.99 to the landed .npy), or the run stops.

BARS (the founder's 2026-12-21 decision, recorded in the decision note as a change made AFTER seeing the 2026-12-21 result; it does NOT apply to or rescue the 381-row index already measured):
  (a)  targets selected >= v19's count (3).
  (b') 0 of the 243 controls lose their v19 rank-1 key (or its mapped successor: REMOVED_MAP, the same 13 keys, no other exception) from the arm's SELECTED set (production phrase.select_facts, MAX_FACTS 3, margin 0.03, floor 0.80).
  (c)  R15 guards pass: for an unlanded candidate this means a full regen before any landing (this cell cannot check it; the verdict says so).
ALWAYS reported beside b': the strict rank-1 loss count (the old bar b). Also reported: how many controls the v19 arm itself does not select (the b' baseline), and which controls lose selection RELATIVE to v19.
INFORMATION ONLY (not a bar): for each DROPPED control, whether any selected row's text contains the lost key's main figure or term; the terms are in eval/controls/w3b_key_terms_2026_12_21.json, chosen BEFORE the run and printed.
Prints ids, keys, ranks and scores only: no eval question or row text."""
import collections
import hashlib
import io
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "eval", "controls"))
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402

HUB_PATH = "w3b/selected_set_three_arms_2026_12_21.json"
ALIAS_FILE = "eval/controls/w3b_alias_candidate_2026_12_21.json"
TERMS_FILE = "eval/controls/w3b_key_terms_2026_12_21.json"
UPLOADED_RUN = "eval/results/w3b_retrieval_measure_2026_12_21.json"
MAGNETS = ["sdl_calculation_example", "vat_withholding_agent_who", "sdl_no_return_if_not_required", "nssf_deducted_but_not_remitted_benefits"]
ARMS = ["v19", "v20", "v20_alias"]
EMBED_MATCH_MIN = 0.99


# ---------- pure, tested logic ----------
def candidate_passages(P, texts, keys, alias_map):
    """The strings embedded for the CANDIDATE arm: precompute_rag_embeddings.embed_passages with the candidate aliases appended (after a row's existing aliases) for the rewritten keys. Restores the module's alias table
    afterwards, so nothing leaks into any later build. A key whose aliases the R15 rank check reverted would silently drop the candidate alias, so that is refused."""
    assert not (set(alias_map) & set(P._V19_REVERTED)), "an alias-map key is in _V19_REVERTED: the candidate alias would be silently dropped"
    saved = {k: list(v) for k, v in P._V19_ALIASES.items()}
    try:
        for k, t in alias_map.items():
            P._V19_ALIASES[k] = list(P._V19_ALIASES.get(k, [])) + [t]
        return P.embed_passages(texts, keys)
    finally:
        P._V19_ALIASES.clear()
        P._V19_ALIASES.update(saved)


def classify_control(k1, arm_keys, shown_rows, order):
    """For one control: k1 = the v19 rank-1 key. Returns (selected, rank1) under an arm: `selected` = k1 (or its mapped successor rows) among the rows shown to the writer; `rank1` = k1's best row is rank 1."""
    rows = W.resolve_rows(k1, arm_keys)
    rank = {j: n + 1 for n, j in enumerate(order)}
    return any(j in shown_rows for j in rows), (min((rank[j] for j in rows), default=None) == 1)


def bar_b_prime(controls):
    """controls: id -> {"selected": bool}. b' PASSES only with ZERO controls out of the selected set."""
    out = sorted(i for i, c in controls.items() if not c["selected"])
    return {"controls": len(controls), "lost_from_selected": len(out), "lost_ids": out, "pass": not out}


def term_in_selected(term, selected_texts):
    t = term.lower()
    return any(t in (x or "").lower() for x in selected_texts)


def verdict(a_pass, b_pass):
    return ("(a) %s, (b') %s, (c) NOT CHECKED HERE: an unlanded candidate needs a full regen with every R15 guard before any landing" % ("PASS" if a_pass else "FAIL", "PASS" if b_pass else "FAIL"))


# ---------- the run ----------
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    W.print_removed_map()
    import numpy as np
    sys.path.insert(0, W.REPO_DIR)
    ts, es = W.sha256_file("kaggle/rag_facts_text.json"), W.sha256_file("kaggle/rag_embeddings.npy")
    if not ts.startswith(W.V20_PINS[0]) or not es.startswith(W.V20_PINS[1]):
        raise SystemExit("REFUSED: not the pinned v20 index")
    texts20 = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
    emb20 = np.load("kaggle/rag_embeddings.npy")
    import scripts.precompute_rag_embeddings as P
    bt, bk, _ = P.build_fact_texts()
    if list(bt) != list(texts20):
        raise SystemExit("REFUSED: builder does not reproduce the v20 text")
    g = lambda p: subprocess.run(["git", "show", W.V19_COMMIT + ":" + p], cwd=W.REPO_DIR, check=True, capture_output=True).stdout
    tb, eb = g("kaggle/rag_facts_text.json"), g("kaggle/rag_embeddings.npy")
    if not hashlib.sha256(tb).hexdigest().startswith(W.V19_PINS[0]) or not hashlib.sha256(eb).hexdigest().startswith(W.V19_PINS[1]):
        raise SystemExit("REFUSED: not the pinned v19 index")
    old = W.v19_keys_from_archive()
    if list(old["texts"]) != json.loads(tb.decode("utf-8")):
        raise SystemExit("REFUSED: builder at v19 does not reproduce the v19 text")
    alias = json.load(open(ALIAS_FILE, encoding="utf-8"))["aliases"]
    T19 = dict(zip(old["keys"], old["texts"]))
    if alias != {k: T19[k] for k in alias} or set(alias) != set(json.load(open("scripts/v20_index_rows.json", encoding="utf-8"))["rewrites"]):
        raise SystemExit("REFUSED: the committed alias map is not the frozen v19 text of the 115 rewritten keys")
    terms = json.load(open(TERMS_FILE, encoding="utf-8"))["terms"]
    print("INFORMATION-ONLY TERMS (chosen before the run; %d keys): %s" % (len(terms), json.dumps({k: v["term"] for k, v in terms.items()}, ensure_ascii=False)))
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3)
    ref = json.load(open(UPLOADED_RUN, encoding="utf-8"))
    live = {r["id"]: r for r in json.load(open(W.LIVE_GATE, encoding="utf-8"))["rows"]}
    tgt = json.load(open(W.TARGET_FILE, encoding="utf-8"))["rows"]
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(W.EMBED_MODEL)

    # ---- the three arms
    A19 = W.load_arm("v19", old["texts"], np.load(io.BytesIO(eb)), list(old["keys"]), W.V19_PINS)
    A20 = W.load_arm("v20", texts20, emb20, list(bk), W.V20_PINS)
    base_strings = P.embed_passages(texts20, list(bk))
    cand_strings = candidate_passages(P, texts20, list(bk), alias)
    changed = [j for j in range(len(bk)) if base_strings[j] != cand_strings[j]]
    assert sorted(bk[j] for j in changed) == sorted(alias), "the candidate changes exactly the %d aliased rows" % len(alias)
    rebuilt = np.array(model.encode(base_strings, show_progress_bar=False))
    rebuilt_n = rebuilt / (np.linalg.norm(rebuilt, axis=1, keepdims=True) + 1e-10)
    land_n = emb20 / (np.linalg.norm(emb20, axis=1, keepdims=True) + 1e-10)
    cos = (rebuilt_n * land_n).sum(axis=1)
    print("R24 (alias arm build): rebuilding the LANDED passage strings reproduces the landed embeddings: min cosine %.5f, rows below %.2f: %d of %d" % (cos.min(), EMBED_MATCH_MIN, int((cos < EMBED_MATCH_MIN).sum()), len(cos)))
    if (cos < EMBED_MATCH_MIN).any():
        print("STOP: the in-memory build does not reproduce the landed embeddings (rows %s); the candidate arm would not be the landed system plus aliases. Read nothing." % [bk[j] for j in np.where(cos < EMBED_MATCH_MIN)[0][:10]])
        raise SystemExit(3)
    cand = np.array(land_n)            # unchanged rows keep the landed vectors, changed rows take the freshly encoded alias passage
    new_e = np.array(model.encode([cand_strings[j] for j in changed], show_progress_bar=False))
    cand[changed] = new_e / (np.linalg.norm(new_e, axis=1, keepdims=True) + 1e-10)
    A_AL = W.load_arm("v20_alias", texts20, cand, list(bk), W.V20_PINS)
    arms = {"v19": A19, "v20": A20, "v20_alias": A_AL}
    assert A_AL["texts"] == texts20, "served texts must be exactly as landed"

    # ---- retrieval (queries encoded once)
    ctrl_ids = sorted(ref["controls"])
    need = sorted(set(ctrl_ids) | set(tgt))
    J = json.load(open(W.D + "s19_judge_out.json", encoding="utf-8"))["v19"]["row_ids"]
    replay_ids = sorted(set(J["wrong"]) | set(J["queue"]) | set(J["live_right_model_wrong"]))
    allq = sorted(set(need) | set(replay_ids))
    qv = model.encode(["query: " + live[i]["question_sw"] for i in allq], show_progress_bar=False)
    QE = {i: qv[n] / (np.linalg.norm(qv[n]) + 1e-10) for n, i in enumerate(allq)}
    cache = {}

    def retrieve(label, qid):
        k = (label, qid)
        if k not in cache:
            arm = arms[label]
            sc = np.dot(arm["nf"], QE[qid])
            order = [int(j) for j in np.argsort(sc)[::-1]]
            scored4 = [(j, float(sc[j])) for j in order[:W.TOPK_WRITER]]
            shown_txt, best = PH.select_facts([(arm["texts"][j], s) for j, s in scored4], PH.DEFAULT_MIN_SCORE)
            shown_rows = [j for j, _s in scored4 if arm["texts"][j] in shown_txt][:PH.MAX_FACTS]
            cache[k] = {"order": order, "shown_rows": shown_rows, "shown_txt": shown_txt, "best": best}
        return cache[k]

    # ---- R24 for the v19 arm: the recorded replay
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
    print("R24 v19 arm vs the recorded v19 run: %s" % dict(agree))
    if not (agree["checked"] == W.EXPECT_CHECKED and agree["best_score_match"] == W.EXPECT_CHECKED and agree["n_facts_match"] == W.EXPECT_CHECKED and agree["exact_checked"] == agree["exact_match"] == W.EXPECT_EXACT):
        print("STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN. Read nothing.")
        raise SystemExit(3)
    # ---- R24 for the v20 arm: the founder's uploaded run, every control
    bad = []
    k1_of = {}
    for i in ctrl_ids:
        r19, r20 = retrieve("v19", i), retrieve("v20", i)
        k1 = A19["keys"][r19["order"][0]]
        k1_of[i] = k1
        rank20 = {j: n + 1 for n, j in enumerate(r20["order"])}
        best20 = min((rank20[j] for j in W.resolve_rows(k1, A20["keys"])), default=None)
        c = ref["controls"][i]
        if k1 != c["v19_rank1_key"] or best20 != c["v20_rank_of_that_key"] or A20["keys"][r20["order"][0]] != c["v20_rank1_key"]:
            bad.append(i)
    print("R24 v20 arm vs the founder's uploaded run: %d of %d controls reproduce" % (len(ctrl_ids) - len(bad), len(ctrl_ids)))
    if bad:
        print("STOP: THE v20 ARM DOES NOT REPRODUCE THE FOUNDER'S RUN on %s. Read nothing." % bad[:10])
        raise SystemExit(3)

    # ---- per arm
    lost77 = sorted(ref["bars"]["b_zero_controls_lose_rank1"]["lost_ids"])
    res = {}
    for label in ARMS:
        arm = arms[label]
        ctr = {}
        for i in ctrl_ids:
            r = retrieve(label, i)
            sel, rank1 = classify_control(k1_of[i], arm["keys"], r["shown_rows"], r["order"])
            ctr[i] = {"k1": k1_of[i], "selected": sel, "rank1": rank1, "shown_keys": [arm["keys"][j] for j in r["shown_rows"]], "shown_txt": r["shown_txt"]}
        tsel = {}
        for i in sorted(tgt):
            r = retrieve(label, i)
            rows_of = [j for k in tgt[i]["expected_keys"] for j in W.resolve_rows(k, arm["keys"])]
            tsel[i] = any(j in r["shown_rows"] for j in rows_of)
        res[label] = {"ctr": ctr, "targets_selected": sum(tsel.values()), "targets": tsel}
    a19 = res["v19"]["targets_selected"]
    out = {"arms": {}}
    print("\n=========== RESULTS (bars as decided 2026-12-21; strict rank-1 loss count = the old bar b, information) ===========")
    for label in ARMS:
        R = res[label]
        bp = bar_b_prime(R["ctr"])
        strict = sorted(i for i, c in R["ctr"].items() if not c["rank1"])
        a_pass = R["targets_selected"] >= a19
        rel = sorted(i for i, c in R["ctr"].items() if not c["selected"] and res["v19"]["ctr"][i]["selected"])
        print("\n--- ARM %s: (a) targets selected %d (v19 %d) -> %s | (b') %d of %d controls out of the SELECTED set -> %s | strict rank-1 loss (old bar b, information): %d | out of selected RELATIVE to v19: %d" %
              (label, R["targets_selected"], a19, "PASS" if a_pass else "FAIL", bp["lost_from_selected"], bp["controls"], "PASS" if bp["pass"] else "FAIL", len(strict), len(rel)))
        print("    %s" % verdict(a_pass, bp["pass"]))
        print("    b' failing ids: %s" % bp["lost_ids"])
        # information: term of the lost key in any selected row
        info = {}
        for i in bp["lost_ids"]:
            t = terms.get(k1_of[i])
            info[i] = None if not t else term_in_selected(t["term"], R["ctr"][i]["shown_txt"])
        print("    DROPPED controls: term of the lost key found in a selected row (information only; None = key had no pre-registered term): %s" % json.dumps(info))
        mag = {}
        for m in MAGNETS:
            mrows = set(j for j, k in enumerate(arms[label]["keys"]) if k == m)
            mag[m] = sorted(i for i, c in R["ctr"].items() if not c["selected"] and any(j in mrows for j in retrieve(label, i)["shown_rows"]))
        print("    MAGNETS: controls out of the selected set while the magnet IS selected: %s" % json.dumps(mag))
        out["arms"][label] = {"a_targets_selected": R["targets_selected"], "a_pass": a_pass, "b_prime": bp, "strict_rank1_loss": len(strict), "strict_rank1_loss_ids": strict, "out_of_selected_relative_to_v19": rel,
                              "dropped_term_info": info, "magnets": mag, "targets": R["targets"],
                              "lost77": {i: ("SELECTED" if R["ctr"][i]["selected"] else "DROPPED") for i in lost77}}
    print("\nTHE 77 LOST CONTROLS (the 2026-12-21 strict-rank-1 losses): SELECTED / DROPPED per arm")
    for i in lost77:
        print("  %-9s v19 %-8s v20 %-8s v20+alias %-8s (lost key %s)" % (i, *(out["arms"][l]["lost77"][i] for l in ARMS), k1_of[i]))
    blob = json.dumps(out, ensure_ascii=False, indent=1)
    open(("/kaggle/working/" if os.path.isdir("/kaggle/working") else "") + "w3b_selected_set_three_arms.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        commit = HfApi(token=tok).create_commit(W.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W3b three-arm selected-set measurement (keys, ranks only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(commit.oid)[:10]))
    else:
        print("no Kaggle secret: written locally only, NOTHING uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
