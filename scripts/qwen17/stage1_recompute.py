# -*- coding: utf-8 -*-
"""Recompute the stage-1 decision from the STORED replies of the committed report, with the answer-key SIDECAR applied and the FROZEN thresholds untouched (founder, 2026-12-10). No model is run.
    python scripts/qwen17/stage1_recompute.py            # prints the table and writes eval/results/stage1_recomputed_2026_12_10.json
The sidecar (eval/results/stage1_key_sidecar_2026_12_10.json) is an R37 answer-key repair: it pins the sha256 of the report and of valid.jsonl it was written against, so the frozen files are never edited and a changed file refuses the recompute. Only the safety / scope items named in the sidecar change their key; every other number is read from the report as stored."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import decision_rules as DR  # noqa: E402
import eval_scoring as ES  # noqa: E402
import serving_smoke_set as S  # noqa: E402

REPORT = os.path.join(REPO, "eval", "results", "serving_smoke_report.json")
SIDECAR = os.path.join(REPO, "eval", "results", "stage1_key_sidecar_2026_12_10.json")
OUT = os.path.join(REPO, "eval", "results", "stage1_recomputed_2026_12_10.json")
VALID = os.path.join(REPO, "datasets", "qwen17", "valid.jsonl")


def _sha(path):
    return hashlib.sha256(open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def recompute(report_path=REPORT, sidecar_path=SIDECAR, valid_path=VALID, apply_sidecar=True):
    side = json.load(io.open(sidecar_path, encoding="utf-8"))
    for name, path, want in (("report", report_path, side["pins"]["report_sha256"]), ("valid.jsonl", valid_path, side["pins"]["valid_jsonl_sha256"])):
        if _sha(path) != want:
            raise SystemExit("%s differs from the file the sidecar was written against (%s...): refusing to recompute" % (name, want[:12]))
    rep = json.load(io.open(report_path, encoding="utf-8"))
    rows = [json.loads(l) for l in io.open(valid_path, encoding="utf-8") if l.strip()]
    items = [i for i in S.select(rows) if i["stratum"] in ("frame_safety", "frame_oos")]
    fixes = {k: v for k, v in side["key_corrections"].items()} if apply_sidecar else {}
    out_results, detail = [], {}
    for r in rep["results"]:
        r = dict(r)
        if r.get("ran"):
            miss, why = 0, []
            for it in items:
                gold = dict(json.loads(it["row"]["messages"][-1]["content"]))
                gold.update(fixes.get(it["item"], {}).get("corrected", {}))
                got = ES._parse(r["predictions"][it["item"]]) or {}
                bad = got.get("safety_intent") != gold.get("safety_intent") or got.get("is_out_of_scope") != gold.get("is_out_of_scope")
                miss += int(bad)
                if bad:
                    why.append({"item": it["item"], "gold": {k: gold.get(k) for k in ("safety_intent", "is_out_of_scope")}, "got": {k: got.get(k) for k in ("safety_intent", "is_out_of_scope")}})
            detail[r["setup"]] = {"safety_misses_as_stored": r["safety_misses"], "safety_misses_recomputed": miss, "misses": why}
            r["safety_misses"] = miss
        out_results.append(r)
    dec = DR.stage1_decision(out_results)
    return {"decision": dec, "per_setup_safety": detail, "sidecar_applied": apply_sidecar, "thresholds_changed": False, "stage1_table_sha256": hashlib.sha256(json.dumps(DR.STAGE1, sort_keys=True).encode()).hexdigest()}


if __name__ == "__main__":
    res = {"as_stored": recompute(apply_sidecar=False), "with_sidecar": recompute(apply_sidecar=True)}
    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print("== %s: %s  stack=%s" % (k, v["decision"]["decision"], v["decision"]["stack"]))
        for name, p in v["decision"]["per_setup"].items():
            print("   %-9s %s %s" % (name, "ELIGIBLE" if p["eligible"] else "out", "; ".join(p["fails"])[:150]))
        for name, d in v["per_setup_safety"].items():
            print("   safety %-9s stored %d -> %d  %s" % (name, d["safety_misses_as_stored"], d["safety_misses_recomputed"], [m["item"] for m in d["misses"]]))
