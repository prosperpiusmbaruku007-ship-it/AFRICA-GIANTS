# -*- coding: utf-8 -*-
"""v21 RETRIEVAL, V2: PER-CHANGE ADOPTION (founder's decision 2026-12-29, taken before any V2 run). Retrieval only: no generation, nothing sealed read, nothing deployed. Runs ONLY as the founder's Kaggle CPU cell (kaggle/RUN_V21_RETRIEVAL_REPLAY_V2.md).

PRE-REGISTERED in docs/decisions/2026-12-29_v21_v2_preregistration.md. The R24 stop and every measurement are the first replay's functions, imported from replay_retrieval_v21.py.
Start: today's served index (383 rows). Each candidate is added to the CUMULATIVE index in a fixed order and kept only if
  (b) zero rank-1 changes, zero previously shown correct facts lost, zero guards broken, on every control, against TODAY's index; and
  (e) every guard anchor names one fact; and
  its own criterion: a text or an alias line raises at least one target row's expected fact; a new fact passes (c) and (d) and reaches top 4 AND shown on the gate row it was written for.
Otherwise the index stays exactly as before the step.
REFUSES (exit 4, nothing encoded) while a changed text has no recorded founder verdict.
Facts are compared by KEY: a reworded fact is still the same fact. The JSON holds ids, keys, ranks, scores and hashes only; the vectors of the final index go beside it as one .npy, so the freeze needs no second run."""
import hashlib
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import replay_retrieval_v21 as R                                                # noqa: E402

NAME = "retrieval_replay_v21_v2.json"
VEC_NAME = "retrieval_replay_v21_v2_vectors.npy"
HUB_DIR = "v21_phase1/"
TOP = 10
TEXT, FACT, ALIAS = "text", "new fact", "alias"
MISSING = {"rank": None, "in_top4": False, "shown": False}


def key_map(ix):
    """served text -> its first key (a text on two rows is one fact)."""
    out = {}
    for k, t in zip(ix.keys, ix.texts):
        out.setdefault(t, k)
    return out


def by_key(ix, qvec, m=None):
    a, m = ix.ask(qvec), m or key_map(ix)
    return {"order": [m[t] for t in a["order"]], "shown": [m[t] for t in a["shown"]]}


class Controls:
    """bar (b) against one fixed baseline, asked once. `gate`: {id: correct keys}; `probes`: [(id, qvec, key)]; `guards`: [(name, qvec, anchors)]."""

    def __init__(self, old, qv, gate, probes, guards):
        mo = key_map(old)

        def canon(keys):
            return {mo[t] for t in old.texts_of(keys)}
        self.items = [(i, qv[i], canon(exp) if exp else set(), None) for i, exp in gate.items()] + [(n, v, canon([k]), None) for n, v, k in probes]
        self.items += [("guard:" + n, v, {mo[t] for t in old.texts if self.names(t, anchors)}, anchors) for n, v, anchors in guards]
        self.before = {n: by_key(old, v, mo) for n, v, _c, _a in self.items}
        self.hit = {n: self.top3_hit(old, v, a) for n, v, _c, a in self.items if a}
        self.population = {"gate": len(gate), "probes": len(probes), "guards": len(guards)}

    @staticmethod
    def names(text, anchors):
        return any(a.lower() in text.lower() for a in anchors)

    def top3_hit(self, ix, qvec, anchors):
        return any(self.names(t, anchors) for t in ix.ask(qvec)["order"][:3])

    def bar_b(self, ix):
        m, r = key_map(ix), {"rank1_changed": [], "lost_correct": [], "guards_broken": [], "lost_other_to_read": [], "gained": [], "rank1_detail": []}
        for n, v, correct, anchors in self.items:
            b, a = self.before[n], by_key(ix, v, m)
            d = R.compare_control(b, a, correct)
            if d["rank1"]:
                r["rank1_changed"].append(n)
                r["rank1_detail"].append({"id": n, "before": b["order"][0], "after": a["order"][0]})
            for field, out in (("lost_correct", "lost_correct"), ("lost_other", "lost_other_to_read"), ("gained", "gained")):
                if d[field]:
                    r[out].append({"id": n, "keys": d[field]})
            if anchors and self.hit[n] and not self.top3_hit(ix, v, anchors):
                r["guards_broken"].append(n[len("guard:"):])
        r["zero"] = not (r["rank1_changed"] or r["lost_correct"] or r["guards_broken"])
        r["population"] = self.population
        return r


