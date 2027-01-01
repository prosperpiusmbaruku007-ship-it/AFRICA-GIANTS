# -*- coding: utf-8 -*-
"""THE v22 TRAINING RUN, KAGGLE DRIVER (founder, 2027-01-01; steps: kaggle/RUN_V22_TRAIN.md). The recipe, the stop rules, the resume and the worker are v21's and the smoke's: they are imported, not copied.
    main(clone, pin, dataset_sha256)      # refuses unless every gate of v22_gates.py passes at this commit, the dataset has exactly this hash, and no stop marker exists
New against v21: its own private repository and paths, and the loss of each new shape beside every evaluation (reported only, no rule reads it). Importing this module does nothing (R40)."""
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
import v22_gates as GT  # noqa: E402
import v22_train_smoke as S  # noqa: E402

ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v22"              # private; created if absent; the only place this run writes


class Hub(R.Hub):
    """v21's hub with v22's repository and paths. The worker keeps v21's names for the five paths; they are translated here, both ways."""

    def __init__(self, api=None, token=None, download=None):
        super().__init__("full", "", api=api, token=token, download=download)
        self.repo = ADAPTER_REPO

    def dest(self, path):
        return super().dest(path).replace("_v21", "_v22")

    def files(self):
        return [f.replace("_v22", "_v21") for f in super().files()]

    def put_dir(self, folder, path, message, only=None, tries=3):
        return super().put_dir(folder, path, message.replace("v21", "v22"), only=only, tries=tries)


def config(pin, data, sha, work, start, bf16, ck):
    return dict(R.config("full", pin, data, sha, "", work, start, bf16), ckpt_dir=os.path.join(work, "ckpt_v22"), resume_path=ck, launch="full")


def launch(cfg, token):
    """one fresh process group; streams the log; a non-zero exit stops here."""
    path = os.path.join(cfg["out_dir"], "v22_worker_config.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    env = dict(os.environ, HF_TOKEN=token, NCCL_IB_DISABLE="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    cmd = [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node=2", os.path.join(HERE, "train_worker_v22_full.py"), "--config", path]
    with open(os.path.join(cfg["out_dir"], "v22_worker.log"), "a", encoding="utf-8") as log:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, env=env, cwd=cfg["out_dir"])
        for line in p.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()
        rc = p.wait()
    if rc:
        raise SystemExit("STOPPED: the training worker exited with code %d. Relay the last 40 lines; do not rerun." % rc)


def check(repo, sha):
    """the gates, then the hash, then the deletion list."""
    if len(sha or "") != 64:
        raise SystemExit("REFUSED: NOT READY. This cell carries no dataset hash: the v22 dataset is not built yet.")
    GT.require_all(repo)
    got = GT.dataset_sha(repo)
    if got != sha:
        raise SystemExit("REFUSED: the dataset's hash is %s, not the pinned %s" % (got[:12], sha[:12]))
    d = os.path.join(repo, *GT.DATASET.split("/"))
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(d, fn) for fn in ("train.jsonl", "valid.jsonl", S.SHAPES)])
    return d


def run(pin, sha, work, start, token, bf16, hub=None, go=launch, repo=REPO):
    d = check(repo, sha)
    hub = (hub or Hub(token=token)).open()
    train, valid = R._rows(os.path.join(d, "train.jsonl")), R._rows(os.path.join(d, "valid.jsonl"))
    print("RELAY | dataset %s | train %d | valid %d | all %d gates passed" % (sha[:12], len(train), len(valid), len(GT.GATES)))
    data = R.write_data(os.path.join(work, "v22_data"), train, valid, R.clean_rows())
    shutil.copy(os.path.join(d, S.SHAPES), os.path.join(data, S.SHAPES))
    cfg = config(pin, data, sha, work, start, bf16, None)
    ck = R.find_resume(hub, R.run_card(cfg), os.path.join(work, "hf_resume"))
    print("RELAY | this session starts from %s" % ("step %d (mirrored checkpoint, with its optimizer)" % R.step_of(ck) if ck else "step 0 (first session: fresh from %s)" % R.RECIPE["base_model"]))
    go(dict(cfg, resume_path=ck), token)


def main(clone, pin, dataset_sha="", work="/kaggle/working"):
    import v21_g0
    v21_g0.require_g0()
    assert os.path.realpath(clone) == os.path.realpath(REPO), "this module was not imported from the pinned clone"
    start = time.time()
    check(REPO, dataset_sha)                                             # before any install or GPU use
    R.ensure_packages()
    g = R.gpus()
    print("RELAY | v22 FULL | commit %s | GPUs %s" % (pin[:12], ", ".join("%s %.1f GB" % x[:2] for x in g)))
    run(pin, dataset_sha, work, start, R.hf_token(), all(x[2] >= 8 for x in g))
