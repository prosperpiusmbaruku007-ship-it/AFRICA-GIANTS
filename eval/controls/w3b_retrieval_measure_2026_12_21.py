# -*- coding: utf-8 -*-
"""W3b RETRIEVAL MEASUREMENT on the replay: the landed 381-row v20 index against the 373-row v19 index. CPU only, NO generation, NO sealed content. Runs in ONE Kaggle cell
(kaggle/RUN_W3B_MEASURE_2026_12_21.md). Committed BEFORE any result exists (R18); the bars below were fixed BEFORE the run and are not editable by what it prints.

METHOD = eval/controls/stage2_diagnosis_2026_12_19/replay_retrieval_v19.py, unchanged where it matters: e5 'query: ' prefix, L2-normalised cosine, the top 4 rows reach the selector, and the selector is the PRODUCTION
chike.core_v2.phrase.select_facts with phrase.DEFAULT_MIN_SCORE (floor 0.80, SECOND_FACT_MARGIN 0.03, MAX_FACTS 3), IMPORTED and never copied. Two arms, same questions, same code:
  ARM v19 = the index as committed at 8a6f345 (373 rows; text sha256 d67c47fb, embeddings cf4c5765), fact keys from the builder AT THAT COMMIT (`git archive` of the commit, run in a separate process), which must reproduce the file text row for row.
  ARM v20 = the index in this checkout (381 rows; text 66cd74b5, embeddings b4cd4611), keys from this tree's build_fact_texts(), which must reproduce the file text row for row.
Both arms REFUSE (nothing is measured) if a pin, a row count or the builder reproduction fails.

R24 PRECONDITION (the baseline arm must reproduce the recorded run before anything is varied): the v19 arm is replayed over the 139 replay rows and must agree with the recorded v19 run on the 96 rows that kept a phrase
diagnostic, exactly as the replay's own hard stop requires (best_score to 0.002 on 96/96; n_facts exact on the 52 that stored it; the implied check on the other 44). If it does not, the run STOPS (exit 3): the v19 arm is not the system that ran.

POPULATIONS, fixed in git before any run:
  TARGETS  = the 15 judge400 upper-bracket rows that stage 2 v19 classified `wrong_fact_retrieved` (w3b_target_rows_2026_12_21.json). Expected fact key(s) per row were fixed from stored artifacts (hand mapping when the row has one,
             otherwise the best word-overlap row of the v19 index against the gold, the proxy of s19_judge.py): see that file. A row is SELECTED in an arm when at least one expected key is among the facts select_facts shows the writer.
             A removed key counts through its successor rows (REMOVED_SUCCESSORS); a removed key with no successor can never be selected.
  CONTROLS = the live-right rows that v19 also got right: gate_production_0e11c3d.json `pass` true, not in the 86 live-right/v19-wrong rows and not in the v19 wrong or queued rows (243 rows, asserted). Their expected fact is not
             known, so a control's "rank-1 fact" is the fact key at rank 1 for that question under the v19 arm. It is LOST when, under the v20 arm, that key is no longer at rank 1 (a removed key is lost unless a successor holds rank 1).
             This is deliberately STRICT: a rank-1 fact that the v19 arm served for the wrong reason also counts, and a new row that legitimately outranks an old one counts as a loss. The strictness is the bar's, not a defect to adjust afterwards.

THE THREE BARS (verbatim from the founder's instruction of 2026-12-21; the decision rule is `evaluate_bars`, tested):
  (a) of the 15 wrong-fact-retrieved TARGET rows, at least as many get an expected fact SELECTED under v20 as under v19;
  (b) 0 CONTROL rows lose their rank-1 fact;
  (c) the R15 guards already PASS: eval/results/regen_landing_verification_v20_2026_12_21.json verdict VERIFIED (text identical to the builder, 48 payload gates, no unexplained moved embedding) and the Kaggle regen's own verification
      passed on 8142bfa (every critical query PASS including the three VAT/EFD threshold displacement guards, contrast, eval_380 disambiguation, rank gate, correction_sync CLEAN). The second half is the founder-relayed Kaggle log,
      recorded in docs/decisions/2026-12-21_r15_v20_landing.md; this script can check only the first half, and says so.
A bar is PASS or FAIL. There is no partial credit and no re-reading of a failed bar as a pass.

NEVER PRINTS ROW TEXT. Per row it prints ids, fact KEYS, ranks and scores only. Uploads ONE JSON to the private diagnostics repo only when the Kaggle secret AFRICA_GIANTS exists (no environment-token fallback).
"""
import collections, hashlib, json, os, re, subprocess, sys

