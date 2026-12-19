# -*- coding: utf-8 -*-
"""W2 of docs/decisions/2026-12-20_round_v20_plan.md: the SELECTOR EXPERIMENT. CPU only (Kaggle: the e5 model does not fit local commit headroom), retrieval only, no generation, no sealed content, writes ids/counts only.
Everything below the line "PRE-REGISTRATION" was fixed and committed BEFORE the first run; the bar is not changed by any result.

PRE-REGISTRATION
Baseline = the production selector as replayed: e5 'query: ' cosine against the pinned 373-row index, top 4 -> chike.core_v2.phrase.select_facts (floor 0.80, SECOND_FACT_MARGIN 0.03, MAX_FACTS 3). The baseline cell MUST reproduce the recorded v19 run first (hard stop, exit 3, nothing written, nothing uploaded): for EVERY gate400 row whose recorded run kept a phrase
diagnostic, the replayed best score matches to 0.002; where the recorded n_facts exists (the writer's answer was accepted) the replayed count is EXACTLY equal; where it does not exist the recorded `why` says how far production got, and the replay must be consistent with that route exactly (`implied_check`: writer reached = phrase_error / bad_shape / model_says_not_covered / checker_rejected -> >= 1 shown fact AND chike.locality.coverage passes; below_floor -> none shown; uncovered -> shown and coverage fails; anything else fails closed) (the founder-accepted implied check, refined 2026-12-20).
POPULATIONS (R22): WRONG-FACT rows = the live-right/v19-wrong rows of expected_fact_map.json (hand-mapped, ids from s19_judge_out.json) whose expected key(s) exist in the index and none is shown at baseline (must be 15, else stop). CONTROL rows = gate400 rows the v19 judge called `correct`, not in the 27 queued, that reached the selector (recorded phrase diagnostic with best_score).
SETTINGS (every one evaluated once; nothing is chosen on the way; the baseline cell is also in the table):
  A. MAX_FACTS in {3,4,5} x SECOND_FACT_MARGIN in {0.03,0.05,0.08} x floor in {0.80,0.78,0.76}; candidates = the top MAX_FACTS+1 by cosine; production code (phrase.select_facts) with its constants set per cell.
  B. HYBRID: pool = e5 top-10 UNION BM25 top-10 (BM25 k1 1.5, b 0.75 over the 373 index texts, fixed Swahili stop-words below); fused score = (1-w)*1/(60+rank_e5) + w*1/(60+rank_bm25) (a missing rank contributes 0); order by fused score (ties: cosine); candidates = first 4 of that order;
     then the baseline rule with floor and margin on the COSINE of the candidates (best = max cosine among the candidates). w in {0.3, 0.5, 0.7}. w = 0 reproduces the baseline exactly (asserted).
  C. TOPIC BOOSTER (never a hard filter): adjusted = cosine + bonus for index rows whose fact key maps (fixed key-prefix table below) to the topic the stored run recorded (card.frame.topic; only 220 of 400 rows have one, so a row without a stored topic gets no bonus); order by adjusted, candidates = top 4, floor on the RAW cosine, margin on the ADJUSTED score.
     bonus in {0.02, 0.04}. bonus = 0 reproduces the baseline exactly (asserted).
  D. B and C together (ranks from the adjusted score) at the single B weight and the single C bonus that each PASS the bar on their own (the smallest if several); not run if either has none.
PER SETTING: (i) WRONG-FACT rows with an expected key shown; (ii) CONTROL rows that LOSE the baseline's first shown fact, rows with >= 1 EXTRA shown fact (a fact not in the baseline shown set), and the mean number of extra facts over all control rows; (iii) the shown-count histogram over the 86 mapped rows;
(iv) R15 GUARDS: every committed critical query (parsed from kaggle/regenerate_rag_e5.py) whose anchor is in the baseline top-3 must still have it in the variant's top-3 (a guard failing at baseline is not a regression); A cells do not change the ranking, so their guards equal the baseline's by construction (still computed).
PASS BAR (all of): (a) >= 8 of the 15 WRONG-FACT rows get an expected fact shown; (b) 0 control rows lose the baseline's first shown fact; (c) <= 10% of control rows gain an extra fact AND the mean extra is <= 0.30; (d) no guard regresses; (e) the baseline reproduces (global, above).
WINNER: among passing settings the one with the FEWEST changed parameters (A counts 1-3, B 1, C 1, D 2); if the minimum is not unique, or none passes, the baseline stays.
LIMITS (printed with the result): the 15 rows are burned for this label, so a passing setting is a fit; it is confirmed on the new sealed v20 set before any enabling. CPU retrieval is necessary, not sufficient: the writer effect of showing different facts is measured only in a later batched GPU window, and a change in the number of shown facts needs the same distribution in the training rows (prompt freeze).
Only 220 of 400 rows carry a stored topic and the key->topic table covers only the mapped prefixes, so C is a weak test of the topic idea; the pattern check's 5 wcf->osha frame errors are the reason it is a booster and not a filter."""
import collections, hashlib, json, math, os, re, sys

