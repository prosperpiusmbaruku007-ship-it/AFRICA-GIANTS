#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE V2 REPLAY'S RESULT, CHECKED, PUBLISHED AND FROZEN (founder, 2026-12-29). Offline: loads no model, embeds nothing, and writes no SERVED index (the regen does that, later).

    python scripts/v21_index_final.py            # (re)write the change list, the review sheet and the step table
    python scripts/v21_index_final.py --freeze   # write scripts/v21_index_frozen.json; refused unless the founder's verdict AGREE is recorded on all 20 rows
    python scripts/v21_index_final.py --check    # exit 1 if a file is not what the committed result gives

`final_rows()` rebuilds the final index from this repository (approved texts, approved alias lines, landed vectors) and refuses unless every text, passage and untouched vector is the one the result file names.
A sheet that holds a verdict is never rewritten."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
D = os.path.join(REPO, "eval", "controls", "v21_phase1")
RESULT, VECTORS, NOTES = os.path.join(D, "retrieval_replay_v21_v2.json"), os.path.join(D, "retrieval_replay_v21_v2_vectors.npy"), os.path.join(D, "v2_reading_notes.json")
RESULT_SHA = "e5fce0c9f0404f02254e71e0dd8ba099166b9b75e601f19ff1f01686890170c6"
VECTOR_FILE_SHA = "23556c3f08538ebf00e8bf540058dc5d12a78c0d1477ef5e09cafe7b3b88a980"
CHANGES = os.path.join(REPO, "docs", "v21_index_final_changes.json")
SHEET = os.path.join(REPO, "docs", "review", "v21_v2_to_read.md")
FROZEN = os.path.join(HERE, "v21_index_frozen.json")
AGREE = "AGREE (founder with the advisor, 2026-12-29)"
STEPS = os.path.join(REPO, "docs", "v21_v2_steps.md")


def _path():
    for p in (REPO, HERE, D):
        if p not in sys.path:
            sys.path.insert(0, p)


def sha(b):
    return hashlib.sha256(b.encode("utf-8") if isinstance(b, str) else b).hexdigest()


def _bytes(p, want):
    with open(p, "rb") as f:
        b = f.read()
    if sha(b) != want:
        raise ValueError("%s is not the file the founder relayed" % os.path.basename(p))
    return b


def result():
    return json.loads(_bytes(RESULT, RESULT_SHA))


def vectors(res=None):
    import numpy as np
    v = np.load(io.BytesIO(_bytes(VECTORS, VECTOR_FILE_SHA)), allow_pickle=False)
    f = (res or result())["final_index"]
    if list(v.shape) != f["vectors_shape"] or str(v.dtype) != "float32" or sha(v.tobytes()) != f["vectors_sha256"]:
        raise ValueError("the vectors are not the ones the result names")
    return v


def kept(res, kind):
    return [s["key"] for s in res["steps"] if s["kept"] and s["kind"] == kind]


def load():
    """(result, all 396 keys, {key: text of today or of 2026-12-28}, {key: V2 text}, final [(key, text, passage)], replay inputs)."""
    _path()
    import numpy as np
    import replay_retrieval_v21 as R
    import replay_retrieval_v21_v2 as V
    res = result()
    (_k, t2, p2, _c), (keys, t1, p1), gate_q, inputs, _rec, _run, _exp, probes, guards, landed = V.load()
    texts, facts, aliases = set(kept(res, "text")), set(kept(res, "new fact")), set(kept(res, "alias"))
    v, f, out, bad = vectors(res), res["final_index"], [], []
    want = [k for j, k in enumerate(keys) if j < len(landed) or k in facts]
    if want != f["keys"]:
        raise ValueError("the final index does not hold the rows its steps kept")
    for n, k in enumerate(want):
        j = keys.index(k)
        t, p = (t2[j], p2[j]) if k in texts | facts else (t1[j], p1[j])
        if k in aliases:
            p = R.with_aliases(p, inputs["alias_candidates"][k])
        if sha(t) != f["text_sha256"][n] or sha(p) != f["passage_sha256"][n]:
            bad.append(k)
        if k not in texts | facts | aliases and not np.array_equal(landed[j].astype("float32"), v[n]):
            bad.append(k + " (vector)")
        out.append((k, t, p))
    if bad:
        raise ValueError("not the index the result names: %s" % ", ".join(bad))
    ask = dict(gate_q)
    ask.update({n: t for n, t, _x in probes})
    ask.update({"guard:" + g[0]: g[1][len("query: "):] for g in guards[0]})
    return {"res": res, "keys": keys, "old": dict(zip(keys, t1)), "v2": dict(zip(keys, t2)), "final": out, "ask": ask, "inputs": inputs}


