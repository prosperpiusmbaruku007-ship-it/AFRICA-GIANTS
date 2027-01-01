# -*- coding: utf-8 -*-
"""The v22 FULL run through its own driver and worker: a real transformers Trainer on CPU, a tiny model, a hub that is a folder. Two sessions, then a third that must refuse. Run by tests/test_v22_training_path.py in a clean interpreter.
    python tests/_v22_full_probe.py WORKDIR"""
import contextlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts", "qwen17")]
import _v21_train_probe as P  # noqa: E402


class Shim:
    """P.run patches `make_trainer_class` and calls `train` on the worker it is given: both must reach the module the full worker wraps."""

    def __init__(self, full):
        self.__dict__.update(full=full, CFG=full.V.CFG, train=full.train)

    def __getattr__(self, k):
        return getattr(self.full.V, k)

    def __setattr__(self, k, v):
        setattr(self.full.V, k, v)


def main(work):
    import train_worker_v22_full as F
    import v22_train_run as T
    row = lambda i, n=6: {"id": "r%03d" % i, "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": " ".join("swali%d" % (i + k) for k in range(n))}, {"role": "assistant", "content": "jibu %d" % i}]}  # noqa: E731
    repo = os.path.join(work, "repo")
    d = os.path.join(repo, "datasets", "qwen17_v22")
    os.makedirs(d)
    for n, rows in (("train.jsonl", [row(i) for i in range(64)]), ("valid.jsonl", [row(i) for i in range(100, 110)]), (T.S.SHAPES, [dict(row(i), v22_slice="ab"[i % 2]) for i in range(300, 306)])):
        with open(os.path.join(d, n), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
    sha = T.GT.dataset_sha(repo)
    T.GT.GATES[:] = [("planted", lambda r=None: "", "-")]
    T.R.clean_rows = lambda *a: [row(i) for i in range(200, 204)]
    api = P.FakeApi(os.path.join(work, "hub"))
    steps = []

    def go(cfg, token, pause=None):
        cfg = dict(cfg, save_every=4, eval_every=4, eval_rows=4, pause_at_step=5 if not steps else None)
        # the card must be the recipe's: the tiny steps are set after it was compared
        F.V.R.run_card = lambda c: {"dataset_sha256": c["dataset_sha256"], "recipe": "tiny"}
        tr, _cb = P.run(Shim(F), T.Hub(api=api, download=api.download), cfg)
        steps.append({"resumed": T.R.step_of(cfg["resume_path"]) if cfg["resume_path"] else 0, "end": tr.state.global_step, "rows": len(tr.train_dataset.items)})
    T.R.run_card = lambda c: {"dataset_sha256": c["dataset_sha256"], "recipe": "tiny"}
    out, refused = io.StringIO(), []
    with contextlib.redirect_stdout(out):
        for n in range(3):
            w = os.path.join(work, "s%d" % n)
            os.makedirs(w)
            try:
                T.run("p" * 40, sha, w, time.time(), None, False, hub=T.Hub(api=api, download=api.download), go=go, repo=repo)
            except SystemExit as e:
                refused.append(str(e))
    repos = sorted({f.split("/", 2)[0] + "/" + f.split("/", 2)[1] for f in (os.path.relpath(os.path.join(a, x), api.d).replace(os.sep, "/") for a, _b, c in os.walk(api.d) for x in c)})
    return {"steps": steps, "refused": refused, "repos": repos, "files": api.list_repo_files(T.ADAPTER_REPO), "messages": [m for _p, m in api.log], "out": out.getvalue()}


if __name__ == "__main__":
    print("PROBE_RESULT " + json.dumps(main(sys.argv[1])))
