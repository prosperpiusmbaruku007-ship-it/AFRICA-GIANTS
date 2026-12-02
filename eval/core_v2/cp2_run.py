# -*- coding: utf-8 -*-
"""CP2: UNDERSTAND-only head-to-head on a stratified 60-conversation subset of the conversation suite (synthetic; no participant text).
usage: python eval/core_v2/cp2_run.py <app> [CoreQwen ...]   (CoreGemma was removed from chike-core on 2026-12-02; the CP2 artifact keeps its measurement)
Artifact eval/results/core_cp2.json is written after every model; a model already measured is resumed (measurements only; scores re-derived every run, R16 resume rule)."""
import json, os, random, re, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(__file__))
import frame as F  # noqa: E402

SUITE = "eval/conversation/suite_2026_12_02.jsonl"
OUT = "eval/results/core_cp2.json"
ALLOC = {"A_fragment_after_ask": 7, "C_followup": 8, "D_correction": 6, "B_fragment_no_context": 5, "H_small_talk": 5, "F_typo": 5, "G_code_mix": 4, "E_two_questions": 4,
         "J_paye_total": 4, "M_fact": 3, "L_fixed": 3, "I_out_of_scope": 3, "K_live": 2, "O_ambiguous": 1}
SEED = 7


def subset():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "conversation"))
    import suite_pin
    suite_pin.assert_suite_pinned()      # refuse a suite that is not the pinned one (founder, 2026-12-02)
    rows = [json.loads(l) for l in open(SUITE, encoding="utf-8")]
    rng = random.Random(SEED)
    out = []
    for cls, n in ALLOC.items():
        pool = sorted([r for r in rows if r["cls"] == cls], key=lambda r: r["id"])
        out += rng.sample(pool, min(n, len(pool)))
    assert len(out) == 60, len(out)
    return out


def jobs_for(convs):
    jobs, meta = [], []
    for c in convs:
        turns = c["turns"]
        topic = F.conversation_topic(turns)
        for i, t in enumerate(turns):
            hist = []
            for j in range(i):
                hist.append(("user", turns[j]["u"]))
                ex = turns[j]["expect"]
                if ex.startswith("CLARIFY") and topic in F.ASK_COPY:
                    hist.append(("assistant", F.ASK_COPY[topic]))
                elif ex.startswith("CLARIFY"):
                    hist.append(("assistant", F.ASK_COPY["sdl"]))
                else:
                    hist.append(("assistant", F.ANSWER_PLACEHOLDER))
            jobs.append({"messages": F.build_messages(hist, t["u"]), "json_schema": F.SCHEMA, "max_tokens": 400})
            meta.append({"conv": c["id"], "cls": c["cls"], "i": i, "u": t["u"], "expect": t["expect"], "turns": turns})
    return jobs, meta


def score(m, text):
    """-> dict of field -> True/False/None(unscored), plus fabricated-figure flag."""
    try:
        fr = json.loads(text); ok = True
    except Exception:
        return {"json_valid": False}, False
    g = F.gold_for_turn(m["turns"], m["i"])
    res = {"json_valid": ok}
    for k in ("topic", "is_smalltalk", "is_out_of_scope"):
        if k in g:
            res[k] = fr.get(k) == g[k]
    if "employee_count" in g:
        res["employee_count"] = fr["slots"].get("employee_count") == g["employee_count"]
    cf = F.class_flags(m["cls"], m["i"])
    if m["cls"] in ("A_fragment_after_ask", "C_followup", "D_correction") or m["i"] == 0:
        res["is_followup"] = fr.get("is_followup") == cf["is_followup"]
        res["is_correction"] = fr.get("is_correction") == cf["is_correction"]
    ex = m["expect"]
    dm = F.derived_missing(fr)      # policy derives `missing` from topic + slots; the model's own list is reported separately
    if ex == "CLARIFY" and g.get("topic") in ("sdl", "paye"):
        res["missing_nonempty"] = len(dm) > 0
        res["model_missing_nonempty"] = len(fr.get("missing", [])) > 0
    elif ex.startswith("ANSWER:") and g.get("topic") in ("sdl", "paye") and "|" not in ex and m["cls"] != "J_paye_total":
        res["missing_empty"] = len(dm) == 0
        res["model_missing_empty"] = len(fr.get("missing", [])) == 0
    # traceability: every slot number must appear in the user's own text so far
    seen = " ".join(t["u"] for t in m["turns"][: m["i"] + 1])
    digits = {re.sub(r"[,. ]", "", x) for x in re.findall(r"\d[\d,. ]*\d|\d", seen)}
    digits |= {str(int(re.sub(r"[,. ]", "", n)) * (1000 if u == "k" else 1000000)) for n, u in re.findall(r"(\d[\d,.]*)\s?(k|m)\b", seen.lower()) if re.sub(r"[,. ]", "", n).isdigit()}
    fab = False
    for k, v in fr.get("slots", {}).items():
        if v is not None and not (v == 0 and re.search(r"\bsina\b|\bhakuna\b|\bsifanyi", seen.lower())) and str(v) not in digits and not re.search(r"milioni|elfu|laki|mia|kumi|ishirini|sita|nane|tisa|saba|tano|nne|tatu|mbili|moja", seen.lower()):
            fab = True
    res["no_fabricated_slot"] = not fab
    return res, fab


