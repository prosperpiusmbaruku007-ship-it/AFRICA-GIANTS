# -*- coding: utf-8 -*-
"""v19 plan item 4 (founder, 2026-12-16): MECHANICAL re-label of the 379 old CONFLICT valid rows under the v18 audit rules. No hand edit, no reading of predictions.

    python scripts/qwen17/relabel_old_conflicts.py [--out DIR]

Input (both sha256-pinned below; the script refuses if either differs):
  datasets/qwen17/valid.jsonl                              (1,520 old v17 valid rows; the original is NEVER modified)
  eval/results/topup_stop_conflicts_2026_12_12.json        (the flags, written 2026-12-12 BEFORE any per-row loss; this script reads only `id`, `verdict` and the rule names)
Output (a SIDECAR; the original valid.jsonl is untouched):
  datasets/qwen17_v18/valid_relabel_2026_12_15.jsonl       CLEAN rows as they were + each CONFLICT row's re-derived row; rows that cannot be re-derived are EXCLUDED and listed in the report
  datasets/qwen17_v18/valid_relabel_report_2026_12_15.json per-rule counts, the excluded ids, the script's own sha

THE RULE (fixed before the first run; every step is the v18 builder / audit module's OWN function, none is new wording):
  RETIRED            -> EXCLUDED (the row states a retired fact: the 0.3% service levy, the Cap.106 market citation, the retired S1 wording).
  any other flag     -> the reply is RE-DERIVED as the builder derives a target: the shown fact that best supports the old reply (word overlap) is cut to the sentences that answer the ask by `build_dataset.tailor(fact, ask_type,
                        polar, question)` (verbatim sentences, so A17 grounding holds by construction); the row's own lead (Ndiyo./Hapana.) and its own S1 tail ("Sina taarifa kuhusu ...") are kept; `v18_ground.fix_lead` repairs the lead
                        (A18); `v18_ground.where_url` / `where_sentence` add the address of a WHERE question (A19). A row that is not a covering answer, or has no shown fact, cannot be re-derived: EXCLUDED.
  THEN every re-derived row is audited again with the SAME checks as the 2026-12-12 flagging (A1-A19 minus A14, old-valid exemptions OFF, plus the retired-text tests): CLEAN -> kept (re-labelled); any flag left -> EXCLUDED as unrecoverable (listed).
  `covers` is never flipped by this script: a row whose answer the builder cannot ground is excluded, not turned into an abstention.
"""
import argparse
import copy
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)

VALID = os.path.join(REPO, "datasets", "qwen17", "valid.jsonl")
VALID_SHA = "e742afdb537e8bef29b920fe84dce987af045615225d005c598c81e913603456"
CONFL = os.path.join(REPO, "eval", "results", "topup_stop_conflicts_2026_12_12.json")
CONFL_SHA = "5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145"
OUT_DIR = os.path.join(REPO, "datasets", "qwen17_v18")
OUT_ROWS = "valid_relabel_2026_12_15.jsonl"
OUT_REPORT = "valid_relabel_report_2026_12_15.json"
ORDER = ["RETIRED", "A17", "A18", "A19", "A12", "A10", "A4"]


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _tidy(s):
    s = re.sub(r"\s+", " ", s or "").strip()
    s = re.sub(r"\s+([.,;:])", r"\1", s)
    s = re.sub(r"^[\s,;:.\-]+", "", s)
    s = re.sub(r"([.,;:])\1+", r"\1", s)
    s = re.sub(r"[,;:]\s*$", "", s)
    if s and s[-1] not in ".!?)\"":
        s += "."
    return s


def _rewrite(r, answer, covers):
    out = copy.deepcopy(r)
    out["answer"], out["covers"] = answer, covers
    for m in out["messages"]:
        if m["role"] == "assistant":
            m["content"] = json.dumps({"covers": covers, "answer": answer}, ensure_ascii=False)
    return out


