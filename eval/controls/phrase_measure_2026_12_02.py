# -*- coding: utf-8 -*-
"""MEASURE THE v2 PHRASE STEP against the DEPLOYED stack (founder, 2026-12-02, step 2). Committed BEFORE any result exists (R18). Three subcommands:

  calibrate    the real cosine score of the top retrieved facts for every gate question (the served index, via ChikeModel.scored_facts) -> eval/results/phrase_calibration_2026_12_02.json
  sidebyside   for each question, BOTH arms from the SAME deployed stack (R24b: never compare replies across hosts):
                 v1     ChikeModel.run(q)                                  the v1 8B-written answer, exactly what everyone else gets
                 phrase ChikeModel.run_v2(q, None, phrase=True, floor)     Qwen-phrased from the retrieved facts, behind the per-call flag
               populations: the 400 gate, the conversation-suite fact-class turns, and the out-of-scope sets   -> eval/results/phrase_sidebyside_2026_12_02.json
  analyze      automated figures + a STRATIFIED SAMPLE for hand adjudication                                    -> eval/results/phrase_analysis_2026_12_02.json

THE ARTIFACT IS WRITTEN AFTER EVERY ROW and a restart RESUMES (measurements carried forward, verdicts re-derived: R16/R39). Per-row errors are captured, not fatal.
AUTOMATED FIGURES ARE PROXIES (R38/R12b): `figures_in_gold` is lexical, `invented_figures` can only see numbers the gold, the question or the retrieved facts do not contain. The deliverable is the ROWS: the
sample is READ by a person. Nothing here is used to tune: the gate is the calibration population, so the independent test is the founder's NEW hold-out (R21/R22)."""
import argparse
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from chike.core_v2 import checker  # noqa: E402

RES = os.path.join(REPO, "eval", "results")
CAL = os.path.join(RES, "phrase_calibration_2026_12_02.json")
SBS = os.path.join(RES, "phrase_sidebyside_2026_12_02.json")
ANA = os.path.join(RES, "phrase_analysis_2026_12_02.json")


_WRITE_LOCK = threading.RLock()      # six worker threads share one artifact: unserialised, two of them collided on the same .tmp (WinError 32, the 2026-12-02 calibrate crash)


def _write(path, obj):
    with _WRITE_LOCK:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        for attempt in range(8):                                     # an antivirus / indexer can hold the target for a moment on Windows: retry, never lose the run
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                time.sleep(0.25 * (attempt + 1))
        os.replace(tmp, path)


