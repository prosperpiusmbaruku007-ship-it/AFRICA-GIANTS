# -*- coding: utf-8 -*-
"""THE v21 G0 SIGNATURE (founder G0, 2026-12-28). Every v21 Phase 1+ BUILD STEP refuses without a valid sign-off. Exit 0 signed and current, 1 REFUSED (names what is missing), 2 could not evaluate (never a pass, R26).

    python scripts/qwen17/v21_g0.py check     # is the sign-off present and does it pin the CURRENT master plan and pre-registration?
    python scripts/qwen17/v21_g0.py sign      # ONLY on the founder's reply: records the signature, pinned to the sha256 of docs/decisions/2026-12-28_v21_master_plan.md AND docs/decisions/2026-12-28_v21_preregistration.md

The signature file `docs/v21_g0_signoff.json` pins both texts as they are NOW (CRLF read as LF, so it verifies on the founder's Windows checkout and on a Linux clone). EDITING EITHER FILE AFTERWARDS VOIDS IT; a plan change after G0 is a new, dated, signed decision.
A build step calls `require_g0()` first thing in its `main()` (never at import time, R40); `tests/test_v21_g0.py` finds every v21 build script by name and fails if one does not, and shows the finder fires on a planted unguarded script (R26).
Never signed by the assistant: `sign` is the only writer and the assistant does not run it."""
import ast
import datetime
import glob
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
PLAN = os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_master_plan.md")
PREREG = os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_preregistration.md")
SIGNOFF = os.path.join(REPO, "docs", "v21_g0_signoff.json")
# the name patterns of a v21 BUILD STEP (Phase 1+): each must call require_g0(). The G0 script itself and the measurement-only Phase 0/1 scripts under eval/controls are not build steps.
BUILD_STEP_GLOBS = ("scripts/qwen17/build_v21*.py", "scripts/qwen17/v21_*.py", "scripts/qwen17/make_v21*.py", "scripts/qwen17/*_v21_phase*.py", "scripts/v21_*.py")
NOT_BUILD_STEPS = {                                                                                     # allowlist BY NAME, each with its reason; pinned shrink-only in tests/test_v21_g0.py (a new entry is a change to G0, not a code change)
    "scripts/qwen17/v21_g0.py": "the G0 gate itself: it signs and checks, it builds nothing",
    "scripts/qwen17/make_v21_review_sheets.py": "a Phase 0 review-sheet generator (2026-12-26/27): reads non-sealed files and writes docs/review sheets; it builds no dataset, index, notebook or training input",
}


def sha_text(p):
    """sha256 of a TEXT file with CRLF read as LF."""
    return hashlib.sha256(open(p, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def signoff_problems(path=None, plan=None, prereg=None):
    path, plan, prereg = path or SIGNOFF, plan or PLAN, prereg or PREREG
    if not os.path.exists(path):
        return ["signature: the founder has not signed the v21 master plan and pre-registration (docs/v21_g0_signoff.json is absent)"]
    s = json.load(io.open(path, encoding="utf-8"))
    out = []
    if s.get("signed_by") != "founder" or not s.get("signed_date"):
        out.append("signature: not recorded as the founder's, with a date")
    for key, p in (("plan_sha256", plan), ("preregistration_sha256", prereg)):
        if not os.path.exists(p):
            out.append("signature: %s is missing" % os.path.basename(p))
        elif s.get(key) != sha_text(p):
            out.append("signature: %s no longer matches the signed text (editing it voids the signature)" % os.path.basename(p))
    return out


class G0Refused(SystemExit):
    """raised by require_g0: a SystemExit with code 1, so a build step stops with the reasons printed and cannot be caught by a bare `except Exception`."""


def require_g0(path=None, plan=None, prereg=None):
    """call FIRST in a v21 build step's main(). Returns None when the sign-off is valid; otherwise prints every problem and exits 1."""
    problems = signoff_problems(path, plan, prereg)
    if problems:
        print("v21 G0: REFUSED. This build step needs the founder's G0 signature.", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        raise G0Refused(1)


def cmd_sign(path=None, plan=None, prereg=None, today=None):
    path, plan, prereg = path or SIGNOFF, plan or PLAN, prereg or PREREG
    for p in (plan, prereg):
        if not os.path.exists(p):
            print("v21 G0: COULD NOT EVALUATE: %s is missing. This is NOT a signature." % os.path.basename(p))
            return 2
    rec = {"what": "the founder's G0 signature of the v21 master plan and of the v21 pre-registration (stage-2 bars, partial-coverage addendum, DEV gate)",
           "plan_sha256": sha_text(plan), "preregistration_sha256": sha_text(prereg), "signed_by": "founder", "signed_date": today or datetime.date.today().isoformat()}
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=1)
    print("recorded the G0 signature: plan %s preregistration %s signed %s" % (rec["plan_sha256"][:12], rec["preregistration_sha256"][:12], rec["signed_date"]))
    return 0


def cmd_check():
    problems = signoff_problems()
    if problems:
        print("v21 G0: REFUSED")
        for p in problems:
            print("  - " + p)
        return 1
    s = json.load(io.open(SIGNOFF, encoding="utf-8"))
    print("v21 G0: SIGNED by the founder %s (plan %s, preregistration %s): every Phase 1+ build step may run." % (s["signed_date"], s["plan_sha256"][:12], s["preregistration_sha256"][:12]))
    return 0


def calls_require_g0(path):
    """True when the file's AST contains a CALL to require_g0 (a bare name or an attribute) inside a function body: a comment, a string or an import alone does not count (R26)."""
    tree = ast.parse(io.open(path, encoding="utf-8").read())
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if isinstance(n, ast.Call):
                    f = n.func
                    if (isinstance(f, ast.Name) and f.id == "require_g0") or (isinstance(f, ast.Attribute) and f.attr == "require_g0"):
                        return True
    return False


def build_steps(root=None):
    root = root or REPO
    found = set()
    for g in BUILD_STEP_GLOBS:
        found |= {os.path.relpath(p, root).replace(os.sep, "/") for p in glob.glob(os.path.join(root, g))}
    return sorted(found - set(NOT_BUILD_STEPS))


def unguarded_build_steps(root=None):
    root = root or REPO
    return [p for p in build_steps(root) if not calls_require_g0(os.path.join(root, p))]


def main(argv):
    if len(argv) != 2 or argv[1] not in ("sign", "check"):
        print(__doc__)
        return 2
    return cmd_sign() if argv[1] == "sign" else cmd_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
