# -*- coding: utf-8 -*-
"""THE COVERS GATE ON THE SUITE'S FACT-PATH TURNS, LIVE (founder, 2026-12-04). The offline CP4 runner has no retrieval index, so the covers gate cannot run in it. The gate can only change a turn that ends on the plain v1
`fact` path; the 62 such turns of suite v2 (taken from eval/results/core_cp4_suite_v2suite_20261204.json) are asked LIVE through the deployed handler entry (eval/conversation/live_entry.py: v2, covers ON, phrase OFF, select OFF),
each as a STANDALONE message (an empty session; a later turn of a conversation loses its context, stated), and scored with the SAME classifier and grade as the CP4 runner. Artifact written after EVERY row; resumable.
    python eval/core_v2/covers_on_fact_rows_2026_12_04.py"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
sys.path.insert(0, REPO)
from live_entry import run_like_handler  # noqa: E402
sys.argv = [sys.argv[0]]                                   # cp4_run reads argv at import: keep it on suite v1 defaults
sys.path.insert(0, HERE)
import cp4_run as C  # noqa: E402

SRC = os.path.join(REPO, "eval", "results", "core_cp4_suite_v2suite_20261204.json")
OUT = os.path.join(REPO, "eval", "results", "covers_on_fact_rows_2026_12_04.json")


def main():
    import modal
    m = modal.Cls.from_name("chike-inference", "ChikeModel")()
    suite = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(REPO, "eval", "conversation", "suite_2026_12_04.jsonl"), encoding="utf-8") if l.strip()}
    prior = {(r["id"], t["u"]): t for r in json.load(open(SRC, encoding="utf-8"))["v2_results"] for t in r["turns"]}
    rows = [(r["id"], i, t["u"]) for r in json.load(open(SRC, encoding="utf-8"))["v2_results"] for i, t in enumerate(r["turns"]) if t["path"] == "fact"]
    art = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"rows": {}}
    for cid, i, u in rows:
        key = f"{cid}#{i}"
        if key in art["rows"] and "error" not in art["rows"][key]:
            continue
        try:
            o = run_like_handler(m, u, None)
            art["rows"][key] = {"id": cid, "cls": suite[cid]["cls"], "turn": i, "u": u, "path": o.get("path"), "action": o.get("action"), "reply": (o.get("reply") or "")[:260],
                                "gate": ((o.get("v2") or {}).get("phrase") or {}).get("why"), "offline_path": "fact", "offline_pass": prior[(cid, u)]["pass"]}
        except Exception as e:  # noqa: BLE001
            art["rows"][key] = {"id": cid, "turn": i, "u": u, "error": type(e).__name__}
        json.dump(art, open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(OUT + ".tmp", OUT)
        print(f"  {len(art['rows'])}/{len(rows)}", flush=True)
    # SCORING (re-derived every run): the same grade as CP4 against the suite's own expectation for that turn
    stats = {"asked": 0, "abstained": 0, "unchanged_fact": 0, "other_path": 0, "pass": 0, "offline_pass": 0, "errors": 0, "abstained_that_offline_passed": 0, "pass_lost": [], "pass_gained": []}
    for key, r in art["rows"].items():
        if "error" in r:
            stats["errors"] += 1
            continue
        t = suite[r["id"]]["turns"][r["turn"]]
        got = C.v2_type({"action": r["action"], "path": r["path"], "reply": r["reply"]})
        ok = C.grade(t, got, r["reply"])[3]
        stats["asked"] += 1
        stats["abstained"] += r["path"] == "fact:v2:covers:unsure"
        stats["unchanged_fact"] += r["path"] == "fact"
        stats["other_path"] += r["path"] not in ("fact", "fact:v2:covers:unsure")
        stats["pass"] += ok
        stats["offline_pass"] += bool(r["offline_pass"])
        if r["offline_pass"] and not ok:
            stats["pass_lost"].append((key, r["u"][:60], r["path"], got))
        if ok and not r["offline_pass"]:
            stats["pass_gained"].append((key, r["u"][:60]))
        if r["path"] == "fact:v2:covers:unsure" and r["offline_pass"]:
            stats["abstained_that_offline_passed"] += 1
    art["stats"] = stats
    json.dump(art, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in stats.items()}))
    for x in stats["pass_lost"]:
        print("LOST", x)


if __name__ == "__main__":
    main()
