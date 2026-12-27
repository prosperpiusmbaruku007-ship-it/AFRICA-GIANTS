# -*- coding: utf-8 -*-
"""v21p drift explained from STORED DATA ONLY (2026-12-28): counts of the 121-row CLEAN guard slice by task family, against v20 train (what v20 trained on), arm A and arm B train (what the pilot trained on), and the pilot-2 replay.
No model, no GPU, no loss is recomputed; the pilot's own measured losses are typed in below as RECORDED (relayed by the founder, 2026-12-28) and are not derived here.
    python eval/controls/v21_phase0/pilot_drift_composition.py     -> eval/controls/v21_phase0/pilot_drift_composition_out.json"""
import io
import json
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import build_pilot_v21p as BP  # noqa: E402
import build_pilot_v21p2 as B2  # noqa: E402
import topup_stop_apply_rule as T  # noqa: E402

RECORDED = {"source": "founder's relay of the Kaggle run, 2026-12-28 (not recomputed here)", "guard_threshold": 0.0695, "stopped_at_step": 23, "of_steps": 69,
            "arm_A": {"gate_receipt": "1c8aca75f992", "clean_eval_loss": 0.07398, "info_loss_300_new_v20_rows": 0.01486, "tokens_per_s": 225},
            "arm_B": {"gate_receipt": "a52e00a29cf3", "clean_eval_loss": 0.08129, "info_loss_300_new_v20_rows": 0.01261, "tokens_per_s": 197},
            "v20_reference": {"clean_eval_loss_final_step_311": 0.06428, "info_loss": 0.012795}}


def shares(rows):
    c = collections.Counter(B2.group_of(r) for r in rows)
    n = len(rows)
    return {"rows": n, "by_group": {k: {"rows": c[k], "share": round(c[k] / n, 4)} for k in sorted(c)}}


def kind_shares(rows):
    c = collections.Counter(("understand" if r["kind"] == "understand" else ("writer abstain" if BP.cov(r) is False else "writer answer")) for r in rows)
    n = len(rows)
    return {k: {"rows": c[k], "share": round(c[k] / n, 4)} for k in ("understand", "writer answer", "writer abstain")}


def main():
    TL = BP.token_len()[0]
    clean, _info = T.clean_ids()
    valid = {r["id"]: r for r in BP.jl(os.path.join(BP.V20, "valid.jsonl"))}
    cs = [valid[i] for i in clean]
    v20 = BP.jl(os.path.join(BP.V20, "train.jsonl"))
    A = BP.jl(os.path.join(REPO, "datasets", "qwen17_pilot_v21p_A", "train.jsonl"))
    B = BP.jl(os.path.join(REPO, "datasets", "qwen17_pilot_v21p_B", "train.jsonl"))
    out = {"recorded_pilot_result": RECORDED, "clean_slice_ids_sha256_flag_file": T.CONFLICTS_SHA256, "clean_slice": {"by_kind": kind_shares(cs), "by_group": shares(cs)["by_group"], "n": len(cs),
           "history_len_gt_0": sum(1 for r in cs if r.get("history_len")), "rule_ids": dict(collections.Counter(r["rule_id"] for r in cs).most_common())},
           "v20_train": {"by_kind": kind_shares(v20), "rows": len(v20), "optimizer_steps": -(-len(v20) // 16)},
           "pilot_arm_A_train": {"by_kind": kind_shares(A), "rows": len(A)}, "pilot_arm_B_train": {"by_kind": kind_shares(B), "rows": len(B)},
           "understand_rows_in_either_pilot_arm": sum(1 for r in A + B if r["kind"] == "understand"),
           "v20_start_adapter_note": "v20 itself was a top-up from v19 on its WHOLE 4,965-row train file (all task families together, 311 steps); the pilot is a top-up from v20 on 1,104 writer-only rows (69 steps)",
           "warmup_steps": {"pilot_69_steps": round(0.03 * 69), "v20_311_steps": round(0.03 * 311)}, "tokens": {"arm_A": sum(TL(r) for r in A), "arm_B": sum(TL(r) for r in B)}}
    p = os.path.join(HERE, "pilot_drift_composition_out.json")
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("clean_slice", "v20_train", "pilot_arm_A_train", "pilot_arm_B_train", "understand_rows_in_either_pilot_arm", "warmup_steps", "tokens")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
