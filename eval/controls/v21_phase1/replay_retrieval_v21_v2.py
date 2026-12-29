# -*- coding: utf-8 -*-
"""ARM V2 OF THE v21 RETRIEVAL REPLAY (founder's instruction 2026-12-29). Retrieval only: no generation, nothing sealed read, no index changed. Runs ONLY as the founder's Kaggle CPU cell (kaggle/RUN_V21_RETRIEVAL_REPLAY_V2.md).

PRE-REGISTERED in docs/decisions/2026-12-29_v21_v2_preregistration.md before any run. The bars, their reading and the R24 stop are the first replay's: its functions are imported from replay_retrieval_v21.py, never copied.
  V2   the landed vectors, except the rows whose served text changes (scripts/v21_v2_texts.py), which are embedded from their new text; the 13 new rows embedded
  V2A  V2 + the approved alias line of a targeted row, only for targets that miss bar (a) in V2 in this same run
REFUSES (exit 4, nothing encoded) until every changed text has the founder's recorded verdict.
WHAT IS NEW: (1) bar (b) compares facts by KEY, because a changed text is still the same fact; with unchanged texts it gives exactly the first script's result (tested). (2) The run records the top 10 keys and scores of every question, and the
score of every changed row before and after, so what outranks what can be read afterwards. (3) Arm V is computed again and recorded, to name the facts the first run only counted, with a check that it repeats the committed first result.
None of the three is a bar. Writes ids, keys, ranks and scores only; uploads ONE JSON to the PRIVATE diagnostics repo."""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import replay_retrieval_v21 as R                                                # noqa: E402

FIRST_RESULT = os.path.join(HERE, "retrieval_replay_v21.json")
ARMS = ("V2", "V2A")
NAME = "retrieval_replay_v21_v2.json"
HUB_PATH = "v21_phase1/" + NAME
TOP = 10


def key_map(ix):
    """served text -> its first key (a text on two rows is one fact)."""
    out = {}
    for k, t in zip(ix.keys, ix.texts):
        out.setdefault(t, k)
    return out


def by_key(ix, qvec):
    a, m = ix.ask(qvec), key_map(ix)
    return {"order": [m[t] for t in a["order"]], "shown": [m[t] for t in a["shown"]]}


def bar_b(old, ix, qv, gate_controls, probes, guards):
    """the first script's bar (b), on keys. Same rules, same output, plus which fact held rank 1 before and after."""
    mo = key_map(old)
    rank1, lost, read, gained, detail, broken = [], [], [], [], [], []

    def canon(keys):
        return {mo[t] for t in old.texts_of(keys)}

    def take(name, qvec, correct):
        b, a = by_key(old, qvec), by_key(ix, qvec)
        d = R.compare_control(b, a, correct)
        if d["rank1"]:
            rank1.append(name)
            detail.append({"id": name, "before": b["order"][0], "after": a["order"][0]})
        for field, out in (("lost_correct", lost), ("lost_other", read), ("gained", gained)):
            if d[field]:
                out.append({"id": name, "keys": d[field]})

    for i, exp in gate_controls.items():
        take(i, qv[i], canon(exp) if exp else set())
    for name, qvec, key in probes:
        take(name, qvec, canon([key]))
    for name, qvec, anchors in guards:
        def hit(index):
            return any(a.lower() in t.lower() for t in index.ask(qvec)["order"][:3] for a in anchors)
        take("guard:" + name, qvec, {mo[t] for t in old.texts if any(a.lower() in t.lower() for a in anchors)})
        if hit(old) and not hit(ix):
            broken.append(name)
    hard = bool(rank1 or lost or broken)
    return {"pass": not hard and not read, "verdict": "FAIL" if hard else ("NEEDS_READING" if read else "PASS"), "rank1_changed": rank1, "rank1_detail": detail, "lost_correct": lost, "guards_broken": broken, "lost_other_to_read": read,
            "gained": gained, "population": {"gate": len(gate_controls), "probes": len(probes), "guards": len(guards)}}


