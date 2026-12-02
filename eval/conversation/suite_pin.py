# -*- coding: utf-8 -*-
"""The conversation suite is PINNED by sha256 (founder, 2026-12-02): every run that scores against it checks the pin first and REFUSES if the file differs.

Why. A suite edited or regenerated under the same name makes two runs incomparable while looking comparable (R22: a measurement must name its population). On 2026-12-02 a regeneration changed 108 rows
because the committed suite had been built with an unrecorded command-line argument (per_seed=4; the default was 2): the generator was deterministic all along, the PARAMETER was not recorded.

The hash is taken over the file with line endings normalised to LF, so a Windows checkout (autocrlf) and a Linux/Kaggle/Modal copy of the same content pin identically.
FAILS CLOSED: a missing pin, an unreadable pin, a pin without a hash and a missing suite are all refusals, never a pass. No import-time side effects (R40)."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.join(HERE, "suite_2026_12_02.jsonl")
PIN = os.path.join(HERE, "suite_2026_12_02.pin.json")


class SuiteChanged(RuntimeError):
    """The suite on disk is not the pinned one (or the pin cannot be read): a score against it would not be comparable."""


def sha256_lf(path):
    with open(path, "rb") as f:
        data = f.read()
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def read_pin(pin_path=None):
    pin_path = pin_path or PIN
    try:
        with open(pin_path, encoding="utf-8") as f:
            pin = json.load(f)
    except Exception as e:                                           # noqa: BLE001
        raise SuiteChanged(f"suite pin unreadable ({pin_path}): {type(e).__name__}: {str(e)[:80]}. Refusing: an unpinned suite is not comparable.") from e
    h = pin.get("sha256_lf") if isinstance(pin, dict) else None
    if not isinstance(h, str) or len(h) != 64 or any(c not in "0123456789abcdef" for c in h):
        raise SuiteChanged(f"suite pin has no valid sha256_lf ({pin_path}). Refusing.")
    return pin


def assert_suite_pinned(suite_path=None, pin_path=None):
    """Return the pinned sha256 when the suite file matches it; raise SuiteChanged otherwise. Paths are read at CALL time (tests point them at copies)."""
    suite_path = suite_path or SUITE
    pin = read_pin(pin_path)
    if not os.path.exists(suite_path):
        raise SuiteChanged(f"suite file missing: {suite_path}. Refusing.")
    got = sha256_lf(suite_path)
    if got != pin["sha256_lf"]:
        raise SuiteChanged(
            f"SUITE DIFFERS FROM ITS PIN: {os.path.basename(suite_path)} sha256 {got[:16]}... != pinned {pin['sha256_lf'][:16]}.... "
            "A score against a different suite is not comparable with the earlier runs. If the change is deliberate (conversations ADDED), re-pin with "
            "`python eval/conversation/build_suite.py --repin --reason \"...\"` and say so in the record; otherwise restore the file.")
    return got
