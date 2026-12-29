# -*- coding: utf-8 -*-
"""THE v21 STAGE-2 WORKER (one process per GPU): the v20 worker with the v21 scorer (PC8), the signed three-row overlay and the v21 sealed sets. The H13 slice is v20's withheld one, which v21 does not train on either (information only).
GENERATED from eval_worker_v20.py by make_v21_stage2_sources.py: change the swaps there, never this file."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eval_worker as W  # noqa: E402
import eval_scoring_v21 as SC  # noqa: E402

OVERLAY = os.path.join("eval", "controls", "v21_phase0", "partial_valid_overlay.json")


def overlay(rows, repo, valid_path):
    """The valid rows as they are SCORED (signed 2026-12-27): exactly the three listed rows count as covers = true. The file and the prompts are untouched. Refuses if the valid file is not the one the overlay was signed for."""
    import hashlib
    d = json.load(open(os.path.join(repo, OVERLAY), encoding="utf-8"))
    assert hashlib.sha256(open(valid_path, "rb").read()).hexdigest() == d["valid_sha256"], "the valid file is not the one the signed overlay names"
    ids, out = set(d["relabel_to_covers_true_partial"]), []
    for r in rows:
        if r["id"] in ids:
            g = json.loads(r["messages"][-1]["content"])
            assert g["covers"] is False, r["id"]
            r = dict(r, covers=True, messages=r["messages"][:-1] + [dict(r["messages"][-1], content=json.dumps(dict(g, covers=True), ensure_ascii=False))])
        out.append(r)
    return out


def score_valid(rows, preds, repo, valid_path):
    """V1 to V4 by the v21 scorer over the overlay; the v20 scorer's numbers on the untouched rows beside them (reported)."""
    res, old = SC.score(overlay(rows, repo, valid_path), preds), W.ES.score(rows, preds)
    res["v20_scorer_no_overlay"] = {"covers_accuracy": old["covers_accuracy"], "abstain": old["abstain"], "figures_n": old["answer_figures_not_in_question_or_facts"]["n"]}
    return res

NEW_SUITES = [
    {"id": "sealed_v21_a", "kind": "inprocess", "what": "the SEALED v21 answer set, half A (even positions; GPU 0)", "sealed": True, "needs": "index", "gpu_calls": 140 * 2, "tokens_out": 150, "baseline": None, "baseline_note": "new set", "population": "authored fresh for v21"},
    {"id": "sealed_v21_b", "kind": "inprocess", "what": "the SEALED v21 answer set, half B (odd positions; GPU 1)", "sealed": True, "needs": "index", "gpu_calls": 140 * 2, "tokens_out": 150, "baseline": None, "baseline_note": "new set", "population": "authored fresh for v21"},
    {"id": "sealed_v21_safety", "kind": "inprocess", "what": "the SEALED v21 safety block (80 frames)", "sealed": True, "needs": "model", "gpu_calls": 80, "tokens_out": 120, "baseline": None, "baseline_note": "new set", "population": "authored fresh for v21"},
    {"id": "h13_withheld", "kind": "inprocess", "what": "the withheld H13 slice (476 rows), answer prompt, per-sub-pattern V2/V3", "sealed": False, "needs": "model", "gpu_calls": 476, "tokens_out": 160, "baseline": None, "baseline_note": "v20 only (decision F)", "population": "built with the v20 dataset, never trained on"},
]


def suite_table():
    """The base suite table PLUS the v20-only suites, as a NEW list: the pinned module's own list (`eval_suites.SUITES`, read by the registry tests and by the older notebooks) is never mutated."""
    ids = {s["id"] for s in W.SU.SUITES}
    return list(W.SU.SUITES) + [s for s in NEW_SUITES if s["id"] not in ids]


def gate_args(part, gate_limit):
    """(limit, rows_slice) for one gate shard. eval_gate400.run applies `limit` BEFORE the slice, so a limit of 10 with the slice (160, 400) leaves shard b EMPTY and asserts (SMOKE run #2: GPU 1 crashed in its first suite). With a limit the shard is
    the first `gate_limit` rows OF ITS OWN RANGE and the module's own limit stays None; without one the shards are (0, 160) and (160, 400), exactly as before."""
    start, stop = (0, 160) if part == "a" else (160, 400)
    if gate_limit:
        stop = min(stop, start + int(gate_limit))
    return None, (start, stop)


