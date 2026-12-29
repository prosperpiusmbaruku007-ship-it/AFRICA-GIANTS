# -*- coding: utf-8 -*-
"""THE v21 TRAINING RUN, KAGGLE DRIVER (master plan section G; steps for the founder: kaggle/RUN_V21_TRAIN.md). Imported by the one-cell notebook from a clone at a PINNED commit; the model work runs in separate processes
(scripts/qwen17/train_worker_v21.py under torch.distributed.run), so the notebook process never touches CUDA. Importing this module does nothing (R40).

    main("smoke", clone, pin, "")            # a tiny fixture through the SAME code path as the full run: train, save, mirror, "session limit", a fresh launch that resumes from the hub with the optimizer, epoch-1 copy, final adapter
    main("full", clone, pin, dataset_sha256) # refuses unless the dataset has exactly that hash AND scripts/qwen17/training_gate.py exits 0 (R50) AND no stop marker exists

WHAT IS DIFFERENT FROM THE v17-v20 CELLS, each because a three-session run needs it:
  * a hub error is an ERROR. The old cells read any exception as "no checkpoint" and "no stop marker": one network fault at the start of session 2 would have restarted from step 0 and overwritten the good checkpoint.
  * a resumed checkpoint must carry this dataset's hash and this recipe (run_card.json), or the run refuses.
  * a non-finite loss is read from the loss itself on every micro-batch (transformers replaces NaN in its logs by default, so a rule that read the log would never fire).
  * a STOPPED run's checkpoint goes to its own folder, so the last healthy checkpoint stays."""
import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v21"              # private; created if absent; FULL mode writes here only
SMOKE_REPO = "prospAprospA007/africa-giants-adapter-v21-smoke"          # private; SMOKE mode writes here only
LATEST, STOPPED, EPOCH1, FINAL, MARKER = "checkpoints_v21/latest", "checkpoints_v21/stopped", "checkpoints_v21/epoch1_NEVER_READ_ON_DEV", "adapter_v21", "checkpoints_v21/stop_rule.json"
DATASET = "datasets/qwen17_v21"
DEV_FROZEN = "eval/dev_v21_full/FROZEN.json"                            # the new DEV set is frozen by hash BEFORE any training (master plan section D)
SLICES = os.path.join(HERE, "v21_train_slices.json")                    # the 121 CLEAN ids and the smoke fixture's ids, both by hash
V20_DIR = os.path.join(REPO, "datasets", "qwen17_v20")
RECIPE = {"base_model": "Qwen/Qwen3-14B", "lora_r": 32, "lora_alpha": 64, "lora_dropout": 0.05, "lr": 1e-4, "epochs": 2, "warmup_ratio": 0.03, "weight_decay": 0.01, "global_batch_rows": 16, "per_device_batch": 1, "max_seq": 2560,
          "save_every": 100, "eval_every": 100, "eval_rows": 150, "seed": 17}          # master plan section G, unchanged; tests/test_v21_train.py reads the plan's sentence and compares
SESSION_LIMIT_HOURS = 11.0
SMOKE_LONGEST = 1280                                                    # tokens of the two synthetic rows of the smoke; the longest v17-v20 row was 1,078
STOP = {"eval_rise": 1.25, "eval_after_step": 300, "eval_consecutive": 2, "train_loss_below": 1.0, "train_loss_by_step": 100}
CLEAN_REPORTED = 0.0695                                                 # v20's own forgetting margin: REPORTED beside the CLEAN-slice loss, never a rule here


