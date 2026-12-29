# -*- coding: utf-8 -*-
"""THE EDITION CONTRACT MUST BLOCK WHAT IT EXISTS TO BLOCK -- and pass a clean tree.

WHY THIS EXISTS. `fine_limit` asserted TZS 100,000 for months because it was read from
data/source_documents/nssf/nssf_act_cap50.pdf, which is REVISED EDITION 2015. R.E.2023 s.76(1)
reads ten million. Nothing in the filename, the fact's `source` field, or any check said which
edition those bytes were.

And the dangerous half is not that the check was absent -- it is that performing it against the
wrong edition RETURNS A CONFIDENT CONFIRMATION. Cap.50's offences clause is s.72 in R.E.2015
and s.76 in R.E.2023, and R.E.2015's own s.76 is a different provision ("Protection of
contributions"). So a reader who looks up "s.76(1)" in the cached PDF reads a real section of a
real Act and comes away satisfied. A citation checked against a cached PDF can CERTIFY AN ERROR.

R26 both directions, because positive-only certifies a control that blocks everything and
negative-only is what the secret scan had: a correct assertion must pass, a wrong edition must
raise, an unknown file must raise, and a file swapped under its own name must raise.
"""
import importlib.util
import json
import os
import shutil
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location(
    "check_source_editions", os.path.join(REPO, "scripts", "check_source_editions.py"))
cse = importlib.util.module_from_spec(_spec)
sys.modules["check_source_editions"] = cse
_spec.loader.exec_module(cse)

NSSF = "nssf/nssf_act_cap50.pdf"

# ⛔ THE CACHED DOCUMENTS ARE GITIGNORED (`data/**/*`); ONLY THE MANIFEST IS COMMITTED.
#
# Found 2026-10-06, the same day this file was written and reported as shipped: MANIFEST.json
# was swallowed by that same rule, so the edition contract existed on one laptop only. This
# test suite was committed and PASSED here while it would have failed in any fresh clone with
# "no MANIFEST.json" -- the suite's green was a property of this machine. Closed by un-ignoring
# the manifest (two lines: git does not descend into an excluded DIRECTORY, so un-ignoring only
# the file has no effect).
#
# The documents themselves stay ignored on purpose -- large and re-fetchable. So in a fresh
# clone the manifest is present and the bytes are not, and the byte-level limbs below CANNOT
# run. They are SKIPPED WITH A REASON rather than silently passing, per R26's rule that a
# census which quietly omits what it cannot exercise reports a cleaner result than it earned.
CORPUS_PRESENT = os.path.isdir(cse.ROOT) and os.path.exists(os.path.join(cse.ROOT, NSSF))
needs_corpus = pytest.mark.skipif(
    not CORPUS_PRESENT,
    reason="cached source documents are gitignored and absent in this checkout; the manifest "
           "is committed but its bytes are not, so byte-level verification cannot run here")


# --- limbs that work EVERYWHERE, manifest-only --------------------------------------------

def test_the_manifest_is_committed_and_readable():
    """The defect this caught: the manifest was ignored, so nothing below it could ever run in
    a clone. If this fails, the un-ignore in .gitignore was reverted."""
    man = cse.load_manifest()
    assert man["files"], "the manifest has no file entries"
    assert man["counts"]["files"] == len(man["files"])


# --- the CLEAN case ------------------------------------------------------------------------

@needs_corpus
def test_the_live_manifest_verifies():
    """A control that cannot pass a clean tree is not a control, it is an outage."""
    assert cse.check() == 0


@needs_corpus
def test_a_correct_edition_assertion_PASSES():
    entry = cse.assert_edition(NSSF, "R.E. 2015")
    assert entry["superseded"] is True
    assert "2015" in entry["edition"]


# --- and each limb, planted ---------------------------------------------------------------

@needs_corpus
def test_asserting_the_WRONG_edition_RAISES():
    """The founding case. Asking this file for R.E.2023 must fail loudly, because reading
    R.E.2015 while believing it is R.E.2023 is exactly how the 100x error was produced AND
    confirmed."""
    with pytest.raises(AssertionError) as e:
        cse.assert_edition(NSSF, "R.E. 2023")
    msg = str(e.value)
    assert "R.E. 2015" in msg
    assert "fine_limit" in msg or "100x" in msg, (
        "the failure message must say WHY this matters -- a bare mismatch invites the reader "
        "to loosen the assertion rather than go find the right edition")