REPO_DIR = os.getcwd()
V19_COMMIT = "8a6f345"
V19_PINS = ("d67c47fb", "cf4c5765", 373)
V20_PINS = ("66cd74b5", "b4cd4611", 381)
EMBED_MODEL = "intfloat/multilingual-e5-base"
TOPK_WRITER = 4
EXPECT_TARGETS, EXPECT_CONTROLS = 15, 243
EXPECT_CHECKED, EXPECT_EXACT = 96, 52
D = "eval/controls/stage2_diagnosis_2026_12_19/"
TARGET_FILE = D + "w3b_target_rows_2026_12_21.json"
RUN = "eval/results/runs/qwen17_v19_vllm_awq_20261219T064144Z/"
LIVE_GATE = "eval/results/gate_production_0e11c3d.json"
LANDING_VERIFICATION = "eval/results/regen_landing_verification_v20_2026_12_21.json"
# 2026-12-21 (v20.1 landing): the instrument measured the 381-row index that was the checkout's `kaggle/` index; the checkout now holds the 383-row v20.1 index, so main() REFUSES (by design). The paths are constants so a test
# can point it at the landed 381-row index (git efc157e) and keep exercising its stop rules.
V20_TEXT_PATH, V20_EMB_PATH = "kaggle/rag_facts_text.json", "kaggle/rag_embeddings.npy"
HUB_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HUB_PATH = "w3b/retrieval_measure_2026_12_21.json"
# THE 13 KEYS THE v20 PACKAGE REMOVED (scripts/v20_index_rows.json "removed"), each decided from the package's OWN recorded removal reason, never from a measurement (founder, 2026-12-21, before any result exists).
# MOVED to a named approved row -> successors listed (the removed key counts through them). DROPPED (wrong, unsourced/parked, noise or duplicate-by-hedge) -> NONE: a target or control that depended on it stays LOST.
# (key, successors, reason, source file:line)
REMOVED_MAP = [
    ("vat_registration_threshold", ["vat_registration_threshold_annual", "vat_registration_threshold_six_months"],
     "MOVED: index-only removal, near-duplicate of its two split rows, which carry the citation (founder, 2026-12-21)", "git 8142bfa; docs/regen_pending.md:3"),
    ("gn487a_transitional_provision", ["gn487a_licensing_authority_no_issue_renew"],
     "MOVED: the approved statement REPLACES served row 57", "docs/regen_pending.md:133"),
    ("paye_all_bands_sequence", ["paye_bands_monthly_2025_26"],
     "MOVED: duplicate of paye_bands_monthly_2025_26 (the marginal bands with base amounts)", "docs/regen_pending.md:150; docs/answer_statements/v20_batch_04_approved_rewrites.json:2"),
    ("gn487a_salon_exception", ["gn487a_prohibited_activity_4"],
     "MOVED: removed as a duplicate of gn487a_prohibited_activity_4", "docs/answer_statements/v20_batch_06_approved_rewrites.json:2"),
    ("council_service_levy_non_corporate_conflict", ["council_service_levy_who_pays_threshold", "council_service_levy_non_corporate_schedule_conflict_current"],
     "MOVED: the two approved statements are already served and carry the content (the TZS 4,000,000 limb the old row omitted)", "docs/answer_statements/v20_batch_07_approved_rewrites.json:2"),
    ("brela_partnership_registration", [],
     "DROPPED: unsourced 'Limited Partnership' claim; ORS is the former name", "docs/regen_pending.md:123"),
    ("_unresolved_items", [], "DROPPED: not a compliance fact (non-fact note)", "docs/regen_pending.md:137"),
    ("brave_search_blocked_tanzania", [], "DROPPED: not a compliance fact (non-fact note)", "docs/regen_pending.md:137"),
    ("BRELA_fees_hedge", [], "DROPPED: an internal instruction that hedges the fee rows", "docs/regen_pending.md:144; docs/answer_statements/v20_nonfact_rows_2026_12_20.md:8"),
    ("course_fee", [], "DROPPED: a verification remark about a figure nobody asked, OSHA-dependent (parked)", "docs/regen_pending.md:144; docs/answer_statements/v20_nonfact_rows_2026_12_20.md:9"),
    ("minimum_contribution_months_health_insurance", [], "DROPPED: 'NOT SETTLEABLE' hedge, no claim made", "docs/regen_pending.md:144; docs/answer_statements/v20_nonfact_rows_2026_12_20.md:12"),
    ("beneficial_owner_information_penalty_maximum", [], "DROPPED: C12, TZS 10,000,000 NOT SOURCED, parked as unsourced", "docs/answer_statements/v20_batch_06_w3b_rows.json:132"),
    ("trademark_renewal_period", [], "DROPPED: C13, Trade and Service Marks Act not cached, parked as unconfirmed (the renewal FEE stays in trademark_fees, the period does not)", "docs/answer_statements/v20_batch_06_w3b_rows.json:133"),
]
REMOVED_SUCCESSORS = {k: list(s) for k, s, _, _ in REMOVED_MAP if s}


