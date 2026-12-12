# -*- coding: utf-8 -*-
"""Progress, projection and watchdogs for the requant notebooks (2026-12-12). requant2 sat ~6.8 h inside `quantize` with no exit line and nobody could tell whether it was progressing: this reads the quantizer's streamed log for the per-layer markers
llmcompressor's sequential pipeline prints ("(k/N): Calibrating ..." then "(k/N): Propagating ..."; the tqdm form "Calibrating ...: k/N" is read too), turns them into per-layer times and a projected total, and stops the quantizer when it is stuck or too slow.
Everything is pure and takes an injectable clock, so it is tested on the CPU. The marker format is the library's, NOT verified on this PC: if no marker is ever seen the monitor says so and reports the log tail, it never invents a projection.
Importing this module does nothing (R40)."""
import json
import os
import re
import signal
import subprocess
import threading
import time

MARK_A = re.compile(r"\((\d+)\s*/\s*(\d+)\)\s*:?\s*(Calibrating|Propagating)", re.I)
MARK_B = re.compile(r"(Calibrating|Propagating)[^\r\n]*?\b(\d+)\s*/\s*(\d+)", re.I)


def parse_markers(text):
    """[(kind, k, n)] in log order; kind 'calibrate' | 'propagate'. Duplicate consecutive lines (tqdm redraws) collapse."""
    out = []
    for line in (text or "").replace("\r", "\n").split("\n"):
        m = MARK_A.search(line)
        if m:
            k, n, kind = int(m.group(1)), int(m.group(2)), m.group(3).lower()
        else:
            m = MARK_B.search(line)
            if not m:
                continue
            kind, k, n = m.group(1).lower(), int(m.group(2)), int(m.group(3))
        kind = "calibrate" if kind.startswith("calib") else "propagate"
        if n < 2 or k > n:
            continue
        if not out or out[-1] != (kind, k, n):
            out.append((kind, k, n))
    return out


class Progress:
    """Feeds on log text; remembers WHEN (by the injected clock) each layer was first seen."""

    def __init__(self, now=time.time):
        self.now, self.first_seen, self.total, self.last_new = now, {}, None, None
        self.t0 = now()

    def feed(self, text):
        new = False
        for kind, k, n in parse_markers(text):
            self.total = n
            if kind == "calibrate" and k not in self.first_seen:
                self.first_seen[k] = self.now()
                self.last_new = self.first_seen[k]
                new = True
        return new

    @property
    def layers_started(self):
        return max(self.first_seen) if self.first_seen else 0

    def seconds_per_layer(self):
        """Mean seconds between the START of layer 1 and the START of the latest layer, over the layers between them (so layers 1-2 are timed once layer 3 has started). None until two layers are complete."""
        if len(self.first_seen) < 3 or 1 not in self.first_seen:
            return None
        k = max(self.first_seen)
        return (self.first_seen[k] - self.first_seen[1]) / (k - 1)

    def projected_total_h(self):
        spl = self.seconds_per_layer()
        return None if (spl is None or not self.total) else spl * self.total / 3600.0

    def idle_s(self):
        return self.now() - (self.last_new if self.last_new is not None else self.t0)