def record(ix, qvecs, changed):
    """{question id: top 10 [key, score] and the score of every changed row, in the order of `changed`}. Keys and scores only."""
    m, js = key_map(ix), [ix.keys.index(k) for k in changed]
    out = {}
    for name, v in qvecs.items():
        sc, seen, top = ix.nf @ v, set(), []
        for j in np.argsort(sc)[::-1]:
            k = m[ix.texts[int(j)]]
            if k not in seen:
                seen.add(k)
                top.append([k, round(float(sc[j]), 4)])
                if len(top) == TOP:
                    break
        out[name] = {"top": top, "changed": [round(float(sc[j]), 4) for j in js]}
    return out


def same_as_first(v_arm, first):
    """arm V of this run repeats the committed first result, bar by bar."""
    f = first["arms"]["V"]
    return {"a": {i: r["rank"] for i, r in v_arm["a"]["rows"].items()} == {i: r["rank"] for i, r in f["a"]["rows"].items()}, "b": all(v_arm["b"][x] == f["b"][x] for x in ("rank1_changed", "lost_correct", "guards_broken", "lost_other_to_read")),
            "c": v_arm["c"]["ranks"] == f["c"]["ranks"], "d": v_arm["d"]["ranks"] == f["d"]["ranks"]}


def run(encode, v2, freeze, gate_q, inputs, recorded, run_rows, expected, probes, guards, vectors, sample=R.VECTOR_SAMPLE, first=None):
    from scripts import v21_index_freeze as F
    keys, texts, passages = freeze
    k2, texts2, passages2, changed = v2
    assert k2 == keys, "V2 may change texts, never the rows or their order"
    n_old = len(vectors)
    old = R.Index(keys[:n_old], texts[:n_old], vectors)

    def q(xs):
        return R._unit(np.vstack([encode(["query: " + x]) for x in xs]))

    def embed(ps):
        return np.vstack([encode([p]) for p in ps])
    ids = sorted(gate_q)
    qv = dict(zip(ids, q([gate_q[i] for i in ids])))
    ok, counts = R.reproduces(old, qv, recorded, run_rows)
    cos = [float(a @ b) for a, b in zip(R._unit(embed([passages[j] for j in sample])), R._unit(vectors[list(sample)]))]
    counts["vector_sample_checked"], counts["vector_sample_match"] = len(cos), sum(c >= 0.9999 for c in cos)
    print("R24 agreement with the recorded run:", json.dumps(counts))
    if not ok or counts["vector_sample_match"] != len(cos):
        return {"STOPPED": True, "agreement": counts}

    new_keys = keys[n_old:]
    rows = F._read(os.path.join(R.REPO, "scripts", "v21_index_rows.json"))["new_rows"]
    targets, multi = inputs["targets"], inputs["multi_limb"]
    own = {"eval_" + g for g in inputs["_gate_rows"].values()}
    controls = {i: expected.get(i) or [] for i in ids if i not in targets and i not in multi and i not in own}
    cq = {k: q(rows[k]["aliases"]) for k in new_keys}
    dq = {k: q(inputs["register_wordings"][k]) for k in new_keys}
    pq = [(n, v, k) for (n, _t, k), v in zip(probes, q([p[1] for p in probes]))]
    gq = [(g[0], v, g[2]) for g, v in zip(guards[0], q([g[1][len("query: "):] for g in guards[0]]))]
    asked = dict(qv)
    asked.update({n: v for n, v, _k in pq})
    asked.update({"guard:" + n: v for n, v, _a in gq})
    asked.update({"%s:%s#%d" % (tag, k, n): v for tag, t in (("own", cq), ("register", dq)) for k, vs in t.items() for n, v in enumerate(vs)})

    def measure(ix, used):
        e = F.anchor_problems(ix.texts, guards)
        r = {"alias_rows": used, "a": R.bar_a(ix, qv, targets), "multi_limb_PC1_not_a_bar": R.multi_limb(ix, qv, multi), "PC1": R.pc1_rows(ix, qv, gate_q, multi, encode), "b": bar_b(old, ix, qv, controls, pq, gq),
             "c": R.bar_c(ix, cq), "d": R.bar_d(ix, dq), "e": {"pass": not e, "problems": e}}
        r["f_report"] = R.bar_f(ix, new_keys, r["c"]["ranks"], r["d"]["ranks"])
        r["new_fact_gate_rows"] = R.bar_a(ix, qv, {"eval_" + g: {"expected": [k]} for k, g in inputs["_gate_rows"].items()})
        r["all_bars_pass"] = all(r[x]["pass"] for x in "abcde")
        return r

    def line(arm, r):
        b = r["b"]
        print("%-3s | (a) %d/%d | (b) %s: rank-1 changed %d, correct lost %d, guards broken %d, to read %d | (c) %d/13 | (d) %d/13 | (e) %d open | alias rows %d | ALL BARS %s"
              % (arm, r["a"]["of"] - len(r["a"]["misses"]), r["a"]["of"], b["verdict"], len(b["rank1_changed"]), len(b["lost_correct"]), len(b["guards_broken"]), len(b["lost_other_to_read"]), 13 - len(r["c"]["misses"]), 13 - len(r["d"]["misses"]),
                 len(r["e"]["problems"]), len(r["alias_rows"]), "PASS" if r["all_bars_pass"] else "NOT PASSED"))
        print("      PC1, every limb's fact shown: %s" % {i: "%d/%d" % (sum(x["limb_shown"]), len(x["limb_shown"])) for i, x in r["PC1"].items() if "limb_shown" in x})

    base = np.vstack([vectors, embed(passages[n_old:])])
    ixv = R.Index(keys, texts, base)
    v_arm = {"a": R.bar_a(ixv, qv, targets), "b": bar_b(old, ixv, qv, controls, pq, gq), "c": R.bar_c(ixv, cq), "d": R.bar_d(ixv, dq)}
    again = same_as_first(v_arm, first or R._read(FIRST_RESULT))
    print("Arm V again (information, not an arm of this run): repeats the first result:", json.dumps(again))
    vec = np.array(base, copy=True)
    js = [keys.index(k) for k in changed]
    vec[js] = embed([passages2[j] for j in js])
    ix2 = R.Index(keys, texts2, vec)
    arms = {"V2": measure(ix2, [])}
    line("V2", arms["V2"])
    used = R.alias_keys(arms["V2"]["a"]["misses"], targets, inputs["alias_candidates"])
    va = np.array(vec, copy=True)
    for k in used:
        j = keys.index(k)
        va[j] = embed([R.with_aliases(passages2[j], inputs["alias_candidates"][k])])[0]
    ixa = R.Index(keys, texts2, va)
    arms["V2A"] = measure(ixa, used)
    line("V2A", arms["V2A"])
    recorded_rows = {"changed_rows": changed, "today": record(old, asked, [k for k in changed if k in old.keys]), "V": record(ixv, asked, changed), "V2": record(ix2, asked, changed), "V2A": record(ixa, asked, changed)}
    recorded_rows["today_changed_rows"] = [k for k in changed if k in old.keys]
    return {"what": "v21 retrieval replay, arms V2 and V2A: ids, keys, ranks, scores only", "agreement": counts, "v2_text_sha256": hashlib.sha256("\n".join(texts2).encode("utf-8")).hexdigest(), "V_again_equals_first_result": again, "arms": arms,
            "record": recorded_rows, "first_arm_clearing_every_bar": next((a for a in ARMS if arms[a]["all_bars_pass"]), None)}


