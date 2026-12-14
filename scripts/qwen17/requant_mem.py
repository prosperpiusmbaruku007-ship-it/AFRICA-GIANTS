# -*- coding: utf-8 -*-
"""Memory helpers for the v18 merge + re-quantize notebook (founder, 2026-12-14, after the GPTQ run was SIGKILLed during finalisation in a 32 GB Kaggle RAM with a ~29.6 GB merged fp16 model).
 * `parse_meminfo` / `read_meminfo` / `tree_rss_gb`: system free RAM and the resident memory of a process tree, read from /proc (no psutil).
 * `MemLogger`: a daemon thread that prints one `[mem]` line every 20 s (RSS of the watched process tree, available RAM, swap) and remembers the peak, so any further OOM is diagnosable from the notebook output.
 * `try_swap`: ask for a swap file on the big disk; if the container refuses (no CAP_SYS_ADMIN), say so and go on.
 * `extrapolate`: peak RSS of a 1-layer and a 2-layer slice through the exact save path -> the projected peak for 40 layers; `would_oom` when it exceeds the limit (30 GB).
Importing this module does nothing (R40)."""
import os
import subprocess
import threading
import time

GB = 1024.0 ** 3
PEAK_LIMIT_GB = 30.0           # founder, 2026-12-14: a projected peak over ~30 GB stops the run before the full quantize ("SAVE WOULD OOM")


def parse_meminfo(text):
    kb = {}
    for line in (text or "").splitlines():
        parts = line.replace(":", " ").split()
        if len(parts) >= 2 and parts[1].isdigit():
            kb[parts[0]] = int(parts[1])
    g = lambda k: round(kb[k] * 1024 / GB, 2) if k in kb else None      # noqa: E731
    return {"total_gb": g("MemTotal"), "free_gb": g("MemFree"), "available_gb": g("MemAvailable"), "swap_total_gb": g("SwapTotal"), "swap_free_gb": g("SwapFree")}


def read_meminfo(path="/proc/meminfo"):
    try:
        return parse_meminfo(open(path, encoding="utf-8").read())
    except OSError:
        return parse_meminfo("")


def _status_kb(status_text, key):
    for line in (status_text or "").splitlines():
        if line.startswith(key + ":"):
            return int(line.split()[1])
    return 0