REPO_DIR = os.getcwd()
INDEX_PIN, EMB_PIN = "d67c47fb", "cf4c5765"
EMBED_MODEL = "intfloat/multilingual-e5-base"
HUB_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HUB_PATH = "stage2_v19/selector_grid_2026_12_20.json"
D = "eval/controls/stage2_diagnosis_2026_12_19/"
RUN = "eval/results/runs/qwen17_v19_vllm_awq_20261219T064144Z/"
LIVE_GATE = "eval/results/gate_production_0e11c3d.json"
BASE = (3, 0.03, 0.80)
BAR = {"wrong_fact_min": 8, "lose_first_max": 0, "extra_rows_share_max": 0.10, "mean_extra_max": 0.30, "guard_regress_max": 0}
STOP_WORDS = frozenset("na ya wa kwa ni la za cha vya katika hii huo ile hizo hiyo yake wake wao yao kuwa au pia ila lakini kama huu hizi zile ndani sana tu je ndio bila hadi kila".split())
KEY_TOPIC = [("gn487a", "non_citizen_rules"), ("nssf", "nssf"), ("paye", "paye"), ("p9", "paye"), ("p45", "paye"), ("sdl", "sdl"), ("wcf", "wcf"), ("osha", "osha"), ("efd", "efd"), ("vat", "vat"),
             ("gn605a", "minimum_wage"), ("minimum_wage", "minimum_wage"), ("brela", "company_registration"), ("company", "company_registration"), ("business_name", "company_registration")]


def topic_of_key(key):
    k = (key or "").lower()
    for pre, topic in KEY_TOPIC:
        if k.startswith(pre) or ("_" + pre) in k:
            return topic
    return None


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def toks(s):
    return [w for w in re.findall(r"[\w']{3,}", (s or "").lower()) if w not in STOP_WORDS]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [collections.Counter(toks(d)) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / len(self.len)
        df = collections.Counter(w for t in self.tf for w in t)
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def scores(self, q):
        qs = set(toks(q))
        out = []
        for t, ln in zip(self.tf, self.len):
            s = 0.0
            for w in qs:
                f = t.get(w, 0)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / self.avg))
            out.append(s)
        return out


def top_by(values, n):
    return sorted(range(len(values)), key=lambda j: (-values[j], j))[:n]


# phrase.run's own `why` values, in the order the production code reaches them (chike/core_v2/phrase.py run()): select_facts -> "below_floor" (no facts, no model call) -> locality.coverage -> "uncovered:..." (no model call) -> the MODEL CALL ->
# "phrase_error:<Exc>" (the call or its JSON parse failed: no `covers` exists yet), "bad_shape", "model_says_not_covered", "checker_rejected", "phrased". `n_facts` is written only by "phrased".
WRITER_REACHED_WHY = ("model_says_not_covered", "checker_rejected", "bad_shape")


