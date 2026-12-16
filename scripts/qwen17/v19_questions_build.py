# -*- coding: utf-8 -*-
"""v19 authored writer questions: docs/qwen17_authored_questions_v19_src/*.txt  ->  docs/qwen17_authored_questions_v19/*.json (the format of docs/qwen17_authored_questions_v18, read by v18_authored.load_answer_questions with Q_DIR pointed here).
One line per question:  <fact key>|<t or v>|<ask R/D/W/P/T/H/O>|<register>|<question>.  Written by hand (never by a model at build time). Idempotent.
    python scripts/qwen17/v19_questions_build.py          # (re)write the JSON
    python scripts/qwen17/v19_questions_build.py check    # print per-key train/valid counts and fail below the floors (train >= 5, valid >= 2)"""
import collections
import glob
import io
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(REPO, "docs", "qwen17_authored_questions_v19_src")
OUT = os.path.join(REPO, "docs", "qwen17_authored_questions_v19")


def read():
    out = collections.OrderedDict()
    for p in sorted(glob.glob(os.path.join(SRC, "*.txt"))):
        for n, line in enumerate(io.open(p, encoding="utf-8"), 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            key, side, ask, reg, q = line.split("|", 4)
            assert side in ("t", "v") and ask in "RDWPTHO" and len(ask) == 1, (p, n)
            out.setdefault(os.path.basename(p), collections.OrderedDict()).setdefault(key, []).append({"q": q.strip(), "reg": reg, "ask": ask, "split": "train" if side == "t" else "valid"})
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    files = read()
    cnt = collections.defaultdict(lambda: [0, 0])
    for d in files.values():
        for k, qs in d.items():
            for q in qs:
                cnt[k][0 if q["split"] == "train" else 1] += 1
    if argv and argv[0] == "check":
        rows = json.load(io.open(os.path.join(REPO, "scripts", "v19_index_rows.json"), encoding="utf-8"))["rows"]
        bad = [(k, cnt[k]) for k in rows if cnt[k][0] < 5 or cnt[k][1] < 2]
        print("keys with questions: %d of %d; below the floors (train>=5, valid>=2): %d %s" % (len(cnt), len(rows), len(bad), bad[:12]))
        print("questions: %d (train %d, valid %d)" % (sum(a + b for a, b in cnt.values()), sum(a for a, b in cnt.values()), sum(b for a, b in cnt.values())))
        return 1 if bad else 0
    os.makedirs(OUT, exist_ok=True)
    for name, d in files.items():
        with io.open(os.path.join(OUT, name.replace(".txt", ".json")), "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    print("wrote %d file(s); %d keys" % (len(files), len(cnt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