# ---- the stop rules (pure) -------------------------------------------------------------------------------------------------------------------------------------------------
def stop_decision(history, nonfinite_step=None):
    """None, or {"rule", "step", "why"}. `history` is the Trainer's log_history (it is saved in every checkpoint, so the rules see the whole run across sessions). Only the three signed rules; the CLEAN-slice loss is never read here."""
    if nonfinite_step is not None:
        return {"rule": "i", "step": nonfinite_step, "why": "a non-finite training loss"}
    for h in history:
        for k in ("loss", "eval_loss"):
            if k in h and not math.isfinite(float(h[k])):
                return {"rule": "i", "step": h.get("step"), "why": "a non-finite %s" % k}
    low, run = None, []
    for h in (x for x in history if "eval_loss" in x):
        v = float(h["eval_loss"])
        high = low is not None and h["step"] > STOP["eval_after_step"] and v > STOP["eval_rise"] * low
        run = run + [(h["step"], v)] if high else []
        if len(run) == STOP["eval_consecutive"]:
            return {"rule": "ii", "step": h["step"], "why": "eval_loss %s is more than 25%% above its minimum so far (%.5f) at two consecutive evals" % (" and ".join("%.5f (step %d)" % (x, s) for s, x in run), low)}
        low = v if low is None else min(low, v)
    for h in history:
        if "loss" in h and h["step"] >= STOP["train_loss_by_step"]:      # the first logged training loss at or after step 100 (logged every 5 steps, so step 100 itself)
            if not float(h["loss"]) < STOP["train_loss_below"]:
                return {"rule": "iii", "step": h["step"], "why": "the training loss is %.4f at step %d, not below 1.0" % (float(h["loss"]), h["step"])}
            break
    return None


# ---- the hub: two private repos, five paths ------------------------------------------------------------------------------------------------------------------------------------
class Hub:
    """Everything this run writes goes through here. `root` is "" in full mode and "smoke_<stamp>/" in smoke mode."""

    def __init__(self, mode, root, api=None, token=None, download=None):
        assert (mode, root == "") in (("full", True), ("smoke", False)), "refused: mode %r with root %r" % (mode, root)
        self.repo, self.root = {"full": ADAPTER_REPO, "smoke": SMOKE_REPO}[mode], root
        if api is None:
            from huggingface_hub import HfApi, snapshot_download
            api, download = HfApi(token=token), snapshot_download
        self.api, self.token, self.download = api, token, download

    def open(self):
        self.api.create_repo(self.repo, private=True, exist_ok=True)
        assert self.api.repo_info(repo_id=self.repo).private is True, "refused: %s is not private" % self.repo
        return self

    def dest(self, path):
        assert path in (LATEST, STOPPED, EPOCH1, FINAL, MARKER), "refused: this run may not write to %r" % path
        return self.root + path

    def files(self):
        """every file under this run's root. An error raises: "could not list" is never "nothing there"."""
        return [f[len(self.root):] for f in self.api.list_repo_files(repo_id=self.repo) if f.startswith(self.root)]

    def put_dir(self, folder, path, message, only=None, tries=3):
        kw = {"allow_patterns": list(only)} if only else {}
        d = self.dest(path)
        return self._retry(lambda: self.api.upload_folder(folder_path=folder, repo_id=self.repo, path_in_repo=d, delete_patterns=["*"], commit_message=message, **kw), tries)

    def put_json(self, obj, path, message, tries=3):
        b = json.dumps(obj, indent=1).encode("utf-8")
        d = self.dest(path)
        return self._retry(lambda: self.api.upload_file(path_or_fileobj=b, path_in_repo=d, repo_id=self.repo, commit_message=message), tries)

    def get_dir(self, path, into):
        d = self._retry(lambda: self.download(repo_id=self.repo, allow_patterns=[self.dest(path) + "/*"], local_dir=into, token=self.token), 3)
        return os.path.join(d, *self.dest(path).split("/"))

    @staticmethod
    def _retry(f, tries, wait=10):
        for n in range(tries):
            try:
                return f()
            except Exception as e:                       # noqa: BLE001
                print("hub call failed (%d of %d): %s" % (n + 1, tries, type(e).__name__), flush=True)
                if n + 1 == tries:
                    raise
                time.sleep(wait if wait else 0)


# ---- data ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _rows(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def _ids_sha(ids):
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()


