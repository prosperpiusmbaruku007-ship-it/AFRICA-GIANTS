# -*- coding: utf-8 -*-
"""QUARANTINE THE ROWS THAT ASSERT A CLAIM NOW KNOWN TO BE WRONG (founder's instruction, 2026-12-06: "don't delete, move to a quarantine list with an R37 log entry").

Claims and their signatures: `scripts/stale_figure_claims.py`. The six claims were ADJUDICATED BY READING every matching row (R37) before this script was written; the per-claim row counts below are PINNED to that
reading, so a signature that starts matching an unread row aborts the run instead of quarantining it. Rows are removed from every stage that feeds or is derived from training (R36): the authored batches
(cleaned_pairs, sft_shaped_pairs), the exported datasets/tier1a/sft/{train,val}_sft.jsonl, and the generated datasets/qwen17/{train,valid}.jsonl. They are APPENDED to
datasets/tier1a/rejected/stale_figures_quarantine_2026_12_06.jsonl (record written FIRST, live files second, idempotent by row sha256).

NOT quarantined, read and kept (the pattern-only scan would have removed them): rows that REJECT a superseded value ("hakuna punguzo la TZS 26,000", "si asilimia 1", "si 15%"), the CORRECT 30-day WCF registration
rule (67 sentences matched the loose `wcf.*siku 30` pattern), the OSHA TZS 1,000,000-5,000,000 penalty (matched the loose GN 487A pattern; it is the OSHA Act s.17(5) figure and is HELD pending the 2017 amendment check),
the NSSF TZS 100,000 worked example, and the dividend "10% for both" rows (partly imprecise, recorded as HELD for a replacement rather than removed).

    python scripts/quarantine_stale_figures_2026_12_06.py [--dry-run]
"""
import glob
import hashlib
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import stale_figure_claims as C  # noqa: E402

QUARANTINE = os.path.join(REPO, "datasets", "tier1a", "rejected", "stale_figures_quarantine_2026_12_06.jsonl")
OUT = os.path.join(REPO, "eval", "results", "stale_figures_quarantine_2026_12_06.json")
REASON = {
    "VAT_LATE_REGISTRATION_PENALTY_OLD": "states the VAT late-registration penalty as 'up to TZS 200,000, 2-12 months'. TAA Cap.438 R.E.2023 s.103(1)(a),(2): 50-100 / 100-200 currency points (TZS 20,000, FA2024 s.97), 1-3 months / 1-2 years (R28 read 2026-12-06).",
    "GN605A_46_SUBSECTORS": "states GN 605A covers '46 sub-sectors'. The Order states NO sub-sector count (16 sectors; 50 rates, 46 of them lettered sub-items under 12 sectors); founder 2026-12-06.",
    "WORK_PERMIT_CLASS_D_EXISTS": "lists a Class D work permit. The Immigration Service Dept Residence Permit Guidelines have Class A, B, C only (fact permit_class_d_does_not_exist, read 2026-09-02).",
    "GN487A_NO_TRANSITION": "says there was no transitional period for existing GN 487A businesses. GN 487A ss.3(2) and 4: licences valid on 28 July 2025 continue to expiry (fact gn487a_transitional_provision, read 2026-08-31).",
    "VAT_WITHHOLDING_REMITTANCE_ON_THE_20TH": "says VAT withholding is remitted on the 20th, the same day as the return. Finance Act 2026 s.95: within 10 days after the end of the tax period, WEF 1 Jul 2026 (fact vat_withholding_remittance_deadline).",
    "WCF_THRESHOLD_DEPENDS_ON_SECTOR": "says the WCF threshold depends on sector. WCF applies to every employer from the first employee, no threshold (fact wcf_threshold_no_minimum).",
}
# PINNED to the individual reading of 2026-12-06: distinct rows per file stage (authored + exported + qwen17). A mismatch aborts.
EXPECTED_ROWS = 51
T = "datasets/tier1a/"
AUTHORED = sorted(glob.glob(T + "cleaned_pairs/*.jsonl") + glob.glob(T + "sft_shaped_pairs/*.jsonl"))
EXPORTED = [T + "sft/train_sft.jsonl", T + "sft/val_sft.jsonl"]
GENERATED = ["datasets/qwen17/train.jsonl", "datasets/qwen17/valid.jsonl"]


def _rel(p):
    return os.path.relpath(p, REPO).replace("\\", "/") if os.path.isabs(p) else p.replace("\\", "/")


def _text(o, f):
    if "messages" in o:                                                    # qwen17: the whole row, prompt facts included (a stale fact in the prompt teaches it too)
        return json.dumps(o, ensure_ascii=False)
    return " ".join(str(o.get(k, "")) for k in ("output", "answer_sw", "answer_en"))


def _hash(o):
    return hashlib.sha256(json.dumps(o, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def find_rows():
    found = []
    for f in AUTHORED + EXPORTED + GENERATED:
        f = _rel(f)
        for ln, raw in enumerate(io.open(os.path.join(REPO, f), encoding="utf-8").read().splitlines(), 1):
            if not raw.strip():
                continue
            o = json.loads(raw)
            ids = C.claims_in(_text(o, f))
            if ids:
                found.append((f, ln, ids, o))
    return found


def main():
    dry = "--dry-run" in sys.argv
    already = set()
    if os.path.exists(QUARANTINE):
        for l in io.open(QUARANTINE, encoding="utf-8"):
            if l.strip():
                already.add(json.loads(l)["row_sha256"])
    found = find_rows()
    by = {}
    for f, ln, ids, o in found:
        for i in ids:
            by[i] = by.get(i, 0) + 1
    print(f"{len(found)} live rows match; per claim {by}")
    if not found:
        print("nothing to do: no live row carries any quarantined claim (idempotent).")
        return 0
    if len(found) != EXPECTED_ROWS:
        print(f"[ABORT] expected exactly {EXPECTED_ROWS} adjudicated rows, found {len(found)}: an unread row matches a signature. Read it, then narrow the signature or re-pin.")
        return 1
    if dry:
        return 0
    os.makedirs(os.path.dirname(QUARANTINE), exist_ok=True)
    with io.open(QUARANTINE, "a", encoding="utf-8", newline="\n") as fh:      # record FIRST
        for f, ln, ids, o in found:
            h = _hash(o)
            if h in already:
                continue
            fh.write(json.dumps({"source_file": f, "source_line_at_quarantine": ln, "action": "removed_from_live_corpus", "claims": ids,
                                 "reasons": [REASON[i] for i in ids], "adjudicated": "individually, by reading each row (2026-12-06); signatures in scripts/stale_figure_claims.py",
                                 "row_sha256": h, "row": o}, ensure_ascii=False) + "\n")
    rm = {}
    for f, ln, ids, o in found:
        rm.setdefault(f, set()).add(ln)
    for f, lns in rm.items():                                                   # THEN the live files
        lines = io.open(os.path.join(REPO, f), encoding="utf-8", newline="").read().splitlines()
        with io.open(os.path.join(REPO, f), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(l for i, l in enumerate(lines, 1) if i not in lns) + "\n")
    left = find_rows()
    assert not left, f"a quarantined claim survives in a live file: {[(x[0], x[1]) for x in left][:5]}"
    rep = {"measured": "2026-12-06", "rows_removed": len(found), "per_claim_rows": by,
           "per_file": {f: len(v) for f, v in sorted(rm.items())}, "quarantine_file": _rel(QUARANTINE)}
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(rep, ensure_ascii=False, indent=2))
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
