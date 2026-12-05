# PC health log (no personal data)

Machine: HP EliteBook 820 G3 laptop, i5-6300U (2 cores/4 threads), **7.9 GB RAM**, Windows 10 Home 19045,
C: 238 GB with **11.7 GB free**, system-managed pagefile (8 GB allocated), battery 35.6/49.1 Wh (**73 % of design**, 1074 cycles).

## Diagnosis 2026-12-05 (read-only; 14-day event log)

| signal | count / finding |
|---|---|
| Kernel-Power 41 (unexpected reboot, no clean shutdown) | **5**: 11-28 16:05, 11-30 11:14, 12-02 13:19, 12-05 07:52, 12-05 18:46 |
| BugCheck 1001 | 11, but **no bugcheck code is recorded** in any of them (no dump written) |
| Low virtual memory (Resource-Exhaustion 2004) | **102**; 68 on 12-05 alone (every 5 min 01:10-06:20, again 18:14-18:42 right before the 18:46 reboot) |
| Peak consumers named in those events | chrome 1.9 GB, python 0.9, claude 0.7, Flow 0.6, MsMpEng 0.4 |
| WHEA corrected hardware errors | present around the 07:49 resume that preceded the 07:52 reboot |
| Power events | repeated "Power source change" (AC/battery flapping), "Critical Battery Trigger Met" 08:47, sleep/resume 06:24 and 08:47 |
| Disk errors | none |
| Defender | real-time protection ON; exclusions not readable without admin |
| Pre-push suite | 6988 tests take **~7.5-8 min** here (hook text says ~90 s) |
| Thermals | not readable via WMI |

## Most likely causes (evidence-ranked)
1. **Memory exhaustion on an 8 GB machine** (Chrome + Claude Code + Python + Defender at once; 102 low-memory events; the 18:46 reboot follows 5 min after a 2004 burst; the earlier "pagefile too small, os error 1455" and pytest MemoryError agree).
2. **Power instability**: the three reboots on 11-28/11-30/12-02 are Kernel-Power 41 with no bugcheck code, which is the signature of a power loss or hard hang, not a software crash. A worn battery (73 %, 1074 cycles), repeated source changes and a critical-battery trigger fit; so do the sleep/resume events (the 07:52 reboot followed a resume with WHEA corrected errors).
3. Not supported by the evidence: disk failure (no disk events), overheating (unreadable, unproven).

## Fixes
**You can do it**
- Close Chrome (and Flow/VLC) before a push or any long run; a push needs about 2.5 GB free.
- Set sleep to **Never on AC** (Battery Optimizer plan has AC sleep timer 0x2a30 = 3 h; the 15:06 sleep today was on a source change) and keep the charger plugged in during long runs; do not run long jobs on battery.
- Free C: (11.7 GB left; the system-managed pagefile cannot grow if C: fills). Aim for 25+ GB.
- Set a fixed pagefile (e.g. 12 GB initial/max) on C: once space is freed.
- Add the repo folder to Defender exclusions (needs admin; MsMpEng peaks at 0.4 GB and scans every test file).
- Consider a new battery (73 % health) and run `chkdsk`/the HP Support Assistant hardware diagnostics (memory test) once; WHEA corrected errors can mean failing RAM.
**I can do it in the repo**
- DONE: `scripts/preflight_ram.py`, called first by `.githooks/pre-push`; warns (never blocks) below 2.5 GB free RAM or 3 GB commit headroom.
- DONE 2026-12-05 (measured, `eval/controls/measure_test_memory_2026_12_05.py`, `measure_suite_peak_2026_12_05.py`, results in `eval/results/`): **no test file in the default pre-push selection is heavy.** Per-file peak (each file in its own process): max 403 MB (`test_eval_gate.py`), median 49 MB, 279 files, none failing. **Whole suite in one process: peak 950 MB, rising steadily over the 472 s run (accumulation, not any one file).** The e5/embedding tests are the `integration` and `network` markers, which `pyproject.toml` addopts already DEselects; they run only deliberately: `python -m pytest -m integration` (run it before regens and deploys, on a machine with RAM to spare). So the requested split already exists and moves nothing; the hook's ~1 GB is not what exhausts an 8 GB machine, Chrome (1.9 GB) and the rest are. If the peak ever matters, the lever is running the suite in 3-4 sequential chunks (peak about 0.5 GB, costs a few minutes of import overhead): not done, say so if you want it.
- Hook message fixed: it said ~90 s, it is ~8 minutes.

## Re-check
After any crash, append: date/time, `Get-WinEvent` ids 41/1001/2004/WHEA for that hour, free RAM at the time if known, what was open.