def targets_on(ix, qv, targets):
    """bar (a) per row; a row whose fact is not in the index yet has no rank."""
    have = set(ix.keys)
    return {i: R.bar_a(ix, qv, {i: {"expected": [k for k in t["expected"] if k in have]}})["rows"][i] if have & set(t["expected"]) else dict(MISSING) for i, t in targets.items()}


def reached(r):
    return r["in_top4"] and r["shown"]


def raised(before, after):
    """rows whose expected fact went up: a better rank, or newly in the top 4 AND shown."""
    return sorted(i for i in after if (after[i]["rank"] is not None and (before[i]["rank"] is None or after[i]["rank"] < before[i]["rank"])) or (reached(after[i]) and not reached(before[i])))


def fell(before, after):
    return sorted(i for i in after if (before[i]["rank"] is not None and after[i]["rank"] > before[i]["rank"]) or (reached(before[i]) and not reached(after[i])))


def candidates(keys, n_old, changed, targets, alias_candidates):
    """THE FIXED ORDER: (1) sibling texts by key, (2) target texts by target row id, (3) the new facts by key, each with its approved text of today, (4) alias lines by target row id."""
    first = {}
    for i in sorted(targets):
        for k in targets[i]["expected"]:
            first.setdefault(k, i)
    old, new = set(keys[:n_old]), list(keys[n_old:])
    texts = [k for k in changed if k in old]
    out = [(1, TEXT, k) for k in sorted(k for k in texts if k not in first)]
    out += [(2, TEXT, k) for k in sorted((k for k in texts if k in first), key=lambda k: (first[k], k))]
    out += [(3, FACT, k) for k in sorted(new)]
    out += [(4, ALIAS, k) for k in sorted(alias_candidates, key=lambda k: (first[k], k))]
    return out


class State:
    """the cumulative index over all rows; new rows are inactive until kept. Rows stay in the freeze's order whatever the order of adoption."""

    def __init__(self, keys, texts, passages, vectors):
        n = len(keys) - len(vectors)
        self.keys, self.texts, self.passages = keys, list(texts), list(passages)
        self.vec = np.vstack([vectors, np.zeros((n, vectors.shape[1]), dtype=vectors.dtype)])
        self.active = [j < len(vectors) for j in range(len(keys))]

    def copy(self):
        s = object.__new__(State)
        s.keys, s.texts, s.passages, s.vec, s.active = self.keys, list(self.texts), list(self.passages), self.vec.copy(), list(self.active)
        return s

    def rows(self):
        return [j for j, a in enumerate(self.active) if a]

    def index(self):
        js = self.rows()
        return R.Index([self.keys[j] for j in js], [self.texts[j] for j in js], self.vec[js])


def top10(ix, qvecs):
    """{question id: top 10 [key, score]}, a text on two rows once."""
    m, out = key_map(ix), {}
    for name, v in qvecs.items():
        sc, seen, top = ix.nf @ v, set(), []
        for j in np.argsort(sc)[::-1]:
            k = m[ix.texts[int(j)]]
            if k not in seen:
                seen.add(k)
                top.append([k, round(float(sc[j]), 4)])
                if len(top) == TOP:
                    break
        out[name] = top
    return out


