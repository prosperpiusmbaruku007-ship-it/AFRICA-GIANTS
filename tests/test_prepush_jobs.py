# -*- coding: utf-8 -*-
"""The pre-push hook's limit on parallel test chunks (founder, 2026-12-30). It used `jobs -rp`, which `sh` does not have where sh is dash ("jobs: Illegal option -r"): the count came back 0 and every chunk started at once.
The REAL hook runs here, in a throwaway repo, with a stub `python` that logs when a chunk starts and ends, under every shell this machine has."""
import os
import shutil
import stat
import subprocess

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOK = os.path.join(REPO, ".githooks", "pre-push")
_GIT = next((d for d in ("C:/Program Files/Git/usr/bin", "C:/Program Files/Git/bin") if os.path.isdir(d)), None)       # on Windows a bare `bash` can be the WSL shim
SHELLS = sorted(s for s in ("sh", "dash", "bash") if shutil.which(s, path=_GIT))
CHUNKS = 5
STUB = """#!/bin/sh
[ "${1:-}" = "-m" ] || exit 0
echo "start $3" >> "$STUB_LOG"
sleep 1
echo "end $3" >> "$STUB_LOG"
case "$3" in *"${STUB_FAIL:-nothing}"*) echo "1 failed"; exit 1 ;; esac
case "$3" in *"${STUB_VANISH:-nothing}"*) kill -9 $PPID; exit 1 ;; esac
echo "1 passed"
"""


def _push(tmp_path, shell, jobs, **env):
    """-> (exit code, output, highest number of chunks at one time, files started)"""
    repo, bin_, log = tmp_path / "r", tmp_path / "bin", tmp_path / "log.txt"
    (repo / "tests").mkdir(parents=True)
    bin_.mkdir()
    for i in range(CHUNKS):
        (repo / "tests" / ("test_%d.py" % i)).write_text("", encoding="utf-8")
    (bin_ / "python").write_text(STUB, encoding="utf-8", newline="\n")
    (bin_ / "python").chmod(0o755)
    log.write_text("", encoding="utf-8")
    e = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CHIKE_"))}
    e.update(PATH=str(bin_) + os.pathsep + e["PATH"], STUB_LOG=str(log), CHIKE_PREPUSH_JOBS=str(jobs), CHIKE_PREPUSH_CHUNKS=str(CHUNKS), **env)
    subprocess.run(["git", "init", "-q", str(repo)], check=True, env=e)
    r = subprocess.run([shutil.which(shell, path=_GIT), HOOK], cwd=str(repo), env=e, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    now = most = 0
    lines = log.read_text(encoding="utf-8").split("\n")
    for x in lines:
        now += x.startswith("start") - x.startswith("end")
        most = max(most, now)
    return r.returncode, r.stdout.decode("utf-8", "replace"), most, sorted(os.path.basename(x) for x in lines if x.startswith("start"))


def test_a_shell_was_found_and_the_hook_is_executable():
    assert "sh" in SHELLS
    assert os.name == "nt" or os.stat(HOOK).st_mode & stat.S_IXUSR


@pytest.mark.parametrize("shell", SHELLS)
def test_the_limit_holds_and_is_used_and_every_file_runs(tmp_path, shell):
    code, out, most, ran = _push(tmp_path, shell, 2)
    assert most == 2, "2 at a time asked, %d ran at once:\n%s" % (most, out)
    assert code == 0 and ran == ["test_%d.py" % i for i in range(CHUNKS)] and "Illegal option" not in out, out


@pytest.mark.parametrize("shell", SHELLS)
def test_no_chunk_starts_after_a_failure_and_the_push_is_blocked(tmp_path, shell):
    code, out, _most, ran = _push(tmp_path, shell, 1, STUB_FAIL="test_0")
    assert code != 0 and "BLOCKED" in out and ran == ["test_0.py"], out


def test_a_chunk_that_dies_without_a_status_neither_hangs_the_hook_nor_passes(tmp_path):
    code, out, _most, _ran = _push(tmp_path, "sh", 1, STUB_VANISH="test_0")
    assert code != 0 and "chunk 1 FAILED (exit 99)" in out, out


@pytest.mark.parametrize("jobs", ["0", "three", "-1"])
def test_a_limit_that_is_not_a_whole_number_of_at_least_one_is_refused(tmp_path, jobs):
    code, out, _most, ran = _push(tmp_path, "sh", jobs)
    assert code != 0 and "CHIKE_PREPUSH_JOBS" in out and not ran, out
