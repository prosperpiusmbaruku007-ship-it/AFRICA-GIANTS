"""Whole-suite peak memory of the pre-push selection (R18: committed before its result is cited; R16: the sample series is rewritten every 10 s, so a crash costs the tail, not the run).
Per-file isolation (measure_test_memory_2026_12_05.py) cannot see ACCUMULATION inside one pytest process; this does.
Output: eval/results/suite_peak_2026_12_05.json  {peak_mb, samples: [[seconds, mb], ...], rc, free_ram_gb_start}"""
import ctypes
import io
import json
import os
import subprocess
import sys
import time

import psutil

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "eval", "results", "suite_peak_2026_12_05.json")


def main():
    extra = sys.argv[1:]
    p = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *extra], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ps = psutil.Process(p.pid)
    t0, peak, samples, last = time.time(), 0, [], 0
    start_free = psutil.virtual_memory().available / 2**30
    while p.poll() is None:
        try:
            mb = (ps.memory_info().rss + sum(c.memory_info().rss for c in ps.children(recursive=True))) / 2**20
        except psutil.Error:
            mb = 0
        peak = max(peak, mb)
        t = time.time() - t0
        if t - last >= 10:
            samples.append([round(t), round(mb)])
            last = t
            io.open(OUT, "w", encoding="utf-8").write(json.dumps({"peak_mb": round(peak), "samples": samples, "running": True, "args": extra, "free_ram_gb_start": round(start_free, 1)}))
        time.sleep(0.2)
    io.open(OUT, "w", encoding="utf-8").write(json.dumps({"peak_mb": round(peak), "samples": samples, "rc": p.returncode, "seconds": round(time.time() - t0), "args": extra, "free_ram_gb_start": round(start_free, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
