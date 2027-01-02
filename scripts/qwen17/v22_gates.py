# -*- coding: utf-8 -*-
"""THE GATES BEFORE v22 TRAINS, IN ORDER (founder with the advisor, 2027-01-01: gates only, no calendar date). One command says which gate is open and who moves next:
    python scripts/qwen17/v22_gates.py            # the list; exit 0 only when every gate passes, 1 when one does not, 2 when one could not be read
The training driver (v22_train_run.py) calls `require_all()` on Kaggle before it installs anything, so the cell cannot run past a closed gate.
Every gate reads a committed file. "Not there" and "not readable" are never a pass."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
DATASET = "datasets/qwen17_v22"
DEV_FROZEN = "eval/dev_v22/FROZEN.json"                                 # written by v22_dev_freeze.py
SMOKE = "eval/results/v22_train_smoke.json"                             # the founder's relay of the smoke, as recorded here
EVAL_CHECK = "eval/results/v22_eval_check.json"                        # the relay of kaggle/RUN_V22_EVAL_CHECK.md
SEALED = "eval/results/v22_sealed_overlap.json"                         # the relay of kaggle/RUN_V22_SEALED_OVERLAP.md
DEV_OVERLAP = "eval/results/v22_dev_overlap.json"                       # v22_gates.py --record-dev-overlap
PREREG = "docs/decisions/v22_preregistration_SIGNED.json"               # {"signed_by": "founder", "date", "file", "sha256", "dataset_sha256"}


def _p(path, repo=None):
    return os.path.join(repo or REPO, *path.split("/"))


def _json(path, repo=None):
    with io.open(_p(path, repo), encoding="utf-8") as f:
        return json.load(f)


def _sha(path, repo=None):
    with open(_p(path, repo), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def dataset_sha(repo=None):
    h = hashlib.sha256()
    for n in ("train.jsonl", "valid.jsonl"):
        with open(_p(DATASET + "/" + n, repo), "rb") as f:
            h.update(f.read())
    return h.hexdigest()


# ---- each gate: repo -> "" when it passes, else what is missing. A missing file raises FileNotFoundError, which reads "not there yet" ----------------------------------------------------------
def smoke(repo=None):
    """both files as the cells wrote them: the smoke, and the short check that the valid eval reads the adapter."""
    for path, least, name in ((SMOKE, 10, "the smoke"), (EVAL_CHECK, 9, "the eval check")):
        d = _json(path, repo)
        got = d.get("checks") or {}
        if d.get("pass") is not True or len(got) < least or not all(v is True for v in got.values()):
            return "%s did not pass: %s" % (name, [k for k, v in got.items() if v is not True] or "incomplete")
    return ""


def index(repo=None):
    import v22_index_final as FI
    FI.load_frozen()
    return FI.vectors_problem() or ""


def dataset(repo=None):
    d = _json(DATASET + "/build_report.json", repo)
    if d["dataset_sha256"] != dataset_sha(repo):
        return "the build report is of another dataset"
    import v22_extra as X
    unread = [b for b in X.batches(_p("docs/review/v22_reads", repo)) if not X.state(b, _p("docs/review/v22_reads", repo))[1].startswith("founder")]
    if unread:
        return "a card was added after this build: sheets %s are not signed" % unread
    bad = [g["gate"] for g in d["gates"] if g["result"] != "PASS"]
    return "gates not passed: %s" % bad if bad or len(d["gates"]) < 15 or not str(d.get("status")).startswith("BUILT") else ""


def sealed(repo=None):
    """every question of the BUILT file is among the questions the cell compared, and none of them is one it found too close (founder, 2027-01-02: those leave training, the sealed items stay)."""
    import v22_sealed_overlap as SO
    d, want = _json(SEALED, repo), _json("docs/v22_new_rows/sealed_questions.json", repo)
    if SO.sha_of(want["hashes"]) != want["sha256"] or SO.problems(d, want):
        return "the relayed result is not of the listed questions"
    with io.open(_p(DATASET + "/train.jsonl", repo), encoding="utf-8") as f:
        built = set(SO.by_hash(map(json.loads, f)))
    near = built & {h["question_sha"] for h in d["hits"]}
    if near:
        return "%d questions of the built file are too close to the sealed set" % len(near)
    new = built - set(want["hashes"])
    return "%d questions of the built file were not compared" % len(new) if new else ""


def dev(repo=None):
    import v22_dev_freeze as DF
    bad = DF.problem(repo or REPO)
    if bad:
        return bad
    x = _json(DEV_OVERLAP, repo)
    return "" if x["dataset_sha256"] == dataset_sha(repo) and x["dev_frozen_sha256"] == _sha(DEV_FROZEN, repo) and x["hits"] == 0 and x["questions_checked"] > 10000 else "the rows were not compared with this DEV set, or some are too close"


def prereg(repo=None):
    d = _json(PREREG, repo)
    if d.get("signed_by") != "founder" or not d.get("date"):
        return "not signed by the founder"
    if _sha(d["file"], repo) != d["sha256"]:
        return "the signed text changed after the signature"
    return "" if d.get("dataset_sha256") == dataset_sha(repo) else "it was signed for another dataset"


def r50(repo=None):
    rc = subprocess.run([sys.executable, "-X", "utf8", "scripts/qwen17/v22_sample.py", "gate"], cwd=repo or REPO, capture_output=True, text=True, encoding="utf-8")
    return "" if rc.returncode == 0 else "the R50 gate exited %d: %s" % (rc.returncode, " ".join(re.findall(r"(?m)^  - (.*)$", rc.stdout))[:300])


GATES = [("1. smoke PASS and the eval check", smoke, "founder: kaggle/RUN_V22_EVAL_CHECK.md"), ("2. index freeze", index, "this session"), ("3. dataset build (easy refusals out, sheets signed)", dataset, "advisor and founder: the open sheets (v22_extra.py --blockers, docs/review/v22_check_reads.md)"),
         ("4. sealed overlap check", sealed, "founder: kaggle/RUN_V22_SEALED_OVERLAP.md"), ("5. DEV pushed, reviewed, frozen, compared", dev, "the DEV session, then the advisor"),
         ("6. founder's 30-row sample (R50)", r50, "founder: docs/founder_sample_v22_30.md"), ("7. pre-registration signed", prereg, "founder")]


def _paths():
    for p in (REPO, os.path.join(REPO, "scripts"), HERE):
        if p not in sys.path:
            sys.path.insert(0, p)


def status(repo=None):
    """[(gate, "PASS" | "OPEN" | "NOT READ", why, who)]"""
    _paths()
    out = []
    for name, fn, who in GATES:
        try:
            why = fn(repo)
            out.append((name, "OPEN" if why else "PASS", why, who))
        except FileNotFoundError as e:
            out.append((name, "OPEN", "not there yet: %s" % os.path.basename(str(e.filename)), who))
        except Exception as e:                                           # noqa: BLE001  unreadable is not a pass
            out.append((name, "NOT READ", type(e).__name__, who))
    return out


def require_all(repo=None):
    bad = [x for x in status(repo) if x[1] != "PASS"]
    if bad:
        raise SystemExit("REFUSED: %d of %d gates are not passed.\n" % (len(bad), len(GATES)) + "\n".join("  %s: %s (%s)" % (n, w, s) for n, s, w, _who in bad))


def record_dev_overlap():
    """compares the built train file with the v22 DEV set and writes counts only."""
    r = subprocess.run([sys.executable, os.path.join(HERE, "v22_overlap_guard.py"), "--dev-v22"], capture_output=True, text=True, encoding="utf-8")
    m = re.search(r"(\d+) train questions checked", r.stdout)
    print(r.stdout.strip())
    if r.returncode != 0 or not m:
        return r.returncode or 2
    os.makedirs(os.path.dirname(_p(DEV_OVERLAP)), exist_ok=True)
    with io.open(_p(DEV_OVERLAP), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"what": "the built v22 train file against the v22 DEV set", "dataset_sha256": dataset_sha(), "dev_frozen_sha256": _sha(DEV_FROZEN), "questions_checked": int(m.group(1)), "hits": 0}, indent=1) + "\n")
    return 0


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _paths()
    from v21_g0 import require_g0
    require_g0()
    if argv == ["--record-dev-overlap"]:
        return record_dev_overlap()
    got = status()
    for name, s, why, who in got:
        print("%-9s %-52s %s" % (s, name, "" if s == "PASS" else "%s | next: %s" % (why, who)))
    return 2 if any(s == "NOT READ" for _n, s, _w, _x in got) else 0 if all(s == "PASS" for _n, s, _w, _x in got) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