def final_rows():
    return load()["final"]


def shown(top, text):
    """production's selection, from the stored top 10."""
    _path()
    from chike.core_v2 import phrase as PH
    back = {}
    for k, _s in top[:4]:
        back.setdefault(text[k], k)
    return [back[t] for t in PH.select_facts([(text[k], s) for k, s in top[:4]], PH.DEFAULT_MIN_SCORE)[0]]


def changes(L=None):
    L = L or load()
    res, old, v2 = L["res"], L["old"], L["v2"]
    landed = set(L["keys"][:383])
    from scripts import v21_v2_texts as T
    waiting = json.load(io.open(T.WAITING, encoding="utf-8"))["keys"]
    kt, kf = kept(res, "text"), kept(res, "new fact")
    why = {(s["kind"], s["key"]): "; ".join(s["why"]) for s in res["steps"]}
    rej_t = [s["key"] for s in res["steps"] if s["kind"] == "text" and not s["kept"]]
    rej_f = [s["key"] for s in res["steps"] if s["kind"] == "new fact" and not s["kept"]]
    twins = [k for k, of in T.TWINS.items() if of in rej_t]
    rest = [k for k in waiting if k in landed and k not in kt + rej_t + twins]
    return {"_what": "GENERATED by scripts/v21_index_final.py from the V2 replay (result sha256 %s). For sessions T3 and T4. Hashes are sha256 of the served text." % RESULT_SHA,
            "status": "FROZEN 2026-12-29: final. The index is scripts/v21_index_frozen.json" if os.path.exists(FROZEN) else "NOT FROZEN: waits for the founder's verdicts in docs/review/v21_v2_to_read.md. A verdict can still take a change out, so check this field before the final assembly.",
            "a_kept_changed_texts": {"rule": "rows that show one of these re-render with the new text. Kind `new fact`: it is in the v21 index, and `text_changed_since_2026_12_28` says whether its first approved wording was replaced.",
                                     "facts": {**{k: {"kind": "text", "old_text_sha256": sha(old[k]), "new_text_sha256": sha(v2[k])} for k in kt},
                                               **{k: {"kind": "new fact", "text_changed_since_2026_12_28": old[k] != v2[k], "old_text_sha256": sha(old[k]), "new_text_sha256": sha(v2[k])} for k in kf}}},
            "b_rejected_changes_old_text_stays": {"rule": "these facts keep today's text: rows that show them are released unchanged. `no_change_drafted` were on the waiting list only as a precaution.",
                                                  "facts": {**{k: {"text_sha256": sha(old[k]), "why": why[("text", k)]} for k in rej_t}, **{k: {"text_sha256": sha(old[k]), "why": "shares its text with " + T.TWINS[k]} for k in twins}},
                                                  "no_change_drafted": {k: {"text_sha256": sha(old[k])} for k in rest}},
            "c_rejected_new_facts": {"rule": "NOT in the v21 index: a row or DEV item that needs one is dropped and replaced. Both wordings are listed so a row can be found by its text.",
                                     "facts": {k: {"text_sha256": sorted({sha(old[k]), sha(v2[k])}), "why": why[("new fact", k)]} for k in rej_f}},
            "note": "Alias lines are retrieval only: they are never served and touch no row."}


