# -*- coding: utf-8 -*-
"""v21 NEAR-DUPLICATE GUARD AGAINST DEV (founder's verdict 2026-12-29, point 6): the ONE v21 step on the dataset side that reads the new DEV and DEV r3. It reads them mechanically and writes ids, scores and hashes ONLY: no DEV word is printed, stored or put in an error message.
    python scripts/qwen17/v21_overlap_guard.py            # writes docs/v21_overlap_hits.json
    python scripts/qwen17/v21_overlap_guard.py --check    # exit 1 when a DEV file or a row source changed since; exit 2 when DEV cannot be read (never "clean")
RULE: B5 (b)-(c), the same code the builders use (v21_reserve_fit.EvalIndex): word-set Jaccard >= 0.7 or a shared run of 8 words, on the normalised question, for every v17-v20 train question, every reply-renewed question and every authored new question.
It runs as its own process. The builders never import it: they read the hits file, which names a refused question by its hash and pins the sources it was computed from, so an unchecked batch refuses to build.
DEV is taken from this checkout when it is there, else from the git refs below (T4's branch until it reaches main); the file hash and the commit are recorded. While T4's set is not frozen the hits file is provisional: re-run it when DEV changes and before the final assembly."""
import hashlib
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_reserve_fit as V  # noqa: E402

DEV_FILES = {"new_dev": "eval/dev_v21_full/dev_v21_full_items.json", "new_dev_waiting": "eval/dev_v21_full/waiting_items.json", "dev_r3": "eval/dev_v21/dev_v21_items.json"}
REFS = ("origin/main", "origin/v21-t4")


class DevUnavailable(Exception):
    pass


def read_dev(repo=REPO, files=None, refs=REFS):
    """-> ({item id: question}, {set name: {path, sha256, from}}). Refuses when a set is missing or empty."""
    items, pins = {}, {}
    for name, path in (files or DEV_FILES).items():
        raw, src, full = None, None, os.path.join(repo, *path.split("/"))
        if os.path.exists(full):
            with open(full, "rb") as f:
                raw, src = f.read(), "checkout"
        for ref in refs if raw is None else ():
            r = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (ref, path)], capture_output=True)
            if r.returncode == 0:
                c = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%H", ref, "--", path], capture_output=True, text=True).stdout.strip()
                raw, src = r.stdout, "%s@%s" % (ref, c[:12])
                break
        if raw is None:
            raise DevUnavailable(name)
        raw = raw.replace(b"\r\n", b"\n")
        d = json.loads(raw.decode("utf-8"))
        got = d["items"]
        none_waits = name == "new_dev_waiting" and got == [] and str(d.get("status")).startswith("none:")      # T4 empties this file, and says so, once its items are built into the main set
        if not (got or none_waits) or not all(x.get("item_id") and x.get("question") for x in got):
            raise DevUnavailable(name + ": empty or malformed")
        items.update({x["item_id"]: x["question"] for x in got})
        pins[name] = {"path": path, "items": len(got), "sha256": hashlib.sha256(raw).hexdigest(), "from": src}
    return items, pins


def hits(questions, items):
    """[{question_sha, dev_id, jaccard, run8}] for each question too close to a DEV item (the closest one)."""
    ids = {}
    for i in sorted(items, reverse=True):
        ids[V.norm(items[i])] = i
    ev, out = V.EvalIndex(ids), []
    for q in sorted({V.norm(x) for x in questions}):
        b = ev.best(q)
        if b:
            out.append({"question_sha": V.qsha(q), "dev_id": ids[b[0]], "jaccard": round(b[1], 2), "run8": b[2]})
    return sorted(out, key=lambda h: h["question_sha"])


def row_questions():
    import build_v21_reserve as R
    import v21_new_rows as W
    import v21_new_writer as WW
    out = [r["question"] for r in V.load_rows()]
    with io.open(os.path.join(REPO, "docs", "v21_renewed_replies.json"), encoding="utf-8") as f:
        out += [r["question"] for r in json.load(f)["replies"]]
    out += [f["question"] for f in R.load_question_fixes()]
    return out + [b[7] for b in W.read_batches()] + [b["question"] for b in WW.read_batches()]


def report(items, pins, questions):
    h = hits(questions, items)
    return {"what": "v21 rows too close to a DEV item: ids, scores and hashes only (scripts/qwen17/v21_overlap_guard.py)", "rule": "word-set Jaccard >= 0.7 or a shared run of 8 words", "dev": pins, "sources": V.source_pins(), "questions_checked": len({V.norm(q) for q in questions}), "hits": h}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    try:
        items, pins = read_dev()
        if "--check" in argv:
            with io.open(V.HITS, encoding="utf-8") as f:
                old = json.load(f)
            same = V.source_pins() == old["sources"] and {k: v["sha256"] for k, v in pins.items()} == {k: v["sha256"] for k, v in old["dev"].items()}
            print("OK: the hits file is current" if same else "STALE: run v21_overlap_guard.py")
            return 0 if same else 1
        rep = report(items, pins, row_questions())
    except DevUnavailable as e:
        print("GUARD NOT RUN: %s cannot be read. This is not a pass." % e)
        return 2
    except Exception as e:                                                                # a parser's message could quote the text it failed on
        print("GUARD NOT RUN: %s. This is not a pass." % type(e).__name__)
        return 2
    with io.open(V.HITS, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rep, ensure_ascii=False, indent=1) + "\n")
    print("questions checked %d, too close to a DEV item %d" % (rep["questions_checked"], len(rep["hits"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
