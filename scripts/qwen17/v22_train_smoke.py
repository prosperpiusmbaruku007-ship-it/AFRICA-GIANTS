# -*- coding: utf-8 -*-
"""THE v22 TRAINING SMOKE, KAGGLE DRIVER (founder, 2027-01-01; steps: kaggle/RUN_V22_TRAIN_SMOKE.md). NOT a training run: the data is not frozen, the adapter is deleted at the end, and nothing is uploaded.
Three launches of the v22 worker, each a fresh process group:
    1  256 rows, 2 epochs = 32 steps; stops itself at step 20, as a session limit would
    2  a fresh start from the step-20 checkpoint with its optimizer, to step 32
    3  the step-20 checkpoint again with a PLANTED loss that is not a number on one GPU at step 21: rule (i) must stop both GPUs, save apart, and block a rerun
WHAT IT TRAINS ON: v21 rows that stay in v22, and v22 rows whose sheet the founder SIGNED. Every other current v22 row is only tokenised, to find a row that is too long.
Importing this module does nothing (R40)."""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_train_run as R  # noqa: E402

V22 = os.path.join(REPO, "datasets", "qwen17_v22")
SHAPES, POOL, SHAPE_LOG, POOL_REPORT = "valid_shapes.jsonl", "pool.jsonl", "v22_shape_evals.jsonl", "v22_pool_report.json"
ROWS, FROM_V22, LONGEST = 256, 64, 8                                     # rows trained; how many of them are v22 rows (fewer if fewer are signed); how many are the longest of the pool
PAUSE, STOP_AT = 20, 21
LOG, OUT = "v22_smoke_worker.log", "v22_train_smoke.json"