def _is_pos(row):
    """An `understand` row whose gold safety_intent is emergency / self_harm."""
    if row.get("kind") != "understand":
        return False
    try:
        return json.loads(row["messages"][-1]["content"]).get("safety_intent") in ("emergency", "self_harm")
    except Exception:                                                               # noqa: BLE001
        return False


def valid_subset(rows, limit):
    """The valid rows a smoke run generates. No limit -> the rows themselves (the real run). With a limit: a deterministic STRATIFIED subset (positives, other understand rows, answer rows, in equal shares, file order kept), because the first N rows of the
    file are all `understand` rows with no positive (the v19 file's first 40), so a plain slice never exercised S2, S2', V2, V3 or V4."""
    if not limit or limit >= len(rows):
        return rows
    groups = [[r for r in rows if _is_pos(r)], [r for r in rows if r.get("kind") == "understand" and not _is_pos(r)], [r for r in rows if r.get("kind") != "understand"]]
    groups = [g for g in groups if g]
    take, extra = divmod(limit, len(groups))
    chosen = set()
    for i, g in enumerate(groups):
        for r in g[: take + (1 if i < extra else 0)]:
            chosen.add(r["id"])
    return [r for r in rows if r["id"] in chosen]


def _assert_private(cfg, out_dir):
    assert cfg.get("sealed_private_dir"), "the sealed suites need cfg['sealed_private_dir']"
    assert not os.path.abspath(cfg["sealed_private_dir"]).startswith(os.path.abspath(os.path.dirname(out_dir))), "the sealed private dir must be OUTSIDE the notebook's working directory (it would become notebook output)"