def tree_rss_gb(pid, proc="/proc"):
    """Resident GB of `pid` plus all its descendants (the notebook watches the quantizer subprocess and anything it spawns). 0.0 when the process is gone."""
    children = {}
    try:
        names = [n for n in os.listdir(proc) if n.isdigit()]
    except OSError:
        return 0.0
    for n in names:
        try:
            stat = open(os.path.join(proc, n, "stat"), encoding="utf-8").read()
            ppid = int(stat.rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        children.setdefault(ppid, []).append(n)
    todo, seen, total = [str(pid)], set(), 0
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            total += _status_kb(open(os.path.join(proc, p, "status"), encoding="utf-8").read(), "VmRSS")
        except OSError:
            pass
        todo += children.get(int(p), [])
    return round(total * 1024 / GB, 2)


def self_peak_gb(proc="/proc"):
    """This process's own high-water resident memory (VmHWM) in GB; None where /proc does not have it."""
    try:
        v = _status_kb(open(os.path.join(proc, "self", "status"), encoding="utf-8").read(), "VmHWM")
    except OSError:
        return None
    return round(v * 1024 / GB, 2) if v else None


def mem_line(tag, rss, mi):
    return "[mem] %s | rss %s GB | RAM available %s of %s GB | swap free %s of %s GB" % (tag, rss, mi.get("available_gb"), mi.get("total_gb"), mi.get("swap_free_gb"), mi.get("swap_total_gb"))


class MemLogger(threading.Thread):
    """Prints a `[mem]` line every `every_s` seconds for the process tree rooted at get_pid() (None = no process yet) and keeps the peak. stop() ends it."""

    def __init__(self, get_pid, tag="", every_s=20, printer=print, sleep=time.sleep, rss=tree_rss_gb, meminfo=read_meminfo):
        super().__init__(daemon=True)
        self.get_pid, self.tag, self.every_s, self.printer, self._sleep, self._rss, self._mi = get_pid, tag, every_s, printer, sleep, rss, meminfo
        self.peak_rss_gb, self.min_available_gb, self.lines, self._stop_flag = 0.0, None, 0, False

    def sample(self):
        pid = self.get_pid()
        rss = self._rss(pid) if pid else 0.0
        mi = self._mi()
        self.peak_rss_gb = max(self.peak_rss_gb, rss)
        a = mi.get("available_gb")
        if a is not None:
            self.min_available_gb = a if self.min_available_gb is None else min(self.min_available_gb, a)
        self.lines += 1
        self.printer(mem_line(self.tag, rss, mi))

    def run(self):
        while not self._stop_flag:
            try:
                self.sample()
            except Exception as e:                                       # a logger must never end the run it is watching
                self.printer("[mem] logger error: %s" % e)
            self._sleep(self.every_s)

    def stop(self):
        self._stop_flag = True


def try_swap(path, gb, run=subprocess.run):
    """Create and enable a swap file of `gb` GB at `path`. Returns {ok, steps, note}; a refusal (swapon needs CAP_SYS_ADMIN, which a Kaggle container usually lacks) is logged and is NOT an error."""
    steps = []
    for name, cmd in (("allocate", ["fallocate", "-l", "%dG" % gb, path]), ("chmod", ["chmod", "600", path]), ("mkswap", ["mkswap", path]), ("swapon", ["swapon", path])):
        try:
            p = run(cmd, capture_output=True, text=True, timeout=300)
            rc, err = p.returncode, ((p.stderr or "") + (p.stdout or "")).strip()[:160]
        except Exception as e:                                           # missing binary, timeout
            rc, err = -1, "%s: %s" % (type(e).__name__, e)
        steps.append({"step": name, "rc": rc, "msg": err})
        if rc != 0:
            return {"ok": False, "steps": steps, "note": "swap NOT enabled (%s refused: %s); continuing without swap" % (name, err or "rc %s" % rc)}
    return {"ok": True, "steps": steps, "note": "swap file %s of %d GB enabled" % (path, gb)}


def extrapolate(points, layers=40, limit_gb=PEAK_LIMIT_GB):
    """points = [(n_layers, peak_rss_gb)] of slices run through the exact save path (at least two sizes). A straight line through the smallest and largest, slope never below 0, projected to `layers`.
    Returns {peak_full_gb, slope_gb_per_layer, would_oom, limit_gb, points}. A peak that was not measured (None) raises: cannot evaluate is not a pass."""
    pts = sorted((int(n), p) for n, p in points)
    if len(pts) < 2 or pts[0][0] == pts[-1][0] or any(p is None for _n, p in pts):
        raise ValueError("need peak RSS for two slice sizes: %r" % (points,))
    (n0, p0), (n1, p1) = pts[0], pts[-1]
    slope = max(0.0, (p1 - p0) / float(n1 - n0))
    full = p1 + slope * (layers - n1)
    return {"peak_full_gb": round(full, 2), "slope_gb_per_layer": round(slope, 3), "would_oom": full > limit_gb, "limit_gb": limit_gb, "points": pts}


class Phases(object):
    """Per-PHASE peak resident memory of a process tree (founder, 2026-12-14b: the save-path peak must be measured per step: quantize, streaming write, pack, vLLM load). A sampler thread reads the tree's RSS every `every_s` seconds (0.25 by default);
    begin(name) starts a phase, end() closes it and prints one `PHASE name peak=.. start=.. end=..` line (flushed, so the notebook's log reader sees it). Sampling can miss a spike shorter than the interval: the peaks are lower bounds of the true high-water mark."""

    def __init__(self, get_pid=os.getpid, every_s=0.25, printer=print, rss=tree_rss_gb):
        self.get_pid, self.every_s, self.printer, self._rss = get_pid, every_s, printer, rss
        self.done, self._cur, self._peak, self._start, self._stop, self._lock = [], None, 0.0, 0.0, False, threading.Lock()
        self._t = threading.Thread(target=self._loop, daemon=True)

    def sample(self):
        v = self._rss(self.get_pid())
        with self._lock:
            if self._cur is not None:
                self._peak = max(self._peak, v)
            self._last = v
        return v

    def _loop(self):
        while not self._stop:
            try:
                self.sample()
            except Exception:
                pass
            time.sleep(self.every_s)

    def start(self):
        self._t.start()
        return self

    def begin(self, name):
        v = self._rss(self.get_pid())
        with self._lock:
            self._cur, self._peak, self._start, self._last = name, v, v, v
        return v

    def end(self):
        v = self._rss(self.get_pid())
        with self._lock:
            rec = {"name": self._cur, "peak_gb": round(max(self._peak, v), 2), "start_gb": round(self._start, 2), "end_gb": round(v, 2)}
            self._cur = None
        self.done.append(rec)
        self.printer("PHASE %s peak=%s start=%s end=%s" % (rec["name"], rec["peak_gb"], rec["start_gb"], rec["end_gb"]))
        return rec

    def stop(self):
        self._stop = True


def parse_phases(log_text):
    """{name: {peak_gb, start_gb, end_gb}} from the `PHASE name peak=.. start=.. end=..` lines of a child's log (the LAST line of a name wins)."""
    import re
    out = {}
    for m in re.finditer(r"^PHASE (\S+) peak=([0-9.]+) start=([0-9.]+) end=([0-9.]+)", log_text or "", re.M):
        out[m.group(1)] = {"peak_gb": float(m.group(2)), "start_gb": float(m.group(3)), "end_gb": float(m.group(4))}
    return out


def project_steps(per_n, layers=40, limit_gb=PEAK_LIMIT_GB, gated=("write", "pack", "vllm")):
    """per_n = {n_layers: {phase: {peak_gb,...}}} for the 1- and 2-layer slices. Returns {phase: extrapolate(...)-dict plus 'gated'}, and `would_oom` = any GATED phase projects over the limit. A phase missing for a slice raises (cannot evaluate is not a pass).
    `quantize` is projected and REPORTED but not gated: the full-size quantize already ran to its last subgraph in the first step-3 run, and its whole-process peak at slice size is dominated by the one-off model load, so a straight line through it says nothing about 40 layers."""
    steps = {}
    names = sorted({k for v in per_n.values() for k in v})
    for ph in names:
        pts = [(n, (per_n[n].get(ph) or {}).get("peak_gb")) for n in sorted(per_n)]
        e = extrapolate(pts, layers=layers, limit_gb=limit_gb)
        e["gated"] = ph in gated
        steps[ph] = e
    missing = [g for g in gated if g not in steps]
    if missing:
        raise ValueError("no measurement for gated phase(s) %s" % missing)
    return {"steps": steps, "would_oom": any(v["gated"] and v["would_oom"] for v in steps.values()), "limit_gb": limit_gb}
