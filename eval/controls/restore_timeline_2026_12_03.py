# -*- coding: utf-8 -*-
"""Restore timeline of chike-core from its own container logs (2026-12-03). Counts, per window, the snapshot restore attempts, the failures ('failed to restore container from snapshot with exit code 137 ... Will
retry with no snapshots'), the clean wakes, and the snapshot creations. The log line, not the call's duration, is the evidence (a failed restore falls back to a full load and the call still succeeds).
    python eval/controls/restore_timeline_2026_12_03.py [minutes]   -> eval/results/cold_start_restore_timeline_2026_12_03.json"""
import json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
minutes = int(sys.argv[1]) if len(sys.argv) > 1 else 240
r = subprocess.run([sys.executable, "-m", "modal", "app", "logs", "chike-core", "--since", f"{minutes}m"], capture_output=True, text=True, timeout=180, encoding="utf-8", errors="replace")
L = (r.stdout or "").split("\n")
ts = re.compile(r"(\d\d-\d\d \d\d:\d\d:\d\d)")
def when(i):
    for l in L[i:i + 60]:
        m = ts.search(l)
        if m:
            return m.group(1)
    return "?"
ev = []
for i, l in enumerate(L):
    if l.startswith("Restoring Function from memory snapshot"):
        ev.append({"line": i, "event": "restore_attempt", "at": when(i)})
    elif "failed to restore container from snapshot" in l:
        ev.append({"line": i, "event": "restore_failed_exit_137" if "exit code 137" in l else "restore_failed_other", "at": when(i)})
    elif "Creating GPU memory snapshot" in l:
        ev.append({"line": i, "event": "snapshot_created", "at": when(i)})
n = lambda k: sum(1 for e in ev if e["event"] == k)
res = {"window_minutes": minutes, "restore_attempts": n("restore_attempt"), "failed_exit_137": n("restore_failed_exit_137"), "failed_other": n("restore_failed_other"), "snapshot_creations": n("snapshot_created"),
       "restored_ok": n("restore_attempt") - n("restore_failed_exit_137") - n("restore_failed_other"), "events": ev}
json.dump(res, open("eval/results/cold_start_restore_timeline_2026_12_03.json", "w", encoding="utf-8"), indent=1)
print({k: v for k, v in res.items() if k != "events"})
