# -*- coding: utf-8 -*-
"""CLAIMS KNOWN TO BE WRONG, AS SIGNATURES (2026-12-06). One definition, two users: `scripts/quarantine_stale_figures_2026_12_06.py` (finds the rows to move out of the live corpora) and
`scripts/qwen17/build_dataset.py::check_row` (refuses to BUILD a row that carries one, so a rebuild can never re-ingest a quarantined claim from a stale source such as the served index until its regen).

THESE ARE NARROW ON PURPOSE. Each signature is the ASSERTION itself, not a wrong_pattern from locked_facts.json: those are loose (`wcf.*siku 30` matches the CORRECT 30-day WCF registration rule and
`wcf.*1%` matched 321 rows), so a pattern-driven quarantine would have deleted correct rows (R37). Every signature below was checked against every live corpus row it matches (read, individually).
A signature that begins to match a row that REJECTS the claim must be narrowed, not widened. No import-time side effects (R40); raw strings only (R39: check `repr(pattern)` has no control character).
"""
import re

CLAIMS = {
    # TAA Cap.438 R.E.2023 s.103(1)(a),(2): 50-100 / 100-200 currency points (TZS 20,000 each, FA2024 s.97), 1-3 months / 1-2 years. The old text is "up to TZS 200,000, 2-12 months" (fact vat_late_registration_penalty).
    "VAT_LATE_REGISTRATION_PENALTY_OLD": re.compile(
        r"faini\s+(?:ya\s+)?(?:hadi|ya\s+hadi)\s+TZS\s+200,000|fine\s+up\s+to\s+TZS\s+200,000|kifungo\s+cha\s+miezi\s+2\s+hadi\s+12|imprisonment\s+2-12\s+months|hadi\s+shilingi\s+za\s+Kitanzania\s+200,000",
        re.I),
    # GN 605A states NO sub-sector count (founder, 2026-12-06): 16 sectors, 50 rates, 46 of them lettered sub-items under 12 sectors.
    "GN605A_46_SUBSECTORS": re.compile(r"\b(?:46|arobaini\s+na\s+sita)\s+(?:sub-?sectors?|sekta\s+ndogo)|(?:sekta\s+ndogo|sub-?sectors?)\s+(?:ni\s+)?46\b", re.I),
    # Immigration Service Department "Residence Permit Guidelines": Class A, B, C only; Class C is the researcher/voluntary class (fact permit_class_d_does_not_exist).
    "WORK_PERMIT_CLASS_D_EXISTS": re.compile(r"\bdarasa\s+d\b\s*\(|\bclass\s+d\b\s*\(|kibali\s+cha\s+darasa\s+d|darasa\s+d\s+ni\s+maalum|class\s+d\s+is\s+specific|needs\s+a\s+class\s+d\s+permit", re.I),
    # GN 487A ss.3(2) and 4: licences valid on 28 July 2025 continue to expiry (fact gn487a_transitional_provision).
    "GN487A_NO_TRANSITION": re.compile(r"hakukuwa\s+na\s+kipindi\s+cha\s+mpito", re.I),
    # Finance Act 2026 s.95: VAT withholding is remitted within 10 days after the end of the tax period, WEF 1 Jul 2026 (fact vat_withholding_remittance_deadline).
    "VAT_WITHHOLDING_REMITTANCE_ON_THE_20TH": re.compile(r"withholding\s+inalipwa\s+TRA\s+tarehe\s+20", re.I),
    # Finance Act 2026 s.27(c)(i)(aa) DELETED the 5% royalty WHT limb for a resident sports entity / the Tanzania Football Federation (inserted by Finance Act 2024 s.46(b)(i)), in operation 1 July 2026: such royalties are "other payments" at 15% (fact royalties_wht_rate, R28 2026-12-07).
    # The signature is the ASSERTION of 5% for those payers; a sentence that says the carve-out was DELETED, or that they pay 15%, does not match.
    "ROYALTY_SPORTS_ENTITY_5_PERCENT": re.compile(r"(?:klabu\s+ya\s+michezo|sports\s+entit|shirikisho\s+la\s+mpira|football\s+federation)[^.!?]{0,90}(?:asilimia\s+5\b|\b5%|five\s+percent)", re.I),
    # WCF applies to every employer from the first employee; there is no sector-dependent threshold (fact wcf_threshold_no_minimum).
    "WCF_THRESHOLD_DEPENDS_ON_SECTOR": re.compile(r"WCF[^.]{0,120}kizingiti\s+kinategemea\s+sekta", re.I),
}


def claims_in(text):
    """Claim ids whose signature occurs in `text`."""
    return [k for k, rx in CLAIMS.items() if rx.search(text)]
