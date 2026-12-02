# Throwaway: run eval/core_v2/cp4_run.py (suite, gate, oos) INSIDE Modal so nothing heavy runs on the founder's PC.
# Pure-stdlib harness; only Qwen understanding is a remote call to chike-core-dev. Artifacts come back as text and are written locally.
import os
import sys
import modal

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HEAD = os.environ.get("CP4_HEAD", "unknown")

app = modal.App("chike-cp4-cloud")
image = (
    modal.Image.debian_slim(python_version="3.11").pip_install("numpy", "requests")
    .add_local_dir(os.path.join(REPO, "chike"), "/repo/chike", ignore=["__pycache__", "*.pyc"])
    .add_local_dir(os.path.join(REPO, "eval"), "/repo/eval", ignore=["__pycache__", "*.pyc", "results", "results/**"])
    .add_local_dir(os.path.join(REPO, "config"), "/repo/config", ignore=["__pycache__"])
    .add_local_dir(os.path.join(REPO, "chike-whatsapp"), "/repo/chike-whatsapp", ignore=["__pycache__", "*.pyc", "bridge", "node_modules"])
    .add_local_dir(os.path.join(REPO, "kaggle"), "/repo/kaggle", ignore=["__pycache__", "*.npy", "*.ipynb", "*.pyc"])
)


@app.function(image=image, timeout=3 * 3600, cpu=2, memory=2048)
def run(core_app: str, modes: list, head: str):
    import io
    import runpy
    import contextlib
    os.chdir("/repo")
    os.makedirs("/repo/eval/results", exist_ok=True)
    _orig = os.popen

    class _P:
        def __init__(self, s): self.s = s
        def read(self): return self.s

    def popen(cmd, *a, **k):
        return _P(head + "\n") if str(cmd).startswith("git rev-parse") else _orig(cmd, *a, **k)
    os.popen = popen
    logs = {}
    for mode in modes:
        raw = io.BytesIO(); buf = io.TextIOWrapper(raw, encoding="utf-8", write_through=True)
        sys.argv = ["cp4_run.py", core_app, mode]
        try:
            with contextlib.redirect_stdout(buf):
                runpy.run_path("/repo/eval/core_v2/cp4_run.py", run_name="__main__")
        except Exception as e:                                       # noqa: BLE001
            buf.write(f"\n[RUN ERROR] {type(e).__name__}: {e}\n")
        buf.flush(); logs[mode] = raw.getvalue().decode("utf-8", "replace")
        print(f"=== {mode} done ===", flush=True)
    files = {}
    for fn in os.listdir("/repo/eval/results"):
        files[fn] = open(os.path.join("/repo/eval/results", fn), encoding="utf-8").read()
    return {"logs": logs, "files": files}


@app.local_entrypoint()
def main(core_app: str = "chike-core-dev", modes: str = "suite,gate,oos"):
    out = run.remote(core_app, modes.split(","), HEAD)
    for m, t in out["logs"].items():
        print(f"\n##### {m}\n{t}")
    for fn, text in out["files"].items():
        with open(os.path.join(REPO, "eval", "results", fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", fn, len(text))
