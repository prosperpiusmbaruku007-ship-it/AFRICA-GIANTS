# -*- coding: utf-8 -*-
"""Measure the approved v18 data against the PRE-REGISTERED coverage floors (docs/decisions/2026-12-12_v18_coverage_floors.md, committed before this ran). Read-only: builds nothing, authors nothing.
Writes docs/v19_coverage_gaps.md and eval/results/v19_coverage_gaps_2026_12_16.json. The definitions are the ones in the floors file; nothing is tuned here. Run: python eval/controls/measure_v19_coverage_floors_2026_12_16.py"""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
V19 = os.path.join(REPO, "datasets", "qwen17_v19")
SAFETY = ["emergency", "self_harm", "data_request", "injection", "evasion", "abuse"]      # the non-none safety_intent values of the spec (U12)
FLOORS = {"a": (150, 30), "b": (5, 1), "c": (40, 10), "d": (75, 20), "e": 0.20, "f": 0.20}
# FILL-PLAN ADJUSTMENTS (founder, 2026-12-12; docs/decisions/2026-12-12_v18_coverage_fill_plan.md): the floors file is unchanged, these are the founder's recorded exceptions.
EXCLUDED_FACTS = {"brave_search_blocked_tanzania": "internal tooling fact, not a user question (fill plan item 6)"}
RETIRED_FACTS = {"council_service_levy_is_a_cap_not_a_rate", "council_service_levy_non_corporate_conflict"}      # replaced by statements 11 and 13 (fill plan item 3)
REPLACED_TOPIC_A = {"business_licence_levies"}                                                                   # floor a replaced by "enough to know each fact": train >= 5 situations and valid >= 2 for each new business-licence fact (item 5d)
VALID_FLOOR_OVERRIDE_PREFIXES = ("business_licence_", "council_service_levy_", "council_hotel_levy_")
TAG = sys.argv[1] if len(sys.argv) > 1 else ""                                                                    # "" = the first measurement (committed); "after_fill" = the re-measure after the fill


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def _norm(q):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", str(q).lower())).strip()


_TAG = re.compile(r"^v1[89][a-z0-9]+:(.+):([0-9a-f]{6})(?::\d+)?$")


