# -*- coding: utf-8 -*-
"""THE v21 RETRIEVAL REPLAY (T1 task 2, 2026-12-28). Retrieval only: no generation, nothing sealed read, no index changed. Runs ONLY as the founder's Kaggle CPU cell (kaggle/RUN_V21_RETRIEVAL_REPLAY.md); e5 is never loaded elsewhere.

BARS: docs/decisions/2026-12-28_v21_c3_retrieval_plan.md section 6, written before this script. HOW EACH IS READ was fixed here before any run (docs/decisions/2026-12-28_v21_replay_prerun.md); no bar moves afterwards.
STEP 1, R24 HARD STOP: the UNCHANGED 383-row index must reproduce the recorded v20 run (best score to 0.002, shown-fact count exact) AND the recorded 2026-12-24 replay (top-4 keys of all 400 rows, scores to 0.002), and re-encoding
sampled landed passages must give the landed vectors (cosine >= 0.9999). Otherwise it writes counts only, uploads nothing, exits 3.
STEP 2, the arms over the frozen 396-row v21 text (scripts/v21_index_freeze.json, re-checked first), in this fixed order:
  V   landed vectors for rows 0-382, new passages for rows 383-395 (the plan)
  VA  V + the DRAFT alias line of a targeted row, only for targets that miss bar (a) in V
  S   every row re-embedded from its served text (the two retrieval-only entries keep their own passage)
  SA  S + the same alias rule
STEP 3, bars (a)-(f) per arm. `first_arm_clearing_every_bar` is a report, not a decision: VA / SA need the founder's approval of the alias wordings.
Production selection is imported, never copied. Writes ids, keys, ranks and scores only; uploads ONE JSON to the PRIVATE diagnostics repo, only where the Kaggle secret exists."""
import collections
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
INPUTS = os.path.join(HERE, "replay_inputs_v21.json")
RECORDED = os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "retrieval_replay_2026_12_24.json")
HAND_MAP = os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "hand_map_judge_wrong_out.json")
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z", "eval_out_gpu1", "gate400_vllm_awq.json")
LIVE_GATE = os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json")
PROBE_FILES = [os.path.join(REPO, "docs", "answer_statements", "v20_batch_0%d_probes.json" % n) for n in (1, 2)]
EMBED_MODEL = "intfloat/multilingual-e5-base"
TOPK = 4
EXPECT_BEST, EXPECT_COUNTS = 220, 159                    # rows of the recorded v20 run that kept a best score / a shown-fact count
VECTOR_SAMPLE = (0, 12, 57, 98, 121, 200, 300, 370, 381, 382)
ARMS = ("V", "VA", "S", "SA")
LONG = 400
HUB_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HUB_PATH = "v21_phase1/retrieval_replay_v21.json"