def slices():
    d = json.load(open(SLICES, encoding="utf-8"))
    for k in ("clean", "smoke_train", "smoke_valid"):
        assert _ids_sha(d[k]["ids"]) == d[k]["ids_sha256"], "the pinned ids of %s changed" % k
    return d


def clean_rows(v20_dir=None):
    """the 121 CLEAN rows, from v20's valid file, in the pinned order."""
    d = slices()["clean"]
    by = {r["id"]: r for r in _rows(os.path.join(v20_dir or V20_DIR, "valid.jsonl"))}
    return [by[i] for i in d["ids"]]


def dataset_sha256(d):
    h = hashlib.sha256()
    for fn in ("train.jsonl", "valid.jsonl"):
        h.update(open(os.path.join(d, fn), "rb").read())
    return h.hexdigest()


def _question(r):
    return " ".join(m["content"] for m in r["messages"] if m["role"] == "user")


def write_data(out, train, valid, clean):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for fn, rows in (("train.jsonl", train), ("valid.jsonl", valid), ("clean121.jsonl", clean)):
        with open(os.path.join(out, fn), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    return out


def check_full_dataset(repo, sha, run=subprocess.run):
    """The dataset by its frozen hash, then R50, then FUTA. Raises SystemExit with the reason."""
    d = os.path.join(repo, *DATASET.split("/"))
    if len(sha or "") != 64:
        raise SystemExit("REFUSED: NOT READY. This cell carries no dataset hash: the v21 dataset is not frozen yet.")
    if not os.path.exists(os.path.join(d, "train.jsonl")):
        raise SystemExit("REFUSED: %s is not in the pinned commit" % DATASET)
    if not os.path.exists(os.path.join(repo, *DEV_FROZEN.split("/"))):
        raise SystemExit("REFUSED: the new DEV set is not frozen in the pinned commit (%s); it is frozen before any training" % DEV_FROZEN)
    got = dataset_sha256(d)
    if got != sha:
        raise SystemExit("REFUSED: the dataset's hash is %s, not the pinned %s" % (got[:12], sha[:12]))
    rc = run([sys.executable, "-X", "utf8", "scripts/qwen17/training_gate.py", "--data", DATASET], cwd=repo).returncode
    if rc != 0:
        raise SystemExit("REFUSED: training_gate.py exited %d, not 0" % rc)
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(d, fn) for fn in ("train.jsonl", "valid.jsonl")])
    return d


def smoke_data(out):
    s = slices()
    tr, va = ({r["id"]: r for r in _rows(os.path.join(V20_DIR, fn))} for fn in ("train.jsonl", "valid.jsonl"))
    return write_data(out, [tr[i] for i in s["smoke_train"]["ids"]], [va[i] for i in s["smoke_valid"]["ids"]], clean_rows()[:4])


# ---- the run ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def run_card(cfg):
    """what a checkpoint must agree with before it is resumed."""
    return {"dataset_sha256": cfg["dataset_sha256"], "recipe": {k: cfg[k] for k in RECIPE}}


def find_resume(hub, card, into):
    """the checkpoint directory to resume from, or None for a first session. A checkpoint of another dataset or recipe refuses. A finished or stopped run refuses."""
    have = set(hub.files())
    if MARKER in have:
        raise SystemExit("REFUSED: a stop rule fired in an earlier session (%s in %s). Nothing reruns automatically: the founder decides." % (MARKER, hub.repo))
    if any(f.startswith(FINAL + "/") for f in have):
        raise SystemExit("REFUSED: this run is FINISHED (%s holds %s)." % (hub.repo, FINAL))
    if not any(f.startswith(LATEST + "/") for f in have):
        return None
    shutil.rmtree(into, ignore_errors=True)
    d = hub.get_dir(LATEST, into)
    need = ("trainer_state.json", "adapter_model.safetensors", "optimizer.pt", "scheduler.pt", "run_card.json")
    lack = [n for n in need if not os.path.exists(os.path.join(d, n))]
    if lack:
        raise SystemExit("REFUSED: the mirrored checkpoint lacks %s" % ", ".join(lack))
    if json.load(open(os.path.join(d, "run_card.json"), encoding="utf-8")) != card:
        raise SystemExit("REFUSED: the mirrored checkpoint belongs to another dataset or recipe")
    return d


