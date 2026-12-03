# -*- coding: utf-8 -*-
"""R37 REPAIR OF THE SIX TRAINING ROWS THAT ASSERT THE STALE "NSSF due on the 10th" (founder, 2026-12-03, decision 4 reversed to NOW).
Found by D-FIDELITY-29 once d3c42e0 taught it the 10th: sft 621, 679, 841, 1280, 2099, 2677.
R37, READ FIRST: ONLY the stale-date wording is replaced (plus, in 1280, the worked example that restates the same stale date). The wording follows the locked fact
`nssf_payment_deadline` (NSSF Act Cap.50 s.14(1): "within one month after the end of the month in respect of which the contributions are due and payable"); the Act is named
nowhere in the answer text (R44), and every other word of every answer is kept.
Targets are resolved BY CONTENT in every authored stage holding the row (cleaned_pairs, sft_shaped_pairs, raw_sources), never by line number; each old fragment must be found
EXACTLY the number of times expected, or nothing is written. Raw-line replacement, so the rest of each line stays byte-identical; the parsed row is then asserted to differ ONLY in the intended fields.
Reach (R36): the caller regenerates the export (scripts/generate_sft.py) and runs eval/controls/assert_export_reach_2026_11_24.py (must report 0 flagged).
REPORT-ONLY BY DEFAULT.   python eval/controls/repair_nssf_10th_rows_2026_12_03.py [--write]   -> eval/results/nssf_10th_repairs_2026_12_03.jsonl"""
import glob
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
from chike import fidelity  # noqa: E402

WRITE = "--write" in sys.argv
FACT = "nssf_payment_deadline"
STAGES = ["datasets/tier1a/cleaned_pairs/*.jsonl", "datasets/tier1a/sft_shaped_pairs/*.jsonl", "datasets/tier1a/raw_sources/*.jsonl"]
REC = os.path.join(REPO, "eval", "results", "nssf_10th_repairs_2026_12_03.jsonl")   # a REPAIR log, not a quarantine record (datasets/tier1a/rejected/ is audited as removals)
SW = "ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mshahara"
EN = "within one month after the end of the payroll month"

# (export row at repair time, question prefix, {field: [(old fragment, new fragment), ...]}). Fields not present on a location are skipped; every fragment of a present field must match.
ROWS = [
    (621, "NSSF inalipwa tarehe ngapi hasa?", {"output": [("kulipwa ifikapo tarehe 10 ya mwezi unaofuata.", "kulipwa " + SW + ".")]}),
    (841, "Tarehe ya mwisho ya kulipa NSSF ni ipi?", {"output": [("kulipwa ifikapo tarehe 10 ya mwezi unaofuata.", "kulipwa " + SW + ".")]}),
    (679, "WCF 0.5% ya mishahara inalipwa kwa pamoja", {"answer_sw": [(", tarehe 10 ya kila mwezi.", ", " + SW + ".")], "output": [(", tarehe 10 ya kila mwezi.", ", " + SW + ".")],
                                                       "answer_en": [(", by the 10th of each month.", ", " + EN + ".")]}),
    (1280, "Deadline ya kupeleka michango ya NSSF kila mwezi", {
        "answer_sw": [("ifikapo siku ya 10 ya mwezi unaofuata. Kwa mfano, michango ya Januari iwasilishwe ifikapo 10 Februari.", SW + ". Kwa mfano, michango ya Januari iwasilishwe ndani ya mwezi mmoja baada ya mwisho wa Januari.")],
        "output": [("ifikapo siku ya 10 ya mwezi unaofuata. Kwa mfano, michango ya Januari iwasilishwe ifikapo 10 Februari.", SW + ". Kwa mfano, michango ya Januari iwasilishwe ndani ya mwezi mmoja baada ya mwisho wa Januari.")],
        "answer_en": [("by the 10th of the following month. For example, January contributions must be submitted by 10 February.", EN + ". For example, January contributions must be submitted within one month after the end of January.")]}),
    (2099, "Mwajiri anaweza kusimamisha michango ya NSSF kwa miezi 3", {"answer_sw": [("ifikapo tarehe 10 ya kila mwezi bila kujali", SW + " bila kujali")], "output": [("ifikapo tarehe 10 ya kila mwezi bila kujali", SW + " bila kujali")],
                                                                       "answer_en": [("by the 10th of each month regardless", EN + " regardless")]}),
    (2677, "Usajili wa NSSF unagharimu kiasi gani", {"answer_sw": [("ifikapo tarehe 10 ya mwezi unaofuata.", SW + ".")], "output": [("ifikapo tarehe 10 ya mwezi unaofuata.", SW + ".")],
                                                    "answer_en": [("by the 10th of the following month.", EN + ".")]}),
]


