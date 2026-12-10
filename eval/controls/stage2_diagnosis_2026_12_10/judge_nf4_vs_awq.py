# -*- coding: utf-8 -*-
"""Judge the 142 NF4 writer replies AND the 142 AWQ replies of the same rows with the PINNED judge (chike.judge defaults: model, provider pin, majority of 5, seed) so the two are compared under identical settings (the stage-2 judge only graded the rows
the regex could not settle; here every reply is graded). Writes after EVERY row and resumes (R16). Off Kaggle; the key is read from OPENROUTER_API_KEY and never printed.
    python eval/controls/stage2_diagnosis_2026_12_10/judge_nf4_vs_awq.py <nf4_retest_writers.json>   ->   eval/results/nf4_judge_2026_12_10.json"""
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, REPO)
SET = os.path.join(REPO, "eval", "controls", "nf4_retest_2026_12_10", "retest_set.json")
OUT = os.path.join(REPO, "eval", "results", "nf4_judge_2026_12_10.json")


def main(writers_path):
    from chike import judge
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set: nothing was sent anywhere")
    doc = json.load(io.open(SET, encoding="utf-8"))
    nf4 = json.load(io.open(writers_path, encoding="utf-8"))["rows"]
    art = json.load(io.open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"rows": {}}
    jobs = []
    for w in doc["writers"]:
        for arm, reply in (("nf4", nf4[w["id"]]["reply"]), ("awq", w["awq_reply"])):
            k = w["id"] + "|" + arm
            if k not in art["rows"]:
                jobs.append((k, w["question"], w["gold"], reply))

    def one(j):
        k, q, gold, reply = j
        v = judge.judge_majority(q, gold, judge.clean_for_judge(reply), api_key=key)
        return k, {"verdict": v["verdict"], "votes": v["votes"], "tie": v["tie"], "err_count": v["err_count"], "n": v["n"], "pin": v["pin"], "pout": v["pout"], "providers": v["providers"]}
    t0, done = time.time(), 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for k, v in ex.map(one, jobs):
            art["rows"][k] = v
            done += 1
            json.dump(art, io.open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
            os.replace(OUT + ".tmp", OUT)
            if done % 40 == 0:
                print("judge %d/%d (%.0f s)" % (done, len(jobs), time.time() - t0), flush=True)
    rows = art["rows"].values()
    art["usd"] = round(sum(v["pin"] for v in rows) * judge.PRICE_IN + sum(v["pout"] for v in rows) * judge.PRICE_OUT, 4)
    art["api_errors"] = sum(v["err_count"] for v in rows)
    art["api_calls"] = sum(v["n"] for v in rows)
    art["judge"] = {"model": judge.DEFAULT_MODEL, "provider_pin": judge.DEFAULT_PROVIDER, "n_votes": judge.DEFAULT_N, "seed": judge.DEFAULT_SEED}
    json.dump(art, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rows", len(art["rows"]), "usd", art["usd"], "api_errors", art["api_errors"], "of", art["api_calls"], art["judge"])


if __name__ == "__main__":
    main(sys.argv[1])