def adopt(state, cands, texts2, passages2, twins, embed, measure_b, anchor_problems, qv, targets, cq, dq, gate_row, alias_candidates, say=print):
    """the loop. Returns (final state, steps)."""
    ix = state.index()
    rows, steps = targets_on(ix, qv, targets), []
    for n, (stage, kind, k) in enumerate(cands, 1):
        j, step = state.keys.index(k), {"step": n, "stage": stage, "kind": kind, "key": k}
        steps.append(step)
        mine = sorted(i for i, t in targets.items() if k in t["expected"])
        if kind == ALIAS and all(reached(rows[i]) for i in mine):               # the founder's standing limit: an alias only where a rank measured in this run still requires it
            step.update({"kept": False, "why": ["not needed: every target row of this fact is already reached"]})
            say("%02d %-8s %-48s NOT NEEDED" % (n, kind, k))
            continue
        s = state.copy()
        if kind == ALIAS:
            s.passages[j] = R.with_aliases(s.passages[j], alias_candidates[k])
        else:
            s.texts[j], s.passages[j], s.active[j] = texts2[j], passages2[j], True
            for twin, of in twins.items():
                if of == k:
                    s.texts[state.keys.index(twin)] = texts2[j]
        s.vec[j] = embed([s.passages[j]])[0]
        ix = s.index()
        b, e, after, why = measure_b(ix), anchor_problems(ix.texts), targets_on(ix, qv, targets), []
        for field, label in (("rank1_changed", "rank-1 changed on"), ("lost_correct", "a shown correct fact lost on"), ("guards_broken", "guard broken:")):
            if b[field]:
                why.append("(b) %s %s" % (label, ", ".join(x if isinstance(x, str) else x["id"] for x in b[field])))
        if e:
            why.append("(e) %d anchors no longer name one fact" % len(e))
        up = raised(rows, after)
        if kind == FACT:
            c, d = R.bar_c(ix, {k: cq[k]}), R.bar_d(ix, {k: dq[k]})
            own = R.bar_a(ix, qv, {gate_row[k]: {"expected": [k]}})["rows"][gate_row[k]]
            step.update({"own_wording_ranks": c["ranks"][k], "register_wording_ranks": d["ranks"][k], "own_gate_row": {"id": gate_row[k], **own}})
            why += [] if c["pass"] else ["(c) own wordings"]
            why += [] if d["pass"] else ["(d) register wordings"]
            why += [] if reached(own) else ["own gate row %s not reached" % gate_row[k]]
        elif not up:
            why.append("raises no target row")
        step.update({"kept": not why, "why": why, "rank1_detail": b["rank1_detail"], "targets_raised": up, "targets_fell": fell(rows, after), "target_ranks": {i: [rows[i]["rank"], after[i]["rank"]] for i in after if rows[i] != after[i]}})
        say("%02d %-8s %-48s %s" % (n, kind, k, "KEPT" if not why else "REJECTED: " + "; ".join(why)[:160]))
        if not why:
            state, rows = s, after
    return state, steps


def run(encode, v2, freeze, gate_q, inputs, recorded, run_rows, expected, probes, guards, vectors, sample=R.VECTOR_SAMPLE, twins=None):
    """-> (result, vectors of the final index or None)."""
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
        return {"STOPPED": True, "agreement": counts}, None

    new_keys, targets, multi = keys[n_old:], inputs["targets"], inputs["multi_limb"]
    rows = F._read(os.path.join(R.REPO, "scripts", "v21_index_rows.json"))["new_rows"]
    gate_row = {k: "eval_" + g for k, g in inputs["_gate_rows"].items()}
    gate = {i: expected.get(i) or [] for i in ids if i not in targets and i not in multi and i not in set(gate_row.values())}
    cq = {k: q(rows[k]["aliases"]) for k in new_keys}
    dq = {k: q(inputs["register_wordings"][k]) for k in new_keys}
    pq = [(n, v, k) for (n, _t, k), v in zip(probes, q([p[1] for p in probes]))]
    gq = [(g[0], v, g[2]) for g, v in zip(guards[0], q([g[1][len("query: "):] for g in guards[0]]))]
    controls = Controls(old, qv, gate, pq, gq)
    start = State(keys, texts, passages, vectors)
    cands = candidates(keys, n_old, changed, targets, inputs["alias_candidates"])
    final, steps = adopt(start, cands, texts2, passages2, twins or {}, embed, controls.bar_b, lambda t: F.anchor_problems(t, guards), qv, targets, cq, dq, gate_row, inputs["alias_candidates"])

    ix, kept = final.index(), [s for s in steps if s["kept"]]
    have = [k for k in new_keys if k in ix.keys]
    before, after = targets_on(old, qv, targets), targets_on(ix, qv, targets)
    e, c, d = F.anchor_problems(ix.texts, guards), R.bar_c(ix, {k: cq[k] for k in have}), R.bar_d(ix, {k: dq[k] for k in have})
    b = controls.bar_b(ix)
    bars = {"a_reported": {"reached": sum(reached(r) for r in after.values()), "of": len(after), "rows": {i: {"today": before[i], "final": after[i]} for i in sorted(after)}}, "b": b, "c": c, "d": d, "e": {"pass": not e, "problems": e},
            "f_report": R.bar_f(ix, have, c["ranks"], d["ranks"]), "multi_limb": R.multi_limb(ix, qv, multi), "PC1": R.pc1_rows(ix, qv, gate_q, multi, encode)}
    js = final.rows()
    vec = np.asarray(final.vec[js], dtype="float32")
    asked = dict(qv)
    asked.update({n: v for n, v, _k in pq})
    asked.update({"guard:" + n: v for n, v, _a in gq})
    asked.update({"%s:%s#%d" % (tag, k, n): v for tag, t in (("own", cq), ("register", dq)) for k, vs in t.items() for n, v in enumerate(vs)})
    print("KEPT %d of %d | per stage: %s" % (len(kept), len(steps), "; ".join("(%d) %d of %d" % (g, sum(s["stage"] == g for s in kept), sum(s["stage"] == g for s in steps)) for g in (1, 2, 3, 4))))
    for i, r in bars["a_reported"]["rows"].items():
        print("  target %s | rank %s -> %s | shown %s -> %s" % (i, r["today"]["rank"], r["final"]["rank"], r["today"]["shown"], r["final"]["shown"]))
    print("FINAL INDEX %d rows | (a) %d/%d reached | (b) rank-1 changed %d, correct lost %d, guards broken %d, to read %d | (c) %d/%d | (d) %d/%d | (e) %d open"
          % (len(js), bars["a_reported"]["reached"], len(after), len(b["rank1_changed"]), len(b["lost_correct"]), len(b["guards_broken"]), len(b["lost_other_to_read"]), len(have) - len(c["misses"]), len(have), len(have) - len(d["misses"]), len(have), len(e)))
    print("PC1, every limb's fact shown: %s" % {i: "%d/%d" % (sum(x["limb_shown"]), len(x["limb_shown"])) for i, x in bars["PC1"].items() if "limb_shown" in x})
    res = {"what": "v21 retrieval, per-change adoption: ids, keys, ranks, scores, hashes only", "agreement": counts, "steps": steps, "final_bars": bars, "freeze_allowed": bool(b["zero"] and not e),
           "final_index": {"keys": ix.keys, "text_sha256": [hashlib.sha256(t.encode("utf-8")).hexdigest() for t in ix.texts], "passage_sha256": [hashlib.sha256(final.passages[j].encode("utf-8")).hexdigest() for j in js],
                           "vectors_sha256": hashlib.sha256(vec.tobytes()).hexdigest(), "vectors_shape": list(vec.shape)},
           "top10": {"today": top10(old, asked), "final": top10(ix, asked)}}
    print("FREEZE ALLOWED:", res["freeze_allowed"])
    return res, vec