def print_removed_map():
    print("REMOVED-KEY MAP (13 keys, from the package's recorded reasons; NONE = dropped, anything depending on it stays LOST):")
    for k, s, why, src in REMOVED_MAP:
        print("  %-48s -> %s\n      %s  [%s]" % (k, ", ".join(s) if s else "NONE", why, src))


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def words(s):
    return set(re.findall(r"[\w']{3,}", (s or "").lower()))


def resolve_rows(key, keys):
    """Row indices serving `key` in an arm, following REMOVED_SUCCESSORS when the key itself is not in the arm."""
    rows = [i for i, k in enumerate(keys) if k == key]
    if rows:
        return rows
    return [i for s in REMOVED_SUCCESSORS.get(key, []) for i, k in enumerate(keys) if k == s]


def evaluate_bars(targets, controls, landing_verified):
    """THE DECISION RULE, pure and tested (tests/test_w3b_measure.py). `targets`: id -> {"v19_selected": bool, "v20_selected": bool}; `controls`: id -> {"lost": bool};
    `landing_verified`: bool. Returns (bars, verdict). A population of the wrong size is a STOP, decided by the caller before this is reached."""
    a19 = sum(1 for t in targets.values() if t["v19_selected"])
    a20 = sum(1 for t in targets.values() if t["v20_selected"])
    lost = sorted(i for i, c in controls.items() if c["lost"])
    bars = {"a_targets_selected_at_least_as_many_as_v19": {"v19": a19, "v20": a20, "pass": a20 >= a19},
            "b_zero_controls_lose_rank1": {"controls": len(controls), "lost": len(lost), "lost_ids": lost, "pass": len(lost) == 0},
            "c_r15_guards_already_pass": {"landing_verification_verified": bool(landing_verified), "kaggle_regen_log": "founder-relayed, recorded in the decision note; not re-checked here", "pass": bool(landing_verified)}}
    ok = all(b["pass"] for b in bars.values())
    return bars, ("ALL THREE BARS PASS" if ok else "AT LEAST ONE BAR FAILS: " + ", ".join(k for k, b in bars.items() if not b["pass"]))


def load_arm(label, texts, emb, keys, pins):
    ts_pref, es_pref, n = pins
    assert len(texts) == n and emb.shape == (n, 768) and len(keys) == n, "%s: shape/count %d %s %d, expected %d" % (label, len(texts), emb.shape, len(keys), n)
    import numpy as np
    return {"label": label, "texts": texts, "keys": keys, "nf": emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)}