def derive(r, flags, B, GRD, AD):
    """-> ([(new_row, via), ...] | None, note); candidates in a FIXED order, the first one the re-audit calls CLEAN is kept. Pure over (row, flags); `None` = excluded. The reply is RE-DERIVED the way the v18 builder derives a target: the sentences of the shown fact that answers the ask (`build_dataset.tailor`), verbatim, with
    the row's own lead and its own S1 tail kept; then the lead repair (A18) and the where-sentence (A19) the builder applies. Nothing is composed; a row the derivation cannot make CLEAN is excluded by the re-audit."""
    ans, covers = r["answer"], bool(r.get("covers"))
    facts, q = r.get("facts") or [], r["question"]
    if "RETIRED" in flags:
        return None, "retired"
    if not covers or not facts:
        return None, "no_covering_answer_to_rederive"
    lead, rest = AD._lead_split(ans)
    tail_m = re.search(r"\s*Sina taarifa kuhusu [^.]+\.", rest)
    s1 = tail_m.group(0).strip() if tail_m else ""
    core_old = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest).strip()
    rw = B._words6(core_old)
    src = max(facts, key=lambda f: len(B._words6(f) & rw))
    ask = r.get("ask_type") or "other"
    polar = bool(lead)
    sid = r.get("source") or ""
    cands = []
    if sid in B.SOURCES and "+" not in sid:                              # (1) the builder's own target for a pinned statement: its verified text, cut to the ask
        cands.append((B.target_for(sid, ask, lead if polar else None, q), B.sentences(B.SOURCES[sid]["text"]), "statement"))
    core = B.tailor(src, ask, polar=polar, question=q)                  # (2) the sentences of the shown fact that answer the ask, verbatim
    cands.append((((lead + " " + core) if (lead and not B.SELF_LEADING.search(core)) else core), B.sentences(src), "shown_fact"))
    out = []
    for new, st_sents, via in cands:
        if s1:
            new = new.rstrip() + " " + s1
        if lead:
            new, _ = GRD.fix_lead(q, new, st_sents, B.DEPENDENT_OPENER)
        u = GRD.where_url(q, facts)
        if u and u not in new:
            new = new.rstrip() + " " + GRD.where_sentence(u)
        new = _tidy(new)
        if new != r["answer"]:
            out.append((_rewrite(r, new, True), via))
    return (out or None), ("answer_changed" if out else "no_change")


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DIR)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    assert _sha(VALID) == VALID_SHA, "valid.jsonl is not the pinned v17 valid file"
    assert _sha(CONFL) == CONFL_SHA, "the conflicts file is not the pinned one"
    import audit_dataset as AD
    import build_dataset as B
    import v18_ground as GRD
    import v18_fill as FILL
    AD._old_valid_ids = lambda: set()
    rows = [json.loads(l) for l in io.open(VALID, encoding="utf-8") if l.strip()]
    conf = json.load(io.open(CONFL, encoding="utf-8"))
    flags_by = {x["id"]: sorted({f["rule"] for f in x["flags"]}, key=ORDER.index) for x in conf["rows_detail"] if x["verdict"] == "CONFLICT"}
    checks = [(n, f) for n, f in AD.CHECKS if not n.startswith("A14")]
    kept, excl, counts = [], [], {"rows": len(rows), "conflict": len(flags_by), "clean_kept_as_is": 0, "relabelled_answer_changed": 0, "relabelled_covers_flipped": 0, "excluded": 0}
    per_rule = {k: {"flagged": 0, "answer_changed": 0, "covers_flipped": 0, "excluded": 0} for k in ORDER}
    for r in rows:
        fl = flags_by.get(r["id"])
        if not fl:
            kept.append(r)
            counts["clean_kept_as_is"] += 1
            continue
        for k in fl:
            per_rule[k]["flagged"] += 1
        cands, note = derive(r, fl, B, GRD, AD)
        why, new = None, None
        if not cands:
            why = note
        else:
            fails = []
            for cand, via in cands:
                left = []
                for n, f in checks:
                    try:
                        left += [n.split("_")[0] for _ in f(cand, B)]
                    except Exception:                                         # noqa: BLE001
                        left.append("RAISED:" + n.split("_")[0])
                blob = (cand.get("answer") or "") + " " + " ".join(cand.get("facts") or [])
                if FILL.states_old_levy(blob) or FILL.MARKET_OLD in blob or "Sina taarifa ya sehemu ya pili" in blob:
                    left.append("RETIRED")
                if not left:
                    new = cand
                    counts["via_" + via] = counts.get("via_" + via, 0) + 1
                    break
                fails.append(via + ":" + ",".join(sorted(set(left))))
            if new is None:
                why = "unrecoverable:" + "|".join(fails)
        if why:
            excl.append({"id": r["id"], "flags": fl, "why": why})
            counts["excluded"] += 1
            for k in fl:
                per_rule[k]["excluded"] += 1
        else:
            kept.append(new)
            if note == "flipped_covers":
                counts["relabelled_covers_flipped"] += 1
                for k in fl:
                    per_rule[k]["covers_flipped"] += 1
            else:
                counts["relabelled_answer_changed"] += 1
                for k in fl:
                    per_rule[k]["answer_changed"] += 1
    rep = {"_what": "v19 plan item 4: mechanical re-label of the old CONFLICT valid rows (method in the script docstring and docs/decisions/2026-12-16_valid_relabel_method.md)",
           "valid_sha256": VALID_SHA, "conflicts_sha256": CONFL_SHA, "script_sha256": _sha(os.path.abspath(__file__)),
           "counts": counts, "per_rule": per_rule, "excluded": excl, "n_sidecar_rows": len(kept)}
    if a.dry:
        print(json.dumps({k: rep[k] for k in ("counts", "per_rule", "n_sidecar_rows")}, indent=1))
        print("excluded sample:", excl[:3])
        return 0
    os.makedirs(a.out, exist_ok=True)
    p = os.path.join(a.out, OUT_ROWS)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    rep["sidecar_sha256"] = _sha(p)
    with io.open(os.path.join(a.out, OUT_REPORT), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: rep[k] for k in ("counts", "per_rule", "n_sidecar_rows", "sidecar_sha256")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