def implied_check(rp, shown_texts, question, coverage_fn):
    """The founder-accepted IMPLIED check (no recorded n_facts), modelled on the production route exactly (2026-12-20: the first version required a stored `covers`, which a `phrase_error` row cannot have, because the JSON parse failed before any `covers` existed).
    -> True when the replayed shown facts are consistent with the recorded outcome `why`: a writer-reached outcome needs >= 1 shown fact AND locality.coverage passing on them; "below_floor" needs NO shown fact; "uncovered:*" needs >= 1 shown fact AND coverage failing. Any other `why` fails closed."""
    why = str((rp or {}).get("why") or "")
    covered = lambda: bool(coverage_fn(question, list(shown_texts))[0])
    if why.startswith("phrase_error:") or why in WRITER_REACHED_WHY:
        return bool(shown_texts) and covered()
    if why == "below_floor":
        return not shown_texts
    if why.startswith("uncovered:"):
        return bool(shown_texts) and not covered()
    return False


def select_prod(cos, maxf, margin, floor, PH):
    """THE PRODUCTION SELECTOR with its constants set for this cell: candidates = top MAX_FACTS+1 by cosine. Returns row indices in shown order."""
    old = (PH.MAX_FACTS, PH.SECOND_FACT_MARGIN)
    PH.MAX_FACTS, PH.SECOND_FACT_MARGIN = maxf, margin
    try:
        cands = top_by(cos, maxf + 1)
        kept, best = PH.select_facts([(str(j), float(cos[j])) for j in cands], floor)
    finally:
        PH.MAX_FACTS, PH.SECOND_FACT_MARGIN = old
    return [int(x) for x in kept]


def select_custom(cands, cos, sc, floor, margin, maxf):
    """The baseline rule over an ORDERED candidate list: floor on the cosine, margin on `sc` against the best `sc` among the candidates, first MAX_FACTS."""
    if not cands:
        return []
    best = max(sc[j] for j in cands)
    return [j for i, j in enumerate(cands) if cos[j] >= floor and (i == 0 or sc[j] >= best - margin)][:maxf]


def fused_order(cos, adj, bm, w, pool_n=10):
    e5 = top_by(adj, pool_n)
    bmr = [j for j in top_by(bm, pool_n) if bm[j] > 0]
    re5, rbm = {j: r + 1 for r, j in enumerate(e5)}, {j: r + 1 for r, j in enumerate(bmr)}
    f = {j: (1 - w) / (60 + re5[j]) if j in re5 else 0.0 for j in set(e5) | set(bmr)}
    for j in rbm:
        f[j] += w / (60 + rbm[j])
    return sorted(f, key=lambda j: (-f[j], -cos[j], j))


def select_variant(cos, bm, topic_rows, bonus, w, floor=0.80, margin=0.03, maxf=3):
    adj = [c + (bonus if j in topic_rows else 0.0) for j, c in enumerate(cos)]
    if w == 0:
        cands = top_by(adj, maxf + 1)
    else:
        cands = fused_order(cos, adj, bm, w)[: maxf + 1]
    return select_custom(cands, cos, adj, floor, margin, maxf)