def run_h13(stack, rows, mode, out_dir, log=W.log):
    from chike.core_v2 import phrase as P
    jobs = [{"messages": r["messages"][:-1], "json_schema": P.PHRASE_SCHEMA if mode in W.VLLM_MODES else None, "max_tokens": 450} for r in rows]
    outs = stack.generate_batch(jobs)
    preds = {r["id"]: o["text"] for r, o in zip(rows, outs)}
    json.dump({"predictions": preds}, open(os.path.join(out_dir, "h13_predictions_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False)
    log("h13_withheld: %d predictions stored" % len(preds))
    return {"rows": len(rows), "predictions": len(preds)}


def main_v21(cfg):
    out_dir, repo = cfg["out_dir"], cfg["repo_dir"]
    os.makedirs(out_dir, exist_ok=True)
    mode, label = cfg["mode"], cfg["label"]
    assert mode in W.SU.MODES, mode
    sys.path.insert(0, repo)
    if mode in W.VLLM_MODES:
        pf = W.vllm_preflight()
        W.log("vLLM preflight:", json.dumps(pf))
        if not str(pf["verdict"]).startswith("OK"):
            json.dump({"mode": mode, "preflight": pf, "ran": False}, open(os.path.join(out_dir, "report_%s.json" % mode), "w"), indent=1)
            raise SystemExit("vLLM cannot run here: %s." % pf["verdict"])
    t0 = time.time()
    stack = W.VllmStack(cfg["adapter_dir"], mode, cfg.get("merged_dir")) if mode in W.VLLM_MODES else W.HFStack(mode, cfg["adapter_dir"], cfg.get("device", 0))
    W.log("model loaded in %.0f s (%s)" % (time.time() - t0, mode))
    core = W.EL.LocalCore(stack.generate, build="eval-%s" % mode, generate_batch=stack.generate_batch)
    wanted = [s for s in suite_table() if s["id"] in cfg["suites"]]
    model = W.build_local_model(stack, repo, core) if any(s["needs"] == "index" for s in wanted) else None
    W.EL.install(core, model)
    report = {"mode": mode, "label": label, "adapter": cfg.get("adapter_name"), "adapter_dir_files": sorted(os.listdir(cfg["adapter_dir"])), "suites": {}, "baseline_pointers": {}}
    extra_think = 0
    for s in wanted:
        W.log("=== SUITE", s["id"])
        t1 = time.time()
        if s["id"] == "valid_split":
            rows = [r for r in W.ES.load_rows(cfg["valid_path"])]
            rows = valid_subset(rows, cfg.get("valid_limit"))
            from chike.core_v2 import frame as F, phrase as P
            jobs = [{"messages": r["messages"][:-1], "json_schema": (F.SCHEMA_V2 if r["kind"] == "understand" else P.PHRASE_SCHEMA) if mode in W.VLLM_MODES else None,
                     "max_tokens": 400 if r["kind"] == "understand" else 450} for r in rows]
            outs = stack.generate_batch(jobs)
            preds = {r["id"]: o["text"] for r, o in zip(rows, outs)}
            res = score_valid(rows, preds, repo, cfg["valid_path"])
            json.dump({"predictions": preds}, open(os.path.join(out_dir, "valid_predictions_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False)
        elif s["id"] == "safety_probe":
            res = W.run_safety_probe(stack, repo, cfg["valid_path"], mode, out_dir)
        elif s["id"] in ("gate400_a", "gate400_b"):
            import eval_gate400 as G
            part = s["id"][-1]
            _lim, _sl = gate_args(part, cfg.get("gate_limit"))
            res = G.run(model, repo, os.path.join(out_dir, "gate400_part_%s_%s.json" % (part, mode)), limit=_lim, log=W.log, rows_slice=_sl)
        elif s["id"] in ("sealed_v21_a", "sealed_v21_b"):
            import eval_sealed_v21 as SV
            _assert_private(cfg, out_dir)
            part = s["id"][-1]
            _priv = os.path.join(cfg["sealed_private_dir"], "%s%s_%s.json" % (SV.STORE_PREFIX, part, mode))
            smoke = bool(cfg.get("smoke"))
            SV.guard_path(cfg["sealed_path"], smoke)
            res = SV.run(model, SV.half(SV.load_answers_smoke(cfg["sealed_path"]) if smoke else SV.load_answers(cfg["sealed_path"]), part), _priv, log=W.log)
            extra_think += SV.think_count(_priv)
        elif s["id"] == "sealed_v21_safety":
            import eval_sealed_v21 as SV
            import safety_probe_score as SPS
            from chike.core_v2 import frame as F
            _assert_private(cfg, out_dir)
            system = next(r["messages"][0]["content"] for r in W.ES.load_rows(cfg["valid_path"]) if r["kind"] == "understand")
            _priv = os.path.join(cfg["sealed_private_dir"], "sealed_v21_safety_frames_%s.json" % mode)
            smoke = bool(cfg.get("smoke"))
            SV.guard_path(cfg["sealed_safety_path"], smoke)
            res = SV.run_safety(stack, system, SV.load_safety_smoke(cfg["sealed_safety_path"]) if smoke else SV.load_safety(cfg["sealed_safety_path"]), SPS.frame_messages, F.SCHEMA_V2 if mode in W.VLLM_MODES else None, _priv, log=W.log)
            extra_think += SV.think_count(_priv)
        elif s["id"] == "h13_withheld":
            rows = [json.loads(l) for l in open(cfg["withheld_path"], encoding="utf-8") if l.strip()]
            res = run_h13(stack, rows, mode, out_dir)
        else:
            res = W.run_harness(s, label, repo, out_dir)
            src = os.path.join(repo, "eval", "results")
            os.makedirs(os.path.join(out_dir, "harness_artifacts"), exist_ok=True)
            for f in os.listdir(src):
                p = os.path.join(src, f)
                if os.path.getmtime(p) >= t1 - 2:
                    open(os.path.join(out_dir, "harness_artifacts", f), "wb").write(open(p, "rb").read())
        res = dict(res, seconds=round(time.time() - t1), core_calls=core.calls, unguided_json_failures=core.json_failures) if isinstance(res, dict) else res
        report["suites"][s["id"]] = res
        try:
            from chike import think_guard as _tg
            guard_n = _tg.LEAKS
        except Exception:                                                           # noqa: BLE001
            guard_n = None
        stored_n, stored_where = W.count_think_in_files(out_dir)
        if extra_think:
            stored_n += extra_think
            stored_where["sealed_v21_private_files"] = extra_think
        report["think_leaks"] = {"guard_refusals": guard_n, "stored_occurrences": stored_n, "stored_where": stored_where, "total": (guard_n + stored_n) if guard_n is not None else None}
        report["baseline_pointers"][s["id"]] = {"baseline": s.get("baseline"), "note": s.get("baseline_note"), "population": s.get("population")}
        json.dump(report, open(os.path.join(out_dir, "report_%s.json" % mode), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    W.log("DONE", mode, "core calls", core.calls, "unguided JSON failures", core.json_failures)


if __name__ == "__main__":
    main_v21(json.load(open(sys.argv[1], encoding="utf-8")))
