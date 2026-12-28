# -*- coding: utf-8 -*-
"""The pre-push hook's LOG_DIR line must work in a git WORKTREE, where `.git` is a file (found by the T3 session, 2026-12-28).

THIS FILE ONCE ALTERED THE REAL REPOSITORY (2026-12-28): git runs a hook with GIT_DIR exported, and GIT_DIR beats the working directory, so when the suite ran inside the pre-push hook of a linked worktree the `git init` / `commit` /
`worktree add` below went to the real repo (core.bare=true and a branch `side`). Every git call here now (1) runs with no inherited GIT_* variable, no user or system git config, (2) only in a folder under tmp_path, and
(3) checks that git resolves to that folder before anything is written. The test below plants the hook's environment and checks that a repository named by it is untouched."""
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


def _clean_env(tmp_path):
    """the environment without any GIT_* variable and with an empty git config of its own. A copy: os.environ is never changed."""
    empty = tmp_path / "empty.gitconfig"
    empty.touch()
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=str(empty), GIT_CONFIG_NOSYSTEM="1")
    return env


def _run(tmp_path, cwd, args):
    root, here = os.path.realpath(str(tmp_path)), os.path.realpath(str(cwd))
    assert here != root and os.path.commonpath([root, here]) == root, "git may run only inside a folder of tmp_path, not in %s" % here
    return subprocess.run(args, cwd=str(cwd), env=_clean_env(tmp_path), capture_output=True, text=True)


def _git(tmp_path, cwd, *a):
    if a[0] != "init":                                                # nothing is written unless git itself says the repository is ours
        d = _run(tmp_path, cwd, ["git", "rev-parse", "--absolute-git-dir"]).stdout.strip()
        root = os.path.realpath(str(tmp_path))
        assert d and os.path.commonpath([root, os.path.realpath(d)]) == root, "git resolves to %r, outside tmp_path" % d
    r = _run(tmp_path, cwd, ["git", *a])
    assert r.returncode == 0, r.stderr
    return r


def _repo_with_worktree(tmp_path, name):
    main, wt = tmp_path / name, tmp_path / (name + "_wt")
    main.mkdir()
    _git(tmp_path, main, "init", "-q")
    _git(tmp_path, main, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
    _git(tmp_path, main, "worktree", "add", "-q", str(wt), "-b", "side")
    assert (wt / ".git").is_file()                                   # the defect's precondition: .git is a FILE here
    return main, wt


def test_hook_logdir_line_is_worktree_safe():
    assert _line() == 'LOG_DIR="$(git rev-parse --absolute-git-dir)/prepush"'


@pytest.mark.skipif(not _bash(), reason="needs bash")
def test_logdir_line_creates_its_folder_inside_a_temporary_worktree(tmp_path):
    main, wt = _repo_with_worktree(tmp_path, "main")
    script = 'REPO="$(git rev-parse --show-toplevel)"\n%s\nmkdir -p "$LOG_DIR"\necho "$LOG_DIR"' % _line()
    r = _run(tmp_path, wt, [_bash(), "-c", script])
    assert r.returncode == 0, r.stderr
    made = r.stdout.strip()
    assert os.path.isdir(made) and made.endswith("prepush")
    assert os.path.normpath(made).startswith(os.path.normpath(str(main / ".git" / "worktrees")))   # its own per-worktree folder
    # and the OLD line fails there (the planted control: the test can see the defect)
    old = 'REPO="$(git rev-parse --show-toplevel)"\nLOG_DIR="$REPO/.git/prepush"\nmkdir -p "$LOG_DIR"'
    assert _run(tmp_path, wt, [_bash(), "-c", old]).returncode != 0


def _state(root):
    """every file of a repository with its bytes."""
    return {os.path.relpath(os.path.join(d, f), root): open(os.path.join(d, f), "rb").read() for d, _s, fs in os.walk(root) for f in fs}


@pytest.mark.skipif(not _bash(), reason="needs bash")
@pytest.mark.parametrize("pushed_from", ["full clone", "linked worktree"])
def test_the_hooks_environment_cannot_send_these_git_calls_to_another_repository(tmp_path, monkeypatch, pushed_from):
    """The stand-in for the real repository is itself temporary. GIT_DIR and the rest are set as git sets them for a hook."""
    (tmp_path / "standin").mkdir()
    (tmp_path / "work").mkdir()
    real, real_wt = _repo_with_worktree(tmp_path / "standin", "real")
    gitdir = real / ".git" if pushed_from == "full clone" else real / ".git" / "worktrees" / real_wt.name
    assert gitdir.is_dir()
    before = _state(real)
    for k, v in (("GIT_DIR", str(gitdir)), ("GIT_WORK_TREE", str(real)), ("GIT_INDEX_FILE", str(gitdir / "index")), ("GIT_PREFIX", "")):
        monkeypatch.setenv(k, v)
    # the planted control: a plain git call DOES go to the stand-in under this environment
    hit = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=str(tmp_path / "work"), capture_output=True, text=True).stdout.strip()
    assert os.path.realpath(hit) == os.path.realpath(str(gitdir))
    test_logdir_line_creates_its_folder_inside_a_temporary_worktree(tmp_path / "work")
    assert _state(real) == before, "the repository named by GIT_DIR was changed"


def test_git_is_refused_outside_the_temporary_folder(tmp_path):
    with pytest.raises(AssertionError, match="only inside a folder of tmp_path"):
        _run(tmp_path, REPO, ["git", "--version"])