def _read(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _unit(m):
    m = np.asarray(m, dtype="float64")
    return m / (np.linalg.norm(m, axis=-1, keepdims=True) + 1e-10)


class Index:
    """one arm: keys, served texts, L2-normalised vectors, with production's selection on top."""

    def __init__(self, keys, texts, vectors):
        assert len(keys) == len(texts) == len(vectors)
        self.keys, self.texts, self.nf = list(keys), list(texts), _unit(vectors)

    def ask(self, qvec):
        from chike.core_v2 import phrase as PH
        from chike.served_dedupe import top_rows_distinct
        sc = self.nf @ qvec
        rows4 = top_rows_distinct(sc, self.texts, TOPK)
        shown, best = PH.select_facts([(self.texts[j], float(sc[j])) for j in rows4], PH.DEFAULT_MIN_SCORE)
        rank, order = {}, []
        for j in np.argsort(sc)[::-1]:                   # rank of each SERVED TEXT, a repeated text counted once
            t = self.texts[int(j)]
            if t not in rank:
                rank[t] = len(rank) + 1
                order.append(t)
        return {"top4": [self.keys[j] for j in rows4], "scores": [float(sc[j]) for j in rows4], "top_texts": [self.texts[j] for j in rows4], "shown": list(shown), "best": best, "rank": rank, "order": order}

    def texts_of(self, keys):
        want = {t for k, t in zip(self.keys, self.texts) if k in keys}
        assert want, "no row for %s" % (keys,)
        return want


def same_top4(old_keys, old_scores, new_keys, new_scores, tol=0.002, tie=0.0002):
    """the replay's top-4 is the recorded one. Two rows whose scores tie within the recorded file's 4-decimal rounding may swap places; nothing else may differ."""
    if len(old_keys) != len(new_keys) or any(abs(a - b) > tol for a, b in zip(old_scores, new_scores)):
        return False
    if list(old_keys) == list(new_keys):
        return True
    if set(old_keys) != set(new_keys):
        return False
    s = dict(zip(old_keys, old_scores))
    return all(a == b or abs(s[a] - s[b]) <= tie for a, b in zip(old_keys, new_keys))


def reproduces(old, qv, recorded, run_rows):
    """R24 counts over the unchanged index."""
    c = collections.Counter()
    for i, r in recorded.items():
        a = old.ask(qv[i])
        c["top4_checked"] += 1
        c["top4_match"] += same_top4([t["key"].replace("retrieval_only_row_", "") for t in r["top4"]], [t["score"] for t in r["top4"]],
                                     [str(old.keys.index(k)) if k.startswith("entry:") else k for k in a["top4"]], a["scores"])
        ph = (run_rows[i].get("v2") or {}).get("phrase") or {}
        if "best_score" in ph:
            c["best_checked"] += 1
            c["best_match"] += abs(float(ph["best_score"]) - (a["best"] or 0.0)) <= 0.002
            if "n_facts" in ph:
                c["count_checked"] += 1
                c["count_match"] += ph["n_facts"] == len(a["shown"])
    ok = c["top4_match"] == c["top4_checked"] == 400 and c["best_match"] == c["best_checked"] == EXPECT_BEST and c["count_match"] == c["count_checked"] == EXPECT_COUNTS
    return ok, dict(c)


def bar_a(ix, qv, targets):
    rows = {}
    for i, t in targets.items():
        a, want = ix.ask(qv[i]), ix.texts_of(t["expected"])
        rows[i] = {"rank": min(a["rank"][w] for w in want), "in_top4": any(w in a["top_texts"] for w in want), "shown": any(w in a["shown"] for w in want)}
    miss = sorted(i for i, r in rows.items() if not (r["in_top4"] and r["shown"]))
    return {"pass": not miss, "misses": miss, "of": len(rows), "rows": rows}


def multi_limb(ix, qv, multi):
    out = {}
    for i, limbs in multi.items():
        a = ix.ask(qv[i])
        out[i] = [{"rank": min(a["rank"][w] for w in ix.texts_of(l)), "in_top4": bool(ix.texts_of(l) & set(a["top_texts"])), "shown": bool(ix.texts_of(l) & set(a["shown"]))} for l in limbs]
    return out


def pc1_rows(ix, qv, gate_q, multi, encode):
    """PC1 (chike.core_v2.phrase.select_for_question, imported) on every gate question with several limbs: the shown keys before and after, and for the 4 multi-limb rows whether each limb's fact is shown. Every other row
    has one limb and keeps its selection."""
    from chike.core_v2 import phrase as PH
    key_of = {}
    for k, t in zip(ix.keys, ix.texts):
        key_of.setdefault(t, k)

    def scorer(text):
        a = ix.ask(_unit(encode(["query: " + text])[0]))
        return list(zip(a["top_texts"], a["scores"]))
    out = {}
    for i in sorted(gate_q):
        if len(PH.limbs_of(gate_q[i])) < 2 and i not in multi:
            continue
        a = ix.ask(qv[i])
        after, _b = PH.select_for_question(scorer, gate_q[i], list(zip(a["top_texts"], a["scores"])), PH.DEFAULT_MIN_SCORE)
        out[i] = {"before": [key_of[t] for t in a["shown"]], "after": [key_of[t] for t in after]}
        if i in multi:
            out[i]["limb_shown"] = [bool(ix.texts_of(l) & set(after)) for l in multi[i]]
    return out


def compare_control(before, after, correct):
    """one control question. rank1: the best fact changed. lost_correct: a fact known to be the correct one was shown and is not. lost_other: another shown fact left (its correctness is not recorded, so a person must read it)."""
    gone = [t for t in before["shown"] if t not in after["shown"]]
    return {"rank1": before["order"][0] != after["order"][0], "lost_correct": [t for t in gone if t in correct], "lost_other": [t for t in gone if t not in correct], "gained": [t for t in after["shown"] if t not in before["shown"]]}


def bar_b(old, ix, qv, gate_controls, probes, guards):
    """probes: [(id, qvec, key)]; guards: [(name, qvec, anchors)]. PASS needs zero rank-1 changes, zero lost correct facts and zero unread losses. NEEDS_READING when only `lost_other` rows remain: never a pass by itself."""
    key_of = {}
    for k, t in zip(ix.keys, ix.texts):
        key_of.setdefault(t, k)
    rank1, lost, read, gained = [], [], [], []

    def take(name, qvec, correct):
        d = compare_control(old.ask(qvec), ix.ask(qvec), correct)
        if d["rank1"]:
            rank1.append(name)
        if d["lost_correct"]:
            lost.append({"id": name, "keys": [key_of[t] for t in d["lost_correct"]]})
        if d["lost_other"]:
            read.append({"id": name, "keys": [key_of[t] for t in d["lost_other"]]})
        if d["gained"]:
            gained.append({"id": name, "keys": [key_of[t] for t in d["gained"]]})

    for i, exp in gate_controls.items():
        take(i, qv[i], old.texts_of(exp) if exp else set())
    for name, qvec, key in probes:
        take(name, qvec, old.texts_of([key]))
    broken = []
    for name, qvec, anchors in guards:
        def hit(index):
            return any(a.lower() in t.lower() for t in index.ask(qvec)["order"][:3] for a in anchors)
        take("guard:" + name, qvec, {t for t in old.texts if any(a.lower() in t.lower() for a in anchors)})
        if hit(old) and not hit(ix):
            broken.append(name)
    hard = bool(rank1 or lost or broken)
    return {"pass": not hard and not read, "verdict": "FAIL" if hard else ("NEEDS_READING" if read else "PASS"), "rank1_changed": rank1, "lost_correct": lost, "guards_broken": broken, "lost_other_to_read": read, "gained": gained,
            "population": {"gate": len(gate_controls), "probes": len(probes), "guards": len(guards)}}


def _ranks(ix, key, qvecs):
    t = next(iter(ix.texts_of([key])))
    return [ix.ask(q)["rank"][t] for q in qvecs]


def bar_c(ix, wordings):
    rows = {k: _ranks(ix, k, q) for k, q in wordings.items()}
    miss = sorted(k for k, r in rows.items() if sum(x <= 3 for x in r) < 4 or min(r) != 1)
    return {"pass": not miss, "misses": miss, "ranks": rows}


def bar_d(ix, wordings):
    """3 register wordings per fact, none of them in any embedded passage: at most ONE may fall outside rank 1-3."""
    rows = {k: _ranks(ix, k, q) for k, q in wordings.items()}
    miss = sorted(k for k, r in rows.items() if sum(x <= 3 for x in r) < len(r) - 1)
    return {"pass": not miss, "misses": miss, "ranks": rows}


def bar_f(ix, new_keys, *rank_tables):
    rows = {k: {"chars": len(next(iter(ix.texts_of([k])))), "worst_rank": max(x for t in rank_tables for x in t[k])} for k in new_keys}
    return {"shorten_first": sorted(k for k, r in rows.items() if r["chars"] > LONG and r["worst_rank"] >= 4), "rows": rows}


def alias_keys(missed, targets, candidates):
    return sorted({k for i in missed for k in targets[i]["expected"] if k in candidates})


def with_aliases(passage, aliases):
    """append asking wordings to a passage in the production convention."""
    mark = " Maneno ya kawaida ya swali: "
    return passage[:-1] + "; " + "; ".join(aliases) + "." if mark in passage else passage + mark + "; ".join(aliases) + "."


def served_passages(keys, texts, passages, aliases_of):
    from scripts.v21_index_freeze import passage_of
    return [p if k.startswith("entry:") else passage_of(t, aliases_of(k)) for k, t, p in zip(keys, texts, passages)]


def run(encode, freeze, gate_q, inputs, recorded, run_rows, expected, probes, guards, vectors, sample=VECTOR_SAMPLE):
    """everything after loading, so the tests drive it with a stub `encode` (list[str] -> array)."""
    from scripts import v21_index_freeze as F
    from scripts.precompute_rag_embeddings import embed_suffix
    keys, texts, passages = freeze
    n_old = len(vectors)
    old = Index(keys[:n_old], texts[:n_old], vectors)

    def q(xs):
        return _unit(np.vstack([encode(["query: " + x]) for x in xs]))
    ids = sorted(gate_q)
    qv = dict(zip(ids, q([gate_q[i] for i in ids])))
    ok, counts = reproduces(old, qv, recorded, run_rows)
    cos = [float(a @ b) for a, b in zip(_unit(np.vstack([encode([passages[j]]) for j in sample])), _unit(vectors[list(sample)]))]
    counts["vector_sample_checked"], counts["vector_sample_match"] = len(cos), sum(c >= 0.9999 for c in cos)
    print("R24 agreement with the recorded run:", json.dumps(counts))
    if not ok or counts["vector_sample_match"] != len(cos):
        return {"STOPPED": True, "agreement": counts}

    new_keys = keys[n_old:]
    rows = F._read(os.path.join(REPO, "scripts", "v21_index_rows.json"))["new_rows"]
    targets, multi = inputs["targets"], inputs["multi_limb"]
    own = {"eval_" + F._read(os.path.join(REPO, "docs", "answer_statements", "v21_g1_facts_draft.json"))["facts"][k]["gate_row"] for k in new_keys}
    controls = {i: expected.get(i) or [] for i in ids if i not in targets and i not in multi and i not in own}
    cq = {k: q(rows[k]["aliases"]) for k in new_keys}
    dq = {k: q(inputs["register_wordings"][k]) for k in new_keys}
    pq = [(n, v, k) for (n, _t, k), v in zip(probes, q([p[1] for p in probes]))]
    gq = [(g[0], v, g[2]) for g, v in zip(guards[0], q([g[1][len("query: "):] for g in guards[0]]))]
    e = F.anchor_problems(texts, guards)

    def embed(ps):
        return np.vstack([encode([p]) for p in ps])
    raw = embed_suffix
    base = {"V": np.vstack([vectors, embed(passages[n_old:])])}
    sp = served_passages(keys, texts, passages, lambda k: rows[k]["aliases"] if k in rows else [])
    sp = [p if k in rows or k.startswith("entry:") else p + raw(k) for k, p in zip(keys, sp)]
    base["S"] = embed(sp)
    arms = {}
    for arm in ARMS:
        used = []
        if arm.endswith("A"):
            missed = arms[arm[0]]["a"]["misses"]
            used = alias_keys(missed, targets, inputs["alias_candidates"])
            vec = np.array(base[arm[0]], copy=True)
            src = passages if arm[0] == "V" else sp
            for k in used:
                j = keys.index(k)
                vec[j] = embed([with_aliases(src[j], inputs["alias_candidates"][k])])[0]
        else:
            vec = base[arm]
        ix = Index(keys, texts, vec)
        r = {"alias_rows": used, "a": bar_a(ix, qv, targets), "multi_limb_PC1_not_a_bar": multi_limb(ix, qv, multi), "PC1": pc1_rows(ix, qv, gate_q, multi, encode), "b": bar_b(old, ix, qv, controls, pq, gq), "c": bar_c(ix, cq), "d": bar_d(ix, dq), "e": {"pass": not e, "problems": e}}
        r["f_report"] = bar_f(ix, new_keys, r["c"]["ranks"], r["d"]["ranks"])
        r["new_fact_gate_rows"] = bar_a(ix, qv, {"eval_" + _gate: {"expected": [k]} for k, _gate in inputs["_gate_rows"].items()})
        r["all_bars_pass"] = all(r[x]["pass"] for x in "abcde")
        arms[arm] = r
        print("%-2s | (a) %d/%d | (b) %s: rank-1 changed %d, correct lost %d, guards broken %d, to read %d | (c) %d/13 | (d) %d/13 | (e) %d open | alias rows %d | ALL BARS %s"
              % (arm, r["a"]["of"] - len(r["a"]["misses"]), r["a"]["of"], r["b"]["verdict"], len(r["b"]["rank1_changed"]), len(r["b"]["lost_correct"]), len(r["b"]["guards_broken"]), len(r["b"]["lost_other_to_read"]),
                 13 - len(r["c"]["misses"]), 13 - len(r["d"]["misses"]), len(e), len(used), "PASS" if r["all_bars_pass"] else "NOT PASSED"))
        print("     PC1, every limb's fact shown: %s" % {i: "%d/%d" % (sum(x["limb_shown"]), len(x["limb_shown"])) for i, x in r["PC1"].items() if "limb_shown" in x})
    base_a = bar_a(old, qv, {i: t for i, t in targets.items() if not set(t["expected"]) <= set(new_keys)})
    return {"what": "v21 retrieval replay: ids, keys, ranks, scores only", "agreement": counts, "baseline_target_ranks": base_a["rows"], "arms": arms,
            "first_arm_clearing_every_bar": next((a for a in ARMS if arms[a]["all_bars_pass"]), None)}


def load():
    """(freeze, gate queries, inputs, recorded replay, run rows, expected keys, probes, guards, vectors); refuses when the frozen index is not the one in this checkout."""
    from scripts import v21_index_freeze as F
    if F._read(F.OUT) != F.build():
        raise SystemExit("REFUSED: scripts/v21_index_freeze.json is not what this checkout builds; nothing was run")
    freeze = F.prospective_index()
    live = {r["id"]: r["question_sw"] for r in _read(LIVE_GATE)["rows"]}
    run_rows, recorded = _read(RUN)["rows"], _read(RECORDED)["rows"]
    if not (set(live) >= set(run_rows) == set(recorded)) or len(recorded) != 400:
        raise SystemExit("REFUSED: the recorded run, the recorded replay and the gate file do not name the same 400 rows")
    gate_q = {i: ((run_rows[i].get("v2") or {}).get("canonical") or live[i]) for i in recorded}
    inputs = _read(INPUTS)
    inputs["_gate_rows"] = {k: f["gate_row"] for k, f in F._read(os.path.join(REPO, "docs", "answer_statements", "v21_g1_facts_draft.json"))["facts"].items()}
    expected = {i: r["expected_keys"] for i, r in recorded.items() if r["expected_keys"]}
    probes = [("probe:%s#%d" % (k, n), t, k) for p in PROBE_FILES for k, ts in _read(p)["probes"].items() if k in freeze[0] for n, t in enumerate(ts)]
    return freeze, gate_q, inputs, recorded, run_rows, expected, probes, F.regen_guards(), np.load(F.VECTORS)


def main(encode=None, out_dir=None, upload=True):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for p in (REPO, os.path.join(REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    args = load()
    if encode is None:
        from sentence_transformers import SentenceTransformer
        encode = SentenceTransformer(EMBED_MODEL).encode
    res = run(encode, *args)
    out_dir = out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else REPO)
    name = "retrieval_replay_v21_STOPPED.json" if res.get("STOPPED") else "retrieval_replay_v21.json"
    blob = json.dumps(res, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(blob)
    if res.get("STOPPED"):
        print("STOP: the replay does not reproduce the recorded run. Nothing was measured and NOTHING was uploaded. Relay the agreement line only.")
        return 3
    print("FIRST ARM CLEARING EVERY BAR:", res["first_arm_clearing_every_bar"])
    if not upload:
        return 0
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if not tok:
        print("no Kaggle secret here: the JSON is local only, NOTHING uploaded")
        return 0
    from huggingface_hub import CommitOperationAdd, HfApi
    api = HfApi(token=tok)
    api.create_repo(HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="v21 retrieval replay (keys, ranks, scores only)")
    print("uploaded %s (sha256 %s) in commit %s" % (HUB_PATH, hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
