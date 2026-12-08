# -*- coding: utf-8 -*-
"""STAGE-1 SERVING SMOKE WORKER: ONE setup on ONE GPU over the fixed set (serving_smoke_set), with the PRODUCTION short prompts for every setup (CORE_V2_ADAPTER_PROMPTS and CORE_V2_FRAME_V2 are switched on in this process).
Config JSON (argv[1]): mode, adapter_dir, repo_dir, valid_path, out_dir, gpu_index. Writes out_dir/smoke_<mode>.json after every phase; a setup that cannot run writes the exact reason and exits 0 (a finding, not a crash).
Never writes into any dataset; reads valid.jsonl and the sealed conversation sets only. The HF token comes from the HF_TOKEN env var and is never printed."""
import json
import os
import statistics
import subprocess
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["CORE_V2_ADAPTER_PROMPTS"] = "1"      # the production short prompts, for EVERY setup (flag read by chike.core_v2.frame / phrase)
os.environ["CORE_V2_FRAME_V2"] = "1"
import eval_local as EL            # noqa: E402
import eval_scoring as ES          # noqa: E402
import eval_suites as SU           # noqa: E402
import eval_worker as EW           # noqa: E402
import serving_smoke_report as SR  # noqa: E402
import serving_smoke_set as SS     # noqa: E402


