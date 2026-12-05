"""Per-test-file peak memory (R18: committed before its result is cited; R16: artifact written after EVERY file, resumable).

Runs each tests/test_*.py in its own pytest subprocess (default addopts, so the same selection as the pre-push hook)
and records the peak working set of the process tree, plus wall time. Output: eval/results/test_memory_2026_12_05.json
"""
import glob, io, json, os, subprocess, sys, time
import psutil

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "eval", "results", "test_memory_2026_12_05.json")


def peak_of(cmd):
    p = subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ps = psutil.Process(p.pid)
    peak, t0 = 0, time.time()
    while p.poll() is None:
        try:
            rss = ps.memory_info().rss + sum(c.memory_info().rss for c in ps.children(recursive=True))
            peak = max(peak, rss)
        except psutil.Error:
            pass
        time.sleep(0.1)
    return p.returncode, peak / 2**20, time.time() - t0


def main():
    done = json.load(io.open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    files = sorted(glob.glob(os.path.join(REPO, "tests", "test_*.py")))
    for f in files:
        rel = os.path.relpath(f, REPO).replace("\\", "/")
        if rel in done and "error" not in done[rel]:
            continue
        try:
            rc, mb, s = peak_of([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", rel])
            done[rel] = {"rc": rc, "peak_mb": round(mb), "seconds": round(s, 1)}
        except Exception as e:  # a fault costs one row, not the run
            done[rel] = {"error": repr(e)}
        io.open(OUT, "w", encoding="utf-8").write(json.dumps(done, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
