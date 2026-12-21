# -*- coding: utf-8 -*-
"""W3b ARM v20_v19vec_r (2026-12-21) = v20_v19vec + TWO RETRIEVAL-ONLY ENTRIES. CPU only, no generation, no sealed content, NOT RUN. Nothing is saved as an index, landed or deployed.

THE ENTRIES (founder, 2026-12-21; data file eval/controls/w3b_retrieval_entries_2026_12_21.json): `gn487a_salon_exception` -> `gn487a_prohibited_activity_4` and `paye_all_bands_sequence` -> `paye_bands_monthly_2025_26`. Each is an extra
index row that carries the EXACT v19 vector of the removed key and SERVES the landed text of its successor (no new wording). Selection dedupes by served text (chike/core_v2/phrase.py `distinct_by_text`), so a fact never fills two
slots. The arm therefore has 383 rows: the 381 of v20_v19vec (v19 vectors by key except the 5 batch-21 rows, new rows on v20 vectors) plus the two entries.

ADJUDICATED BY THE FOUNDER (the bar b'' itself is NOT changed): eval_064 and eval_259 are NOT losses (written reasons in the data file); eval_317 (salon) and eval_342 (top PAYE rate premise) are REAL losses this arm must fix.
INTENDED REMOVALS (eval_079, eval_194) are reported separately, as before.

PASS FOR THIS ARM = (a) targets selected >= v19's 3, AND (b'') 0 lost after the two adjudicated items (and the intended removals), AND the 111 R15 guards pass on this arm's vectors, AND the 44 new-row probes rank <= 3 against it
(rank counts a repeated served text once). The binding bar (c) is still a full regen before any landing.
Stop rule (exit 3, read nothing): the v19 arm reproduces the recorded replay run; the v20 arm reproduces the founder's uploaded W3b run on every control; the constructed rows are byte-equal to the vectors they claim; the guard
harness passes 111/111 on the LANDED vectors; and the v20_v19vec arm REPRODUCES the founder's uploaded result of the previous run (b'' failing ids eval_064, eval_259, eval_317, eval_342; 111/111 guards).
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
import w3b_v19vec_2026_12_21 as V  # noqa: E402

HUB_PATH = "w3b/v19vec_r_2026_12_21.json"
ENTRIES_FILE = "eval/controls/w3b_retrieval_entries_2026_12_21.json"
PROBE_FILES = ("v20_batch_01_probes.json", "v20_batch_02_probes.json")
ARMS = ["v19", "v20_v19vec", "v20_v19vec_r"]


# ---------- pure, tested logic ----------
def add_entries(mat, keys, texts, emb19, keys19, entries):
    """mat/keys/texts of v20_v19vec + the retrieval-only entries appended LAST: the exact v19 vector of the entry key, the entry key as its key, the landed text of its successor as its text. Never mutates its inputs."""
    import numpy as np
    pos19 = {k: j for j, k in enumerate(keys19)}
    pos = {k: j for j, k in enumerate(keys)}
    rows, nk, nt = [], list(keys), list(texts)
    for ek, succ in entries.items():
        assert ek in pos19 and ek not in pos, ("an entry key must be a v19 key that v20 removed", ek)
        assert succ in pos, ("the successor must be a served v20 key", succ)
        rows.append(emb19[pos19[ek]])
        nk.append(ek)
        nt.append(texts[pos[succ]])
    return np.vstack([mat, np.array(rows)]), nk, nt


def check_entry_rows(mat_r, keys_r, texts_r, mat, emb19, keys19, texts20, keys20, entries):
    """R24 for the entries: the first rows are the v20_v19vec rows untouched, each entry row is byte-equal to its v19 vector, and serves exactly its successor's landed text. Returns the offending keys."""
    import numpy as np
    bad = []
    n = len(keys20)
    if mat_r.shape != (n + len(entries), mat.shape[1]) or not np.array_equal(mat_r[:n], mat) or keys_r[:n] != list(keys20) or texts_r[:n] != list(texts20):
        bad.append("<base rows changed>")
    pos19 = {k: j for j, k in enumerate(keys19)}
    for off, (ek, succ) in enumerate(entries.items()):
        j = n + off
        if keys_r[j] != ek or not np.array_equal(mat_r[j], emb19[pos19[ek]]) or texts_r[j] != texts20[keys20.index(succ)]:
            bad.append(ek)
    return bad


def shown_rows_of(scored4_rows, texts, shown_txt):
    """Rows among the top-4 whose served text was selected. A retrieval-only entry and its successor share one text, so up to two rows can stand for one selected fact: both count as selected, and the selection itself
    has already dropped the repeat. With no repeated text this is the old list."""
    return [j for j in scored4_rows if texts[j] in shown_txt]


def distinct_rank(order, texts, row):
    """1-based rank of `row` among rows counted by distinct served text (a repeated text counts once, at its best position). None if absent."""
    seen = set()
    for j in order:
        if texts[j] not in seen:
            seen.add(texts[j])
            if texts[j] == texts[row]:
                return len(seen)
    return None