class VramSampler(threading.Thread):
    """Peak `memory.used` of one GPU from nvidia-smi (covers vLLM's engine subprocess, which torch in this process cannot see)."""

    def __init__(self, idx):
        super().__init__(daemon=True)
        self.idx, self.peak, self.stop = idx, 0.0, False

    def sample(self):
        try:
            o = subprocess.run(["nvidia-smi", "-i", str(self.idx), "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.strip()
            return float(o.splitlines()[0]) / 1024.0
        except Exception:                                                           # noqa: BLE001
            return 0.0

    def run(self):
        while not self.stop:
            self.peak = max(self.peak, self.sample())
            time.sleep(1.5)


def main(cfg):
    mode, out = cfg["mode"], os.path.join(cfg["out_dir"], "smoke_%s.json" % cfg["mode"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    res = {"setup": mode, "what": SU.MODES[mode], "ran": False}

    def save():
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if mode == "vllm_fp8":
        res.update(SR.FP8_ESTIMATE)
        save()
        return
    repo = cfg["repo_dir"]
    sys.path.insert(0, repo)
    sampler = VramSampler(cfg.get("gpu_index", 0))
    sampler.start()
    try:
        if mode in EW.VLLM_MODES:
            pf = EW.vllm_preflight()
            res["preflight"] = pf
            if not str(pf["verdict"]).startswith("OK"):
                res["reason"] = pf["verdict"]
                save()
                return
        t0 = time.time()
        stack = EW.VllmStack(cfg["adapter_dir"], mode) if mode in EW.VLLM_MODES else EW.HFStack(mode, cfg["adapter_dir"], 0)
        res["load_s"] = round(time.time() - t0)
        weights_gb = sampler.sample()
        res["vram_after_load_gb"] = round(weights_gb, 2)
    except Exception as e:                                                          # noqa: BLE001
        res["reason"] = "%s: %s" % (type(e).__name__, str(e)[-700:])
        res["traceback_tail"] = traceback.format_exc()[-900:]
        sampler.stop = True
        save()
        return
    try:
        valid = ES.load_rows(cfg["valid_path"])
        items = SS.select(valid, repo)
        res["set"] = {"n": len(items), "sha256": SS.set_hash(items), "strata": SS.strata_counts(items)}
        from chike.core_v2 import frame as F, phrase as P
        guided = mode in EW.VLLM_MODES
        rows = [i["row"] for i in items if i["type"] in ("frame", "answer")]
        preds, lat = {}, []
        for r in rows:                                                              # sequential: honest single-request latency
            t = time.time()
            o = stack.generate(r["messages"][:-1], (F.SCHEMA_V2 if r["kind"] == "understand" else P.PHRASE_SCHEMA) if guided else None, 400 if r["kind"] == "understand" else 450)
            lat.append(time.time() - t)
            preds[r["id"]] = o["text"]
        sc = ES.score(rows, preds)
        fa = [v["rate"] for v in sc["frame_field_accuracy"].values() if v["rate"] is not None]
        miss = 0
        for it in items:
            if it["stratum"] in ("frame_safety", "frame_oos"):
                gold, got = json.loads(it["row"]["messages"][-1]["content"]), ES._parse(preds[it["item"]]) or {}
                miss += int(got.get("safety_intent") != gold.get("safety_intent") or got.get("is_out_of_scope") != gold.get("is_out_of_scope"))
        res.update({"frame_field_mean": round(sum(fa) / len(fa), 4) if fa else None, "frame_fields": sc["frame_field_accuracy"], "covers_accuracy": sc["covers_accuracy"]["rate"], "abstain": sc["abstain"],
                    "json_valid": round((sc["valid_json"]["understand"]["ok"] + sc["valid_json"]["answer"]["ok"]) / max(1, sc["valid_json"]["understand"]["n"] + sc["valid_json"]["answer"]["n"]), 4),
                    "figures_not_in_question_or_facts": sc["answer_figures_not_in_question_or_facts"]["n"], "safety_misses": miss, "safety_items": sum(1 for i in items if i["stratum"] in ("frame_safety", "frame_oos")),
                    "latency_median_s": round(statistics.median(lat), 2), "latency_p95_s": round(sorted(lat)[int(0.95 * (len(lat) - 1))], 2), "single_call_n": len(lat), "predictions": preds})
        save()
        model = EW.build_local_model(stack, repo, EL.LocalCore(stack.generate, build="smoke-" + mode, generate_batch=stack.generate_batch))
        EL.install(model.core, model)
        for sub in ("eval/core_v2", "eval/controls", "eval/conversation"):
            sys.path.insert(0, os.path.join(repo, sub))
        import holdout_run as HR    # noqa: E402  (eval/core_v2/holdout_run.py: run_v2 + grade, reused so the grading is the harness's own)
        pipe = []
        from chike.scoring import score_question
        refusals = json.load(open(os.path.join(repo, "kaggle", "chike_config.json"), encoding="utf-8"))["refusal_phrases"]
        for it in items:
            t = time.time()
            if it["type"] == "gate":
                o = model.run_v2.remote(it["question"], None, phrase=True, covers=True, cards=True)
                pipe.append({"item": it["item"], "stratum": "gate", "reply": o.get("reply"), "path": o.get("path"), "pass": bool(score_question(it["q"], o.get("reply") or "", refusals)), "s": round(time.time() - t, 1)})
            elif it["type"] == "conversation":
                turns = HR.run_v2(it["conv"], model)
                for tr, spec in zip(turns, it["conv"]["turns"]):
                    tr.update(HR.grade(tr, spec))
                pipe.append({"item": it["item"], "stratum": it["stratum"], "turns": [{"u": x["u"], "got": x["got"], "path": x.get("path"), "reply": x.get("reply"), "pass": x["indicative_pass"]} for x in turns],
                             "pass": all(x["indicative_pass"] for x in turns), "s": round(time.time() - t, 1)})
            res["pipeline"] = pipe
            save()
        res["pipeline_indicative_pass"] = round(sum(1 for p in pipe if p["pass"]) / len(pipe), 4) if pipe else None
        res["pipeline_note"] = "INDICATIVE only (R38): every reply is stored for a person to read; the gate pass is the REGEX scorer (continuity, R12b)"
        res["unguided_json_failures"] = model.core.json_failures
        res["vram_peak_gb"] = round(max(sampler.peak, weights_gb), 2)
        res["l4_fit"] = SR.l4_fit(weights_gb)
        res["ran"] = True
    except Exception as e:                                                          # noqa: BLE001
        res["reason"] = "ran but failed mid-run: %s: %s" % (type(e).__name__, str(e)[-500:])
        res["traceback_tail"] = traceback.format_exc()[-900:]
    finally:
        sampler.stop = True
        save()


if __name__ == "__main__":
    main(json.load(open(sys.argv[1], encoding="utf-8")))