@needs_corpus
def test_an_UNKNOWN_file_RAISES_rather_than_being_skipped():
    """An undeclared cached source has no known edition, and 'no known edition' is precisely
    the state fine_limit was verified against. Skipping it would reproduce that state while
    reporting success."""
    with pytest.raises(AssertionError) as e:
        cse.assert_edition("nssf/not_a_real_cached_file.pdf", "R.E. 2023")
    assert "not in the source manifest" in str(e.value)


@needs_corpus
def test_a_file_SWAPPED_UNDER_ITS_NAME_RAISES(tmp_path):
    """The edition is a claim about BYTES, not about a path. If the file changes, the declared
    edition stops being a statement about what is there -- and a stale declaration is worse
    than none, because it is trusted.

    Planted by overwriting the real file and restoring it afterwards, so this exercises the
    actual hash comparison rather than a mock of it.
    """
    full = os.path.join(cse.ROOT, NSSF)
    backup = tmp_path / "backup.pdf"
    shutil.copy2(full, backup)
    try:
        with open(full, "ab") as fh:
            fh.write(b"\n%planted-byte-for-the-swap-test\n")
        with pytest.raises(AssertionError) as e:
            cse.assert_edition(NSSF, "R.E. 2015")
        assert "FILE CHANGED UNDER ITS NAME" in str(e.value)
    finally:
        shutil.copy2(backup, full)
    # and the restore must leave the tree clean, or this test has broken the repo
    cse.assert_edition(NSSF, "R.E. 2015")


# --- the declarations themselves -----------------------------------------------------------

@needs_corpus
def test_the_superseded_act_names_its_replacement_and_the_renumbering():
    """A 'superseded' flag with no pointer sends the reader looking. The replacement's routes
    and the renumbering offsets are the two things they will need."""
    entry = cse.assert_edition(NSSF, "R.E. 2015")
    assert "R.E. 2023" in entry["superseded_by"]
    assert "oagmis" in entry["superseded_by"] or "nssf.go.tz" in entry["superseded_by"]
    dnv = entry["do_not_verify_against"]
    assert "s.76" in dnv and "s.72" in dnv, (
        "the s.72/s.76 shift is the specific trap this file carries; naming it is the point")


def test_the_empty_cached_source_is_DECLARED_not_silently_present():
    """nssf_ulipaji_mchango.txt is 0 bytes. Anything 'verified against' it was verified against
    nothing, and that verification would have looked exactly like a successful one -- R26's
    inert control, in the source layer. It must be declared, not merely tolerated."""
    man = cse.load_manifest()["files"]
    e = man["nssf/nssf_ulipaji_mchango.txt"]
    assert e["bytes"] == 0
    assert "0 BYTES" in e["edition"]


