# -*- coding: utf-8 -*-
"""THE TOP-UP STOP DIAGNOSIS, applied MECHANICALLY (docs/decisions/2026-12-12_topup_stop_diagnosis_rule.md, committed before any per-row loss existed).

    python scripts/qwen17/topup_stop_apply_rule.py <diagnostic report.json> [--write]   # prints the verdict and the numbers behind it; exit 0 STALE_YARDSTICK / FORGETTING, 2 CANNOT_EVALUATE
    --write  also writes eval/results/topup_stop_verdict_2026_12_12.json (the file the two follow-up notebooks read: a notebook refuses unless its branch is the one named there)

Also holds the pure row selection shared with the Kaggle worker (select_rows) so the notebook and the rule can never read different rows. Importing this module does nothing (R40); it never imports torch."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
CONFLICTS = os.path.join(REPO, "eval", "results", "topup_stop_conflicts_2026_12_12.json")
CONFLICTS_SHA256 = "5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145"      # the Step-1 file, committed before any loss
SLICE_N, NEW_N = 150, 300
SLICE_IDS_SHA256 = "fe7780a2e044c8ff8512e675072bae7233c75eb03fcbcfa5402e8f8c70dac00f"
# thresholds of the pre-registered rule: never edited after results
RECORDED = {"ckpt1400": 0.06662, "v18ck200": 0.08805454522371292}
REPRO_TOL = 0.003
CONFLICT_SHARE = 0.75
CLEAN_MARGIN = 0.02
ORIGINAL_STOP = 0.0866
V18_CK200_REVISION = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"
CK1400_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"


def _rows(p):
    with io.open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def ids_sha256(ids):
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()


def select_rows(repo=REPO):
    """-> (slice_rows, new_rows). slice = the first 150 rows of datasets/qwen17/valid.jsonl (the worker's eval slice); new = the 300 rows of datasets/qwen17_v18/valid.jsonl with id q18_*, ordered by sha256(id)."""
    old = _rows(os.path.join(repo, "datasets", "qwen17", "valid.jsonl"))
    sl = old[:SLICE_N]
    assert ids_sha256([r["id"] for r in sl]) == SLICE_IDS_SHA256, "the stop slice is not the pinned first 150 rows of the v17 valid split"
    new = sorted((r for r in _rows(os.path.join(repo, "datasets", "qwen17_v18", "valid.jsonl")) if str(r["id"]).startswith("q18_")), key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest())[:NEW_N]
    assert len(new) == NEW_N
    return sl, new


def clean_ids(conflicts_path=CONFLICTS):
    raw = open(conflicts_path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == CONFLICTS_SHA256, "the Step-1 conflict file changed after the rule was written"
    d = json.loads(raw.decode("utf-8"))
    sl = [o for o in d["rows_detail"] if o["in_slice"]]
    return [o["id"] for o in sl if o["verdict"] == "CLEAN"], [o["id"] for o in sl if o["verdict"] == "CONFLICT"]


def _mean(xs):
    return sum(xs) / len(xs)


def apply_rule(losses, clean, conflict, repro_tol=REPRO_TOL):
    """losses = {'ckpt1400': {id: loss}, 'v18ck200': {id: loss}} over the 150 slice rows (and optionally the new rows, ignored here). Returns the verdict dict (no side effects)."""
    ids = clean + conflict
    out = {"verdict": None, "reasons": []}
    a, b = losses.get("ckpt1400") or {}, losses.get("v18ck200") or {}
    missing = [i for i in ids if i not in a or i not in b]
    if len(ids) != SLICE_N or missing:
        out.update(verdict="CANNOT_EVALUATE", reasons=["fewer than %d slice rows have a loss under both adapters (%d missing)" % (SLICE_N, len(missing))])
        return out
    m1400, m200 = _mean([a[i] for i in ids]), _mean([b[i] for i in ids])
    out.update(mean_all_1400=m1400, mean_all_200=m200)
    for name, m in (("ckpt1400", m1400), ("v18ck200", m200)):
        if abs(m - RECORDED[name]) > repro_tol:
            out["reasons"].append("reproduction gate: %s row-mean %.5f differs from the recorded %.5f by more than %.3f" % (name, m, RECORDED[name], repro_tol))
    D = {i: b[i] - a[i] for i in ids}
    inc = sum(D.values())
    out["increase"] = inc
    if inc <= 0:
        out["reasons"].append("the total increase is not positive (%.5f)" % inc)
    if out["reasons"]:
        out["verdict"] = "CANNOT_EVALUATE"
        return out
    share = sum(D[i] for i in conflict) / inc
    c1400, c200 = _mean([a[i] for i in clean]), _mean([b[i] for i in clean])
    out.update(conflict_share=share, clean_n=len(clean), conflict_n=len(conflict), clean_mean_1400=c1400, clean_mean_200=c200, clean_margin=c200 - c1400,
               conflict_mean_1400=_mean([a[i] for i in conflict]) if conflict else None, conflict_mean_200=_mean([b[i] for i in conflict]) if conflict else None)
    cond_a, cond_b = share >= CONFLICT_SHARE, c200 <= c1400 + CLEAN_MARGIN
    out["cond_a_share_ge_75pct"], out["cond_b_clean_within_0.02"] = cond_a, cond_b
    if cond_a and cond_b:
        out.update(verdict="STALE_YARDSTICK", clean_stop_value=c1400 + CLEAN_MARGIN, clean1400=c1400,
                   next="resume from checkpoint-200 (%s) with the CLEAN-slice stop rule: eval_loss on the %d CLEAN slice rows <= %.5f, every 200 steps" % (V18_CK200_REVISION, len(clean), c1400 + CLEAN_MARGIN))
    else:
        out.update(verdict="FORGETTING", next="ONE restart from checkpoint-1400 (%s) at LR 2e-5 into checkpoints_v18b/ and adapter_v18b, original stop rule %.4f on the full 150 slice; if it also stops: STOP and report" % (CK1400_REVISION, ORIGINAL_STOP))
    return out


def info_new_rows(losses, new_ids):
    a, b = losses.get("ckpt1400") or {}, losses.get("v18ck200") or {}
    ids = [i for i in new_ids if i in a and i in b]
    return {"n": len(ids), "mean_1400": _mean([a[i] for i in ids]) if ids else None, "mean_200": _mean([b[i] for i in ids]) if ids else None}


def losses_from_report(rep):
    """rep = the diagnostic report: {'adapters': {'ckpt1400': {'rows': {id: {'loss':..}}}, 'v18ck200': {...}}}."""
    return {k: {i: v["loss"] for i, v in (rep["adapters"][k].get("rows") or {}).items()} for k in ("ckpt1400", "v18ck200") if k in rep.get("adapters", {})}


VERDICT_OUT = os.path.join(REPO, "eval", "results", "topup_stop_verdict_2026_12_12.json")


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw = open(argv[0], "rb").read()
    rep = json.loads(raw.decode("utf-8"))
    assert rep.get("revisions") == {"ckpt1400": CK1400_REVISION, "v18ck200": V18_CK200_REVISION} and rep.get("slice_ids_sha256") == SLICE_IDS_SHA256, "the report is not about the pinned adapters and the pinned slice"
    losses = losses_from_report(rep)
    clean, conflict = clean_ids()
    res = apply_rule(losses, clean, conflict)
    _, new = select_rows()
    res["information_only_new_v18_valid_rows"] = info_new_rows(losses, [r["id"] for r in new])
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if "--write" in argv and res["verdict"] != "CANNOT_EVALUATE":
        out = dict(res, report_sha256=hashlib.sha256(raw).hexdigest(), conflicts_sha256=CONFLICTS_SHA256, clean_ids=clean)
        with io.open(VERDICT_OUT, "w", encoding="utf-8", newline=chr(10)) as f:
            json.dump(out, f, indent=1, ensure_ascii=False)
        print("wrote", VERDICT_OUT)
    return 2 if res["verdict"] == "CANNOT_EVALUATE" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
