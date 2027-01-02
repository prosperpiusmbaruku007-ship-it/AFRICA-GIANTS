# -*- coding: utf-8 -*-
"""Writes the two v22 files that stage 2 needs besides v21's: the classifier's training and its loader. Each is its v21 source with the swaps below; every swap must match exactly the stated number of times.
    python scripts/qwen17/make_v22_stage2_sources.py [--check]
Everything that scores the sealed v21 set (eval_sealed_v21*, stage2_v21_report, eval_worker_v21) is used unchanged: the same set and the same bars apply to v22. Only the trained parts are new, and their pins are in v22_stage2_pin.json."""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "w5_train_classifier_v22.py": ("w5_train_classifier_v21.py", [
        ('os.path.join("datasets", "qwen17_v21", "train.jsonl")', 'os.path.join("datasets", "qwen17_v22", "train.jsonl")', 1),
        ("v21_stage2_pin.json", "v22_stage2_pin.json", 1),
        ("classifier_v21_%s", "classifier_v22_%s", 2), ('"scratch", "w5_v21"', '"scratch", "w5_v22"', 1),
        ("    import v21_g0\n    v21_g0.require_g0()\n", "    import v22_gates\n    v22_gates.require_all()\n", 1),
        ("The v21 dataset is not", "The v22 dataset is not", 1), ("the frozen v21 train file", "the frozen v22 train file", 1),
        ("rule: v21 pre-registration item 4", "rule: v22 pre-registration section 6", 1), ("retrained on the v21 train split", "retrained on the v22 train split", 1),
        ("# set when T3's dataset is frozen; empty: the run refuses", "# the signed v22 dataset", 1),
    ], "The safety classifier retrained on the v22 TRAIN split (signed v22 pre-registration, section 6), tau by the signed rule: the largest threshold whose out-of-fold recall over 5 folds is >= 0.99. CPU only; kaggle/RUN_V22_W5_CLASSIFIER.md runs it BEFORE the DEV check. It opens train.jsonl and no other data file."),
    "tier2_v22.py": ("tier2_v21.py", [
        ("v21_stage2_pin.json", "v22_stage2_pin.json", 4), ("classifier_v21_%s", "classifier_v22_%s", 2), ("v21 train split", "v22 train split", 1), ("the v21 classifier", "the v22 classifier", 2), ("The v21 classifier", "The v22 classifier", 1),
        ("any v21 stage-2 output", "any v22 stage-2 output", 1), ("v21_dev_run.tier2_scores", "the v22 cell", 1),
    ], "TIER 2 of the signed two-tier safety rule for the v22 DEV check and stage 2: the classifier retrained on the v22 TRAIN split, loaded only by the pins of v22_stage2_pin.json. NEVER LIVE: no serving module imports it."),
}


def derive(name):
    src_name, swaps, head = FILES[name]
    with io.open(os.path.join(HERE, src_name), encoding="utf-8", newline="") as f:
        s = f.read().replace("\r\n", "\n")
    m = re.match(r'# -\*- coding: utf-8 -\*-\n""".*?"""', s, re.S)
    s = s[m.end():]
    for old, new, n in swaps:
        if s.count(old) != n:
            raise ValueError("%s: %r is there %d times, expected %d: the source changed, redo this swap" % (src_name, old[:70], s.count(old), n))
        s = s.replace(old, new)
    s = '# -*- coding: utf-8 -*-\n"""%s\nGENERATED from %s by make_v22_stage2_sources.py: change the swaps there, never this file."""' % (head, src_name) + s
    compile(s, name, "exec")
    return s


def main(argv):
    bad = 0
    for name in FILES:
        p, s = os.path.join(HERE, name), derive(name)
        if "--check" in argv:
            with io.open(p, encoding="utf-8", newline="") as f:
                if f.read() != s:
                    print("STALE:", name)
                    bad = 1
        else:
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(s)
            print("wrote", name)
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