def test_NOTHING_is_verified_against_the_zero_byte_source():
    """⭐ THE CENSUS CAME BACK EMPTY, AND THAT IS THE FINDING -- recorded as an assertion so it
    stays true rather than as a grep that was run once.

    `nssf/nssf_ulipaji_mchango.txt` is 0 bytes, and the fear was obvious: anything "verified
    against" it was verified against nothing, and that verification would have looked exactly
    like a successful one. So the question was which facts rested on it.

    THE ANSWER IS NONE, and the pipeline is why. `data/raw/processed_files.json` records
    `"zero_facts": true` for this path and the extraction record carries `"content": ""` with
    md5 d41d8cd98f00b204e9800998ecf8427e -- the md5 of the empty string. The extractor saw an
    empty file, derived nothing, and said so. Zero locked facts cite it; zero corpus or gold
    rows cite it.

    Worth stating plainly rather than manufacturing a worklist: the control that mattered here
    WORKED, and the honest report is a clean one. What remains is not a verification defect but
    a COVERAGE gap -- that page's content was never captured -- and it is now moot, because
    s.14(1) is grounded directly in Cap.50 R.E.2023 and two other captures of the equivalent
    portal page exist.

    The one residual blemish: the extraction record cites `source_url: "nssf.or.tz"`, the
    DNS-failing domain the corpus-wide rewrite exists for. Noted, not load-bearing, since no
    fact descends from it.
    """
    facts = json.load(open(os.path.join(REPO, "scripts", "locked_facts.json"),
                           encoding="utf-8"))
    citing = [k for k, v in facts.items()
              if isinstance(v, dict) and "ulipaji_mchango" in json.dumps(v, ensure_ascii=False)]
    assert not citing, (
        f"{citing} now cite the ZERO-BYTE source data/source_documents/nssf/"
        f"nssf_ulipaji_mchango.txt. A fact resting on an empty file is unverified no matter "
        f"what its status field says -- re-check the claim against Cap.50 R.E.2023 and cite "
        f"that, or mark the fact unverified. Do NOT point it at the empty file.")

    # And no training pair or gold row may cite it either.
    import glob
    offenders = []
    for pat in ("datasets/tier1a/**/*.jsonl", "eval/**/*.jsonl"):
        for p in glob.glob(os.path.join(REPO, pat), recursive=True):
            body = open(p, encoding="utf-8", errors="replace").read()
            if "ulipaji_mchango" in body or "ulipaji-mchango" in body:
                offenders.append(os.path.relpath(p, REPO))
    assert not offenders, (
        f"{offenders} cite the zero-byte source. Same reasoning as above.")


def test_the_duplicate_brela_capture_is_declared_as_one_capture_not_two():
    """`brela_ada_kampuni_v2.html` is BYTE-IDENTICAL to `brela_ada_kampuni.html`. The '_v2'
    suffix asserts a second observation that does not exist, and the BRELA fee dispute turns on
    whether the page was read twice. Reading the filename instead of the bytes is R34."""
    man = cse.load_manifest()["files"]
    a = man["brela/brela_ada_kampuni.html"]
    b = man["brela/brela_ada_kampuni_v2.html"]
    assert a["sha256"] == b["sha256"]
    assert "BYTE-IDENTICAL" in b["edition"]


@needs_corpus
def test_no_fact_rests_ONLY_on_a_superseded_cached_source():
    """⛔ THE WIRING THAT MAKES THE MANIFEST DO SOMETHING. A manifest nothing consults is a
    document, not a control (R26: the index contract fired on all three limbs and production
    never imported it).

    14 locked facts still name data/source_documents/nssf/nssf_act_cap50.pdf -- the R.E.2015
    copy -- in their legacy `source` field. That field is kept deliberately (R27: a correction
    amends the fields the defect requires and leaves provenance alone), and on its own it is
    harmless history. What is NOT harmless is a fact whose ONLY basis is that file, because
    that is precisely the state `fine_limit` was in: a real citation to a real document, read
    confidently, 100x wrong, with the error undetectable from the fact object.

    So the invariant is not "never mention the superseded file" -- it is "never rest on it
    alone". A fact naming it must also carry a current primary_source or verified_by naming
    R.E.2023. A NEW NSSF fact sourced only to the cached PDF fails here.
    """
    facts = json.load(open(os.path.join(REPO, "scripts", "locked_facts.json"),
                           encoding="utf-8"))
    man = cse.load_manifest()["files"]
    superseded_paths = [p for p, e in man.items() if e["superseded"]]
    assert superseded_paths, "no source is flagged superseded -- this test would be vacuous"
    basenames = [p.split("/")[-1] for p in superseded_paths]

    naming, resting_only = [], []
    for key, v in facts.items():
        if not isinstance(v, dict):
            continue
        blob = json.dumps(v, ensure_ascii=False)
        if not any(b in blob for b in basenames):
            continue
        naming.append(key)
        current = f"{v.get('primary_source') or ''} {v.get('verified_by') or ''}"
        if "R.E.2023" not in current and "R.E. 2023" not in current:
            resting_only.append(key)

    assert naming, (
        "no fact names the superseded cached source any more. If the legacy `source` fields "
        "were cleaned up, delete this test rather than leaving it to pass vacuously.")
    assert not resting_only, (
        f"{len(resting_only)} fact(s) rest on the SUPERSEDED R.E.2015 cached PDF with no "
        f"current R.E.2023 citation: {resting_only}. That is the exact state fine_limit was in "
        f"-- and reading a renumbered edition returns a confident WRONG confirmation, not an "
        f"error. Re-read the provision in Cap.50 R.E.2023 (see the manifest's superseded_by "
        f"routes) and cite it, rather than removing the `source` field.")