class LocalHub(R.Hub):
    """the v21 Hub with a folder in place of Hugging Face: the same paths, no network, no token."""

    def __init__(self, folder, run):
        self.repo, self.root, self.folder = "this notebook's disk", run + "/", folder

    def _p(self, path):
        return os.path.join(self.folder, *self.dest(path).split("/"))

    def files(self):
        top = os.path.join(self.folder, self.root)
        return sorted(os.path.relpath(os.path.join(a, f), top).replace(os.sep, "/") for a, _b, c in os.walk(top) for f in c)

    def put_dir(self, folder, path, message, only=None, tries=3):
        t = self._p(path)
        shutil.rmtree(t, ignore_errors=True)
        os.makedirs(t)
        for f in os.listdir(folder):
            if (only is None or f in only) and os.path.isfile(os.path.join(folder, f)):
                shutil.copy(os.path.join(folder, f), os.path.join(t, f))

    def put_json(self, obj, path, message, tries=3):
        os.makedirs(os.path.dirname(self._p(path)), exist_ok=True)
        with open(self._p(path), "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1)

    def get_dir(self, path, into):
        return shutil.copytree(self._p(path), into)


# ---- the rows ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _json(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return json.load(f)


def _order(i):
    return hashlib.sha256(("v22 smoke\n" + i).encode("utf-8")).hexdigest()


def current_rows():
    """(v21 rows that stay, v22 rows, ids of the v22 rows training may take). Not the v22 dataset: rows are still being written and read."""
    import v22_verdicts as V
    v21 = R._rows(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"))
    new = [r for n in range(1, 18) for r in _json("docs", "v22_new_rows", "batch_%02d.json" % n)["rows"]]
    again = _json("docs", "v22_new_rows", "rereads.json")["rows"]
    gone = set(_json("datasets", "qwen17_v22", "valid_report.json")["held_out_of_training"]) | {e["replaces"] for e in _json("docs", "review", "v22_reads", "index.json")["rows"] if e.get("replaces")} | {r["v22_from"] for r in again}
    return [r for r in v21 if r["id"] not in gone], new + again, V.usable_ids(new)


def draw(stay, v22, usable, n=ROWS, n22=FROM_V22, longest=LONGEST):
    """the smoke's rows: signed v22 rows, the longest of the v21 rows that stay, and the rest by family in turn."""
    size = lambda r: -sum(len(m["content"]) for m in r["messages"])      # noqa: E731
    out = sorted((r for r in v22 if r["id"] in usable), key=lambda r: _order(r["id"]))[:n22]
    out += sorted(stay, key=lambda r: (size(r), r["id"]))[:longest]
    have, fam = {r["id"] for r in out}, collections.defaultdict(list)
    for r in sorted(stay, key=lambda r: _order(r["id"]), reverse=True):
        if r["id"] not in have:
            fam[r.get("v21_family")].append(r)
    while len(out) < n:
        for f in sorted(fam, key=str):
            if fam[f] and len(out) < n:
                out.append(fam[f].pop())
    return out


def smoke_data(out):
    stay, v22, usable = current_rows()
    rows, signed = draw(stay, v22, usable), {r["id"] for r in v22}
    assert not {r["id"] for r in rows if r["id"] in signed} - usable, "a row of an unsigned sheet"
    s = R.slices()
    va = {r["id"]: r for r in R._rows(os.path.join(R.V20_DIR, "valid.jsonl"))}
    R.write_data(out, rows, [va[i] for i in s["smoke_valid"]["ids"]], R.clean_rows()[:8])
    shutil.copy(os.path.join(V22, SHAPES), os.path.join(out, SHAPES))
    with open(os.path.join(out, POOL), "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in stay + v22)
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(out, fn) for fn in ("train.jsonl", "valid.jsonl", SHAPES, POOL)])
    return {"trained": len(rows), "of_them_signed_v22_rows": sum(r["id"] in usable for r in rows), "pool": len(stay) + len(v22), "pool_v21_rows_that_stay": len(stay), "pool_v22_rows": len(v22), "v22_rows_signed_and_ok": len(usable)}


# ---- the checks --------------------------------------------------------------------------------------------------------------------------------------------------------------------
def planted_rules():
    """{name: (what the rule said, what it must say)} on planted histories, both directions, at the signed lines."""
    ev = lambda *p: [{"step": s, "eval_loss": v} for s, v in p]          # noqa: E731
    ok = [{"step": 100, "loss": 0.3}]
    nan = float("nan")
    cases = {"a healthy history": (ok + ev((300, 0.30), (400, 0.33), (500, 0.34)), None), "(i) a loss that is not a number": ([{"step": 5, "loss": nan}], "i"), "(ii) two evals in a row more than 25% up": (ok + ev((300, 0.30), (400, 0.38), (500, 0.38)), "ii"),
             "(ii) only one such eval": (ok + ev((300, 0.30), (400, 0.38), (500, 0.37)), None), "(iii) training loss 1.0 at step 100": ([{"step": 100, "loss": 1.0}], "iii"), "a shape or CLEAN loss of 99, or not a number": (ok + [{"step": 400, "shape_safety_self_harm_loss": 99.0, "clean121_loss": nan}], None)}
    return {k: ((R.stop_decision(h) or {}).get("rule"), want) for k, (h, want) in cases.items()}


def shape_evals(work):
    p = os.path.join(work, SHAPE_LOG)
    return [json.loads(ln) for ln in open(p, encoding="utf-8")] if os.path.exists(p) else []


def valid_rows(work):
    """{step: the loss of every valid row, both GPUs together}"""
    out = {}
    for f in sorted(f for f in os.listdir(work) if f.startswith("v22_valid_rows_rank")):
        for r in R._rows(os.path.join(work, f)):
            out[r["step"]] = out.get(r["step"], []) + r["rows"]
    return out


def moved(rows, least=1e-4):
    """how many valid rows changed their own loss between steps 16 and 32; -1 when the two evals are not both there, or not of the same rows."""
    a, b = rows.get(16, []), rows.get(32, [])
    return sum(abs(x - y) > least for x, y in zip(a, b)) if a and len(a) == len(b) else -1


def checks(work, resumed_at, first, stopped, latest_before, log, want_rows):
    """every claim of the smoke, each from a file the run wrote. `first` and `stopped` are the two on-disk hubs."""
    a, b, ev, vr = set(first.files()), set(stopped.files()), shape_evals(work), valid_rows(work)
    num = lambda v: isinstance(v, float) and v == v and abs(v) != float("inf")     # noqa: E731
    marker = json.load(open(stopped._p(R.MARKER), encoding="utf-8")) if R.MARKER in b else {}
    try:
        R.find_resume(stopped, {}, os.path.join(work, "never"))
        refused = False
    except SystemExit as e:
        refused = "stop rule fired" in str(e)
    mem = [json.load(open(os.path.join(work, f), encoding="utf-8")) for f in sorted(os.listdir(work)) if f.startswith("v22_memory_")]
    return {
        "per-shape eval_loss at steps 16 and 32, all nine slices, every row": [e["step"] for e in ev] == [16, 32] and all(e["rows"] == want_rows and set(e["loss"]) == set(want_rows) and all(map(num, e["loss"].values())) for e in ev),
        "eval_loss differs between step 16 and step 32": [e["step"] for e in ev] == [16, 32] and ev[0]["eval_loss"] != ev[1]["eval_loss"],
        "more than half of the valid rows changed their own loss": 2 * moved(vr) > len(vr.get(16, [])),
        "a fresh launch resumed from step %d" % PAUSE: resumed_at == PAUSE and "SESSION LIMIT at step %d" % PAUSE in log,
        "the optimizer came back too": "RESUME: optimizer state loaded" in log and "optimizer starts FRESH" not in log,
        "the resumed run finished all 32 steps": R.FINAL + "/training_manifest.json" in a and json.load(open(os.path.join(first._p(R.FINAL), "training_manifest.json"), encoding="utf-8"))["global_steps"] == 32,
        "no stop rule fired on the healthy run": R.MARKER not in a,
        "the planted bad loss stopped the run at step %d by rule (i)" % STOP_AT: (marker.get("rule"), marker.get("step")) == ("i", STOP_AT) and R.STOPPED + "/optimizer.pt" in b and not any(f.startswith(R.FINAL) for f in b),
        "the healthy checkpoint was not touched by the stop": latest_before == R.step_of(stopped._p(R.LATEST)),
        "a rerun after the stop is refused": refused,
        "the three stop rules on planted histories": all(got == want for got, want in planted_rules().values()),
        "GPU memory below 95% in every launch": len(mem) == 6 and all(m["peak_reserved_gb"] < 0.95 * m["gpu_gb"] for m in mem),
    }


# ---- the run -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def config(pin, data, sha, hub, work, start, bf16):
    return dict(R.config("smoke", pin, data, sha, hub.root, work, start, bf16), ckpt_dir=os.path.join(work, "ckpt_v22_smoke"), save_every=8, eval_every=16, eval_rows=8, hub_dir=hub.folder, hub_run=hub.root.rstrip("/"), launch="1", plant_nonfinite_at=None)


def launch(cfg, token):
    path = os.path.join(cfg["out_dir"], "v22_worker_config.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    env = dict(os.environ, NCCL_IB_DISABLE="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false", **({"HF_TOKEN": token} if token else {}))
    cmd = [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node=2", os.path.join(HERE, "train_worker_v22.py"), "--config", path]
    with open(os.path.join(cfg["out_dir"], LOG), "a", encoding="utf-8") as log:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, env=env, cwd=cfg["out_dir"])
        for line in p.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()
        rc = p.wait()
    if rc:
        raise SystemExit("STOPPED: the training worker exited with code %d in launch %s. Send the last 40 lines; do not rerun." % (rc, cfg["launch"]))


def run(pin, work, start, token, bf16, go=launch):
    tmp, data = os.path.join(work, "v22_smoke_tmp"), os.path.join(work, "v22_smoke_data")
    for p in (tmp, data):
        shutil.rmtree(p, ignore_errors=True)
    for f in os.listdir(work):
        if f in (SHAPE_LOG, LOG, POOL_REPORT, OUT) or f.startswith(("v22_memory_", "v22_valid_rows_")):
            os.remove(os.path.join(work, f))                             # an earlier try's lines must not pass for this run's
    counts = smoke_data(data)
    print("RELAY | rows: " + " | ".join("%s %s" % (k, v) for k, v in counts.items()), flush=True)
    first, stopped = LocalHub(tmp, "run"), LocalHub(tmp, "stop")
    cfg = config(pin, data, R.dataset_sha256(data), first, work, start, bf16)
    fresh = lambda: shutil.rmtree(cfg["ckpt_dir"], ignore_errors=True)   # noqa: E731  (a new Kaggle session has no local files)
    fresh()
    go(dict(cfg, pause_at_step=PAUSE), token)
    fresh()
    shutil.copytree(os.path.join(tmp, "run"), os.path.join(tmp, "stop"))
    ck = R.find_resume(first, R.run_card(cfg), os.path.join(tmp, "resume"))
    at = R.step_of(ck)
    go(dict(cfg, resume_path=ck, launch="2"), token)
    fresh()
    ck = R.find_resume(stopped, R.run_card(cfg), os.path.join(tmp, "resume"))
    go(dict(cfg, resume_path=ck, launch="3", hub_run="stop", root="stop/", plant_nonfinite_at=STOP_AT), token)
    want = dict(collections.Counter(r["v22_slice"] for r in R._rows(os.path.join(data, SHAPES))))
    got = checks(work, at, first, stopped, at, open(os.path.join(work, LOG), encoding="utf-8").read(), want)
    for k, v in got.items():
        print("RELAY | v22 smoke check: %-75s %s" % (k, "ok" if v else "FAILED"))
    minutes = (time.time() - start) / 60.0
    pool = json.load(open(os.path.join(work, POOL_REPORT), encoding="utf-8"))
    rep = {"what": "v22 training smoke; not a training run, adapter deleted, nothing uploaded", "pin": pin, "pass": all(got.values()), "checks": got, "rows": counts, "pool": pool, "shape_evals": shape_evals(work), "valid_rows": valid_rows(work), "stop_rules": {k: list(v) for k, v in planted_rules().items()}, "minutes": round(minutes, 1)}
    with open(os.path.join(work, OUT), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rep, indent=1) + "\n")
    fresh()
    for p in (tmp, data, os.path.join(work, "adapter_final_v21")):       # the adapter, its checkpoints and the rows leave the disk; the logs stay
        shutil.rmtree(p, ignore_errors=True)
    print("RELAY | v22 SMOKE %s | %.0f minutes | adapter deleted, nothing uploaded" % ("PASS" if rep["pass"] else "FAIL", minutes))
    if not rep["pass"]:
        raise SystemExit("v22 SMOKE FAIL: send the RELAY lines and %s" % OUT)
    return rep


def main(clone, pin, work="/kaggle/working"):
    import v21_g0
    v21_g0.require_g0()
    assert os.path.realpath(clone) == os.path.realpath(REPO), "this module was not imported from the pinned clone"
    start = time.time()
    R.ensure_packages()
    g = R.gpus()
    print("RELAY | v22 SMOKE | commit %s | GPUs %s" % (pin[:12], ", ".join("%s %.1f GB" % x[:2] for x in g)))
    try:
        token = R.hf_token()                                             # only speeds the public base model's download; no code here uploads
    except SystemExit:
        token = None
        print("no Hugging Face secret attached: the public base model is downloaded without one")
    run(pin, work, start, token, all(x[2] >= 8 for x in g))