def monitor(poll, kill, read_log, now=time.time, sleep=time.sleep, max_idle_s=25 * 60, max_projected_h=None, stop_after_projection=False, no_marker_grace_s=None, every_s=20, printer=print, stop_flag=lambda: False):
    """Watch a running quantizer. poll() -> exit code or None; kill() stops it; read_log() -> the whole log text so far.
    Ends when: the process exits ('exited'), no NEW layer for max_idle_s ('stalled': killed), the projection exceeds max_projected_h ('too_slow': killed), the projection is known and stop_after_projection ('projected': killed),
    no marker of any kind within no_marker_grace_s ('no_progress_markers': killed), or stop_flag() ('watchdog': killed). Returns a dict with the numbers; every layer is printed as it appears."""
    P = Progress(now)
    shown, last_print = 0, -1e9
    while True:
        text = read_log()
        P.feed(text)
        while shown < P.layers_started:
            shown += 1
            t = P.first_seen.get(shown)
            if t is not None:
                printer("   [quantize] layer %d/%s started %.0f s after the monitor began (%.1f min)" % (shown, P.total, t - P.t0, (t - P.t0) / 60))
        h = P.projected_total_h()
        rc = poll()
        why = None
        if rc is not None:
            why = "exited"
        elif stop_flag():
            why = "watchdog"
        elif max_projected_h is not None and h is not None and h > max_projected_h:
            why = "too_slow"
        elif stop_after_projection and h is not None:
            why = "projected"
        elif P.idle_s() > max_idle_s and P.first_seen:
            why = "stalled"
        elif no_marker_grace_s is not None and not P.first_seen and (now() - P.t0) > no_marker_grace_s:
            why = "no_progress_markers"
        if why:
            if why not in ("exited",):
                kill()
            spl = P.seconds_per_layer()
            return {"ended": why, "exit_code": rc, "layers_started": P.layers_started, "total_layers": P.total, "seconds_per_layer": spl, "projected_total_h": h,
                    "monitor_s": round(now() - P.t0), "idle_s": round(P.idle_s()), "log_tail": (text or "")[-800:]}
        if now() - last_print >= 5 * every_s:
            last_print = now()
            printer("   [quantize] %s layers started of %s | projected full quantize: %s | no new layer for %.0f s" % (P.layers_started, P.total, ("%.2f h" % h) if h is not None else "not known yet", P.idle_s()))
        sleep(every_s)


def kill_tree(proc):
    """Stop a child started with start_new_session=True and everything it spawned (the quantizer forks workers)."""
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


class Watchdog:
    """A global time limit. At the limit it sets .fired, kills every registered child process tree and writes where it was; the notebook's loops all poll .fired. If the main thread has not finished `grace_s` later, `on_hard_stop` runs
    (the notebook uses it to write the report, upload it and leave the kernel), so the notebook ends at the limit no matter what a stuck call is doing."""

    def __init__(self, limit_s, now=time.time, on_fire=None, on_hard_stop=None, grace_s=120):
        self.limit_s, self.now, self.grace_s = limit_s, now, grace_s
        self.t0, self.fired, self.stage, self.children, self.where = now(), False, "start", [], None
        self.on_fire, self.on_hard_stop, self.done = on_fire, on_hard_stop, False
        self._lock = threading.Lock()

    def set_stage(self, name):
        self.stage = name

    def register(self, proc):
        with self._lock:
            self.children.append(proc)
        return proc

    def remaining_s(self):
        return self.limit_s - (self.now() - self.t0)

    def check(self):
        """One tick (the thread calls it every few seconds; tests call it directly). Returns True the first time it fires."""
        if self.fired or self.remaining_s() > 0:
            return False
        self.fired, self.where = True, self.stage
        with self._lock:
            kids = list(self.children)
        for c in kids:
            if c.poll() is None:
                kill_tree(c)
        if self.on_fire:
            self.on_fire(self.where)
        return True

    def start(self, every_s=5):
        def loop():
            while not self.done:
                if self.check():
                    t = self.now()
                    while not self.done and self.now() - t < self.grace_s:
                        time.sleep(2)
                    if not self.done and self.on_hard_stop:
                        self.on_hard_stop(self.where)
                    return
                time.sleep(every_s)
        th = threading.Thread(target=loop, daemon=True)
        th.start()
        return th

    def finish(self):
        self.done = True


def gpu_sample(run=subprocess.run):
    """[(index, used_MiB, util_%)] from nvidia-smi, or [] when it cannot be read."""
    try:
        s = run(["nvidia-smi", "--query-gpu=index,memory.used,utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
        return [tuple(int(x) for x in re.split(r"\s*,\s*", l.strip())) for l in s.strip().splitlines() if l.strip()]
    except Exception:
        return []


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
