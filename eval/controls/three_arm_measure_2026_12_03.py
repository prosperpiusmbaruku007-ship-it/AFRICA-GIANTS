# -*- coding: utf-8 -*-
"""THREE-ARM MEASUREMENT (founder, 2026-12-03, decision 5): v1-WRITTEN vs SELECT vs the FIXED PHRASE step, on the SAME 142 sampled rows of the 2026-12-02 side-by-side, from the SAME deployed stack (R24b: never compare
replies across hosts). Committed BEFORE any result exists (R18).

  v1      ChikeModel.run(q)                                             the v1 8B-written answer, with the production guard stage and the locality guard
  select  ChikeModel.run_v2(q, None, False, floor, True)                the model only PICKS a retrieved fact; the reply is that fact's own text + the deterministic authority line
  phrase  ChikeModel.run_v2(q, None, True, floor, False)                the phrase step AFTER the fixes (deterministic authority, top fact + a close second, degenerate/echo detector, the production guard stage)

  measure   run the arms (artifact after EVERY ROW, resume, per-row errors captured)   -> eval/results/three_arm_2026_12_03.json
  analyze   automated figures                                                          -> eval/results/three_arm_analysis_2026_12_03.json
  diff      print ONLY the rows where an arm's reply differs from v1 (identical text cannot be better or worse: those are 'equivalent' mechanically; the hand read is on the rest)

THE AUTOMATED FIGURES ARE PROXIES (R38/R12b). `invented_figures` can only see a number that the gold, the question and the arm's own served facts do not contain; `wrong_authority` compares the host the reply names with the
host chike.core_v2.phrase.authority_for(question) would name. A person reads the rows. A RESUME carries data forward (replies, paths, timings), never a verdict (R39)."""
import argparse
import importlib.util
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
_spec = importlib.util.spec_from_file_location("phrase_measure", os.path.join(HERE, "phrase_measure_2026_12_02.py"))
PM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PM)
from chike.core_v2 import phrase as PH  # noqa: E402

RES = os.path.join(REPO, "eval", "results")
ART = os.path.join(RES, "three_arm_2026_12_03.json")
ANA = os.path.join(RES, "three_arm_analysis_2026_12_03.json")
SAMPLE = os.path.join(RES, "phrase_analysis_2026_12_02.json")
ARMS = ("v1", "select", "phrase")
_HOST = re.compile(r"\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:go\.tz|or\.tz|org|com)\b", re.I)
_LABOUR = re.compile(r"likizo|notisi|mshahara|ajira|kazi|mfanyakazi|wafanyakazi|elra|gn\s*605|kuachisha|mwajiri", re.I)


def sample_rows():
    """The 142 sampled rows (ids from the side-by-side analysis), as population rows. Asserts every id resolves."""
    ids = json.load(open(SAMPLE, encoding="utf-8"))["sample_ids"]
    pool = {r["id"]: r for r in PM.gate_rows() + PM.oos_rows() + PM.suite_fact_rows()}
    rows = [pool[i] for i in ids if i in pool]
    assert len(rows) == len(ids) == 142, (len(rows), len(ids))
    return rows


class Clients:
    def __init__(self):
        import modal
        self.m = modal.Cls.from_name("chike-inference", "ChikeModel")()

    def v1(self, q, floor):
        return self.m.run.remote(q)

    def select(self, q, floor):
        return self.m.run_v2.remote(q, None, False, floor, True)

    def phrase(self, q, floor):
        return self.m.run_v2.remote(q, None, True, floor, False)

    def build(self):
        return self.m.served_index_identity.remote().get("build")


def measure(clients, rows, floor, workers=6, path=ART, build=None):
    art = PM._read(path) or {"floor": floor, "build": build, "rows": {}}
    if art.get("floor") != floor:
        raise SystemExit(f"the artifact was measured at floor {art.get('floor')}; refusing to mix floors ({floor}): move it aside")
    if build and art.get("build") not in (None, build):
        raise SystemExit(f"the artifact was measured on build {art.get('build')}, the live build is {build}: refusing to mix builds (R24b); move it aside")
    art["build"] = art.get("build") or build
    done = art["rows"]

    def one(r):
        prev = done.get(r["id"]) or {}
        arms = {a: (prev.get(a) if (prev.get(a) or {}).get("ok") else PM._timed(getattr(clients, a), r["q"], floor)) for a in ARMS}
        with PM._WRITE_LOCK:
            done[r["id"]] = {"id": r["id"], "pop": r["pop"], "answer_type": r["answer_type"], "q": r["q"], "gold": r.get("gold"), **arms}
            PM._write(path, {"harness": "three_arm_measure_2026_12_03.py", "floor": floor, "build": art["build"], "rows": done})
    todo = [r for r in rows if not all(((done.get(r["id"]) or {}).get(a) or {}).get("ok") for a in ARMS)]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(one, todo))
    return done


# ---------------------------------------------------------------- analysis ----------------------------------------------------------------
def reply_of(arm):
    return ((arm or {}).get("out") or {}).get("reply") or ""


def path_of(arm):
    return ((arm or {}).get("out") or {}).get("path") or ""


