# -*- coding: utf-8 -*-
"""DEV ISOLATION (founder's rule, 2026-12-28): the v21 dataset builders and any row author never read the DEV files, `docs/review/v21_dev_*`, the DEV r3 items or the T4 independence pairs.
`forbid_dev()` is called in a builder's main(), before anything is read: from then on this PROCESS cannot open such a path (a Python audit hook, so a library or a helper is stopped too). It cannot be undone, which is the point; so it is never called at import time (R40)
and a test calls it only in a subprocess. The comparison of rows with DEV is made by ONE separate program, v21_overlap_guard.py (founder, 2026-12-29): it writes ids, scores and hashes only, and the builders read that file."""
import os
import re
import sys

_DEV = re.compile(r"(?:^|/)eval/[^/]*dev[^/]*(?:/|$)|(?:^|/)docs/review/[^/]*dev(?:_|\.|$)[^/]*$|(?:^|/)docs/review/dev_[^/]*$|(?:^|/)[^/]*(?:dev_v21|v21_dev|dev_r3|independence_pairs|dev_independence)[^/]*$", re.I)
_OWN = {"dev_isolation.py", "test_dev_isolation.py"}


class DevRead(PermissionError):
    pass


def is_dev_path(p):
    s = os.fspath(p) if isinstance(p, (str, os.PathLike)) else ""
    s = s.replace("\\", "/")
    base = s.rsplit("/", 1)[-1]
    return base not in _OWN and not base.startswith(("dev_isolation", "test_dev_isolation")) and bool(_DEV.search(s))


def forbid_dev():
    def hook(event, args):
        if event == "open" and args and isinstance(args[0], (str, os.PathLike)) and is_dev_path(args[0]):
            raise DevRead("a v21 builder may not read a DEV file: %s" % args[0])
        if event == "subprocess.Popen" and any(is_dev_path(a) or re.search(r":\S*(?:dev_v21|v21_dev)", a) for a in (args[1] if isinstance(args[1], (list, tuple)) else [str(args[1])]) if isinstance(a, str)):
            raise DevRead("a v21 builder may not hand a DEV path to another program")
    sys.addaudithook(hook)
