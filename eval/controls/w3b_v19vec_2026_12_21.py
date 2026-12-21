# -*- coding: utf-8 -*-
"""W3b ARM "v20 served / v19 retrieval" (v20_v19vec), 2026-12-21. CPU only, no generation, no sealed content, NOT RUN. Nothing is saved as an index, landed or deployed.

THE ARM. Served text = the landed 381 texts, unchanged. Retrieval vectors, by key:
  * every key that exists in BOTH v19 and v20 takes its EXACT v19 embedding vector (the frozen 373-row .npy, by key) ...
  * ... EXCEPT the 5 founder-revised rows (batch 21, guard fixes), which keep their v20 landed vectors: council_service_levy_non_corporate_schedule_conflict_current, council_service_levy_who_pays_threshold,
    penalty_fine_tanzanian_citizen, gn487a_msaidizi_definition, gn487a_penalty_noncitizen;
  * the 21 NEW rows keep their v20 landed vectors; the 13 removed keys are absent (REMOVED_MAP successors, as before).
No passage is encoded: the vectors are copied, so the ONLY thing that needs e5 is the query (and the R15 guard queries).

BARS (founder, 2026-12-21, recorded as changes made AFTER seeing the three-arm result; none rescues a measured index; FROZEN after this, no further change this round):
  (a)  targets selected >= v19's count.
  (b'') 0 controls that are SELECTED under v19 drop out of the arm's SELECTED set (production phrase.select_facts, MAX_FACTS 3, margin 0.03, floor 0.80; the same 13-key successor map). A control NOT selected under v19
        (eval_192) cannot count as lost. INTENDED REMOVALS, reported separately and NOT counted: eval_079 (brela_partnership_registration, unsourced) and eval_194 (trademark_renewal_period, unconfirmed): an unsourced
        claim is never re-added to pass a retrieval bar.
  (c)  R15 guards pass: the binding check is a FULL REGEN before any landing. Here the committed critical queries, the NSSF contrast guard and the eval_380 disambiguation guard are run against the arm's vectors as INFORMATION.
Always printed beside b'': the strict rank-1 loss count (the old bar b).
R24 / stop rule (exit 3, read nothing): the v19 arm reproduces the recorded replay run; the v20 arm reproduces the founder's uploaded W3b run on every control; the v20_v19vec rows are byte-equal to the recorded v19 / v20 vectors they
claim; and the R15 guard harness run on the LANDED v20 vectors PASSES every guard (it passed in the Kaggle regen: a harness that fails the landed index is the harness's fault, R26).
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
import w3b_selected_set_2026_12_21 as S  # noqa: E402

HUB_PATH = "w3b/v19vec_2026_12_21.json"
EXCEPTIONS = ["council_service_levy_non_corporate_schedule_conflict_current", "council_service_levy_who_pays_threshold", "penalty_fine_tanzanian_citizen", "gn487a_msaidizi_definition", "gn487a_penalty_noncitizen"]
INTENDED_REMOVAL_KEYS = {"brela_partnership_registration": "eval_079", "trademark_renewal_period": "eval_194"}
ARMS = ["v19", "v20", "v20_v19vec"]
UPLOADED_RUN = S.UPLOADED_RUN


# ---------- pure, tested logic ----------
def build_v19vec(emb19, keys19, emb20, keys20, exceptions=EXCEPTIONS):
    """The v20_v19vec matrix: v20 landed vectors, with the exact v19 vector (by key) for every key in BOTH indexes except `exceptions`. Returns (matrix, replaced_keys). Never mutates its inputs."""
    import numpy as np
    pos19 = {k: j for j, k in enumerate(keys19)}
    assert len(pos19) == len(keys19), "v19 keys must be unique"
    out = np.array(emb20, copy=True)
    replaced = []
    for j, k in enumerate(keys20):
        if k in pos19 and k not in exceptions:
            out[j] = emb19[pos19[k]]
            replaced.append(k)
    return out, replaced


def check_v19vec_rows(mat, replaced, emb19, keys19, emb20, keys20, exceptions=EXCEPTIONS):
    """R24 for the constructed arm: every row is byte-equal to the recorded vector it claims. Returns a list of offending keys."""
    import numpy as np
    pos19 = {k: j for j, k in enumerate(keys19)}
    rep = set(replaced)
    bad = []
    for j, k in enumerate(keys20):
        want = emb19[pos19[k]] if k in rep else emb20[j]
        if not np.array_equal(mat[j], want):
            bad.append(k)
    both = {k for k in keys20 if k in pos19}
    if rep != both - set(exceptions):
        bad.append("<replaced set != (keys in both) - exceptions>")
    return bad


def classify_key(key, new_keys, exceptions=EXCEPTIONS):
    return "NEW" if key in new_keys else ("EXCEPTION" if key in exceptions else "NEITHER")


def bar_b_double_prime(sel_v19, sel_arm, k1_by_id, intended=INTENDED_REMOVAL_KEYS):
    """sel_v19 / sel_arm: id -> bool (the v19 rank-1 key is in the SELECTED set under v19 / under the arm). A control counts as lost only if selected under v19, not selected under the arm, and not an intended removal.
    Controls not selected under v19 can never be lost; intended removals are reported separately."""
    never = sorted(i for i in sel_v19 if not sel_v19[i])
    intended_ids = sorted(i for i in sel_v19 if k1_by_id[i] in intended)
    lost = sorted(i for i in sel_v19 if sel_v19[i] and not sel_arm[i] and k1_by_id[i] not in intended)
    return {"controls": len(sel_v19), "lost": len(lost), "lost_ids": lost, "never_selected_under_v19": never, "intended_removals": {i: {"key": k1_by_id[i], "selected_in_arm": bool(sel_arm[i])} for i in intended_ids}, "pass": not lost}


def _unit(v):
    import numpy as np
    return v / (np.linalg.norm(v) + 1e-10)


def extract_guards(path="kaggle/regenerate_rag_e5.py"):
    """The committed critical queries, parsed out of the regen script's own list (cannot drift from it)."""
    import ast
    t = ast.parse(open(path, encoding="utf-8").read())
    for n in t.body:
        if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == "critical_queries" for x in n.targets):
            return ast.literal_eval(n.value)
    raise SystemExit("critical_queries not found in the regen script")


