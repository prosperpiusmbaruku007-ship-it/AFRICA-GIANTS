# -*- coding: utf-8 -*-
"""Upload a Kaggle run's report and stored replies to the private -smoke repo in ONE commit, under reports/<label>/<UTC timestamp>/ (founder, 2026-12-10).
Why: the first attempt uploaded the whole Kaggle output (including a repo clone), one commit per file, and hit Hugging Face's 128-commits/hour limit after ~128 files. ONE create_commit carries any number of files and counts once.
ALLOWLIST ONLY: reports, stored replies, logs and configs the run wrote. Never the repo clone (AFRICA-GIANTS), the vLLM venv, the downloaded adapter, an input dataset or anything over MAX_BYTES; `collect_files` is pure and tested. Importing this module does nothing (R40); huggingface_hub is imported only inside `upload_run`.
The fetch side is `scripts/qwen17/fetch_run_report.py` (latest report of a label, downloaded to eval/results/)."""
import datetime
import fnmatch
import os

SMOKE_REPO = "prospAprospA007/africa-giants-adapter-v17-smoke"
MAX_BYTES = 60 * 1024 * 1024
ALLOW = ["serving_smoke_report.json", "eval_report.json", "sealed_v19_aggregate_*.json", "judge_gate400_*.json", "smoke_*.log", "arm_gpu*.log", "smoke_cfg_*.json", "eval_cfg_gpu*.json",
         "smoke_out/*", "eval_out_gpu0/*", "eval_out_gpu1/*"]
DENY_PARTS = ("AFRICA-GIANTS", "venv_vllm", "adapter", "kaggle/input", "__pycache__", ".git")


def collect_files(work_dir):
    """[(local_path, relative_path)] of the allowlisted files under work_dir, sorted. A path containing a denied part, or a file over MAX_BYTES, is never included."""
    out = []
    for root, dirs, files in os.walk(work_dir):
        rel_root = os.path.relpath(root, work_dir).replace(os.sep, "/")
        dirs[:] = [d for d in dirs if d not in ("AFRICA-GIANTS", "venv_vllm", "adapter", "__pycache__", ".git")]
        for f in files:
            rel = f if rel_root == "." else rel_root + "/" + f
            if any(part in rel.split("/") for part in DENY_PARTS):
                continue
            if not any(fnmatch.fnmatch(rel, pat) for pat in ALLOW):
                continue
            p = os.path.join(root, f)
            try:
                if os.path.getsize(p) > MAX_BYTES:
                    continue
            except OSError:
                continue
            out.append((p, rel))
    return sorted(out, key=lambda x: x[1])


def prefix_for(label, now=None):
    now = now or datetime.datetime.utcnow()
    return "reports/%s/%s" % (label, now.strftime("%Y%m%dT%H%M%SZ"))


def upload_one_commit(api, repo_id, files, prefix, message, op_factory=None):
    """EXACTLY ONE create_commit call. files from collect_files; op_factory(path_in_repo, path_or_fileobj) -> an operation (default: huggingface_hub.CommitOperationAdd)."""
    if not files:
        raise ValueError("nothing to upload: the allowlist matched no file (the run wrote no report)")
    if op_factory is None:
        from huggingface_hub import CommitOperationAdd
        op_factory = lambda path_in_repo, path_or_fileobj: CommitOperationAdd(path_in_repo=path_in_repo, path_or_fileobj=path_or_fileobj)   # noqa: E731
    ops = [op_factory(prefix + "/" + rel, local) for local, rel in files]
    info = api.create_commit(repo_id=repo_id, repo_type="model", operations=ops, commit_message=message)
    return {"n_files": len(ops), "repo": repo_id, "prefix": prefix, "commit": getattr(info, "oid", None) or str(info)}


def upload_run(work_dir, label, token, repo_id=SMOKE_REPO, now=None):
    from huggingface_hub import HfApi
    files = collect_files(work_dir)
    return upload_one_commit(HfApi(token=token), repo_id, files, prefix_for(label, now), "run report %s: %d files, one commit" % (label, len(files)))