def step_state(arm_name, arm):
    """What the arm's step did: picked | phrased | unsure | fallback:<why> | not_applicable (an engine / fixed statement / refusal: the step never ran). v1 is always 'v1'."""
    if arm_name == "v1":
        return "v1"
    out = (arm or {}).get("out") or {}
    p = out.get("path") or ""
    if p == "fact:v2:select":
        return "picked"
    if p == "fact:v2":
        return "phrased"
    if p.endswith(":unsure") and p.startswith("fact:v2"):
        return "unsure"
    why = (((out.get("v2") or {}).get("phrase")) or {}).get("why")
    return "fallback:" + why.split(":")[0] if why else "not_applicable"


def named_hosts(reply):
    """The hosts the reply names in its closing 'Thibitisha na ...' clause (or anywhere if there is no such clause). PURE."""
    m = list(re.finditer(r"thibitisha\s+na\b", reply or "", re.I))
    tail = (reply or "")[m[-1].start():] if m else (reply or "")
    return {h.lower() for h in _HOST.findall(tail)}


def expected_host(question):
    key = PH.authority_for(question)
    if key == "general":
        return None
    hosts = {h.lower() for h in _HOST.findall(PH.AUTHORITIES[key])}
    return hosts or None


def wrong_authority(question, reply):
    """True when the reply names an authority host and the question's deterministic authority is a DIFFERENT host. A reply that names none, or a question with no deterministic authority, is not counted. PROXY. PURE."""
    got, want = named_hosts(reply), expected_host(question)
    return bool(got and want and not (got & want))


def labour_on_non_labour(question, reply):
    return "kazi.go.tz" in (reply or "") and not _LABOUR.search(question or "")


def figures(text):
    return PM.checker.numbers(text)


def invented(r, arm):
    gold = r.get("gold") or ""
    if not gold:
        return None
    facts = ((arm.get("out") or {}).get("facts") or []) if arm.get("ok") else []
    return sorted(figures(reply_of(arm)) - (figures(gold) | figures(r["q"]) | figures(" ".join(facts))))


def arm_metrics(rows, arm_name):
    rs = list(rows)
    st = [step_state(arm_name, r[arm_name]) for r in rs]
    rep = [reply_of(r[arm_name]) for r in rs]
    secs = [(r[arm_name] or {}).get("seconds") for r in rs]
    inv = [invented(r, r[arm_name]) for r in rs]
    return {"n": len(rs), "errors": sum(not (r[arm_name] or {}).get("ok") for r in rs),
            "states": PM._count(st), "sina_uhakika": sum(PM.is_unsure(x) for x in rep), "sina_uhakika_rate": round(sum(PM.is_unsure(x) for x in rep) / max(1, len(rs)), 3),
            "invented_figure_rows": sum(bool(x) for x in inv if x is not None), "invented_figure_rows_scored": sum(x is not None for x in inv),
            "wrong_authority_rows": sum(wrong_authority(r["q"], x) for r, x in zip(rs, rep)), "labour_ministry_on_non_labour_rows": sum(labour_on_non_labour(r["q"], x) for r, x in zip(rs, rep)),
            "seconds_p50_p90": [PM.pct(secs, 50), PM.pct(secs, 90)], "seconds_mean": round(sum(s for s in secs if isinstance(s, (int, float))) / max(1, len(secs)), 2)}


def differs_from_v1(r, arm_name):
    return reply_of(r[arm_name]).strip() != reply_of(r["v1"]).strip()


def analyze(done):
    rs = [{**r, "id": i} for i, r in done.items()]
    out = {"n": len(rs), "arms": {a: arm_metrics(rs, a) for a in ARMS}, "by_pop": {}, "rows_differing_from_v1": {a: sum(differs_from_v1(r, a) for r in rs) for a in ARMS if a != "v1"}}
    for pop in sorted({r["pop"] for r in rs}):
        sub = [r for r in rs if r["pop"] == pop]
        out["by_pop"][pop] = {a: arm_metrics(sub, a) for a in ARMS}
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["measure", "analyze", "diff"])
    ap.add_argument("--floor", type=float, default=0.80)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(argv)
    if a.cmd == "measure":
        c = Clients()
        done = measure(c, sample_rows(), a.floor, a.workers, build=c.build())
        print("rows measured:", len(done))
        return 0
    done = (PM._read(ART) or {}).get("rows") or {}
    if a.cmd == "analyze":
        res = analyze(done)
        PM._write(ANA, res)
        print(json.dumps({"n": res["n"], "arms": res["arms"], "rows_differing_from_v1": res["rows_differing_from_v1"]}, ensure_ascii=False, indent=1))
        return 0
    for i, r in sorted(done.items()):
        diffs = [x for x in ("select", "phrase") if differs_from_v1({**r, "id": i}, x)]
        if not diffs:
            continue
        print(f"## {i} [{r['pop']}/{r['answer_type']}] select={step_state('select', r['select'])} phrase={step_state('phrase', r['phrase'])}\nQ: {r['q'][:230]}\nGOLD: {(r.get('gold') or '')[:200]}")
        for x in ("v1", "select", "phrase"):
            print(f"{x.upper()}: {reply_of(r[x]).replace(chr(10), ' ')[:420]}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