def sheet(L=None):
    L = L or load()
    res, notes = L["res"], json.load(io.open(NOTES, encoding="utf-8"))
    new = {k: t for k, t, _p in L["final"]}
    lost = {x["id"]: x["keys"] for x in res["final_bars"]["b"]["lost_other_to_read"]}
    gained = {x["id"]: x["keys"] for x in res["final_bars"]["b"]["gained"]}
    assert set(notes) == set(lost)
    count = {w: sum(n[0] == w for n in notes.values()) for w in ("better", "harmless", "LOOK")}
    order = sorted(lost, key=lambda i: (("LOOK", "better", "harmless").index(notes[i][0]), list(lost).index(i)))
    out = ["# v21: the 20 rows to read before the index is frozen (2026-12-29)", "",
           "Generated by `scripts/v21_index_final.py` from the V2 replay. On these questions a fact that is shown today is no longer shown, and that fact was never recorded as the right one (a lost right fact would have rejected the change).", "",
           "**The assistant's reading: %d harmless, %d better, %d to look at.** The first fact is the same on all 20. For each row write **AGREE**, or say what is wrong. **The index is not frozen until these are answered.**" % (count["harmless"], count["better"], count["LOOK"]), "",
           "Up to 3 facts are shown to the model per question, in this order. The full text of every fact that left or came in is at the end.", ""]
    used = []
    for n, i in enumerate(order, 1):
        t, f = res["top10"]["today"][i], res["top10"]["final"][i]
        a, b = shown(t, L["old"]), shown(f, new)
        assert a[0] == b[0] and set(a) - set(b) == set(lost[i]) and set(b) - set(a) == set(gained[i])
        used += [k for k in lost[i] + gained[i] if k not in used]
        out += ["## %d. `%s`: %s" % (n, i, notes[i][0]), "", "**Question:** " + L["ask"][i], "", "- **Left:** " + ", ".join("`%s`" % k for k in lost[i]), "- **Came in:** " + ", ".join("`%s`" % k for k in gained[i]),
                "- **Shown now:** " + ", ".join("`%s`" % k for k in b), "- **Reading:** " + notes[i][1], "- **Verdict:** ", ""]
    out += ["## The facts named above", ""]
    out += ["- `%s`: %s" % (k, new.get(k) or L["old"][k]) for k in sorted(used)]
    return "\n".join(out) + "\n"


def open_verdicts(L):
    """the rows of the sheet without the founder's AGREE. ValueError when anything but the verdicts differs from what the result gives."""
    import re
    cur = io.open(SHEET, encoding="utf-8").read()
    if re.sub(r"(?m)^- \*\*Verdict:\*\*.*$", "- **Verdict:** ", cur) != sheet(L):
        raise ValueError("the review sheet is not the one this result gives")
    return [i for i, v in re.findall(r"(?ms)^## \d+\. `(.+?)`.*?^- \*\*Verdict:\*\*(.*?)$", cur) if not v.strip().startswith(AGREE)]


def frozen(L=None):
    """the v21 index, pinned. Refuses while a verdict is open or bar (b) or (e) does not hold."""
    L = L or load()
    left = open_verdicts(L)
    if left:
        raise ValueError("NOT FROZEN: no founder's AGREE on %s" % ", ".join(left))
    from scripts import v21_index_freeze as F
    res, rows = L["res"], L["final"]
    bad = F.anchor_problems([t for _k, t, _p in rows])
    if bad or not (res["freeze_allowed"] and res["final_bars"]["b"]["zero"]):
        raise ValueError("NOT FROZEN: a bar does not hold on the final index")
    return {"_what": "GENERATED by scripts/v21_index_final.py --freeze; do not edit. THE v21 INDEX: exact served texts, with the vectors beside them. It replaces the PLAN in scripts/v21_index_freeze.json, which stays as the input the two replays ran on. "
                     "NOT a served index: nothing live reads it until the regen.",
            "status": "FROZEN 2026-12-29", "verdicts": "founder with the advisor, 2026-12-29: AGREE on all 20 rows of docs/review/v21_v2_to_read.md",
            "counts": {"rows": len(rows), "landed_v20_1": F.N_OLD, "new_v21": len(rows) - F.N_OLD, "changed_texts": len(kept(res, "text")), "alias_lines": len(kept(res, "alias"))},
            "text_sha256": sha("\n".join(t for _k, t, _p in rows)), "passages_sha256": sha("\n".join(p for _k, _t, p in rows)),
            "vectors": {"file": os.path.relpath(VECTORS, REPO).replace(os.sep, "/"), "file_sha256": VECTOR_FILE_SHA, "values_sha256": res["final_index"]["vectors_sha256"], "shape": res["final_index"]["vectors_shape"], "dtype": "float32",
                        "model": "intfloat/multilingual-e5-base", "normalised": "at read time (L2)"},
            "source_result": {"file": os.path.relpath(RESULT, REPO).replace(os.sep, "/"), "sha256": RESULT_SHA},
            "rows": [{"row": n, "key": k, "text": t, "text_sha256": sha(t), "passage_sha256": sha(p)} for n, (k, t, p) in enumerate(rows)]}