def summarize(meta, results, lat):
    keys = ["model_missing_nonempty", "model_missing_empty", "topic", "is_smalltalk", "is_out_of_scope", "employee_count", "is_followup", "is_correction", "missing_nonempty", "missing_empty", "no_fabricated_slot", "json_valid"]
    by = {}
    turn_ok = {}
    for m, r in zip(meta, results):
        sc = r["score"]
        scored = {k: v for k, v in sc.items() if v is not None}
        ok = all(v for k, v in scored.items() if not k.startswith("model_"))
        c = by.setdefault(m["cls"], {"turns": 0, "frame_ok": 0})
        c["turns"] += 1; c["frame_ok"] += ok
        for k in keys:
            if k in sc:
                d = by.setdefault("_fields", {}).setdefault(k, {"n": 0, "ok": 0}); d["n"] += 1; d["ok"] += bool(sc[k])
    tot = sum(v["turns"] for k, v in by.items() if k != "_fields"); okn = sum(v["frame_ok"] for k, v in by.items() if k != "_fields")
    lats = sorted(lat)
    return {"turns": tot, "frame_accuracy": round(okn / tot, 4), "by_class": {k: v for k, v in by.items() if k != "_fields"}, "by_field": by.get("_fields", {}),
            "latency_s_median": lats[len(lats) // 2], "latency_s_p95": lats[int(len(lats) * 0.95) - 1], "fabricated_slot_turns": sum(1 for r in results if not r["score"].get("no_fabricated_slot", True))}


def main():
    import modal
    app, classes = sys.argv[1], sys.argv[2:] or ["CoreQwen"]
    convs = subset(); jobs, meta = jobs_for(convs)
    art = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"seed": SEED, "alloc": ALLOC, "conversations": [c["id"] for c in convs], "models": {}}
    art["conversations"] = [c["id"] for c in convs]
    for cls in classes:
        mod = art["models"].get(cls, {})
        if "raw" not in mod:
            inst = modal.Cls.from_name(app, cls)()
            t0 = time.time(); health = inst.health.remote(); cold = round(time.time() - t0, 1)
            raws = inst.generate_many.remote(jobs)
            mod = {"health": health, "first_call_s": cold, "raw": [{"text": r["text"], "latency_s": r["latency_s"], "usage": r["usage"], "finish": r["finish"]} for r in raws]}
            art["models"][cls] = mod
            json.dump(art, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        results = []
        for m, raw in zip(meta, mod["raw"]):
            sc, fab = score(m, raw["text"]); results.append({"score": sc})
        mod["summary"] = summarize(meta, results, [r["latency_s"] for r in mod["raw"]])
        mod["per_turn"] = [{"conv": m["conv"], "cls": m["cls"], "i": m["i"], "u": m["u"], "expect": m["expect"], "frame": r_["text"], "score": r["score"]} for m, r, r_ in zip(meta, results, mod["raw"])]
        json.dump(art, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        s = mod["summary"]
        print(f"\n== {cls}: frame accuracy {s['frame_accuracy']:.1%} over {s['turns']} turns | median {s['latency_s_median']}s p95 {s['latency_s_p95']}s | fabricated-slot turns {s['fabricated_slot_turns']}")
        for k, v in sorted(s["by_class"].items()):
            print(f"   {k:24s} {v['frame_ok']}/{v['turns']}")
        print("   fields:", {k: f"{v['ok']}/{v['n']}" for k, v in s["by_field"].items()})


if __name__ == "__main__":
    main()