def arm_verdict(a_pass, b_after_adjudication, guards_pass, probes_pass):
    ok = a_pass and b_after_adjudication == 0 and guards_pass and probes_pass
    return ("PASS (a, b'' 0 after the two adjudicated items, 111/111 guards, 44/44 probes); the binding (c) is a full regen before any landing" if ok else
            "FAIL: (a) %s, (b'' after adjudication) %d, (guards) %s, (probes) %s" % ("PASS" if a_pass else "FAIL", b_after_adjudication, "PASS" if guards_pass else "FAIL", "PASS" if probes_pass else "FAIL"))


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
    new_keys = list(pk["new_rows"])
    EN = json.load(open(ENTRIES_FILE, encoding="utf-8"))
    entries, adjudicated = EN["entries"], EN["adjudicated_not_losses"]
    mat, replaced = V.build_v19vec(emb19, list(old["keys"]), emb20, list(bk))
    badrows = V.check_v19vec_rows(mat, replaced, emb19, list(old["keys"]), emb20, list(bk))
    mat_r, keys_r, texts_r = add_entries(mat, list(bk), list(texts20), emb19, list(old["keys"]), entries)
    bad_e = check_entry_rows(mat_r, keys_r, texts_r, mat, emb19, list(old["keys"]), list(texts20), list(bk), entries)
    print("v20_v19vec_r: %d rows = %d (v20_v19vec) + %d retrieval-only entries %s; %d texts occur twice" % (len(keys_r), len(bk), len(entries), json.dumps(entries), len(texts_r) - len(set(texts_r))))
    if badrows or bad_e or len(keys_r) != 383 or len(texts_r) - len(set(texts_r)) != len(entries):
        print("STOP: the constructed arms are not byte-equal to the recorded vectors they claim: %s" % (badrows + bad_e)[:10])
        raise SystemExit(3)
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3)
    ref = json.load(open(S.UPLOADED_RUN, encoding="utf-8"))
    live = {r["id"]: r for r in json.load(open(W.LIVE_GATE, encoding="utf-8"))["rows"]}
    tgt = json.load(open(W.TARGET_FILE, encoding="utf-8"))["rows"]
    critical = V.extract_guards()
    probes = {}
    for fn in PROBE_FILES:
        probes.update(json.load(open("docs/answer_statements/" + fn, encoding="utf-8"))["probes"])
    n_probes = sum(len(probes[k]) for k in new_keys)
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(W.EMBED_MODEL)
    A19 = W.load_arm("v19", old["texts"], emb19, list(old["keys"]), W.V19_PINS)
    A20 = W.load_arm("v20", texts20, emb20, list(bk), W.V20_PINS)
    AV = W.load_arm("v20_v19vec", texts20, mat, list(bk), W.V20_PINS)
    AR = W.load_arm("v20_v19vec_r", texts_r, mat_r, keys_r, (None, None, 383))
    arms = {"v19": A19, "v20": A20, "v20_v19vec": AV, "v20_v19vec_r": AR}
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
            cache[k] = {"order": order, "shown_rows": shown_rows_of([j for j, _s in scored4], arm["texts"], shown_txt), "shown_txt": shown_txt, "best": best}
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
    print("R24 v19 arm vs the recorded v19 run (production select_facts WITH the dedupe: no repeats exist in v19, so unchanged): %s" % dict(agree))
    if not (agree["checked"] == W.EXPECT_CHECKED and agree["best_score_match"] == W.EXPECT_CHECKED and agree["n_facts_match"] == W.EXPECT_CHECKED and agree["exact_checked"] == agree["exact_match"] == W.EXPECT_EXACT):
        print("STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN. Read nothing.")
        raise SystemExit(3)
    bad, k1_of = [], {}
    for i in ctrl_ids:
        r19, r20 = retrieve("v19", i), None
        k1 = A19["keys"][r19["order"][0]]
        k1_of[i] = k1
        sc20 = np.dot(A20["nf"], QE[i])
        o20 = [int(j) for j in np.argsort(sc20)[::-1]]
        rank20 = {j: n + 1 for n, j in enumerate(o20)}
        best20 = min((rank20[j] for j in W.resolve_rows(k1, A20["keys"])), default=None)
        c = ref["controls"][i]
        if k1 != c["v19_rank1_key"] or best20 != c["v20_rank_of_that_key"] or A20["keys"][o20[0]] != c["v20_rank1_key"]:
            bad.append(i)
    print("R24 v20 arm vs the founder's uploaded run: %d of %d controls reproduce" % (len(ctrl_ids) - len(bad), len(ctrl_ids)))
    if bad:
        print("STOP: THE v20 ARM DOES NOT REPRODUCE THE FOUNDER'S RUN on %s. Read nothing." % bad[:10])
        raise SystemExit(3)
    enc_cache = {}

    def encode(q):
        if q not in enc_cache:
            enc_cache[q] = model.encode([q])[0]
        return enc_cache[q]
    guards = {lab: V.run_guards(arms[lab]["nf"], arms[lab]["texts"], encode, critical) for lab in ("v20", "v20_v19vec", "v20_v19vec_r")}
    gf = {lab: sorted(k for k, v in gg.items() if not v) for lab, gg in guards.items()}
    print("\nR15 GUARDS (111 = %d critical + contrast + disambiguation): failing on LANDED v20 %s | on v20_v19vec %s | on v20_v19vec_r %s" % (len(critical), gf["v20"], gf["v20_v19vec"], gf["v20_v19vec_r"]))
    if gf["v20"] or gf["v20_v19vec"] or len(guards["v20"]) != 111:
        print("STOP: the guard harness must pass 111/111 on the LANDED vectors and reproduce the founder's 111/111 on v20_v19vec. Read nothing.")
        raise SystemExit(3)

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
    # R24 for the v20_v19vec arm: the founder's uploaded result of the previous run
    bp_prev = V.bar_b_double_prime(sel19, {i: c["selected"] for i, c in res["v20_v19vec"]["ctr"].items()}, k1_of)
    if bp_prev["lost_ids"] != EN["recorded_v20_v19vec_result"]["b_double_prime_lost_ids"]:
        print("STOP: THE v20_v19vec ARM DOES NOT REPRODUCE THE FOUNDER'S RESULT (b'' failing ids %s, recorded %s). Read nothing." % (bp_prev["lost_ids"], EN["recorded_v20_v19vec_result"]["b_double_prime_lost_ids"]))
        raise SystemExit(3)
    print("R24 v20_v19vec reproduces the founder's uploaded result: b'' failing ids %s" % bp_prev["lost_ids"])
    # probes on the new arm
    probe_res, probe_bad = [], []
    for k in new_keys:
        for q in probes[k]:
            sc = np.dot(AR["nf"], V._unit(model.encode(["query: " + q])[0]))
            order = [int(j) for j in np.argsort(sc)[::-1]]
            rank = distinct_rank(order, AR["texts"], AR["keys"].index(k))
            probe_res.append((k, rank))
            if rank is None or rank > 3:
                probe_bad.append((k, rank))
    print("V20 NEW-ROW PROBES on v20_v19vec_r: %d of %d at rank <= 3 (distinct served text); failing %s" % (len(probe_res) - len(probe_bad), len(probe_res), probe_bad))
    out = {"arms": {}, "guards": guards, "probes": {"n": len(probe_res), "failing": probe_bad}}
    print("\n=========== RESULTS (bar b'' frozen; adjudicated items and intended removals listed separately; strict rank-1 = the old bar b, information) ===========")
    for label in ARMS:
        R = res[label]
        bp = V.bar_b_double_prime(sel19, {i: c["selected"] for i, c in R["ctr"].items()}, k1_of)
        adj = sorted(i for i in bp["lost_ids"] if i in adjudicated)
        real = sorted(i for i in bp["lost_ids"] if i not in adjudicated)
        strict = sorted(i for i, c in R["ctr"].items() if not c["rank1"])
        asel = sum(R["targets"].values())
        print("\n--- ARM %s: (a) targets selected %d (v19 %d) -> %s | (b'') %d lost: adjudicated NOT losses %s, REAL %s | strict rank-1 loss: %d" % (label, asel, a19, "PASS" if asel >= a19 else "FAIL", bp["lost"], adj, real, len(strict)))
        print("    INTENDED REMOVALS (not counted): %s | not selected under v19 itself: %s" % (json.dumps(bp["intended_removals"]), bp["never_selected_under_v19"]))
        slots = {}
        for i in bp["lost_ids"]:
            c = R["ctr"][i]
            slots[i] = {"lost_key": k1_of[i], "took_slot_rank1_key": c["rank1_key"], "class": ("SELF" if c["rank1_key"] == k1_of[i] else V.classify_key(c["rank1_key"], set(new_keys))), "shown": {k: V.classify_key(k, set(new_keys)) for k in c["shown_keys"]},
                              "adjudicated": i in adjudicated}
            print("      %-9s lost %-48s taken by %-48s %s%s" % (i, k1_of[i], c["rank1_key"], slots[i]["class"], "  [ADJUDICATED: not a loss]" if i in adjudicated else ""))
        out["arms"][label] = {"a_targets_selected": asel, "b_double_prime": bp, "b_adjudicated": adj, "b_real": real, "strict_rank1_loss": len(strict), "slot_takers": slots}
        if label == "v20_v19vec_r":
            print("    ENTRY CHECK: eval_317 selected=%s, eval_342 selected=%s" % (R["ctr"]["eval_317"]["selected"], R["ctr"]["eval_342"]["selected"]))
            v = arm_verdict(asel >= a19, len(real), not gf["v20_v19vec_r"], not probe_bad)
            print("    VERDICT v20_v19vec_r: " + v)
            out["verdict"] = v
    blob = json.dumps(out, ensure_ascii=False, indent=1)
    open(("/kaggle/working/" if os.path.isdir("/kaggle/working") else "") + "w3b_v19vec_r.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        commit = HfApi(token=tok).create_commit(W.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W3b v20_v19vec_r arm (keys, ranks only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(commit.oid)[:10]))
    else:
        print("no Kaggle secret: written locally only, NOTHING uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