def main(strict=True):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, REPO_DIR)
    ts, es = sha256_file("kaggle/rag_facts_text.json"), sha256_file("kaggle/rag_embeddings.npy")
    print("index text sha256 %s... | embeddings sha256 %s..." % (ts[:8], es[:8]))
    if not ts.startswith(INDEX_PIN) or not es.startswith(EMB_PIN):
        raise SystemExit("REFUSED: the index in this checkout is not the pinned R15 v19 index; nothing was run")
    texts = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
    import numpy as np
    emb = np.load("kaggle/rag_embeddings.npy")
    assert emb.shape == (len(texts), 768) and len(texts) == 373
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _ = build_fact_texts()
    if list(bt) != list(texts):
        raise SystemExit("REFUSED: build_fact_texts() does not reproduce the pinned index text")
    keys = list(bk)
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    assert (PH.DEFAULT_MIN_SCORE, PH.SECOND_FACT_MARGIN, PH.MAX_FACTS) == (BASE[2], BASE[1], BASE[0]), "baseline constants differ from the repo"
    print("selector = chike.core_v2.phrase.select_facts (imported); baseline constants", BASE)
    nf = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    row_topic = [topic_of_key(k) for k in keys]
    bm25 = BM25(texts)
    # rows
    live = {r["id"]: r for r in json.load(open(LIVE_GATE, encoding="utf-8"))["rows"]}
    run = json.load(open(RUN + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    judge = json.load(open(RUN + "judge_gate400_vllm_awq.json", encoding="utf-8"))["per_id"]
    J = json.load(open(D + "s19_judge_out.json", encoding="utf-8"))["v19"]["row_ids"]
    amap = {k: v for k, v in json.load(open(D + "expected_fact_map.json", encoding="utf-8")).items() if not k.startswith("_")}
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBED_MODEL)
    ids = sorted(live)
    cos = {}
    for n, i in enumerate(ids):
        qe = model.encode(["query: " + live[i]["question_sw"]])[0]
        cos[i] = [float(x) for x in np.dot(nf, qe / (np.linalg.norm(qe) + 1e-10))]
    bmx = {i: bm25.scores(live[i]["question_sw"]) for i in ids}
    topic_rows = {}
    for i in ids:
        t = ((run[i].get("v2") or {}).get("card") or {}).get("frame", {}).get("topic") if i in run else None
        topic_rows[i] = {j for j, rt in enumerate(row_topic) if t and rt == t}
    n_topic = sum(1 for i in ids if topic_rows[i])
    print("rows %d; rows with a usable stored topic %d" % (len(ids), n_topic))
    # baseline per row (production code) + reproduction check (hard stop)
    base = {i: select_prod(cos[i], BASE[0], BASE[1], BASE[2], PH) for i in ids}
    chk = collections.Counter()
    for i in ids:
        rp = ((run[i].get("v2") or {}).get("phrase")) if i in run else None
        if not (rp and "best_score" in rp):
            continue
        chk["checked"] += 1
        chk["best_score_match"] += abs(float(rp["best_score"]) - max(cos[i][j] for j in top_by(cos[i], 4))) <= 0.002
        if "n_facts" in rp:
            chk["exact_checked"] += 1; chk["exact_match"] += rp["n_facts"] == len(base[i])
        else:
            chk["implied_checked"] += 1; chk["implied_match"] += implied_check(rp, [texts[j] for j in base[i]], live[i]["question_sw"], LOC.coverage)
    ok = chk["checked"] > 0 and chk["best_score_match"] == chk["checked"] and chk["exact_match"] == chk["exact_checked"] and chk["implied_match"] == chk["implied_checked"]
    print("baseline reproduction (all rows with a recorded phrase diagnostic): %s -> %s" % (dict(chk), "OK" if ok else "FAILED"))
    # the w=0 / bonus=0 cells must equal the baseline on every row (asserted)
    same = all(select_variant(cos[i], bmx[i], topic_rows[i], 0.0, 0.0) == base[i] for i in ids)
    print("variant machinery at w=0, bonus=0 equals the production baseline on all %d rows: %s" % (len(ids), same))
    if strict and not (ok and same):
        blob0 = json.dumps({"STOPPED": True, "reproduction": dict(chk), "machinery_equals_baseline": same}, indent=1)
        open("/kaggle/working/selector_grid_STOPPED.json" if os.path.isdir("/kaggle/working") else "selector_grid_STOPPED.json", "w", encoding="utf-8").write(blob0)
        print("=" * 100); print("STOP: THE BASELINE DOES NOT REPRODUCE THE RECORDED RUN (or the variant machinery differs from it). Nothing was evaluated or uploaded. Report this line and the counts above."); print("=" * 100)
        raise SystemExit(3)
    # populations
    wrong_fact = sorted(i for i in J["live_right_model_wrong"] if isinstance(amap.get(i), list) and any(k in keys for k in amap[i]) and not any(keys[j] in set(amap[i]) for j in base[i]))
    queue = set(J["queue"])
    control = sorted(i for i in ids if judge.get(i, {}).get("verdict") == "correct" and i not in queue and i in run and ((run[i].get("v2") or {}).get("phrase") or {}).get("best_score") is not None)
    mapped86 = sorted(i for i in J["live_right_model_wrong"] if isinstance(amap.get(i), list))
    print("WRONG-FACT rows %d (expected 15) | CONTROL rows %d | mapped rows %d" % (len(wrong_fact), len(control), len(mapped86)))
    if strict and len(wrong_fact) != 15:
        raise SystemExit("STOP: the wrong-fact population is %d, not the 15 of the replay; nothing was evaluated" % len(wrong_fact))
    # guards
    src = open("kaggle/regenerate_rag_e5.py", encoding="utf-8").read()
    committed = re.findall(r"\(\s*'([^']+)'\s*,\s*'(query: [^']+)'\s*,\s*\[([^\]]*)\]\s*\)", src)
    assert committed, "parsed zero committed critical queries"
    guards = []
    for name, query, anchors in committed:
        want = [a.strip().strip("'\"") for a in anchors.split("','")] if anchors else []
        want = [a.strip().strip("'\"") for a in want if a.strip()]
        if not want:
            continue
        qe = model.encode([query])[0]
        c = [float(x) for x in np.dot(nf, qe / (np.linalg.norm(qe) + 1e-10))]
        guards.append((name, want, c, bm25.scores(query.replace("query: ", ""))))
    print("committed critical queries parsed: %d" % len(guards))

    def hit(top3, want):
        return any(any(a.lower() in texts[j].lower() for a in want) for j in top3)
    base_guard = {g[0]: hit(top_by(g[2], 3), g[1]) for g in guards}

    def guard_regressions(w, bonus):
        if w == 0:
            return []                                    # the ranking is the cosine ranking (C needs a frame topic, which a guard query has none of)
        out = []
        for name, want, c, bmq in guards:
            if base_guard[name] and not hit(fused_order(c, c, bmq, w)[:3], want):
                out.append(name)
        return out

    def evaluate(label, params, fn, w, bonus, changed):
        shown = {i: fn(i) for i in ids}
        fixed = [i for i in wrong_fact if any(keys[j] in set(amap[i]) for j in shown[i])]
        lose = [i for i in control if base[i] and base[i][0] not in shown[i]]
        extra = {i: len(set(shown[i]) - set(base[i])) for i in control}
        rows_extra = sum(1 for v in extra.values() if v)
        mean_extra = sum(extra.values()) / len(control) if control else 0.0
        hist = collections.Counter(len(shown[i]) for i in mapped86)
        gr = guard_regressions(w, bonus)
        res = {"label": label, "params": params, "changed_params": changed, "wrong_fact_fixed": len(fixed), "wrong_fact_fixed_ids": fixed, "control_rows": len(control), "control_lose_first_fact": len(lose), "control_lose_first_fact_ids": lose,
               "control_rows_with_extra": rows_extra, "control_rows_with_extra_share": round(rows_extra / len(control), 4) if control else None, "control_mean_extra": round(mean_extra, 4), "shown_count_hist_mapped86": {str(k): v for k, v in sorted(hist.items())},
               "guard_regressions": gr}
        res["pass"] = bool(res["wrong_fact_fixed"] >= BAR["wrong_fact_min"] and len(lose) <= BAR["lose_first_max"] and res["control_rows_with_extra_share"] <= BAR["extra_rows_share_max"] and mean_extra <= BAR["mean_extra_max"] and len(gr) <= BAR["guard_regress_max"])
        return res
    results = []
    for maxf in (3, 4, 5):
        for margin in (0.03, 0.05, 0.08):
            for floor in (0.80, 0.78, 0.76):
                ch = (maxf != 3) + (margin != 0.03) + (floor != 0.80)
                results.append(evaluate("A max=%d margin=%.2f floor=%.2f" % (maxf, margin, floor), {"max_facts": maxf, "margin": margin, "floor": floor}, (lambda i, m=maxf, g=margin, f=floor: select_prod(cos[i], m, g, f, PH)), 0, 0.0, ch))
    for w in (0.3, 0.5, 0.7):
        results.append(evaluate("B hybrid w=%.1f" % w, {"lexical_weight": w}, (lambda i, w=w: select_variant(cos[i], bmx[i], set(), 0.0, w)), w, 0.0, 1))
    for b in (0.02, 0.04):
        results.append(evaluate("C topic bonus=%.2f" % b, {"bonus": b}, (lambda i, b=b: select_variant(cos[i], bmx[i], topic_rows[i], b, 0.0)), 0, b, 1))
    bp = sorted((r for r in results if r["label"].startswith("B") and r["pass"]), key=lambda r: r["params"]["lexical_weight"])
    cp = sorted((r for r in results if r["label"].startswith("C") and r["pass"]), key=lambda r: r["params"]["bonus"])
    if bp and cp:
        w, b = bp[0]["params"]["lexical_weight"], cp[0]["params"]["bonus"]
        results.append(evaluate("D hybrid w=%.1f + topic bonus=%.2f" % (w, b), {"lexical_weight": w, "bonus": b}, (lambda i: select_variant(cos[i], bmx[i], topic_rows[i], b, w)), w, b, 2))
    else:
        print("D not run: B passing %d, C passing %d (both need one)" % (len(bp), len(cp)))
    passing = [r for r in results if r["pass"] and r["changed_params"] > 0]
    if passing:
        m = min(r["changed_params"] for r in passing)
        best = [r for r in passing if r["changed_params"] == m]
        winner = best[0]["label"] if len(best) == 1 else "BASELINE STAYS (tie at %d changed parameter(s) among: %s)" % (m, "; ".join(r["label"] for r in best))
    else:
        winner = "BASELINE STAYS (no setting passes the bar)"
    print("\n%-34s %5s %6s %7s %8s %6s %s" % ("setting", "fixed", "lose1", "extra%", "meanExtra", "guards", "PASS"))
    for r in results:
        print("%-34s %5d %6d %7.1f %8.3f %6d %s" % (r["label"], r["wrong_fact_fixed"], r["control_lose_first_fact"], 100 * (r["control_rows_with_extra_share"] or 0), r["control_mean_extra"], len(r["guard_regressions"]), "PASS" if r["pass"] else ""))
    print("\nWINNER per the pre-registered rule: %s" % winner)
    print("LIMITS: the 15 rows are burned for this label (a passing setting is a fit; confirm on the sealed v20 set before enabling); CPU retrieval is necessary, not sufficient (writer effect needs a batched GPU window); only %d of %d rows carry a stored topic." % (n_topic, len(ids)))
    payload = {"what": "W2 selector grid, retrieval only, ids/counts only", "index_text_sha256": ts, "embeddings_sha256": es, "head": os.popen("git rev-parse HEAD").read().strip(), "bar": BAR, "baseline_reproduction": dict(chk),
               "populations": {"wrong_fact": len(wrong_fact), "wrong_fact_ids": wrong_fact, "control": len(control), "mapped86": len(mapped86), "rows_with_topic": n_topic}, "committed_guards": len(guards), "winner": winner, "settings": results}
    blob = json.dumps(payload, ensure_ascii=False, indent=1)
    open("/kaggle/working/selector_grid_v19.json" if os.path.isdir("/kaggle/working") else "selector_grid_v19.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    print("[auth] token %s" % ("present" if tok else "MISSING"))
    if not tok:
        print("no Kaggle secret here: the JSON is written locally only, NOTHING uploaded"); return payload
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi(token=tok)
    api.create_repo(HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="W2 selector grid (ids, counts only)")
    print("uploaded %s (%d bytes, sha256 %s...) in commit %s" % (HUB_PATH, len(blob.encode("utf-8")), hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))
    return payload


if __name__ == "__main__":
    main()