def load():
    """the first script's inputs, plus the V2 index. ValueError when a changed text has no recorded verdict."""
    from scripts import v21_v2_texts as T
    rows = T.approved()
    bad = T.problems(rows)
    if bad:
        raise ValueError("; ".join(bad))
    return (T.index_v2(rows),) + tuple(R.load())


def main(encode=None, out_dir=None, upload=True):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for p in (R.REPO, os.path.join(R.REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    try:
        args = load()
    except ValueError as e:
        print("REFUSED, nothing was run or uploaded: %s" % e)
        return 4
    if encode is None:
        from sentence_transformers import SentenceTransformer
        encode = SentenceTransformer(R.EMBED_MODEL).encode
    res = run(encode, *args)
    out_dir = out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else R.REPO)
    blob = json.dumps(res, ensure_ascii=False, indent=None if not res.get("STOPPED") else 1, separators=(",", ":"))
    with open(os.path.join(out_dir, NAME.replace(".json", "_STOPPED.json") if res.get("STOPPED") else NAME), "w", encoding="utf-8", newline="\n") as f:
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
    api.create_repo(R.HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(R.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo=HUB_PATH, path_or_fileobj=blob.encode("utf-8"))], commit_message="v21 retrieval replay V2 (keys, ranks, scores only)")
    print("uploaded %s (sha256 %s) in commit %s" % (HUB_PATH, hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
