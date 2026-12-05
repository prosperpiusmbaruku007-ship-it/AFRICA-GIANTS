"""Warn (never block) before the pre-push suite if free memory is low.

The suite is ~8 minutes and its peak adds to whatever else is open; on a 8 GB machine with
Chrome and Claude Code running, Windows logs low-virtual-memory events (2004) and has rebooted
unexpectedly. See PC_HEALTH.md. Exit code is always 0: refusing a push on a memory reading
would be a gate whose failure mode is blocking the founder; it only prints a loud warning.
Windows-only (ctypes); on other platforms it prints nothing and exits 0.
"""
import ctypes
import sys

WARN_FREE_GB = 2.5     # available physical memory below this: warn
WARN_COMMIT_GB = 3.0   # commit headroom (RAM + pagefile) below this: warn


class _MS(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]


def read_gb():
    s = _MS()
    s.dwLength = ctypes.sizeof(_MS)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
        return None
    g = 1024 ** 3
    return s.ullAvailPhys / g, s.ullAvailPageFile / g, s.ullTotalPhys / g


def verdict(free_gb, commit_gb):
    """Pure: list of warning strings (empty = fine)."""
    out = []
    if free_gb < WARN_FREE_GB:
        out.append(f"only {free_gb:.1f} GB RAM free (< {WARN_FREE_GB}): close Chrome/other apps first")
    if commit_gb < WARN_COMMIT_GB:
        out.append(f"only {commit_gb:.1f} GB commit headroom (< {WARN_COMMIT_GB}): the suite may hit MemoryError")
    return out


def main():
    if not hasattr(ctypes, "windll"):
        return 0
    r = read_gb()
    if r is None:
        return 0
    free, commit, total = r
    w = verdict(free, commit)
    print(f"[pre-push] memory: {free:.1f} GB free of {total:.1f}, commit headroom {commit:.1f} GB")
    for line in w:
        print(f"[pre-push] !! WARNING: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