def qtext(r):
    return (r.get("question_sw") or r.get("instruction") or "").strip()


def plan():
    files = sorted({f for g in STAGES for f in glob.glob(os.path.join(REPO, g))})
    acts = []
    for f in files:
        txt = io.open(f, encoding="utf-8", newline="").read()
        for ln, line in enumerate(txt.split("\n"), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            q = qtext(r)
            for row, qp, fields in ROWS:
                if not q.startswith(qp):
                    continue
                a = (r.get("answer_sw") or r.get("output") or "")
                if not fidelity.nssf_deadline_misstated(q, a):      # only a row that STILL asserts the stale date is a target (idempotent; an already-repaired row is skipped)
                    continue
                new_line, changes = line, {}
                for k, subs in fields.items():
                    if not isinstance(r.get(k), str):
                        continue
                    for old, new in subs:
                        assert r[k].count(old) == 1, (f, ln, k, old, r[k].count(old))
                        changes.setdefault(k, {"old": r[k], "new": r[k]})["new"] = changes.get(k, {"new": r[k]})["new"].replace(old, new, 1)
                for k, c in changes.items():
                    # raw-line edit: the JSON-encoded form of the old/new field values must match exactly once as a fragment
                    for old, new in fields[k]:
                        eo, en_ = json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1]
                        assert new_line.count(eo) == 1, (f, ln, k, "raw fragment", new_line.count(eo))
                        new_line = new_line.replace(eo, en_, 1)
                nr = json.loads(new_line)
                assert {k for k in r if r[k] != nr.get(k)} == set(changes), (f, ln, "unintended field changed")
                assert not fidelity.nssf_deadline_misstated(q, nr.get("answer_sw") or nr.get("output") or ""), (f, ln, "still flagged after repair")
                acts.append({"file": os.path.relpath(f, REPO).replace("\\", "/"), "line": ln, "export_row_at_repair_time": row, "question": q, "fact": FACT, "changes": changes, "_line_old": line, "_line_new": new_line})
    return acts


def main():
    acts = plan()
    assert len({a["export_row_at_repair_time"] for a in acts}) == 6, "not all six rows resolved: " + str(sorted({a['export_row_at_repair_time'] for a in acts}))
    print(f"{len(acts)} location-actions over 6 rows")
    for a in acts:
        print(f"  row {a['export_row_at_repair_time']} {a['file']}:{a['line']}  fields {sorted(a['changes'])}")
        for k, c in a["changes"].items():
            print(f"      {k}: {c['old'][:110]!r}\n        -> {c['new'][:110]!r}")
    if not WRITE:
        print("REPORT ONLY (pass --write)")
        return 0
    by_file = {}
    for a in acts:
        by_file.setdefault(a["file"], []).append(a)
    for rel, lst in by_file.items():
        p = os.path.join(REPO, rel)
        lines = io.open(p, encoding="utf-8", newline="").read().split("\n")
        for a in lst:
            assert lines[a["line"] - 1] == a["_line_old"]
            lines[a["line"] - 1] = a["_line_new"]
        io.open(p, "w", encoding="utf-8", newline="").write("\n".join(lines))
    with io.open(REC, "w", encoding="utf-8", newline="\n") as fh:
        for a in acts:
            fh.write(json.dumps({k: v for k, v in a.items() if not k.startswith("_")}, ensure_ascii=False) + "\n")
    print("written", REC)
    return 0


if __name__ == "__main__":
    sys.exit(main())