def v19_keys_from_archive():
    """The fact keys of the 373-row index: the builder AT the v19 landing commit, extracted with `git archive` (scripts/ and docs/answer_statements/, which the builder reads) into a temp directory and run in a SEPARATE process
    (never a module swap: half-swapped imports are how an arm agrees with the wrong thing). No worktree, so no repository state changes."""
    import io, tarfile, tempfile
    blob = subprocess.run(["git", "archive", V19_COMMIT, "scripts", "docs/answer_statements"], cwd=REPO_DIR, check=True, capture_output=True).stdout
    d = tempfile.mkdtemp(prefix="w3b_v19_")
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(d)
    code = "import sys, json; sys.path.insert(0, 'scripts'); import precompute_rag_embeddings as p; t, k, _ = p.build_fact_texts(); print(json.dumps({'texts': t, 'keys': k}))"
    out = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], cwd=d, check=True, capture_output=True, text=True, encoding="utf-8").stdout
    return json.loads(out.strip().splitlines()[-1])


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print_removed_map()
    sys.path.insert(0, REPO_DIR)
    import numpy as np
    # ---- 1. the pins, before any model loads
    tp, ep = V20_TEXT_PATH, V20_EMB_PATH
    ts, es = sha256_file(tp), sha256_file(ep)
    print("v20 index in this checkout: text sha256 %s... embeddings sha256 %s..." % (ts[:8], es[:8]))
    if not ts.startswith(V20_PINS[0]) or not es.startswith(V20_PINS[1]):
        raise SystemExit("REFUSED: the index in this checkout is not the pinned R15 v20 index (%s / %s); nothing was run" % (V20_PINS[0], V20_PINS[1]))
    texts20 = json.load(open(tp, encoding="utf-8"))
    emb20 = np.load(ep)
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _ = build_fact_texts()
    if list(bt) != list(texts20):
        raise SystemExit("REFUSED: build_fact_texts() does not reproduce the v20 index text row for row")
    v19 = json.loads(subprocess.run(["git", "show", V19_COMMIT + ":kaggle/rag_facts_text.json"], cwd=REPO_DIR, check=True, capture_output=True).stdout.decode("utf-8"))
    emb_blob = subprocess.run(["git", "show", V19_COMMIT + ":kaggle/rag_embeddings.npy"], cwd=REPO_DIR, check=True, capture_output=True).stdout
    txt_blob = subprocess.run(["git", "show", V19_COMMIT + ":kaggle/rag_facts_text.json"], cwd=REPO_DIR, check=True, capture_output=True).stdout
    if not hashlib.sha256(txt_blob).hexdigest().startswith(V19_PINS[0]) or not hashlib.sha256(emb_blob).hexdigest().startswith(V19_PINS[1]):
        raise SystemExit("REFUSED: the index at %s is not the pinned R15 v19 index (%s / %s)" % (V19_COMMIT, V19_PINS[0], V19_PINS[1]))
    import io
    emb19 = np.load(io.BytesIO(emb_blob))
    old = v19_keys_from_archive()
    if list(old["texts"]) != list(v19):
        raise SystemExit("REFUSED: the builder at %s does not reproduce the v19 index text row for row; fact keys cannot be attached" % V19_COMMIT)
    A19 = load_arm("v19", v19, emb19, list(old["keys"]), V19_PINS)
    A20 = load_arm("v20", texts20, emb20, list(bk), V20_PINS)
    print("arms: v19 %d rows, v20 %d rows; removed keys with successors: %s" % (len(A19["texts"]), len(A20["texts"]), sorted(REMOVED_SUCCESSORS)))
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (0.80, 0.03, 3), "selector constants differ from the replay's"
    # ---- 2. the populations
    J = json.load(open(D + "s19_judge_out.json", encoding="utf-8"))["v19"]["row_ids"]
    wrong, queue, lr86 = J["wrong"], J["queue"], set(J["live_right_model_wrong"])
    live = {r["id"]: r for r in json.load(open(LIVE_GATE, encoding="utf-8"))["rows"]}
    tgt = json.load(open(TARGET_FILE, encoding="utf-8"))["rows"]
    live_right_v19_right = sorted(i for i, r in live.items() if r["pass"] and i not in lr86 and i not in wrong and i not in queue)
    if len(tgt) != EXPECT_TARGETS or len(live_right_v19_right) != EXPECT_CONTROLS:
        raise SystemExit("STOP: population drift: %d targets (expected %d), %d controls (expected %d); nothing was evaluated" % (len(tgt), EXPECT_TARGETS, len(live_right_v19_right), EXPECT_CONTROLS))
    replay_ids = sorted(set(wrong) | set(queue) | lr86)
    rec_rows = json.load(open(RUN + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    # ---- 3. retrieval
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBED_MODEL)
    cache = {}

    def retrieve(arm, qid):
        k = (arm["label"], qid)
        if k not in cache:
            q = live[qid]["question_sw"]
            qe = model.encode(["query: " + q])[0]
            sc = np.dot(arm["nf"], qe / (np.linalg.norm(qe) + 1e-10))
            order = [int(j) for j in np.argsort(sc)[::-1]]
            scored4 = [(j, float(sc[j])) for j in order[:TOPK_WRITER]]
            shown_txt, best = PH.select_facts([(arm["texts"][j], s) for j, s in scored4], PH.DEFAULT_MIN_SCORE)
            shown_rows = [j for j, _s in scored4 if arm["texts"][j] in shown_txt][:PH.MAX_FACTS]
            cache[k] = {"order": order, "score": {j: float(sc[j]) for j in order[:10]}, "shown_rows": shown_rows, "shown_txt": shown_txt, "best": best}
        return cache[k]

    # ---- 4. R24: the v19 arm must reproduce the recorded run
    agree = collections.Counter()
    for n, i in enumerate(replay_ids):
        rp = ((rec_rows.get(i) or {}).get("v2") or {}).get("phrase")
        if not (rp and "best_score" in rp):
            continue
        r = retrieve(A19, i)
        agree["checked"] += 1
        agree["best_score_match"] += abs(float(rp["best_score"]) - r["best"]) <= 0.002
        if "n_facts" in rp:
            ok = rp["n_facts"] == len(r["shown_txt"]); agree["exact_checked"] += 1; agree["exact_match"] += ok
        else:
            ok = bool(r["shown_txt"]) and ("covers" in rp) and bool(LOC.coverage(live[i]["question_sw"], r["shown_txt"])[0])
        agree["n_facts_match"] += ok
    print("R24: v19 arm vs the recorded v19 run (rows that kept a phrase diagnostic): %s" % dict(agree))
    if not (agree["checked"] == EXPECT_CHECKED and agree["best_score_match"] == EXPECT_CHECKED and agree["n_facts_match"] == EXPECT_CHECKED and agree["exact_checked"] == agree["exact_match"] == EXPECT_EXACT):
        print("=" * 100)
        print("STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN. Nothing below is the system that ran. Report these numbers and do not read any bar: %s" % dict(agree))
        print("=" * 100)
        raise SystemExit(3)
    # ---- 5. targets
    trows, tpayload = {}, {}
    print("\nTARGETS (the %d wrong-fact-retrieved rows): expected key(s), then per arm: SELECTED?, best rank of an expected key, keys shown" % len(tgt))
    for i in sorted(tgt):
        exp = tgt[i]["expected_keys"]
        rec = {}
        for arm in (A19, A20):
            r = retrieve(arm, i)
            rows_of = [j for k in exp for j in resolve_rows(k, arm["keys"])]
            rank_of = {j: n + 1 for n, j in enumerate(r["order"])}
            rec[arm["label"]] = {"selected": any(j in r["shown_rows"] for j in rows_of), "best_expected_rank": (min(rank_of[j] for j in rows_of) if rows_of else None),
                                 "shown_keys": [arm["keys"][j] for j in r["shown_rows"]], "top3": [{"key": arm["keys"][j], "score": round(r["score"][j], 4)} for j in r["order"][:3]]}
        trows[i] = {"v19_selected": rec["v19"]["selected"], "v20_selected": rec["v20"]["selected"]}
        tpayload[i] = {"expected_keys": exp, "source": tgt[i]["source"], **{k: v for k, v in rec.items()}}
        print("  %-9s exp=%s | v19: %s rank %s %s | v20: %s rank %s %s" % (i, exp, "SEL" if rec["v19"]["selected"] else "---", rec["v19"]["best_expected_rank"], rec["v19"]["shown_keys"],
                                                                      "SEL" if rec["v20"]["selected"] else "---", rec["v20"]["best_expected_rank"], rec["v20"]["shown_keys"]))
    # ---- 6. controls
    crows, cpayload = {}, {}
    print("\nCONTROLS (%d live-right, v19-right rows): the rank-1 key under v19 and where it is under v20" % len(live_right_v19_right))
    for i in live_right_v19_right:
        r19, r20 = retrieve(A19, i), retrieve(A20, i)
        k1 = A19["keys"][r19["order"][0]]
        rows20 = resolve_rows(k1, A20["keys"])
        rank20 = {j: n + 1 for n, j in enumerate(r20["order"])}
        best20 = min((rank20[j] for j in rows20), default=None)
        lost = best20 != 1
        crows[i] = {"lost": lost}
        cpayload[i] = {"v19_rank1_key": k1, "v19_rank1_score": round(r19["score"][r19["order"][0]], 4), "v20_rank_of_that_key": best20, "v20_rank1_key": A20["keys"][r20["order"][0]], "lost": lost}
        if lost:
            print("  LOST %-9s v19 rank-1 %s | under v20 it is at rank %s; v20 rank-1 is %s (%.4f)" % (i, k1, best20, A20["keys"][r20["order"][0]], r20["score"][r20["order"][0]]))
    print("  controls whose rank-1 key is unchanged at rank 1: %d of %d" % (sum(1 for c in cpayload.values() if not c["lost"]), len(cpayload)))
    # ---- 7. the bars
    landing = json.load(open(LANDING_VERIFICATION, encoding="utf-8")) if os.path.exists(LANDING_VERIFICATION) else {}
    bars, verdict = evaluate_bars(trows, crows, str(landing.get("verdict", "")) == "VERIFIED")
    print("\nBARS (fixed before the run):")
    for k, b in bars.items():
        print("  %s  %s  %s" % ("PASS" if b["pass"] else "FAIL", k, {x: y for x, y in b.items() if x != "pass"}))
    print("VERDICT: %s" % verdict)
    payload = {"what": "W3b retrieval measurement, v20 (381) vs v19 (373), retrieval only, no generation, no row text", "head": os.popen("git rev-parse HEAD").read().strip(), "v19_commit": V19_COMMIT,
               "pins": {"v19": V19_PINS, "v20": V20_PINS}, "agreement_with_recorded_v19_run": dict(agree), "bars": bars, "verdict": verdict, "targets": tpayload, "controls": cpayload}
    blob = json.dumps(payload, ensure_ascii=False, indent=1)
    out = "/kaggle/working/w3b_retrieval_measure.json" if os.path.isdir("/kaggle/working") else "w3b_retrieval_measure.json"
    open(out, "w", encoding="utf-8").write(blob)
    print("wrote %s (%d bytes)" % (out, len(blob.encode("utf-8"))))
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    print("[auth] token %s" % ("present" if tok else "MISSING"))
    if tok:
        from huggingface_hub import HfApi, CommitOperationAdd
        api = HfApi(token=tok)
        api.create_repo(HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
        info = api.create_commit(HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W3b retrieval measurement v20 vs v19 (keys, ranks, scores only)")
        print("uploaded %s in commit %s" % (HUB_PATH, str(info.oid)[:10]))
    else:
        print("no Kaggle secret here: the JSON is written locally only, NOTHING uploaded")
    return 0 if all(b["pass"] for b in bars.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