CONTRAST_QUERY = "query: Kampuni ina wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja. NSSF jumla ya kampuni ni kiasi gani?"
DISAMBIG_QUERY = "query: Faini ya chini kabisa anayotozwa asiye raia kwa kukiuka GN 487A ni TZS ngapi hasa?"


def top3_distinct(scores, texts):
    """The top-3 row indices by score, a repeated served text counted ONCE (a retrieval-only entry serves another row's text). With no repeated text this is exactly argsort(scores)[-3:][::-1]."""
    import numpy as np
    out, seen = [], set()
    for i in np.argsort(scores)[::-1]:
        if texts[int(i)] in seen:
            continue
        seen.add(texts[int(i)])
        out.append(int(i))
        if len(out) == 3:
            break
    return out


def run_guards(nf, texts, encode, critical):
    """The regen's three R15 retrieval guards, same conditions, against normalised vectors `nf`: every critical query (top-3 holds an anchor), the NSSF contrast guard, the eval_380 disambiguation guard. `encode(query)` returns
    a raw query vector. The top-3 counts a repeated served text once (identical to the regen's top-3 when no text repeats). Returns {name: bool}."""
    import numpy as np
    res = {}
    for name, query, expected in critical:
        top3 = top3_distinct(np.dot(nf, _unit(encode(query))), texts)
        res["critical:" + name] = any(kw.lower() in texts[i].lower() for i in top3 for kw in expected)
    top3 = top3_distinct(np.dot(nf, _unit(encode(CONTRAST_QUERY))), texts)
    res["contrast:NSSF 120k"] = any(("1,440,000" in texts[i]) and any(c in texts[i].lower() for c in ("si tzs 120,000", "si 120,000")) for i in top3)
    dtop = top3_distinct(np.dot(nf, _unit(encode(DISAMBIG_QUERY))), texts)
    has_10m = any(("10,000,000" in texts[i] or "milioni kumi" in texts[i].lower()) for i in dtop)
    has_license = any("kukopesha, kukodisha au kukabidhi leseni" in texts[i].lower() for i in dtop)
    ncit = [i for i, t in enumerate(texts) if t.startswith("Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A")]
    assert len(ncit) == 1, ("the 10M non-citizen row must be found by its opening words, exactly once", ncit)
    five_alone = [i for i in dtop if "5,000,000" in texts[i] and "10,000,000" not in texts[i]]
    res["disambiguation:eval_380"] = bool(has_10m and not has_license and ((not five_alone) or int(dtop[0]) == ncit[0]))
    return res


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
    emb19 = np.load(io.BytesIO(eb))
    pk = json.load(open("scripts/v20_index_rows.json", encoding="utf-8"))
    new_keys = set(pk["new_rows"])
    mat, replaced = build_v19vec(emb19, list(old["keys"]), emb20, list(bk))
    badrows = check_v19vec_rows(mat, replaced, emb19, list(old["keys"]), emb20, list(bk))
    both = [k for k in bk if k in set(old["keys"])]
    print("v20_v19vec: %d rows; %d take their exact v19 vector, %d keep v20 vectors (%d founder-revised exceptions + %d new rows + %d unchanged-by-construction); %d keys in both indexes; %d removed keys absent" %
          (len(bk), len(replaced), len(bk) - len(replaced), len(EXCEPTIONS), len(new_keys), len(bk) - len(replaced) - len(EXCEPTIONS) - len(new_keys), len(both), len(pk["removed"])))
    assert all(k in set(bk) for k in EXCEPTIONS)
    if badrows or len(replaced) != len(both) - len([k for k in EXCEPTIONS if k in set(both)]):
        print("STOP: the constructed arm is not byte-equal to the recorded vectors it claims: %s" % badrows[:10])
        raise SystemExit(3)
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3)
    ref = json.load(open(UPLOADED_RUN, encoding="utf-8"))
    live = {r["id"]: r for r in json.load(open(W.LIVE_GATE, encoding="utf-8"))["rows"]}
    tgt = json.load(open(W.TARGET_FILE, encoding="utf-8"))["rows"]
    critical = extract_guards()
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(W.EMBED_MODEL)
    A19 = W.load_arm("v19", old["texts"], emb19, list(old["keys"]), W.V19_PINS)
    A20 = W.load_arm("v20", texts20, emb20, list(bk), W.V20_PINS)
    AV = W.load_arm("v20_v19vec", texts20, mat, list(bk), W.V20_PINS)
    arms = {"v19": A19, "v20": A20, "v20_v19vec": AV}
    ctrl_ids = sorted(ref["controls"])
    J = json.load(open(W.D + "s19_judge_out.json", encoding="utf-8"))["v19"]["row_ids"]
    replay_ids = sorted(set(J["wrong"]) | set(J["queue"]) | set(J["live_right_model_wrong"]))
    allq = sorted(set(ctrl_ids) | set(tgt) | set(replay_ids))
    qv = model.encode(["query: " + live[i]["question_sw"] for i in allq], show_progress_bar=False)
    QE = {i: _unit(qv[n]) for n, i in enumerate(allq)}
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
    bad, k1_of = [], {}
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
    for kk, ii in INTENDED_REMOVAL_KEYS.items():
        assert k1_of[ii] == kk, ("the intended-removal control's v19 rank-1 key is not what the founder named", ii, kk, k1_of[ii])
    assert sorted(i for i in ctrl_ids if k1_of[i] in INTENDED_REMOVAL_KEYS) == sorted(INTENDED_REMOVAL_KEYS.values())

    # ---- the R15 guards (information for v20_v19vec; the LANDED vectors are the harness control)
    enc_cache = {}

    def encode(q):
        if q not in enc_cache:
            enc_cache[q] = model.encode([q])[0]
        return enc_cache[q]
    guards = {lab: run_guards(arms[lab]["nf"], texts20 if lab != "v19" else None, encode, critical) for lab in ("v20", "v20_v19vec")}
    gfail20 = sorted(k for k, v in guards["v20"].items() if not v)
    print("\nR15 GUARD HARNESS CONTROL on the LANDED v20 vectors (Kaggle regen passed all): %d guards, failing %s" % (len(guards["v20"]), gfail20))
    print("R15 GUARDS on v20_v19vec (INFORMATION, not the bar: the binding (c) is a full regen): %d of %d PASS" % (sum(guards["v20_v19vec"].values()), len(guards["v20_v19vec"])))
    for k, v in sorted(guards["v20_v19vec"].items()):
        if not v:
            print("   FAIL %s" % k)
    print("   per-guard PASS list: %s" % sorted(k for k, v in guards["v20_v19vec"].items() if v))
    if gfail20:
        print("STOP: the guard harness FAILS the landed index, so it is not the regen's guard. Read the guard lines as invalid.")
        raise SystemExit(3)

    # ---- per arm
    res = {}
    for label in ARMS:
        arm = arms[label]
        ctr, tsel = {}, {}
        for i in ctrl_ids:
            r = retrieve(label, i)
            sel, rank1 = S.classify_control(k1_of[i], arm["keys"], r["shown_rows"], r["order"])
            ctr[i] = {"selected": sel, "rank1": rank1, "rank1_key": arm["keys"][r["order"][0]], "shown_keys": [arm["keys"][j] for j in r["shown_rows"]]}
        for i in sorted(tgt):
            r = retrieve(label, i)
            tsel[i] = any(j in r["shown_rows"] for k in tgt[i]["expected_keys"] for j in W.resolve_rows(k, arm["keys"]))
        res[label] = {"ctr": ctr, "targets": tsel}
    a19 = sum(res["v19"]["targets"].values())
    sel19 = {i: c["selected"] for i, c in res["v19"]["ctr"].items()}
    out = {"arms": {}, "guards": guards}
    print("\n=========== RESULTS (bars frozen 2026-12-21; strict rank-1 loss count = the old bar b, information) ===========")
    for label in ARMS:
        R = res[label]
        bp = bar_b_double_prime(sel19, {i: c["selected"] for i, c in R["ctr"].items()}, k1_of)
        strict = sorted(i for i, c in R["ctr"].items() if not c["rank1"])
        asel = sum(R["targets"].values())
        print("\n--- ARM %s: (a) targets selected %d (v19 %d) -> %s | (b'') %d lost -> %s | strict rank-1 loss (old bar b, information): %d" % (label, asel, a19, "PASS" if asel >= a19 else "FAIL", bp["lost"], "PASS" if bp["pass"] else "FAIL", len(strict)))
        print("    b'' failing ids: %s" % bp["lost_ids"])
        print("    INTENDED REMOVALS (not counted): %s" % json.dumps(bp["intended_removals"]))
        print("    not selected under v19 itself (cannot count as lost): %s" % bp["never_selected_under_v19"])
        slots = {}
        for i in bp["lost_ids"]:
            c = R["ctr"][i]
            slots[i] = {"lost_key": k1_of[i], "took_slot_rank1_key": c["rank1_key"], "class": ("SELF" if c["rank1_key"] == k1_of[i] else classify_key(c["rank1_key"], new_keys)),
                        "shown": {k: classify_key(k, new_keys) for k in c["shown_keys"]}}
        tally = collections.Counter(s["class"] for s in slots.values())
        print("    SLOT-TAKERS for the b'' failures (rank-1 key under this arm): %s" % dict(tally))
        for i, s in slots.items():
            print("      %-9s lost %-48s taken by %-48s %s | shown %s" % (i, s["lost_key"], s["took_slot_rank1_key"], s["class"], s["shown"]))
        out["arms"][label] = {"a_targets_selected": asel, "a_pass": asel >= a19, "b_double_prime": bp, "strict_rank1_loss": len(strict), "strict_rank1_loss_ids": strict, "slot_takers": slots}
    blob = json.dumps(out, ensure_ascii=False, indent=1)
    open(("/kaggle/working/" if os.path.isdir("/kaggle/working") else "") + "w3b_v19vec.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        commit = HfApi(token=tok).create_commit(W.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W3b v20_v19vec arm (keys, ranks only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(commit.oid)[:10]))
    else:
        print("no Kaggle secret: written locally only, NOTHING uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