def load():
    """the V2 index and the first script's inputs. ValueError when a changed text has no recorded verdict."""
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
    from scripts import v21_v2_texts as T
    try:
        args = load()
    except ValueError as e:
        print("REFUSED, nothing was run or uploaded: %s" % e)
        return 4
    if encode is None:
        from sentence_transformers import SentenceTransformer
        encode = SentenceTransformer(R.EMBED_MODEL).encode
    res, vec = run(encode, *args, twins=T.TWINS)
    out_dir = out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else R.REPO)
    stopped = bool(res.get("STOPPED"))
    blob = json.dumps(res, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with open(os.path.join(out_dir, NAME.replace(".json", "_STOPPED.json") if stopped else NAME), "wb") as f:
        f.write(blob)
    if stopped:
        print("STOP: the replay does not reproduce the recorded run. Nothing was measured and NOTHING was uploaded. Relay the agreement line only.")
        return 3
    buf = io.BytesIO()
    np.save(buf, vec)
    with open(os.path.join(out_dir, VEC_NAME), "wb") as f:
        f.write(buf.getvalue())
    print("result sha256 %s" % hashlib.sha256(blob).hexdigest())
    if not upload:
        return 0
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    if not tok:
        print("no Kaggle secret here: the two files are local only, NOTHING uploaded")
        return 0
    from huggingface_hub import CommitOperationAdd, HfApi
    api = HfApi(token=tok)
    api.create_repo(R.HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    ops = [CommitOperationAdd(path_in_repo=HUB_DIR + n, path_or_fileobj=x) for n, x in ((NAME, blob), (VEC_NAME, buf.getvalue()))]
    info = api.create_commit(R.HUB_REPO, repo_type="dataset", operations=ops, commit_message="v21 retrieval, per-change adoption (keys, ranks, scores; vectors of the final index)")
    print("uploaded %s and %s in commit %s" % (HUB_DIR + NAME, VEC_NAME, str(info.oid)[:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
