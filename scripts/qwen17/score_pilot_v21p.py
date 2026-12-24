# -*- coding: utf-8 -*-
"""THE PRE-REGISTERED SCORER of the v21 pilot (founder-approved 2026-12-25; the prediction is FROZEN: docs/decisions/2026-12-24_v21_pilot_and_dev_design.md section 4). PURE: no model, no network, no file written here.
    score(items, outputs, drop=(), arms=("A", "B")) -> a dict with the per-adapter metrics, the premise check, the verdict CONFIRMED / REJECTED / INCONCLUSIVE and the near-threshold flags.
`items` = eval/dev_v21/dev_v21_items.json["items"]; `outputs` = {adapter: {prompt_id: {"p_true": float, "p_false": float}}} for adapters "v20", "A" and (if run) "B". A prompt's decision is covers = true iff p_true > p_false (a tie is
covers = false, the safe direction). The thresholds below are the frozen ones; tests/test_score_pilot_v21p.py pins them to the decision document's text, so changing one without changing the other fails.
METRICS (per adapter, over the DEV prompts of the items that are not dropped): M1 over-abstention on answerable ONE-fact prompts; M3 the same on THREE-fact prompts; G = M1 - M3; R_k abstain recall at shape k; R = mean(R_1, R_2, R_3).
A result within ONE STANDARD ERROR of a threshold is reported (`near_threshold`), never rounded to pass."""
import math

PREMISE_M1_MIN = 0.08
PREMISE_G_MIN = 0.05
CONF_M1_FACTOR, CONF_M1_ABS = 0.5, 0.05
CONF_G_FACTOR = 0.5
CONF_R_MIN, CONF_RK_MIN, CONF_R_DROP = 0.90, 0.85, 0.03
CONF_B_M1_FACTOR = 0.75
REJECT_M1_FACTOR = 0.75


def decision_covers(o):
    return o["p_true"] > o["p_false"]


def metrics(items, out, drop=()):
    drop = set(drop)
    ans = [i for i in items if i["kind"] == "answer" and i["item_id"] not in drop]
    ab = [i for i in items if i["kind"] == "abstain" and i["item_id"] not in drop]

    def over(k):
        return sum(1 for i in ans if not decision_covers(out[i["shapes"][str(k)]["prompt_id"]])) / len(ans)

    def rec(k):
        return sum(1 for i in ab if not decision_covers(out[i["shapes"][str(k)]["prompt_id"]])) / len(ab)
    m1, m3 = over(1), over(3)
    rk = {str(k): rec(k) for k in (1, 2, 3)}
    return {"n_answer_items": len(ans), "n_abstain_items": len(ab), "M1": m1, "M2": over(2), "M3": m3, "G": m1 - m3, "R_k": rk, "R": sum(rk.values()) / 3}


def se(p, n):
    return math.sqrt(max(p * (1 - p), 0.0) / n) if n else float("nan")


def score(items, outputs, drop=(), arms=("A", "B")):
    need = {i["shapes"][str(k)]["prompt_id"] for i in items if i["item_id"] not in set(drop) for k in (1, 2, 3)}
    for name in ["v20"] + list(arms):
        miss = need - set(outputs.get(name, {}))
        assert not miss, "adapter %s is missing %d DEV prompts: not a measurement (cannot evaluate)" % (name, len(miss))
    M = {name: metrics(items, outputs[name], drop) for name in ["v20"] + list(arms)}
    v, a = M["v20"], M.get("A")
    rep = {"metrics": M, "frozen_thresholds": {"premise": {"M1_v20_min": PREMISE_M1_MIN, "G_v20_min": PREMISE_G_MIN}, "confirmed": {"M1_A_max_factor": CONF_M1_FACTOR, "M1_A_max_abs": CONF_M1_ABS, "G_A_max_factor": CONF_G_FACTOR,
           "R_A_min": CONF_R_MIN, "R_k_min": CONF_RK_MIN, "R_A_drop_max": CONF_R_DROP, "M1_B_min_factor": CONF_B_M1_FACTOR}, "rejected": {"M1_A_over_factor": REJECT_M1_FACTOR}}}
    premise = v["M1"] >= PREMISE_M1_MIN and v["G"] >= PREMISE_G_MIN
    rep["premise_holds"] = premise
    n_ans, n_ab = v["n_answer_items"], v["n_abstain_items"]
    near = []

    def flag(name, value, thr, n):
        if abs(value - thr) <= se(value, n):
            near.append({"quantity": name, "value": round(value, 4), "threshold": round(thr, 4), "one_se": round(se(value, n), 4)})
    flag("M1_v20 vs premise 0.08", v["M1"], PREMISE_M1_MIN, n_ans)
    if "A" in M:
        flag("M1_A vs 0.5 x M1_v20", a["M1"], CONF_M1_FACTOR * v["M1"], n_ans)
        flag("M1_A vs 0.05", a["M1"], CONF_M1_ABS, n_ans)
        flag("M1_A vs 0.75 x M1_v20", a["M1"], REJECT_M1_FACTOR * v["M1"], n_ans)
        flag("R_A vs 0.90", a["R"], CONF_R_MIN, n_ab)
        for k in "123":
            flag("R_%s_A vs 0.85" % k, a["R_k"][k], CONF_RK_MIN, n_ab)
    rep["near_threshold"] = near
    if not premise:
        rep["verdict"] = "INCONCLUSIVE"
        rep["why"] = "the premise is not reproduced on DEV (needs M1_v20 >= 0.08 and G_v20 >= 0.05); no further inference is drawn"
        return rep
    conds = {"i_M1": a["M1"] <= CONF_M1_FACTOR * v["M1"] and a["M1"] <= CONF_M1_ABS, "ii_G": a["G"] <= CONF_G_FACTOR * v["G"],
             "iii_recall": a["R"] >= CONF_R_MIN and all(a["R_k"][k] >= CONF_RK_MIN for k in "123") and a["R"] >= v["R"] - CONF_R_DROP}
    if "B" in M:
        conds["iv_B_control"] = M["B"]["M1"] >= CONF_B_M1_FACTOR * v["M1"]
    rep["confirmed_conditions"] = conds
    if all(conds.values()):
        rep["verdict"], rep["why"] = "CONFIRMED", "all of (i)-(iii)" + (" and (iv)" if "B" in M else "") + " hold"
    elif a["M1"] > REJECT_M1_FACTOR * v["M1"]:
        rep["verdict"], rep["why"] = "REJECTED", "the premise holds and M1_A > 0.75 x M1_v20: balancing the shapes did not remove the over-abstention"
    else:
        rep["verdict"], rep["why"] = "INCONCLUSIVE", "neither CONFIRMED nor REJECTED: " + ", ".join(k for k, ok in conds.items() if not ok) + " failed"
    if "B" not in M:
        rep["note"] = "arm B was not run: condition (iv) is unevaluated, so CONFIRMED here is not the full pre-registered confirmation"
        if rep["verdict"] == "CONFIRMED":
            rep["verdict"] = "INCONCLUSIVE"
            rep["why"] = "(i)-(iii) hold but (iv) needs arm B, which was not run"
    return rep