def step_of(ck):
    return json.load(open(os.path.join(ck, "trainer_state.json"), encoding="utf-8"))["global_step"]


def config(mode, pin, data_dir, dataset_sha, root, work, start, use_bf16=False):
    c = dict(RECIPE, mode=mode, pin=pin, data_dir=data_dir, dataset_sha256=dataset_sha, root=root, out_dir=work, ckpt_dir=os.path.join(work, "ckpt_v21"), session_start=start, session_limit_hours=SESSION_LIMIT_HOURS,
             resume_optimizer=True, resume_path=None, smoke_longest=SMOKE_LONGEST, parallel="ddp", n_gpu=2, use_bf16=use_bf16, pause_at_step=None)
    if mode == "smoke":
        c.update(save_every=4, eval_every=4, eval_rows=4)
    return c


def hf_token():
    try:
        from kaggle_secrets import UserSecretsClient
        for name in ("HF_TOKEN", "AFRICA_GIANTS"):
            try:
                v = UserSecretsClient().get_secret(name)
            except Exception:                            # noqa: BLE001  (a missing secret raises)
                continue
            if v:
                print("Hugging Face token found in the Kaggle secret", name)
                return v
    except ImportError:
        pass
    raise SystemExit("REFUSED: no Hugging Face token: attach the Kaggle secret AFRICA_GIANTS to this notebook")


def ensure_packages():
    import importlib.metadata as md
    from packaging.version import Version
    need = {"transformers": "4.51.0", "peft": "0.14.0", "bitsandbytes": "0.45.0", "accelerate": "1.0.0", "huggingface_hub": "0.25.0"}

    def lacks(p, v):
        try:
            return Version(md.version(p)) < Version(v)
        except md.PackageNotFoundError:
            return True
    missing = [p + ">=" + v for p, v in need.items() if lacks(p, v)]
    if missing:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + missing, check=True)
    print("RELAY | packages:", ", ".join("%s %s" % (p, md.version(p)) for p in need))


def gpus(probe=None):
    """[(name, GB, compute capability major)]; refuses anything but 2 GPUs (the plan's DDP on 2 x T4; no silent single-GPU run)."""
    probe = probe or subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout
    g = [(p[0], float(p[1]) / 1024.0, int(float(p[2]))) for p in ([x.strip() for x in ln.split(",")] for ln in probe.strip().splitlines()) if len(p) >= 3]
    if len(g) != 2:
        raise SystemExit("REFUSED: %d GPU found. Set the accelerator to GPU T4 x2." % len(g))
    return g


def launch(cfg, token):
    """one FRESH process group per call; streams the log; a non-zero exit stops here."""
    path = os.path.join(cfg["out_dir"], "v21_worker_config.json")
    json.dump(cfg, open(path, "w", encoding="utf-8"), indent=1)
    env = dict(os.environ, HF_TOKEN=token, NCCL_IB_DISABLE="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    cmd = [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node=2", os.path.join(HERE, "train_worker_v21.py"), "--config", path]
    with open(os.path.join(cfg["out_dir"], "v21_worker.log"), "a", encoding="utf-8") as log:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, env=env, cwd=cfg["out_dir"])
        for line in p.stdout:
            print(line, end="", flush=True)
            log.write(line)
        rc = p.wait()
    if rc:
        raise SystemExit("STOPPED: the training worker exited with code %d. Relay the last 40 lines; do not rerun." % rc)