def test_undeclared_sources_are_COUNTED_so_the_gap_cannot_go_quiet():
    """52 of 61 cached sources have no edition marker in them at all. That is the honest number
    and it must stay visible: a manifest that reported only the 9 declared files would read as
    complete coverage. This asserts the count is tracked, and SHRINKS-ONLY -- declaring more is
    progress, silently dropping one from the census is not.
    """
    man = cse.load_manifest()
    undeclared = man["counts"]["undeclared"]
    # 62 -> 78 on 2026-11-16 (73 + Finance Act 2026 for the mixed-supply fact, + 4 for the OCR-read VAT Regulations 2015/2018 and their OCR texts): eleven sources cached WITH their editions for the four-unanswered-questions follow-up (Cap.263 R.E.2023, GN 185/2016,
    # GN 668/2021, GN 47/2017, VAT Act and Income Tax Act R.E.2023, three VAT amending Regulations, two TRA captures). Declared, so `undeclared` did not grow.
    # 78 -> 85 on 2026-11-17: seven sources cached WITH their editions for the licence-validity / dividend / company-return / GN 605A follow-up (Finance Acts 2024 and 2025, Business Licensing Act Cap.101 R.E.2023 and the
    # superseded Cap.208 2002 print, BRELA's 2021 amendments matrix and Newsletter No.10, the GN 605A Order). All declared, so `undeclared` did not grow.
    # 85 -> 87 on 2026-11-17 (batch 2): the OFFICIAL kazi.go.tz copy of GN 605A (it carries the signature block the TanzLII reproduction omits) and the Labour Institutions Act Cap.300 (30 Nov 2019 consolidation). Both declared.
    # 87 -> 88 on 2026-11-17: the Companies Act Cap.212 R.E.2023 (the annual-return deadline, PROGRESS 4aw/4ay), cached WITH its edition read from the page header. Declared, so `undeclared` did not grow.
    # 88 -> 90 on 2026-11-22: the VETA Act Cap.82 R.E.2023 (tra/) and the NSSF Act Cap.50 R.E.2023 (nssf/), each cached WITH its edition read from the page header (SDL scope and NSSF age-60 facts). Declared, so `undeclared` did not grow.
    # 90 -> 92 on 2026-11-24: the two cached TRA SDL captures (tra_sdl_page_{en,sw}_2026_11_23.html), declared, so the UNDECLARED count did not move
    # 92 -> 93 on 2026-11-24b: the DATED wcf.go.tz contribution-page capture (wcf_contribution_2026_11_24.html), declared, so the UNDECLARED count did not move
    # 97 -> 98 on 2026-12-05: the DATED live BRELA fee-page capture (brela_ada_kampuni_20261205T193934Z.html), declared, so the UNDECLARED count did not move
    # 98 -> 99 on 2026-12-06: Finance Act 2017 (labour/finance_act_2017_trab.pdf), cached WITH its edition read from the cover page (OSH Act s.17 amendment), declared, so `undeclared` did not grow
    # 99 -> 100 on 2026-12-06: the DATED live BRELA business-name fee capture (brela_ada_majina_20261206.html), declared, so `undeclared` did not grow
    # 100 -> 101 on 2026-12-07: the Tax Revenue Appeals Act Cap.408 R.E.2023 (tra/), cached WITH its edition read from the page header (the TRAB statement, s.17(2)), declared, so `undeclared` did not grow
    # 102 -> 105 on 2026-12-07: TAA Cap.438 R.E.2023, GN 352J of 2025 and GN 101 of 2016 (the EFD sources, edition read from each), declared
    # 101 -> 102 on 2026-12-07: the ELRA Cap.366, TanzLII version of 14 March 2025 (elra/), cached WITH its edition read from the page, declared
    # 105 -> 107 on 2026-12-07: the two DATED TRA EFD page captures (tra_page_efd-vfd-suppliers_*, tra_page_know-about-e-fiscal-devices-efd_*), declared, so `undeclared` did not grow
    # 107 -> 110 on 2026-12-07: three DATED BRELA service-page captures (brela_services_*_20261207T182818Z.html), declared, so `undeclared` did not grow
    # 110 -> 113 on 2026-12-08 (download list rows 3/12 and the mof.go.tz Cap.290 copy): the two dated BRELA fee captures (trade-and-service-marks-fees, patent-fees) and the Local Government Finance Act Cap.290 R.E.2019. All three declared, so `undeclared` did not grow.
    # 113 -> 114 on 2026-12-09: the TCRA National Numbering and Signaling Point Codes Plan v1.16 (June 2026), cached WITH its edition read from its cover (the emergency short codes of the safety replies). Declared, so `undeclared` did not grow.
    # 114 -> 116 on 2026-12-09: the C-Sema 2024 annual report (the 116 helpline operator's own 24/7 statement) and the findahelpline.com capture that corroborates it, both cached WITH their editions. Declared, so `undeclared` did not grow.
    # 116 -> 117 on 2026-12-12: the Local Government Finances Act Cap.290 R.E.2023 (tra.go.tz copy) for the business-licence / service-levy R28 read, cached WITH its edition read from the page header. Declared, so `undeclared` did not grow.
    # 117 -> 125 on 2026-12-15 (v19 batch 1): eight DATED live captures (tra paying-taxes, interest-penalties, withholding-tax, starting-business; nssf payment-of-contributions; wcf contribution; brela bos-home, ors-home), all declared; the stale nssf_mobile_taarifa.html was also declared (superseded), so `undeclared` fell by one
    # 125 -> 127 on 2026-12-15 (v19 batch 2b): two captures declared (bot MPC 244 statement; TRA Act Cap.399 R.E.2019 from mof.go.tz)
    # 127 -> 133 on 2026-12-16 (v19 batch 4): six dated NSSF benefit-page captures declared
    # 133 -> 135 on 2026-12-16 (v19 batch 6): two dated BRELA page captures declared (business names; the industrial-licence page)
    # 135 -> 136 on 2026-12-28 (v21 T1): the DATED live NSSF employer-registration page capture (nssf_page_employers_20261228T1515Z.html, HTTP 200), declared, so `undeclared` did not grow
    # 136 -> 139 on 2026-12-29 (founder): the OHS Act Cap.297 (TanzLII, 31 Dec 2023) and two instruments under the Business Names Act (GN 434 of 2021, GN 127 of 2014), all declared, so `undeclared` did not grow
    # 139 -> 140 on 2026-12-29: the Business Names Act Cap.213 R.E.2023 (brela.go.tz), declared, so `undeclared` did not grow
    assert man["counts"]["files"] == 140, (
        f"the source tree changed size ({man['counts']['files']} files) -- rebuild the manifest "
        f"and re-derive this number rather than editing it")
    assert undeclared <= 52, (
        f"{undeclared} undeclared sources, up from 52. A new cached source must arrive WITH its "
        f"edition read from the document, not be added and declared later.")


def test_a_rebuild_keeps_the_recorded_capture_time_of_unchanged_bytes():
    old = {"sha256": "a", "captured_local_mtime_utc": "2026-07-01T07:43:31Z"}
    assert cse.kept_capture(old, "a", "2026-12-28T17:14:00Z") == "2026-07-01T07:43:31Z"
    assert cse.kept_capture(old, "b", "2026-12-28T17:14:00Z") == cse.kept_capture(None, "a", "2026-12-28T17:14:00Z") == "2026-12-28T17:14:00Z"


def test_the_ohs_act_carries_its_edition_risk_and_the_two_business_names_files_say_they_are_not_the_act():
    f = cse.load_manifest()["files"]
    assert "outstanding amendments" in f["osha/ohs_act_cap297_20231231_tanzlii.pdf"]["edition_risk"] and "tanzlii.org" in f["osha/ohs_act_cap297_20231231_tanzlii.pdf"]["source_url"]
    assert all(f["brela/" + n]["note"].startswith("NOT the Act") for n in ("gn434_2021_business_names_deputy_registrars_notice.pdf", "gn127_2014_business_names_registration_rules_tanzlii.pdf"))
