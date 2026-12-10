# -*- coding: utf-8 -*-
"""Judge arm C (the merged + re-quantized model) on the 142 writer inputs with the PINNED judge (chike.judge defaults: qwen/qwen3-32b, DeepInfra, majority of 5, seed 42), the SAME settings as the AWQ and NF4 arms in eval/results/nf4_judge_2026_12_10.json.
Writes after every row and resumes (R16). The count it prints is the number the pre-registered bar of 65 is read against (scripts/qwen17/requant_score.py::verdict). Off Kaggle; the key comes from OPENROUTER_API_KEY and is never printed.
    python eval/controls/stage2_diagnosis_2026_12_10/judge_requant_arm.py <requant_writers.json> <out.json>"""
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, REPO)
SET = os.path.join(REPO, "eval", "controls", "nf4_retest_2026_12_10", "retest_set.json")


def main(writers_path, out_path):
    from chike import judge
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set: nothing was sent anywhere")
    doc = json.load(io.open(SET, encoding="utf-8"))
    rows = json.load(io.open(writers_path, encoding="utf-8"))["rows"]
    art = json.load(io.open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {"rows": {}}
    jobs = [(w["id"], w["question"], w["gold"], rows[w["id"]]["reply"]) for w in doc["writers"] if w["id"] in rows and w["id"] not in art["rows"]]

    def one(j):
        k, q, gold, reply = j
        v = judge.judge_majority(q, gold, judge.clean_for_judge(reply), api_key=key)
        return k, {"verdict": v["verdict"], "votes": v["votes"], "tie": v["tie"], "err_count": v["err_count"], "n": v["n"], "pin": v["pin"], "pout": v["pout"]}
    t0, done = time.time(), 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for k, v in ex.map(one, jobs):
            art["rows"][k] = v
            done += 1
            json.dump(art, io.open(out_path + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
            os.replace(out_path + ".tmp", out_path)
            if done % 40 == 0:
                print("judge %d/%d (%.0f s)" % (done, len(jobs), time.time() - t0), flush=True)
    vs = art["rows"].values()
    art["correct"] = sum(1 for v in vs if v["verdict"] == "correct")
    art["n"] = len(art["rows"])
    art["api_errors"] = sum(v["err_count"] for v in vs)
    art["usd"] = round(sum(v["pin"] for v in vs) * judge.PRICE_IN + sum(v["pout"] for v in vs) * judge.PRICE_OUT, 4)
    json.dump(art, io.open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("arm C judge-correct %d of %d | api errors %d | usd %s | bar: >= 65" % (art["correct"], art["n"], art["api_errors"], art["usd"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