def run_smoke(pin, work, start, token, bf16, hub=None, go=launch):
    root = time.strftime("smoke_%Y%m%dT%H%M%SZ/", time.gmtime(start))
    hub = (hub or Hub("smoke", root, token=token)).open()
    data = smoke_data(os.path.join(work, "v21_smoke_data"))
    cfg = config("smoke", pin, data, dataset_sha256(data), hub.root, work, start, bf16)
    shutil.rmtree(cfg["ckpt_dir"], ignore_errors=True)
    go(dict(cfg, pause_at_step=5), token)                                # "session 1": stops itself at step 5 of 8, as the session limit would
    shutil.rmtree(cfg["ckpt_dir"], ignore_errors=True)                   # a new Kaggle session has no local files
    ck = find_resume(hub, run_card(cfg), os.path.join(work, "hf_resume"))
    assert ck and step_of(ck) == 5, "the resumed checkpoint is not step 5"
    go(dict(cfg, resume_path=ck), token)                                 # "session 2"
    have = hub.files()
    checks = {"resumed at step 5 with the optimizer": True, "epoch-1 copy": EPOCH1 + "/adapter_model.safetensors" in have, "final adapter": FINAL + "/adapter_model.safetensors" in have,
              "manifest": FINAL + "/training_manifest.json" in have, "no stop marker": MARKER not in have}
    peaks = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(work, "v21_report_rank*.json")))]
    checks["memory below 95%"] = len(peaks) == 2 and all(p["peak_reserved_gb"] < 0.95 * p["gpu_gb"] for p in peaks)
    for k, v in checks.items():
        print("RELAY | smoke check: %-40s %s" % (k, "ok" if v else "FAILED"))
    print("RELAY | SMOKE %s | %.0f minutes" % ("PASS" if all(checks.values()) else "FAIL", (time.time() - start) / 60.0))
    if not all(checks.values()):
        raise SystemExit("SMOKE FAIL: do not start the full run")


def run_full(pin, sha, work, start, token, bf16, hub=None, go=launch, repo=REPO):
    d = check_full_dataset(repo, sha)
    hub = (hub or Hub("full", "", token=token)).open()
    train, valid, clean = _rows(os.path.join(d, "train.jsonl")), _rows(os.path.join(d, "valid.jsonl")), clean_rows(os.path.join(repo, "datasets", "qwen17_v20"))
    asked = {_question(r) for r in train}
    print("RELAY | dataset %s | train %d | valid %d | training gate CLEARED | CLEAN-slice questions also in train: %d of %d" % (sha[:12], len(train), len(valid), sum(_question(r) in asked for r in clean), len(clean)))
    data = write_data(os.path.join(work, "v21_data"), train, valid, clean)
    cfg = config("full", pin, data, sha, "", work, start, bf16)
    ck = find_resume(hub, run_card(cfg), os.path.join(work, "hf_resume"))
    print("RELAY | this session starts from %s" % ("step %d (mirrored checkpoint, with its optimizer)" % step_of(ck) if ck else "step 0 (first session: fresh from %s)" % RECIPE["base_model"]))
    go(dict(cfg, resume_path=ck), token)


def main(mode, clone, pin, dataset_sha="", work="/kaggle/working"):
    sys.path.insert(0, HERE)
    import v21_g0
    v21_g0.require_g0()
    assert mode in ("smoke", "full"), "MODE must be smoke or full"
    assert os.path.realpath(clone) == os.path.realpath(REPO), "this module was not imported from the pinned clone"
    start = time.time()
    if mode == "full" and len(dataset_sha or "") != 64:
        check_full_dataset(REPO, dataset_sha)                            # refuses before any install or GPU use
    ensure_packages()
    g = gpus()
    print("RELAY | v21 %s | commit %s | GPUs %s" % (mode.upper(), pin[:12], ", ".join("%s %.1f GB" % x[:2] for x in g)))
    tok, bf16 = hf_token(), all(x[2] >= 8 for x in g)                    # native bf16 needs compute capability 8: a T4 trains in fp16
    run_smoke(pin, work, start, tok, bf16) if mode == "smoke" else run_full(pin, dataset_sha, work, start, tok, bf16)