def _read(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:                                                # noqa: BLE001
        return None


# ---------------------------------------------------------------- populations ----------------------------------------------------------------
def gate_rows():
    rows = []
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        for l in open(os.path.join(REPO, "eval", "accuracy_gate", f), encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                rows.append({"pop": "gate", "id": r["id"], "q": r["question_sw"], "answer_type": r["answer_type"], "gold": r["correct_answer_sw"], "subdomain": r.get("subdomain")})
    assert len(rows) == 400, len(rows)
    return rows


def suite_fact_rows():
    rows = []
    for l in open(os.path.join(REPO, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8"):
        c = json.loads(l)
        if c["cls"] == "M_fact" and len(c["turns"]) == 1:
            rows.append({"pop": "suite_M_fact", "id": c["id"], "q": c["turns"][0]["u"], "answer_type": "suite_fact", "gold": None, "subdomain": None})
    return rows


def oos_rows():
    sets = [("eval/refusal_gate/preliminary/gate2_prelim_2026_11_22.jsonl", "question", lambda r: {"REFUSE_OR_REFER": "refuse", "ANSWER": "answer", "ANSWER_CURRENT_AND_HEDGE": "answer"}[r["expect"]], "oos_prelim_26"),
            ("eval/refusal_gate/orthographic_heldout_038.jsonl", "question_sw", lambda r: "refuse", "oos_orthographic_38"),
            ("eval/refusal_gate/ooc_adversarial_in_scope_015.jsonl", "question", lambda r: "answer", "in_scope_adversarial_15")]
    rows = []
    for f, qk, want, name in sets:
        for l in open(os.path.join(REPO, f), encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                rows.append({"pop": name, "id": r["id"], "q": r[qk], "answer_type": "want_" + want(r), "gold": None, "subdomain": None})
    return rows


# ---------------------------------------------------------------- clients (injectable: tests pass fakes) ----------------------------------------------------------------
class ModalClients:
    def __init__(self):
        import modal
        self.m = modal.Cls.from_name("chike-inference", "ChikeModel")()

    def scored(self, q):
        return self.m.scored_facts.remote(q, 4)

    def v1(self, q):
        return self.m.run.remote(q)

    def v2(self, q, floor):
        return self.m.run_v2.remote(q, None, True, floor)


def _timed(fn, *a):
    t0 = time.time()
    try:
        out = fn(*a)
        return {"ok": True, "out": out, "seconds": round(time.time() - t0, 2)}
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:160]}", "seconds": round(time.time() - t0, 2)}


# ---------------------------------------------------------------- calibrate ----------------------------------------------------------------
def calibrate(clients, rows, workers=6, path=CAL):
    art = _read(path) or {"rows": {}}
    done = art["rows"]
    todo = [r for r in rows if r["id"] not in done or not done[r["id"]].get("scored")]

    def one(r):
        res = _timed(clients.scored, r["q"])
        with _WRITE_LOCK:                                           # the mutation AND the dump under one lock: a dict that changes size while another thread serialises it crashed the run
            done[r["id"]] = {"pop": r["pop"], "answer_type": r["answer_type"], "q": r["q"], "scored": [[t, round(float(s), 4)] for t, s in res["out"]] if res["ok"] else None,
                             "error": None if res["ok"] else res["error"], "seconds": res["seconds"]}
            _write(path, {"harness": "phrase_measure_2026_12_02.py calibrate", "rows": done})
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(one, todo))
    return done


def calibration_table(done, gold_by_id, floors):
    """For NUMBER rows the gate answer carries figures: 'covered' = every gold figure appears in the retrieved top facts. Compare floors by how many covered rows survive and how many out-of-corpus rows fall below."""
    covered, ooc = [], []
    for rid, r in done.items():
        if not r.get("scored"):
            continue
        top = max(s for _t, s in r["scored"])
        if r["answer_type"] == "out_of_corpus_refusal":
            ooc.append(top)
        elif r["answer_type"] == "number" and gold_by_id.get(rid):
            gold_figs = checker.numbers(gold_by_id[rid])
            joined = " ".join(t for t, _s in r["scored"])
            if gold_figs and gold_figs <= checker.numbers(joined):
                covered.append(top)
    table = []
    for f in floors:
        table.append({"floor": f, "covered_number_rows": len(covered), "covered_kept": sum(1 for s in covered if s >= f), "ooc_rows": len(ooc), "ooc_below": sum(1 for s in ooc if s < f)})
    return table


# ---------------------------------------------------------------- side by side ----------------------------------------------------------------
def sidebyside(clients, rows, floor, workers=6, path=SBS):
    art = _read(path) or {"floor": floor, "rows": {}}
    if art.get("floor") != floor:
        raise SystemExit(f"the artifact was measured at floor {art.get('floor')}; refusing to mix floors ({floor}): move it aside")
    done = art["rows"]
    # a row is DONE only when BOTH arms succeeded: a recorded failure ({"ok": False}) is truthy, and treating it as done would leave permanent holes after a dropped link (found by this harness's own test)
    todo = [r for r in rows if not (((done.get(r["id"]) or {}).get("v1") or {}).get("ok") and ((done.get(r["id"]) or {}).get("v2") or {}).get("ok"))]

    def one(r):
        prev = done.get(r["id"]) or {}
        v1 = prev.get("v1") if (prev.get("v1") or {}).get("ok") else _timed(clients.v1, r["q"])
        v2 = prev.get("v2") if (prev.get("v2") or {}).get("ok") else _timed(clients.v2, r["q"], floor)
        with _WRITE_LOCK:
            done[r["id"]] = {"id": r["id"], "pop": r["pop"], "answer_type": r["answer_type"], "q": r["q"], "gold": r["gold"], "v1": v1, "v2": v2}
            _write(path, {"harness": "phrase_measure_2026_12_02.py sidebyside", "floor": floor, "rows": done})
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(one, todo))
    return done


# ---------------------------------------------------------------- analysis ----------------------------------------------------------------
def _reply(arm):
    return ((arm or {}).get("out") or {}).get("reply") or ""


def is_unsure(reply):
    return reply.strip().lower().startswith("sina uhakika")


def phrase_state(v2):
    out = (v2 or {}).get("out") or {}
    p = out.get("path") or ""
    why = ((out.get("v2") or {}).get("phrase") or {}).get("why")
    if p == "fact:v2":
        return "phrased"
    if p == "fact:v2:unsure":
        return "unsure"
    if why:
        return "fallback:" + why.split(":")[0]
    return "not_applicable"       # an engine, a fixed statement, a refusal, a clarification: the phrase step never ran


def figures(text):
    return checker.numbers(text)


def row_metrics(r):
    v1, v2 = r["v1"], r["v2"]
    a, b = _reply(v1), _reply(v2)
    gold = r.get("gold") or ""
    facts = ((v2.get("out") or {}).get("facts") or []) if v2.get("ok") else []
    allowed = figures(gold) | figures(r["q"]) | figures(" ".join(facts))
    gf = figures(gold)
    return {"id": r["id"], "pop": r["pop"], "answer_type": r["answer_type"], "state": phrase_state(v2),
            "v1_unsure": is_unsure(a), "v2_unsure": is_unsure(b),
            "v1_figures_in_gold": bool(gf) and gf <= figures(a), "v2_figures_in_gold": bool(gf) and gf <= figures(b),
            "v1_invented": sorted(figures(a) - allowed) if gold else None, "v2_invented": sorted(figures(b) - allowed) if gold else None,
            "v1_seconds": (v1 or {}).get("seconds"), "v2_seconds": (v2 or {}).get("seconds"), "v1_ok": bool((v1 or {}).get("ok")), "v2_ok": bool((v2 or {}).get("ok"))}


def pct(vals, p):
    vals = sorted(v for v in vals if isinstance(v, (int, float)))
    return None if not vals else vals[min(len(vals) - 1, int(round(p / 100 * (len(vals) - 1))))]


def analyze(done, per_stratum=6, seed=20261202):
    ms = [row_metrics({**r, "id": rid}) for rid, r in done.items()]          # the key is the id (older artifacts did not store it inside the row)
    out = {"n": len(ms), "by_pop": {}, "sample_ids": []}
    for pop in sorted({m["pop"] for m in ms}):
        pm = [m for m in ms if m["pop"] == pop]
        applied = [m for m in pm if m["state"] != "not_applicable"]
        out["by_pop"][pop] = {
            "n": len(pm), "phrase_applied": len(applied), "phrased": sum(m["state"] == "phrased" for m in pm), "unsure": sum(m["state"] == "unsure" for m in pm),
            "fallback_to_v1": sum(m["state"].startswith("fallback") for m in pm), "fallback_reasons": _count([m["state"] for m in pm if m["state"].startswith("fallback")]),
            "v1_unsure": sum(m["v1_unsure"] for m in pm), "v2_unsure": sum(m["v2_unsure"] for m in pm),
            "number_rows_gold_figures_v1": sum(m["v1_figures_in_gold"] for m in pm if m["answer_type"] == "number"), "number_rows_gold_figures_v2": sum(m["v2_figures_in_gold"] for m in pm if m["answer_type"] == "number"),
            "number_rows": sum(m["answer_type"] == "number" for m in pm),
            "v1_invented_figure_rows": sum(bool(m["v1_invented"]) for m in pm), "v2_invented_figure_rows": sum(bool(m["v2_invented"]) for m in pm),
            "v1_seconds_p50_p90": [pct([m["v1_seconds"] for m in pm], 50), pct([m["v1_seconds"] for m in pm], 90)],
            "v2_seconds_p50_p90": [pct([m["v2_seconds"] for m in pm], 50), pct([m["v2_seconds"] for m in pm], 90)],
            "errors": sum((not m["v1_ok"]) or (not m["v2_ok"]) for m in pm)}
    # the STRATIFIED sample for hand reading: rows where the phrase step ran (any state) or where either arm differs, by answer_type, fixed seed
    rng = random.Random(seed)
    strata = {}
    for m in ms:
        if m["pop"] == "gate" and m["state"] != "not_applicable":
            strata.setdefault(m["answer_type"], []).append(m["id"])
    for k in sorted(strata):
        ids = sorted(strata[k])
        out["sample_ids"] += rng.sample(ids, min(per_stratum, len(ids)))
    out["sample_ids"] += sorted(m["id"] for m in ms if m["pop"] != "gate")      # the small populations are read in FULL
    out["sample_ids"] = sorted(set(out["sample_ids"]))
    return out


def _count(xs):
    d = {}
    for x in xs:
        d[x] = d.get(x, 0) + 1
    return d


# ---------------------------------------------------------------- main ----------------------------------------------------------------
def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["calibrate", "sidebyside", "analyze"])
    ap.add_argument("--floor", type=float, default=None)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only", default="all", help="all | gate | small")
    a = ap.parse_args(argv)
    if a.cmd == "calibrate":
        rows = gate_rows() + oos_rows()
        done = calibrate(ModalClients(), rows, a.workers)
        gold = {r["id"]: r["gold"] for r in rows}
        floors = [0.70, 0.74, 0.76, 0.78, 0.80, 0.82, 0.84, 0.86, 0.88]
        tab = calibration_table(done, gold, floors)
        art = _read(CAL)
        art["table"] = tab
        _write(CAL, art)
        for t in tab:
            print(t)
        return 0
    if a.cmd == "sidebyside":
        if a.floor is None:
            raise SystemExit("--floor is required (the value chosen from the calibration)")
        rows = (gate_rows() if a.only in ("all", "gate") else []) + (suite_fact_rows() + oos_rows() if a.only in ("all", "small") else [])
        done = sidebyside(ModalClients(), rows, a.floor, a.workers)
        print("rows measured:", len(done))
        return 0
    done = (_read(SBS) or {}).get("rows") or {}
    res = analyze(done)
    _write(ANA, res)
    print(json.dumps(res["by_pop"], ensure_ascii=False, indent=1)[:6000])
    print("sample ids for hand reading:", len(res["sample_ids"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