def load_frozen(path=None):
    """(keys, texts, vectors) for a build. Needs only the frozen file and the vectors; refuses when either moved."""
    d = json.load(io.open(path or FROZEN, encoding="utf-8"))
    ts = [r["text"] for r in d["rows"]]
    if not d["status"].startswith("FROZEN") or len(ts) != d["counts"]["rows"] or sha("\n".join(ts)) != d["text_sha256"] or any(sha(t) != r["text_sha256"] for t, r in zip(ts, d["rows"])):
        raise ValueError("scripts/v21_index_frozen.json is not the frozen index")
    v = vectors()
    if d["vectors"]["file_sha256"] != VECTOR_FILE_SHA or len(v) != len(ts):
        raise ValueError("the vectors are not the frozen ones")
    return [r["key"] for r in d["rows"]], ts, v


def steps(L=None):
    res = (L or {}).get("res") or result()
    out = ["# v21 V2 replay: the 54 steps (2026-12-29)", "", "Generated by `scripts/v21_index_final.py`. Reasons are the replay's own words. `raised` / `fell`: target rows whose fact moved up / down at that step.", "", "| step | kind | fact | result | why | raised | fell |", "|---|---|---|---|---|---|---|"]
    for s in res["steps"]:
        out.append("| %d | %s | `%s` | %s | %s | %s | %s |" % (s["step"], s["kind"], s["key"], "**KEPT**" if s["kept"] else "rejected", "; ".join(s["why"]) or "-", ", ".join(s.get("targets_raised", [])) or "-", ", ".join(s.get("targets_fell", [])) or "-"))
    return "\n".join(out) + "\n"


def main(argv=None):
    sys.path.insert(0, os.path.join(HERE, "qwen17"))
    from v21_g0 import require_g0              # noqa: E402
    require_g0()
    argv = sys.argv[1:] if argv is None else argv
    L = load()
    from scripts import v21_v2_texts as T
    has_verdicts = T.has_verdicts
    if "--freeze" in argv or os.path.exists(FROZEN):
        try:
            s = json.dumps(frozen(L), ensure_ascii=False, indent=1) + "\n"
        except ValueError as e:
            print("REFUSED: %s" % e)
            return 1
        if os.path.exists(FROZEN) and io.open(FROZEN, encoding="utf-8").read() != s:
            print("REFUSED: scripts/v21_index_frozen.json is not what the result gives. A frozen index is never rewritten")
            return 1
        if not os.path.exists(FROZEN):
            io.open(FROZEN, "w", encoding="utf-8", newline="\n").write(s)
            print("FROZEN: wrote", os.path.relpath(FROZEN, REPO))
    for p, s in {CHANGES: json.dumps(changes(L), ensure_ascii=False, indent=1) + "\n", SHEET: sheet(L), STEPS: steps(L), T.WAITING: T.dump(T.waiting())}.items():
        cur = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        if p == SHEET and has_verdicts(cur):
            print("the review sheet holds verdicts: not rewritten")
        elif "--check" in argv:
            if cur != s:
                print("%s is not what the result gives: rerun scripts/v21_index_final.py" % os.path.relpath(p, REPO))
                return 1
        else:
            io.open(p, "w", encoding="utf-8", newline="\n").write(s)
            print("wrote", os.path.relpath(p, REPO))
    print("final index: %d rows, every text, passage and untouched vector is the result's" % len(L["final"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
