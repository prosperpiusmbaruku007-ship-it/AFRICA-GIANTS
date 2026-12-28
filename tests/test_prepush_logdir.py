# -*- coding: utf-8 -*-
"""The pre-push hook's LOG_DIR line must work in a git WORKTREE, where `.git` is a file (found by the T3 session, 2026-12-28)."""
import os
import re
import shutil
import subprocess

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOK = os.path.join(REPO, ".githooks", "pre-push")


def _bash():
    """Git's own bash (the one that runs the hook); on Windows a bare `bash` can be the WSL shim."""
    for c in ("C:/Program Files/Git/bin/bash.exe", "C:/Program Files/Git/usr/bin/bash.exe"):
        if os.path.exists(c):
            return c
    return shutil.which("bash")


def _line():
    m = re.search(r"^LOG_DIR=.*$", open(HOOK, encoding="utf-8").read(), re.M)
    assert m, "no LOG_DIR line in the hook"
    return m.group(0)


def _git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True)


def test_hook_logdir_line_is_worktree_safe():
    assert _line() == 'LOG_DIR="$(git rev-parse --absolute-git-dir)/prepush"'


@pytest.mark.skipif(not _bash(), reason="needs bash")
def test_logdir_line_creates_its_folder_inside_a_temporary_worktree(tmp_path):
    main = tmp_path / "main"
    wt = tmp_path / "wt"
    main.mkdir()
    _git(main, "init", "-q")
    _git(main, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
    _git(main, "worktree", "add", "-q", str(wt), "-b", "side")
    assert (wt / ".git").is_file()                                   # the defect's precondition: .git is a FILE here
    script = 'REPO="$(git rev-parse --show-toplevel)"\n%s\nmkdir -p "$LOG_DIR"\necho "$LOG_DIR"' % _line()
    r = subprocess.run([_bash(), "-c", script], cwd=wt, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    made = r.stdout.strip()
    assert os.path.isdir(made) and made.endswith("prepush")
    assert os.path.normpath(made).startswith(os.path.normpath(str(main / ".git" / "worktrees")))   # its own per-worktree folder
    # and the OLD line fails there (the planted control: the test can see the defect)
    old = 'REPO="$(git rev-parse --show-toplevel)"\nLOG_DIR="$REPO/.git/prepush"\nmkdir -p "$LOG_DIR"'
    assert subprocess.run([_bash(), "-c", old], cwd=wt, capture_output=True, text=True).returncode != 0