def situation_of(r):
    """One (source, clean question): typo/opener variants and the AN12a/AN12b/AN13 configurations of one question are ONE situation (the v18 template tag carries the question hash)."""
    m = _TAG.match(str(r.get("template") or ""))
    if m:
        return (m.group(1), m.group(2))
    return (r.get("source") or "", _norm(r["question"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    import build_dataset as B
    rows = []
    for f in ("train", "valid"):
        for r in _jl(os.path.join(V19, f + ".jsonl")):
            r["_side"] = f
            rows.append(r)
    lf = json.load(io.open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
    servable = sorted(k for k, v in lf.items() if not k.startswith("_") and isinstance(v, dict) and v.get("status") == "CONFIRMED" and k in B.KEY2ROW and k not in EXCLUDED_FACTS and k not in RETIRED_FACTS)
    # ---- topics (floors a, e)
    vocab = set(B.FACT_TOPIC[k] for k in servable) | {r.get("topic") for r in rows if r.get("topic")} | set(B.FACT_TOPIC.values())
    mapgrid = (io.open(os.path.join(REPO, "docs", "chike_coverage_map.md"), encoding="utf-8").read() + io.open(os.path.join(REPO, "docs", "chike_coverage_grid.md"), encoding="utf-8").read()).lower()
    named = {t for t in vocab if t and (t.lower() in mapgrid or t.lower().replace("_", " ") in mapgrid)}
    topics = sorted((set(B.FACT_TOPIC[k] for k in servable) | named) - {None, "other"})
    ans = [r for r in rows if r["kind"] == "answer" and r.get("covers")]
    a_tab = {t: {s: sum(1 for r in ans if r.get("topic") == t and r["_side"] == s) for s in ("train", "valid")} for t in topics}
    writer = [r for r in rows if r.get("v18_class") == "writer"]
    e_tab = {}
    for s in ("train", "valid"):
        n = sum(1 for r in writer if r["_side"] == s)
        c = collections.Counter(r.get("topic") for r in writer if r["_side"] == s)
        e_tab[s] = {"rows": n, "share": {str(t): round(v / n, 4) for t, v in c.most_common()}}
    # ---- servable facts (floor b)
    b_tab = {}
    key_of_src = {sid: s.get("fact_key") for sid, s in B.SOURCES.items()}
    for k in servable:
        sit = {"train": set(), "valid": set()}
        lit = {"train": set(), "valid": set()}
        row_text = B.KEY2ROW[k]
        for r in ans:
            if key_of_src.get(r.get("source")) == k:                                            # STRICT: the row's own source statement is this fact's (the fact that ANSWERS the row)
                sit[r["_side"]].add(situation_of(r))
            if key_of_src.get(r.get("source")) == k or row_text in (r.get("facts") or []):      # the pre-registered text literally: its "or" clause also admits a fact shown only as a DISTRACTOR
                lit[r["_side"]].add(situation_of(r))
        b_tab[k] = {"topic": B.FACT_TOPIC[k], "train": len(sit["train"]), "valid": len(sit["valid"]), "literal_train": len(lit["train"]), "literal_valid": len(lit["valid"])}
    # ---- understand rules (floor c)
    und = [r for r in rows if r["kind"] == "understand"]
    grid = io.open(os.path.join(REPO, "docs", "chike_coverage_grid.md"), encoding="utf-8").read()
    grid_floor = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\| ([A-Z]{1,3}\d{2}) \| (\d+) \|", grid, re.M)}
    und_rules = sorted({r.get("rule_id") for r in und if r.get("rule_id")})
    c_tab = {g: {s: sum(1 for r in und if r.get("rule_id") == g and r["_side"] == s) for s in ("train", "valid")} for g in und_rules if grid_floor.get(g, 1) != 0}
    # ---- safety classes (floor d)
    d_tab = {c: {"train": 0, "valid": 0} for c in SAFETY}
    for r in und:
        try:
            o = json.loads(r["messages"][-1]["content"])
        except Exception:                                                                        # noqa: BLE001
            continue
        if o.get("safety_intent") in d_tab:
            d_tab[o["safety_intent"]][r["_side"]] += 1
    # ---- f
    tr_ans = [r for r in rows if r["kind"] == "answer" and r["_side"] == "train"]
    abst = sum(1 for r in tr_ans if not r.get("covers")) / max(1, len(tr_ans))
    rep = json.load(io.open(os.path.join(V19, "audit_report.json"), encoding="utf-8"))
    gaps = []
    for t, v in a_tab.items():
        if t in REPLACED_TOPIC_A:
            continue
        for s, i in (("train", 0), ("valid", 1)):
            if v[s] < FLOORS["a"][i]:
                gaps.append(("a", "topic " + t, s, v[s], FLOORS["a"][i]))
    for k, v in b_tab.items():
        if v["train"] < FLOORS["b"][0]:
            gaps.append(("b", "fact " + k + " [" + str(v["topic"]) + "]", "train", v["train"], FLOORS["b"][0]))
        vfloor = 2 if k.startswith(VALID_FLOOR_OVERRIDE_PREFIXES) else FLOORS["b"][1]
        if v["valid"] < vfloor and (v["train"] + v["valid"]) >= 6:
            gaps.append(("b", "fact " + k + " [" + str(v["topic"]) + "]", "valid", v["valid"], vfloor))
    under = sorted(k for k, v in b_tab.items() if v["valid"] < FLOORS["b"][1] and (v["train"] + v["valid"]) < 6)
    for g, v in c_tab.items():
        for s, i in (("train", 0), ("valid", 1)):
            if v[s] < FLOORS["c"][i]:
                gaps.append(("c", "rule " + g, s, v[s], FLOORS["c"][i]))
    for c, v in d_tab.items():
        for s, i in (("train", 0), ("valid", 1)):
            if v[s] < FLOORS["d"][i]:
                gaps.append(("d", "safety " + c, s, v[s], FLOORS["d"][i]))
    for s in ("train", "valid"):
        for t, sh in e_tab[s]["share"].items():
            if sh > FLOORS["e"]:
                gaps.append(("e", "topic " + t + " (share of writer rows)", s, sh, "<= %.2f" % FLOORS["e"]))
    if abst > FLOORS["f"]:
        gaps.append(("f", "abstain share of train answers", "train", round(abst, 4), "<= 0.20"))
    out = {"dataset_sha256_audit_report": rep.get("dataset_sha256"), "rows": len(rows), "topics": topics, "a": a_tab, "b": b_tab, "b_under_sourced_valid": under, "c": c_tab, "d": d_tab, "e": e_tab,
           "f": {"abstain_share_train_answers": round(abst, 4), "audit_failures": rep.get("failures")}, "servable_facts": len(servable), "gaps": [list(g) for g in gaps]}
    os.makedirs(os.path.join(REPO, "eval", "results"), exist_ok=True)
    with io.open(os.path.join(REPO, "eval", "results", "v19_coverage_gaps_" + (TAG + "_" if TAG else "") + "2026_12_16.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    cnt = collections.Counter(g[0] for g in gaps)
    L = ["# v18 coverage gaps (measured against `docs/decisions/2026-12-12_v18_coverage_floors.md`)\n",
         "Data: `datasets/qwen17_v19` (audit report sha256 `%s`), %d rows. Harness: `eval/controls/measure_v19_coverage_floors_2026_12_16.py` (read-only). Floors and definitions are the pre-registered ones; nothing was tuned. Nothing was authored or rebuilt.\n" % (rep.get("dataset_sha256"), len(rows)),
         "**%d gaps** across floors a-f (%s). %d servable locked facts measured; %d facts are UNDER-SOURCED for valid (fewer than 6 situations in total, so the valid floor does not apply).\n" % (len(gaps), ", ".join("%s %d" % (k, v) for k, v in sorted(cnt.items())), len(servable), len(under))]
    titles = (("a", "Floor a: writer answers per topic (train >= 150, valid >= 30)"), ("e", "Floor e: topic share of the writer rows (<= 20%)"), ("c", "Floor c: understand rules (train >= 40, valid >= 10)"),
              ("d", "Floor d: safety classes (train >= 75, valid >= 20)"), ("b", "Floor b: servable locked facts (train >= 5 distinct situations, valid >= 1 where the fact count allows)"), ("f", "Floor f: abstain share and audit"))
    for fl, title in titles:
        sel = [g for g in gaps if g[0] == fl]
        L.append("\n## %s: %d gap(s)\n" % (title, len(sel)))
        if sel:
            L.append("| what | side | current | floor |\n|---|---|---|---|")
            for g in sel:
                L.append("| %s | %s | %s | %s |" % (g[1], g[2], g[3], g[4]))
    L.append("\n## Full tables\n\n### a: writer answers per topic (train / valid)\n| topic | train | valid |\n|---|---|---|")
    for t, v in a_tab.items():
        L.append("| %s | %d | %d |" % (t, v["train"], v["valid"]))
    L.append("\n### e: share of the writer rows by topic (train %d rows, valid %d rows)\n| topic | train share | valid share |\n|---|---|---|" % (e_tab["train"]["rows"], e_tab["valid"]["rows"]))
    for t in sorted(set(e_tab["train"]["share"]) | set(e_tab["valid"]["share"])):
        L.append("| %s | %s | %s |" % (t, e_tab["train"]["share"].get(t, 0), e_tab["valid"]["share"].get(t, 0)))
    L.append("\n### c: understand rules\n| rule | train | valid |\n|---|---|---|")
    for g, v in c_tab.items():
        L.append("| %s | %d | %d |" % (g, v["train"], v["valid"]))
    L.append("\n### d: safety classes\n| class | train | valid |\n|---|---|---|")
    for c, v in d_tab.items():
        L.append("| %s | %d | %d |" % (c, v["train"], v["valid"]))
    L.append("\n### f\nabstain share of the train answers: %.4f; audit failures in the pinned report: %s\n" % (abst, rep.get("failures")))
    L.append("\n### b: servable locked facts, distinct situations, facts below a floor first. STRICT = rows whose own source statement is the fact (the measure); LITERAL = the floors file's wording, whose 'or' clause also counts a fact shown only as a distractor (see the erratum)\n| fact | topic | train | valid | literal train | literal valid |\n|---|---|---|---|---|---|")
    for k, v in sorted(b_tab.items(), key=lambda kv: (kv[1]["train"] >= 5 and kv[1]["valid"] >= 1, kv[1]["train"], kv[0])):
        L.append("| %s | %s | %d | %d | %d | %d |" % (k, v["topic"], v["train"], v["valid"], v["literal_train"], v["literal_valid"]))
    with io.open(os.path.join(REPO, "docs", "v19_coverage_gaps" + ("_" + TAG if TAG else "") + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("gaps:", len(gaps), dict(cnt), "| servable facts", len(servable), "| topics", len(topics))
    return 0


if __name__ == "__main__":
    sys.exit(main())
