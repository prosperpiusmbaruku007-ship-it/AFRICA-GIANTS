#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EVERY CACHED SOURCE CARRIES ITS EDITION, AND ANY CHECK AGAINST ONE ASSERTS THE EDITION FIRST.

Usage:
    python scripts/check_source_editions.py            # verify the manifest (exit 1 on drift)
    python scripts/check_source_editions.py --build     # regenerate the manifest from content
    assert_edition("data/source_documents/nssf/nssf_act_cap50.pdf", "R.E. 2015")   # from code

WHY, and it is not hypothetical. `fine_limit` said TZS 100,000 because it was read from
data/source_documents/nssf/nssf_act_cap50.pdf -- which is REVISED EDITION 2015, where s.72(1)
genuinely says "one hundred thousand shillings". R.E.2023 s.76(1) says ten million. The fact
was not unchecked; it was CHECKED AGAINST THE WRONG EDITION, and nothing in the filename, the
`source` field or the fact's own metadata said which edition the file was.

⛔ THE TWO FORMS OF THE RENUMBERING TRAP, both present in Cap.50, and the reason an edition
assertion has to come FIRST rather than alongside:

    POINTS AT NOTHING ....... s.5A does not exist in R.E.2023. Four facts cited the First
                              Schedule as made under "ss.5A(c), 12(1)"; R.E.2023's own rubric
                              reads "sections 5(2)(c) and 12(1) and (5)". A reader checking
                              s.5A finds no such section. FAILS LOUDLY.
    POINTS AT THE WRONG THING  The offences clause is s.72 in R.E.2015 and s.76 in R.E.2023.
                              In R.E.2015, s.76 is "Protection of contributions" -- a
                              different provision. A reader checking "s.76(1)" against the
                              cached R.E.2015 PDF reads the wrong section and comes away
                              CONFIDENTLY CONFIRMED.

The second is the form that was actually operating, and it means **checking a citation against
a cached PDF can certify an error**. A verification pass that does not first establish which
edition it is holding is not a verification pass; it is a coin flip whose result is reported as
evidence.

WHAT AN "EDITION" IS, PER KIND -- because most of these files are not statutes:
    statute   the Revised Edition printed on its cover ("REVISED EDITION OF 2015")
    gazette   the GN number and publication date printed on it
    portal    the CAPTURE DATE -- a regulator's page has no edition, so the only honest answer
              is when we fetched it. Where the page embeds dated news items, those bound the
              capture from below and are recorded as evidence rather than asserted.
    advisory  the tax year on its cover ("2025/2026")

R26 both directions: tests/test_source_editions.py plants a swapped file (must block) and a
clean tree (must pass).
"""
import argparse
import hashlib
import html
import io
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(REPO, "data", "source_documents")
MANIFEST = os.path.join(ROOT, "MANIFEST.json")

# ── EDITION FACTS, each READ FROM THE DOCUMENT and quoted, never inferred from a filename ──
# A file absent from here is reported as UNDECLARED rather than skipped: an undeclared cached
# source is exactly the state fine_limit was verified against.
DECLARED = {
    "nssf/nssf_act_cap50.pdf": {
        "kind": "statute",
        "edition": "R.E. 2015",
        "edition_evidence": "cover: 'CHAPTER 50 THE NATIONAL SOCIAL SECURITY FUND ACT, "
                            "[PRINCIPAL LEGISLATION] REVISED EDITION OF 2015 ... incorporates "
                            "all amendments made up to and including 31st December, 2015'",
        "superseded": True,
        "superseded_by": "Cap.50 R.E. 2023 (OAG 2025 compilation), sha256 2a820e67ed109cd36059, "
                         "773,203 bytes, 50pp, at "
                         "https://www.nssf.go.tz/uploads/publications/"
                         "en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf and "
                         "https://oagmis.oag.go.tz/portal/acts/revised/155/download "
                         "(byte-identical)",
        "do_not_verify_against": "THIS FILE PRODUCED THE fine_limit 100x ERROR. s.72(1) here is "
                                 "s.76(1) in R.E.2023, and this edition's s.76 is a DIFFERENT "
                                 "provision ('Protection of contributions'). Renumbering "
                                 "offsets confirmed from R.E.2023's own bracketed notes: "
                                 "s.23<-[21] s.25<-[23] s.29<-[27] s.46<-[44] s.47<-[45] "
                                 "s.50<-[48] s.51<-[49] s.76<-[72]; s.11/s.12/s.14 unmoved.",
    },
    "immigration/gn487a_official_gazette.pdf": {
        "kind": "gazette",
        "edition": "GN No. 487A, published 28/7/2025",
        "edition_evidence": "page 1: 'GOVERNMENT NOTICE No. 487A published on 28/7/2025 THE "
                            "BUSINESS LICENSING ACT, (CAP. 101)'",
        "superseded": False,
    },
    "brela/brela_ada_kampuni.html": {
        "kind": "portal",
        "edition": "capture of brela.go.tz/pages/tozo-za-kampuni, not earlier than 10 Jun 2026",
        "edition_evidence": "embedded news items dated '10 Jun 2026' and '02 Jun 2026' bound "
                            "the capture from below. A regulator's page has no edition, so the "
                            "capture date is the only honest answer and is recorded as a BOUND, "
                            "not as a date we know.",
        "superseded": True,
        "superseded_by": "data/source_documents/brela/brela_ada_kampuni_20261006T140442Z.html "
                         "-- a live re-fetch on 2026-10-06 which is NOT byte-identical and on "
                         "which several fees DIFFER. This capture is the OLDER evidence and "
                         "R29 gives the newer reading.",
        "note": "⭐ THIS CAPTURE BEARS ON THREE DISPUTES OPEN IN CLAUDE.md Section 11, and is "
                "quoted here so the next reader does not have to re-derive it:\n"
                "  item 14 ('Ada zinazolipwa na kampuni ambapo KIFUNGU XII cha Sheria "
                "kinahusika'), fourth bullet: 'Ada ya kuchelewa kufungua jalada/usajili wa "
                "waraka wowote inalipwa kwa Msajili (kwa mwezi au sehemu ya siku za mwezi) ni "
                "Dola za Kimarekani 25 /=' -- USD 25, under PART XII. The string '70,000' "
                "appears NOWHERE in this capture.\n"
                "  item 2: 'Usajili wa kampuni ambayo haina mtaji wa hisa ... Tsh. 300,000 /=' "
                "-- and '500,000' appears NOWHERE in this capture.\n"
                "  item 10: 'Gharama za kujaza taarifa ya mwaka Tsh. 22,000 /=' and item 9: "
                "late filing 'TSHS 2,500 /=' per month -- both already locked, re-confirmed.\n"
                "⚠️ THIS DOES NOT DISPROVE THE 2026-10-04 READING of TZS 70,000. It establishes "
                "that NO CACHED ARTIFACT SUPPORTS IT and that the one capture we hold says USD "
                "25. A live page can change; an unsaved live reading cannot be checked by "
                "anyone, which is the whole argument for capturing before citing.\n"
                "🔴 RESOLVED 2026-10-06 BY RE-FETCHING: the page DID change. See the "
                "timestamped capture below. Every figure quoted above is accurate FOR THIS "
                "CAPTURE and superseded as a statement about the current page.",
    },
    "brela/brela_ada_kampuni_20261006T140442Z.html": {
        "kind": "portal",
        "edition": "live capture of brela.go.tz/pages/tozo-za-kampuni at 2026-10-06T14:04:42Z",
        "edition_evidence": "fetched with curl, HTTP 200, 57,804 bytes, sha256 "
                            "8d5543ac68eb4d3dc72fd1762dc7cc9c037870df65ac33f3654eb3c11c73b52c. "
                            "The capture timestamp is IN THE FILENAME, so the edition cannot be "
                            "separated from the file. Embedded news item '28 Sep 2026' is "
                            "consistent with it.",
        "superseded": False,
        "note": "⭐ THIS CAPTURE RESOLVES THE BRELA FEE DISPUTES, AND IT RESOLVES THEM AGAINST "
                "THE CACHED JUNE EVIDENCE.\n"
                "The dispute was never two contradictory readings of one page -- IT WAS A REAL "
                "AMENDMENT BETWEEN TWO DATES. The June capture (mtime 2026-06-30 04:42, "
                "re-fetched 16:44 the same day to byte-identical bytes) and this one differ, so "
                "'disputed' was the wrong frame: both readings were correct, at different "
                "times. That dissolves the conflict; what remains is a provenance question, "
                "not a contradiction.\n\n"
                "THE WHOLE PART XII SCHEDULE IS NOW DENOMINATED IN TZS, not USD -- which is why "
                "this is a substantive amendment and not a rounding, exactly as CLAUDE.md "
                "Section 11 anticipated. Item 15, 'Ada chini ya Masharti ya SEHEMU YA XII ya "
                "Sheria (Makampuni ya Nje)':\n"
                "  (i)   certified copy of the constitution ............ TZS 2,000,000  (was USD 750)\n"
                "  (ii)  any Part XII document except the balance sheet . TZS 600,000  (was USD 220)\n"
                "  (iii) balance sheet .............................. TZS 600,000  (was USD 220)\n"
                "  (iv)  failure/delay to file, per month or part month . TZS 70,000   (was USD 25)\n"
                "⭐ So '15(iv)' is EXACTLY the right citation, and the June capture's 'item 14' "
                "was the OLD numbering -- the item numbers moved with the redenomination.\n\n"
                "  item 2  company without share capital .............. TZS 500,000  (was 300,000)\n\n"
                "UNCHANGED, and worth recording as unchanged so the next reader need not "
                "re-derive it:\n"
                "  item 1(a) incorporation, share capital up to 1,000,000 .. TZS 95,000\n"
                "  item 7    annual return ............................. TZS 22,000\n"
                "  item 6    late filing, per month or part month ....... TZS 2,500\n"
                "  item 3    company NAME fee .......................... TZS 50,000 (label is "
                "now 'utunzaji' = maintenance, where June read 'kulinda' = reservation; same "
                "figure, different word -- flagged because the locked fact says 'reservation')\n\n"
                "⚠️ WHAT THIS STILL DOES NOT SETTLE. This is a REGULATOR SUMMARY PAGE, not the "
                "instrument. Companies Act Cap.212 s.458 and s.489(3) delegate every fee amount "
                "to the Minister's regulations, so no fee is settleable from the Act and the "
                "Companies (Fees) Regulations remain unlocated. The page-level evidence is now "
                "consistent, dated, saved and hashed; the amending instrument is still the open "
                "question.",
    },
    "brela/brela_ada_kampuni_v2.html": {
        "kind": "portal",
        "edition": "BYTE-IDENTICAL to brela_ada_kampuni.html -- NOT a second capture",
        "edition_evidence": "sha256 equal to brela/brela_ada_kampuni.html.",
        "superseded": False,
        "note": "⛔ THE '_v2' SUFFIX ASSERTS A SECOND OBSERVATION THAT DOES NOT EXIST. Two "
                "files, one capture. Anything that reads these as two readings of the page at "
                "two times is reading a filename, not a document (R34). Kept rather than "
                "deleted so the duplication is recorded instead of quietly resolved.",
    },
    "nssf/nssf_ulipaji_mchango.txt": {
        "kind": "portal",
        "edition": "NONE -- THE FILE IS 0 BYTES",
        "edition_evidence": "size 0. There is no content and therefore no edition.",
        "superseded": False,
        "note": "⛔ AN EMPTY CACHED SOURCE IS THE R26 INERT-CONTROL SHAPE IN THE SOURCE LAYER. "
                "Anything recorded as 'verified against' this path was verified against "
                "nothing, and the verification would have looked exactly like a successful one. "
                "Kept and declared rather than deleted so the gap is visible; re-fetch or "
                "remove deliberately.",
    },
    "nssf/nssf_go_contributions.html": {
        "kind": "portal",
        "edition": "capture of nssf.go.tz/pages/payment-of-contributions; the page itself "
                   "cites 'R.E. 2018'",
        "edition_evidence": "the string 'R.E. 2018' appears in the page body.",
        "superseded": False,
        "note": "The Fund's own portal cites R.E.2018 on this page and R.E 2023 on "
                "nssf_go_registration.html -- TWO EDITIONS OF ITS OWN ACT across two pages of "
                "one site. Neither is the statute; use Cap.50 R.E.2023 for any section number.",
    },
    "nssf/nssf_go_registration.html": {
        "kind": "portal",
        "edition": "capture of nssf.go.tz registration overview; the page itself cites "
                   "'R.E 2023'",
        "edition_evidence": "the string 'R.E 2023' appears in the page body.",
        "superseded": False,
    },
    "tra/tra_taxes_duties_2025_2026.pdf": {
        "kind": "advisory",
        "edition": "TRA 'Taxes and Duties at a Glance' July 2025 (FY 2025/2026)",
        "edition_evidence": "cover: 'TAXES FOR OUR DEVELOPMENT JULY, 2025'",
        "superseded": False,
        "note": "A regulator SUMMARY, not the statute. CLAUDE.md Section 4 records that this "
                "family's Class A transport row could not be verified against primary text.",
    },
    "tra/habib_advisory_tax_guide_2025_26.pdf": {
        "kind": "advisory",
        "edition": "Hanif Habib & Co. tax guide 2025/2026",
        "edition_evidence": "cover text names the firm and the 2025/2026 year.",
        "superseded": False,
    },
    # ---- 2026-11-16 four-unanswered-questions follow-up: every file below was READ for a fact and its edition is quoted from it ----
    'wcf/wca_cap263_re2023_osg.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header of every page after the first: 'THE WORKERS COMPENSATION ACT [CAP . 263 R.E. 2023]'; first page 'CHAPTER 263 THE WORKERS COMPENSATION ACT [PRINCIPAL LEGISLATION]', footer '(c)2025 Government of Tanzania. All rights reserved ... OAG'. Fetched 2026-11-16 from https://elibrary.osg.go.tz/server/api/core/bitstreams/d71ef688-13fb-466d-ac95-ccb03e455514/content (host ownership verified from osg.go.tz, which links to http://elibrary.osg.go.tz/). s.34(1) reads 'within seven  days after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred'.",
    },
    'wcf/gn185_2016_workers_compensation_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 185, published 27/5/2016',
        'edition_evidence': "page 1: 'Supplement No. 21 27th May, 2016 ... GOVERNMENT NOTICE NO. 185 published on 27/5/2016 THE WORKERS' COMPENSATION REGULATIONS, 2016'. Fetched 2026-11-16 from the Parliament of Tanzania copy (www.parliament.go.tz/uploads/documents/sw-1738841389-1476206253-GN 185-...pdf). Reg.15 'Notification of accident by employee or employer'.",
    },
    'wcf/gn668_2021_wc_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 668, published 10/9/2021',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE No. 668 Published On. 10/9/2021 ... THE WORKERS COMPENSATION (AMENDMENT) REGULATIONS, 2021'. Amends regulations 13, 26(1), 36, 38, 41(1) ...; does NOT amend regulation 15. Fetched 2026-11-16 from wcf.go.tz.",
    },
    'labour/gn47_2017_elr_general_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 47, published 24/02/2017',
        'edition_evidence': "page 1: 'Supplement No. 8 24th February, 2017 ... GOVERNMENT NOTICE NO. 47 published on 24/02/2017 THE EMPLOYMENT AND LABOUR RELATIONS (GENERAL) REGULATIONS'. The only written-contract requirement in it is Reg.10(1) (a child's employment). Fetched 2026-11-16 from commons.laws.africa.",
    },
    'tra/vat_act_cap148_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header from the first section onward: 'THE VALUE ADDED TAX ACT [CAP. 148 R.E. 2023]'; first page 'CHAPTER 148 THE VALUE ADDED TAX ACT [PRINCIPAL LEGISLATION]'. Fetched from tra.go.tz/images/uploads/acts/The_Value_Added_Tax_Act.pdf. Amended after this edition by Finance Acts 2024 (s.105 -> s.29(4),(5)), 2025 (s.126 -> s.29(5),(6)) and 2026 (s.91 -> s.5(5),(7)); this file does NOT contain those amendments.",
        'superseded': False,
        'note': 'A consolidated Act is a snapshot: read the amending Finance Acts before encoding anything from it.',
    },
    'tra/income_tax_act_cap332_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header: 'THE INCOME TAX ACT [CAP. 332 R.E. 2023]'. Fetched from tra.go.tz/images/uploads/acts/The_Income_Tax_Act.pdf. Amended after this edition by the Finance Acts 2024-2026; this file does NOT contain those amendments. s.106(4) proviso (3:2 ratio) is [s. 83] in R.E.2019.",
        'note': 'A consolidated Act is a snapshot: read the amending Finance Acts before encoding any rate or schedule from it.',
    },
    'tra/gn714_2021_vat_general_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 714, published 8/10/2021',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE No. 714 Published On. 8/10/2021 ... THE VALUE ADDED TAX (GENERAL) (AMENDMENT) REGULATIONS, 2021'. Replaces regulation 36B (refund for goods bought in Zanzibar). No registration provision.",
    },
    'tra/gn448y_2023_vat_general_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 448Y, published 30/6/2023',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE NO. 448Y published on 30/6/2023 THE VALUE ADDED TAX ACT, (CAP.148) ... REGULATIONS'. No registration provision.",
    },
    'tra/gn352k_2025_vat_general_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 352K, published 30/6/2025',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE No. 352K published on 30/6/2025 THE VALUE ADDED TAX ACT, (CAP. 148) ... REGULATIONS'. No registration provision.",
    },
    'tra/tra_faq_57_2026_11_16.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/ajax/faq/57 on 2026-11-16',
        'edition_evidence': "fetched 2026-11-16 (this session; a regulator FAQ has no edition, so the capture date is the honest answer). States: 'Voluntary registration is also allowed for certain specific economic activities' and names none.",
    },
    'tra/tra_sdl_page_en_2026_11_23.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/page/skills-development-levy-sdl (EN) on 2026-11-23T21:46:12Z',
        'edition_evidence': "fetched 2026-11-23T21:46:12Z (curl, HTTP 200). States the return is submitted 'to TRA through IDRAS on or before the 7th day of the month following the payroll month' and (EN) payment 'to the respective Tax Region'; names NO payment form, control number or bank (no 'ITX' / '300.01'). The raw sha256 differs from the 2026-11-22 capture recorded in PROGRESS 4bj/4bk (f9bad8ad...): the page embeds a per-request csrf_token, so the 11-22 bytes are NOT reproducible; the substantive statements were re-compared and are unchanged. The 11-22 file was never cached.",
    },
    'tra/tra_sdl_page_sw_2026_11_23.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/sw/page/skills-development-levy-sdl (SW) on 2026-11-23T21:46:12Z',
        'edition_evidence': "fetched 2026-11-23T21:46:12Z (curl, HTTP 200). States 'ritani kila mwezi kupitia IDRAS kabla au ifikapo tarehe 7 ya mwezi unaofuata'; names no payment form. Raw sha256 differs from the 2026-11-22 record (bc3b3159...) because of the page's per-request csrf_token; substance unchanged.",
    },
    'tra/tra_vat_page_2026_11_16.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/page/value-added-tax-vat on 2026-11-16',
        'edition_evidence': "fetched 2026-11-16; embedded news items dated '06 November, 2026' bound the capture from below. States the registration rules (threshold, professionals / Government entities / intending traders) with no mention of voluntary registration.",
    },
    'elra/ELRA_Cap366_2025-03-14.pdf': {
        'kind': 'statute',
        'edition': 'TanzLII version of 14 March 2025 (includes the Labour Laws (Amendments) Act 2025, Act 4 of 2025)',
        'edition_evidence': "web print (74 pages) of https://tanzlii.org/en/akn/tz/act/2004/6/eng@2025-03-14, saved by the founder 2026-12-07 12:07; the page states 'This is the latest version of this Act. 14 March 2025' and '[This is the version of this document from 14 March 2025.]', and lists '[Amended by Labour Laws (Amendments) Act, 2025 (Act 4 of 2025) on 14 March 2025]'. Full Act: sections 1 to 105 present in the text layer. The Act is revised and consolidated as at 30 November 2019 by the AG's Office with later amendments applied by Laws.Africa for TanzLII, so section numbers are the TanzLII consolidation's (R44: never quote them in answer text).",
        'superseded': False,
    },
    'tra/tax_administration_act_cap438_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "running header on every text page: 'THE TAX ADMINISTRATION ACT [CAP . 438 R.E. 2023]'; cover 'CHAPTER 438 THE TAX ADMINISTRATION ACT [PRINCIPAL LEGISLATION]'; OAG watermark '2025 Government of Tanzania'. Fetched from tra.go.tz (images/uploads/acts/Tax_Administration_Act.pdf) with curl on 2026-12-07 (HTTP 200, 945,982 bytes, 88 pages). s.44 'Issuance of fiscal receipt' read from this file: (1) 'A person who supplies goods, renders services or receives payment in respect of goods supplied or services rendered shall issue fiscal receipt.' (2) the Commissioner General may publish a list of persons or class of persons excluded; (3) an excluded person issues a manual receipt. No turnover figure appears in the section.",
        'superseded': False,
    },
    'tra/gn352j_2025_tax_administration_general_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 352J published 30/6/2025',
        'edition_evidence': "first page: 'GOVERNMENT NOTICE No. 352J published on. 30/6/2025 THE TAX ADMINISTRATION ACT, (CAP. 438) REGULATIONS (Made under section 113) THE TAX ADMINISTRATION (GENERAL) (AMENDMENT) REGULATIONS, 2025'. Fetched from tra.go.tz with curl on 2026-12-07 (HTTP 200, 226,843 bytes). It replaces 'electronic fiscal device' with 'fiscal device' and amends regs 31-36 (supplier capital, device connection, failure reporting); it adds no turnover threshold.",
        'superseded': False,
    },
    'tra/gn101_2016_tax_administration_general_regulations.doc': {
        'kind': 'gazette',
        'edition': 'GN No. 101 of 2016 (original text, as at 2016; amended since, including by GN 352J of 2025)',
        'edition_evidence': "Word document (98 pages, saved 25 May 2016) of the Tax Administration (General) Regulations, 2016, fetched from tra.go.tz (images/uploads/regulations/TAX_ADMINISTRATION_(GENERAL)_REGULATION,_2016_2.doc) with curl on 2026-12-07 (HTTP 200, 1,929,216 bytes); the amending GN 352J of 2025 cites it as 'GN. No. 101 of 2016'. The EFD regulations (use, inspection, temporary manual receipt in reg. 42) contain no turnover threshold in the text read; this is the ORIGINAL text, so a later amendment other than GN 352J is not excluded.",
        'superseded': False,
    },
    'tra/the_tax_revenue_appeals_act_cap408_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header on the text pages: 'THE TAX REVENUE APPEALS ACT [CAP. 408 R.E. 2023]'; cover 'CHAPTER 408 THE TAX REVENUE APPEALS ACT [PRINCIPAL LEGISLATION]'; every page carries the OAG copyright watermark '2025 Government of Tanzania'. Fetched from tra.go.tz (images/uploads/acts/The_Tax_Revenue_Appeals_Act.pdf) with curl on 2026-12-07 (HTTP 200, 595,583 bytes). The text layer is partly garbled by the watermark; pypdf extraction reads s.17 cleanly: s.17(2)(a) 'a notice of appeal is served upon the Commissioner General within thirty days following the date on which a notice of final determination ... is served on the appellant' and (b) 'the appeal is lodged with the Board within forty-five days following the date on which [the same notice] is served on the appellant'; s.17(3) the 15-day 'notice of intention to appeal' is for an appeal from the Board to the Tribunal. Finance Act 2026 ss.84-85 amend ss.8 and 23 only.",
        'superseded': False,
    },
    'tra/finance_act_2026_no2.pdf': {
        'kind': 'gazette',
        'edition': 'Finance Act 2026 (No. 2), 30th June 2026',
        'edition_evidence': "page 1: 'No. 2 The Finance Act, 2026 ... THE UNITED REPUBLIC OF TANZANIA No. 2 30th June, 2026 ACT SUPPLEMENT To The Special Gazette of the United Republic of Tanzania No. 8 Vol. 107 Dated 30th June, 2026'; s.2 'This Act shall come into operation on the 1st day of July, 2026'. s.91(b) adds VAT Act s.5(7) (3:2 goods:services apportionment of the value subject to withholding); s.27(a)(iii) adds First Schedule para 2(4) of the Income Tax Act. Fetched from tra.go.tz.",
    },
    'tra/finance_act_2025_no11.pdf': {
        'kind': 'gazette',
        'edition': 'Finance Act 2025 (No. 11), 30th June 2025',
        'edition_evidence': "page 1: 'No. 11 The Finance Act, 2025 ... THE UNITED REPUBLIC OF TANZANIA No. 11 30th June, 2025 ACT SUPPLEMENT to the Special Gazette ... No.6 Vol.106 dated 30th June, 2025'; s.2 'This Act shall come into operation on the 1st day of July, 2025'. Part XIII amends the Income Tax Act: s.59 amends s.117(3)(b) (CPA threshold: individual turnover > 500 million, corporation gross income > 100 million); s.60(e) amends First Schedule para 4(c) only (NOT 4(b) dividends). Its s.14 'section 20' and s.109 'section 54' belong to other Acts. Fetched from tra.go.tz (THE_FINANCE_ACT,_2025.pdf) 2026-11-17 by search-located URL, not a guess.",
    },
    'tra/finance_act_2024_no6.pdf': {
        'kind': 'gazette',
        'edition': 'Finance Act 2024 (No. 6), 1st July 2024',
        'edition_evidence': "page 1: 'No. 6 The Finance Act, 2024 ... THE UNITED REPUBLIC OF TANZANIA'; s.2 'This Act shall come into operation on the 1st day of July, 2024'. Part X amends the Income Tax Act USING THE PRE-REVISION NUMBERING (its s.91 = R.E.2023 s.117, its s.82 = s.105, bracket notes in the R.E. confirm): s.44 adds a nine-month return limb for a person whose financial statement is audited by the Controller and Auditor General and renumbers old s.91(2) as (3), so R.E.2023 s.117(2) is FA2025's s.117(3); s.46(b) amends First Schedule para 4(b) by adding a royalty-to-sports-entity limb, leaving dividends untouched. No amendment to s.20 (year of income). Fetched from tra.go.tz (Finance_Act_2024_(1).pdf) 2026-11-17, located by search.",
    },
    'brela/business_licensing_act_cap101_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header on every page: 'THE BUSINESS LICENSING ACT [CAP. 101 R.E. 2023]'; cover 'CHAPTER 101 THE BUSINESS LICENSING ACT [PRINCIPAL LEGISLATION]'. CHAPTER NUMBER: the same Act (No. 25 of 1972) was Cap. 208 in the 2002 print and is Cap. 101 here; the number 208 now belongs to the Business Activities Registration Act (elibrary.osg.go.tz item 2700d1bd..., 'Chapter 208 R.E. 2023'). Cap. 101 is confirmed independently by Finance Act 2025 Part VI ('AMENDMENT OF THE BUSINESS LICENSING ACT, (CAP. 101)') and by GN 487A. s.7(1) 'A business licence granted under this Act shall be valid for a period of twelve months from the date of issuance', s.7(2) up to three consecutive years' fee; its history note for s.7 lists Acts 20 of 1978 s.30, 11 of 2000 s.4, 2 of 2014 s.6 (none later). Does NOT incorporate Finance Act 2025 Part VI (no 'non-citizen' in the text) -- which amends ss.3, 4 and adds 14A and does not touch s.7. Fetched from brela.go.tz 2026-11-17, located by search.",
        'superseded': False,
    },
    'brela/business_licensing_act_cap208_2002_tanzlii.pdf': {
        'kind': 'statute',
        'edition': 'Cap. 208 as at 31 July 2002',
        'edition_evidence': "cover: 'Tanzania Business Licensing Act Chapter 208 Legislation as at 31 July 2002. Note: There are outstanding amendments that have not yet been applied: Act 2 of 2014, Act 15 of 2015, Act 4 of 2018, Act 12 of 2023'. s.7 'Every business licence granted under this Act shall expire on the thirtieth day of June next following the date of issue.'",
        'superseded': True,
        'superseded_by': 'Cap. 101 R.E. 2023, brela/business_licensing_act_cap101_re2023.pdf (sha256 650aa1c7...). s.7 (Validity of licences) was amended by Act 2 of 2014 s.6 to twelve months from issuance; the section number did not move (s.7 in both).',
        'do_not_verify_against': 'THIS EDITION PRODUCED THE 30 JUNE ERROR in locked fact business_licence_expiry_30_june, which read CONFIRMED for three months. s.7 here says 30 June; s.7 of R.E.2023 says twelve months. The chapter number also changed (208 -> 101), so a search for Cap.208 now finds a different Act.',
    },
    'brela/companies_act_cap212_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "page header on every page: 'THE COMPANIES ACT [CAP. 212 R.E. 2023]'; cover 'CHAPTER 212 THE COMPANIES ACT [PRINCIPAL LEGISLATION]'. Read 2026-11-17 for the annual-return deadline: Part 'ANNUAL RETURN', s.131(1) 'A company shall deliver to the Registrar, successive annual returns each of which is made up to a date not later than the \"return date\", that is- (a) the anniversary of the company's incorporation; or (b) if the company's last return ... was made up to a different date, the anniversary of that date'; s.131(3) 'fails to deliver an annual return in accordance with this Chapter within twenty eight days of the return date, the company and every officer of the company who is in default shall be liable to a fine'. The file's own page furniture carries a 2025 OAG copyright watermark, so the text extraction is scrambled in layout mode: read in raw mode.",
        'superseded': False,
    },
    'tra/veta_act_cap82_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "running page header: 'THE VOCATIONAL EDUCATION AND TRAINING ACT [CAP . 82 R.E. 2023]'; cover 'CHAPTER 82 THE VOCATIONAL EDUCATION AND TRAINING ACT [PRINCIPAL LEGISLATION]'. Fetched 2026-11-22 from https://www.tra.go.tz/images/uploads/acts/THE_VOCATIONAL_EDUCATION_AND_TRAINING_ACT.pdf. Read for SDL scope: s.14(1) 'from every employer who has in his employment ten or more employees'; s.19(1)(a)-(j) ten exemption paragraphs (i = TaESA interns); s.19(3) Minister of Finance may exempt by Gazette order. NOT the operative text alone: Finance Act 2024 s.112 adds s.19(1)(k) and Finance Act 2026 s.98 rewords s.19(1)(a) -- Finance Act 2025 has no VETA Act amendment (all three cached under tra/).",
        'superseded': False,
    },
    'nssf/nssf_act_cap50_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "running page header: 'THE NATIONAL SOCIAL SECURITY FUND ACT [CAP . 50 R.E. 2023]'; cover 'CHAPTER 50 THE NATIONAL SOCIAL SECURITY FUND ACT [PRINCIPAL LEGISLATION]'. Fetched 2026-11-22 from https://www.nssf.go.tz/uploads/publications/en-1771921274-NSSF%20ACT%20CAP%2050%20RE.%202023.pdf (the file nssf_act_cap50.pdf's superseded_by entry already named this sha256). Read for NSSF contributions at age 60: s.2 'pensionable age means the age of sixty years'; Part III (ss.6-10) and Part IV (ss.11-20) set NO age at which contributions start or stop; s.20 does not relieve the employer for an employee in receipt of or entitled to a benefit; age appears only in benefit provisions (ss.25, 28, 29, 41).",
        'superseded': False,
    },
    'brela/brela_matrix_business_licensing_act_2021.pdf': {
        'kind': 'portal',
        'edition': 'BRELA proposed-amendments matrix, 25 Nov 2021',
        'edition_evidence': "file name 'MATRIX-BUSINESS LICENSING ACT-25 NOV 2021'; states 'amendment of Section 7 by Finance Act 2014 which provided the Validity of Business License to be 12 Months from the date of issuance'. A regulator's own working paper: corroborates the statute, does not replace it.",
        'superseded': False,
    },
    'brela/brela_newsletter_no10_licensing_2024.pdf': {
        'kind': 'portal',
        'edition': 'BRELA Newsletter No. 10 (English), file stamped 2024-10-29',
        'edition_evidence': "article 'THE ROLE OF BUSINESS LICENSING SYSTEMS IN SIMPLIFYING THE ISSUANCE OF BUSINESS LICENCES IN TANZANIA': 'Business licences category A are issued ... by BRELA'; 'Since 1st July 2017, the responsibility for issuing business licences Category A ... was transferred' to BRELA; category B by Local Government Authorities. The Act itself (s.6) delegates the appointment of licensing authorities to a Gazette order that was not located.",
        'superseded': False,
    },
    'labour/gn605a_2025_minimum_wage_order.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 605A of 2025, published 13 October 2025 (Special Supplement 9)',
        'edition_evidence': "TanzLII/Laws.Africa reproduction of 'Labour Institutions (Minimum Wage for Private Sector) Order, 2025 (Government Notice 605A of 2025)', 'Published in Special Supplement 9 on 13 October 2025. Assented to on 23 September 2025. Commenced on 1 January 2026', '[Made under section 39(1)]' of the Labour Institutions Act. Names no consultancy; contains no average-increase figure. Fetched from the media.tanzlii.org mirror recorded in locked fact gn605a_average_increase (reachable by plain curl; the HTML front end is the CAPTCHA'd one).",
        'superseded': False,
    },
    'brela/brela_ada_majina_20261206.html': {
        'kind': 'portal',
        'edition': 'capture of brela.go.tz/pages/tozo-za-majina-ya-biashara (Ada za Majina ya Biashara) on 2026-12-06 (the page carries no year label)',
        'edition_evidence': "fetched with curl, HTTP 200, 32283 bytes, sha256 16066ebe7abbf2eb0ec794f1a13a561296b8222c6961fe3b5d3c71a9b722cecd. Reads: 'Ada ya maombi 15,000.00', 'Ada ya uendeshaji (inalipwa kila mwaka) 5,000.00', 'Maombi ya kusajili Notisi ya Usitishaji wa Biashara 10,000.00'. Re-check for answer-statement batch 06 (business_name_maintenance_fee); the page is the same URL the 2026-09-01 read used. Effective date of the fees is unknown.",
        'superseded': False,
    },
    'brela/brela_ada_kampuni_20261205T193934Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz/pages/tozo-za-kampuni at 2026-12-05T19:39:34Z',
        'edition_evidence': "fetched with curl, HTTP 200, 57796 bytes, sha256 5f2fc4118cdf57c4b29507c71e10698de3252c811b7bda64acbbc61d0f1c79af. The capture timestamp is IN THE FILENAME. Embedded news item '01 Dec 2026' is consistent with it.",
        'note': 'Re-check for the answer-statement BRELA fee batch (statements 37-41, advisor 2026-12-05). The page TEXT is identical to the 2026-10-06 capture in every fee line (only the news sidebar changed), so every fee in brela_ada_kampuni_20261006T140442Z.html is CURRENT as at 2026-12-05T19:39:34Z. Still a regulator summary page, not the instrument; effective dates stay unknown.',
        'superseded': False,
    },
    'tra/tra_page_efd-vfd-suppliers_20261207T124843Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz EFD/VFD Suppliers page at 2026-12-07T12:48:43Z',
        'edition_evidence': "fetched with curl, 57220 bytes, sha256 b8c63ba283937f84... (prefix). The capture timestamp is IN THE FILENAME. Reads: 'Obligation to Acquire and Use EFD/VFD: A person who supplies goods, renders services or receives payment ... whose his/her annual turnover is assessed to be Tzs.11 million and above shall acquire and issue fiscal receipt by using fiscal device'.",
        'note': 'Regulator summary page, not the instrument; no year label, effective date unknown. Source of the 2026-12-07 EFD rule reversal (docs/decisions/2026-12-07_efd_rule_reversal.md).',
        'superseded': False,
    },
    'tra/tra_page_know-about-e-fiscal-devices-efd_20261207T124843Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz E-Fiscal Devices (EFD) page at 2026-12-07T12:48:43Z',
        'edition_evidence': "fetched with curl, 62316 bytes, sha256 820dfdafa6baa2cd... (prefix). The capture timestamp is IN THE FILENAME. Reads: 'The second phase includes non VAT registered traders ... Persons who are not VAT registered with a turnover ranging from TSHS 11 million and above per year'.",
        'note': 'Regulator summary page, not the instrument; no year label, effective date unknown. Describes a phased roll-out, which is why it does not settle the threshold alone.',
        'superseded': False,
    },
    'labour/finance_act_2017_trab.pdf': {
        'kind': 'gazette',
        'edition': 'Finance Act 2017 (No. 4), 30th June 2017',
        'edition_evidence': "page 1: 'No. 4 The Finance Act 2017 ... ACT SUPPLEMENT No. 4 30th June, 2017 to the Gazette of the United Republic of Tanzania No. 26 Vol 98 dated 30th June, 2017'; 'The Act shall come into operation on the 1st day of July, 2017'. Part IX s.40 amends the OSH Act (Cap. 297) s.17: inserts (4) (compliance licence fees do not apply to private schools) and renames (4),(5) as (5),(6). Fetched from trab.go.tz, read 2026-12-06.",
        'superseded': False,
    },
    'wcf/wcf_contribution_2026_11_24.html': {
        'kind': 'portal',
        'edition': 'captured 2026-11-24T08:31:54Z (live page https://www.wcf.go.tz/pages/contribution; the site gives no edition or date)',
        'edition_evidence': "Fetched by curl, HTTP 200, 98,436 bytes. wcf.go.tz is the Workers Compensation Fund's own portal (whitelisted; ownership verified 2026-10-05). Reads: 'michango katika sekta binafsi ni asilimia 0.5% na sekta ya umma asilimia 0.5% ya mapato ya mfanyakazi kila mwezi'. DATED, UNLIKE wcf/wcf_michango.html (capture date unrecorded, edition UNDECLARED), which carries the same text.",
        'superseded': False,
    },
    'tra/tra_income_tax_for_individuals_2026_12_04.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/page/income-tax-for-individuals on 2026-12-04 (the page carries no year label)',
        'edition_evidence': "fetched with curl -L on 2026-12-04, HTTP 200; the page prints 'For Tanzania Mainland Monthly Taxable Income' with the table NIL to 270,000; 8% over 270,000; 20,000 + 20% over 520,000; 68,000 + 25% over 760,000; 128,000 + 30% over 1,000,000, and the note 'Annual Income of Tshs 3,240,000/= is not taxable'. A LIVE page: this is the capture, dated; the current version must be re-read (R28 current-version check for card_004, founder 2026-12-04).",
        'superseded': False,
    },
    'tra/tra_public_notice_vat_reduced_rate_16_2025_09_02.pdf': {
        'kind': 'notice',
        'edition': "TRA Public Notice 'Effective application of VAT reduced rate of 16%', Dar es Salaam, 2nd September 2025 (Commissioner General)",
        'edition_evidence': "the page's own text: 'EFFECTIVE APPLICATION OF VAT REDUCED RATE OF 16% ... Dar es Salaam, 2nd September, 2025 ... PUBLIC NOTICE ... Issued by; Yusuph Juma Mwenda THE COMMISSIONER GENERAL'. States that effective application of s.5(6) depends on a further Public notice specifying the persons eligible and the manner, which the Commissioner General 'is currently working on'. Fetched with curl from tra.go.tz/images/uploads/public_notice/english/ 2026-12-04 (R28 pass for answer card_022).",
        'superseded': False,
    },
    'tra/tra_taxes_and_duties_at_a_glance_2025_26.pdf': {
        'kind': 'guide',
        'edition': "TRA 'Taxes and Duties at a Glance 2025/26', July 2025",
        'edition_evidence': "page 1: 'TAXES FOR OUR DEVELOPMENT JULY, 2025'; section 4.0 'Resident Individual Income Tax (Tanzania Mainland and Zanzibar) With effect from 1st July 2021', Monthly Income Tax Rate table (270,000 NIL; 8%; 20,000 + 20%; 68,000 + 25%; 128,000 + 30%). Fetched with curl from tra.go.tz/images/uploads/pages/ 2026-12-04 (R28 pass for answer card_004).",
        'superseded': False,
    },
    'labour/labour_laws_amendments_act_4_2025_fbattorneys.pdf': {
        'kind': 'statute',
        'edition': 'The Labour Laws (Amendments) Act, 2025 (Act No. 4 of 2025), Gazette Supplement 14 March 2025; copy hosted by FB Attorneys',
        'edition_evidence': "page 1: 'No. 4 The Labour Laws (Amendments) Act, 2025 ... ARRANGEMENT OF SECTIONS'; s.8 adds s.33(8) (premature birth: paid maternity leave from birth up to the completion of 40 weeks of pregnancy and the s.33(6) period within the leave cycle); s.9 inserts 'or in case of premature birth 7 days,' into s.34(1)(a) ONLY (the 3 days and the 4 days are the ELRA's own text, not this Act's). Fetched with curl from fbattorneys.co.tz 2026-12-04 (R28 pass for answer cards 016 and 017).",
        'superseded': False,
    },
    'labour/gn605a_2025_kazi_go_tz_official.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 605A, published 13/10/2025 (Special Gazette No. 6 Vol. 106, official copy on kazi.go.tz)',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE No. 605A published on 13/10/2025 LABOUR INSTITUTIONS ACT, (CAP. 300) ORDER (Made under section 39(1)) THE LABOUR INSTITUTIONS (MINIMUM WAGE FOR PRIVATE SECTOR) ORDER, 2025'; 'Special Gazette of the United Republic of Tanzania No. 6 Vol. 106 Dated 13th October, 2025'; final page signature block 'Dodoma, 23th September, 2025 ... Minister of State, Prime Minister's Office - Labour, Youth, Employment and Persons with Disability'. The OFFICIAL copy: unlike the TanzLII reproduction it carries the signature block. Fetched from kazi.go.tz 2026-11-17 (search-located URL).",
        'superseded': False,
    },
    'labour/labour_institutions_act_cap300_2019_tanzlii.pdf': {
        'kind': 'statute',
        'edition': 'Cap. 300 as at 30 November 2019 (Act 3 of 2020 not applied)',
        'edition_evidence': "cover: 'Tanzania Labour Institutions Act Chapter 300 Legislation as at 30 November 2019. Note: There are outstanding amendments that have not yet been applied: Act 3 of 2020'. s.39(1) 'After considering the report and recommendations of the wage board and the Council, the Minister shall make a wage order determining the minimum wage and other conditions of employment ...'; 'Minister' means the Minister for the time being responsible for labour matters. A 2019 consolidation: s.39 has NOT been checked against Act 3 of 2020 or later amendments.",
        'superseded': False,
    },
    'tra/gn225_2015_vat_general_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 225, published 19/06/2015',
        'edition_evidence': "OCR of page 1: 'Value Added Tax (General) Regulations, 2015 G.N. No. 225 ... GOVERNMENT NOTICE NO. 225 published on 19/06/2015 VALUE ADDED TAX (GENERAL) REGULATIONS, 2015'. IMAGE-ONLY PDF (no text layer): read by machine OCR 2026-11-16; Part IV regs 11-16 = registration. Fetched from tra.go.tz/images/uploads/regulations/.",
    },
    'tra/gn608_2018_vat_general_amendment_regulations.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 608, published 19/10/2018',
        'edition_evidence': "OCR of page 1: 'Supplement No. 40 19th October, 2018 ... GOVERNMENT NOTICE No. 608 published on 19/10/2018 THE VALUE ADDED TAX ACT (CAP. ...)'. IMAGE-ONLY PDF: machine OCR 2026-11-16; no registration provision.",
    },
    'tra/gn225_2015_vat_general_regulations_OCR.json': {
        'kind': 'portal',
        'edition': 'machine OCR (rapidocr-onnxruntime) of gn225_2015_vat_general_regulations.pdf, 2026-11-16',
        'edition_evidence': "A DERIVED artifact, not a source: per-page OCR text of the sibling PDF (40 pages). Spacing is degraded ('Applicationbyintending trader'); quote the PDF, never this file. Kept so the claim 'no voluntary route in the 2015 Regulations' can be re-checked without re-running OCR.",
    },
    'tra/gn608_2018_vat_general_amendment_regulations_OCR.json': {
        'kind': 'portal',
        'edition': 'machine OCR (rapidocr-onnxruntime) of gn608_2018_vat_general_amendment_regulations.pdf, 2026-11-16',
        'edition_evidence': 'A DERIVED artifact (8 pages), see the GN 225 OCR entry.',
    },
    'brela/brela_ada_alama_20261207T234115Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz/pages/trade-and-service-marks-fees at 2026-12-07T23:41:15Z',
        'edition_evidence': "fetched with curl, HTTP 200, 53,263 bytes (download list row 12, 2026-12-08). The capture timestamp is IN THE FILENAME. Regulator's own fee page for trade and service marks (items 1-23+: single registration TZS 60,000, renewal TZS 30,000, notice of opposition TZS 60,000 ...). It cites the Rules by rule number, NOT by Government Notice, so it is the portal tier for the figures and not the instrument; effective dates are unknown.",
        'superseded': False,
    },
    'brela/brela_ada_hataza_20261207T234129Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz/pages/patent-fees at 2026-12-07T23:41:29Z',
        'edition_evidence': "fetched with curl, HTTP 200, 58,058 bytes after two dropped connections (download list row 12, 2026-12-08). The capture timestamp is IN THE FILENAME. Regulator's own fee page for patents (item 2: application for a patent TZS 12,000; item 3: utility certificate TZS 10,000; item 19: annual fees TZS 4,000 rising by 1,000 a year). It cites the Rules by rule number, NOT by Government Notice, so it is the portal tier for the figures and not the instrument; effective dates are unknown.",
        'superseded': False,
    },
    'tcra/National_Numbering_and_Signaling_Point_Code_Plans_2026_486d1c745d.pdf': {
        'kind': 'guide',
        'edition': 'TCRA National Numbering and Signaling Point Codes Plan, Version 1.16-June 2026, document no. TCRA/DICT/CRTM/PLA-NMSP/002, dated 1st July 2026',
        'edition_evidence': "Read by Claude Code 2026-12-09 from the PDF itself (32 pages, 1,816,050 bytes; pypdf text; page 1 cover: 'Document No: TCRA/DICT/CRTM/PLA-NMSP/002, Version 1.16-June 2026', 'Date: 1st July 2026'; page 2 approved by the Director General). Supplied by the founder from TCRA's own publication (the plan's download URLs return 404 to curl, so the file came via the founder's browser). "
                            "Table 11 'Life and safety (free of charge) services' (document pages 15-16, PDF pages 22-23): 112 'Emergency, Police', 114 'Fire Services', 115 'Ambulance Services & M-mama Services', 116 'Child Help Line' (also 111 Crime Stoppers, 113 Anti-corruption, 117 Health Help Line, 119 Anti-Drugs, 190 Disaster Services, 195 Anti-human trafficking, 199 Medical Emergency for Outbreak Diseases), every one 'Operational', section 2.3.2 'Life and Safety Services (Free of Charge)'. "
                            "Table 12 (East Africa common short codes) repeats 112 'Emergency, Police' and 116 'Child Helpline'. The plan does NOT say 116 is staffed 24 hours: it says free of charge and Operational. Backs sources/safety_numbers_manifest.json.",
        'superseded': False,
    },
    'csema/csema_annual_report_2024_e2823d_a11028b0.pdf': {
        'kind': 'guide',
        'edition': 'C-Sema (Tanzania National Child Helpline 116) Annual Report 2024, 16 pages',
        'edition_evidence': "Read by Claude Code 2026-12-09 from the PDF itself (pypdf; cover 'ANNUAL REPORT 2024 / THE TANZANIA NATIONAL CHILD HELPLINE - 116 / SUICIDE PREVENTION INTERVENTION'). Fetched from https://www.sematanzania.org/_files/ugd/e2823d_a11028b0e1734f2ca39e2b43e437c03b.pdf on 2026-12-09T03:04Z; the server truncated the first two downloads (1,437,696 and 2,232,320 bytes, no %%EOF) and this copy is the complete one (3,784,616 bytes = the Content-Length header, ends with %%EOF). Page 5: 'our toll-free helpline that operates 24 hours a day'. Page 6: 'through our 24/7 toll-free helpline'. The OPERATOR's own statement: the source of the '24 hours, every day' limb of the self-harm string (TCRA remains the source of the number and of 'free of charge').",
        'superseded': False,
    },
    'csema/findahelpline_tz_suicidal_thoughts_20261209T030600Z.html': {
        'kind': 'portal',
        'edition': 'live capture of findahelpline.com/countries/tz/topics/suicidal-thoughts at 2026-12-09T03:06Z',
        'edition_evidence': "fetched with curl, HTTP 200, 191428 bytes. The capture timestamp is IN THE FILENAME. Third-party directory, entry 'National Child Helpline Tanzania - 116' marked 'Information verified by this helpline': 'providing 24/7, free, compassionate and confidential support by phone and online chat ... We are open 24 hours a day, every day of the week.' CORROBORATION only (a directory is not the operator); the 'confidential' claim is NOT used in any string.",
        'superseded': False,
    },
    'general/local_government_finance_act_cap290_re2023_tra.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023 (Cap. 290, OAG print 2025), as amended up to Finance Act 2023 (Act No. 7 of 2023); NOT yet amended by Finance Acts 2025 and 2026',
        'edition_evidence': "cover: 'CHAPTER 290 THE LOCAL GOVERNMENT FINANCES ACT [PRINCIPAL LEGISLATION]' and the running header '[CAP. 290 R.E. 2023]' on every page (pypdf and pdftotext read, 60 pages, watermarked '(c)2025 Government of Tanzania ... OAG'); the amendment margin notes run to '7 of 2023 s. 40 / s. 42' (Finance Act 2023) and NO Act of 2024 or 2025: s.6(1)(v) still reads 'at the rate not exceeding 0.3 percent' and the Schedule 4(a) still 'cap 0.3%', which Finance Act 2025 ss.69(b), 70(b) and 72(c) (in operation 1 July 2025, s.2) replace by 'of 0.25 percent' / '0.25%'. Fetched with curl from tra.go.tz/images/uploads/acts/The_Local_Government_Finances_Act.pdf (linked from tra.go.tz/index.php/laws) on 2026-12-12, HTTP 200, 804,780 bytes. Read: s.6(1)(v) (urban authorities) and s.7(1)(z) (district councils): service levy payable by corporate entities or any person conducting business with a business licence whose annual turnover exceeds four million shillings; Schedule 4(a) lists 'non-corporate entities' among the exemptions; Schedule 5(b) market dues 'as prescribed under the Business Licensing Act, Cap. 101'.",
        'superseded': False,
        'note': "THE CURRENT TEXT = this R.E.2023 + Finance Act 2024 s.53 (s.37A only) + Finance Act 2025 Part XVI (ss.68-72: s.6(1)(q) hotel levy and (v) service levy, s.7(1)(t) and (z), s.8(1)(l), Schedule) + Finance Act 2026 Part XIII (ss.48-53: s.6(1)(s) and s.7(1)(x) land-rent share, s.34, s.41). Read each of those Acts forward before encoding any figure from this consolidation (R29 mode 3, the consolidated-Act rule).",
    },
    'general/local_government_finance_act_cap290_mof_1676544247.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2019 (revised up to and including 30 November 2019)',
        'edition_evidence': "cover: 'CHAPTER 290 THE LOCAL GOVERNMENT FINANCE ACT [PRINCIPAL LEGISLATION] REVISED EDITION 2019. This Edition ... has been revised up to and including 30th November, 2019' (Attorney General Kilangi, Dodoma, 30th November, 2019); running header '[CAP. 290 R.E.2019]'. Fetched from mof.go.tz (uploads/documents/en-1676544247-CHAPTER_290-...-01.pdf; the number is a Feb 2023 upload stamp) with curl on 2026-12-08, HTTP 200, 216,491 bytes. Read: the service-levy source clause (all monies from the service levy payable by corporate entities or any person conducting business with a business licence 'at the rate not exceeding 0.3 percent of the turnover net of the value added tax and excise duty') and the Schedule row 4(a) (service levy: exemptions 'in excess of cap of 0.3% of turnover' and 'non-corporate entities').",
        'superseded': False,
        'note': "NOT A CURRENT TEXT ON ITS OWN (R29 mode 2): a 2019 consolidation, and BOTH Finance Act 2025 and Finance Act 2026 amend this Act (download list row 5). A figure read here needs the amending Acts' text before it is encoded; the TanzLII latest consolidation (row 4, awaited from the founder) supersedes it as the base text.",
    },
    'brela/brela_services_registration-of-companies_20261207T182818Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz /services/registration-of-companies page at 2026-12-07T18:28:18Z',
        'edition_evidence': 'fetched with curl, 34646 bytes, sha256 746933122d58af47... (prefix). The capture timestamp is IN THE FILENAME. The page states no processing time (read for the BRELA re-reads, docs/r28_reads_2026_12_07_batch11.md).',
        'superseded': False,
        'note': 'Regulator service page, not the instrument; no year label, effective date unknown.',
    },
    'brela/brela_services_business-licence_20261207T182818Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz /services/business-licence page at 2026-12-07T18:28:18Z',
        'edition_evidence': 'fetched with curl, 34551 bytes, sha256 d4dfaccad6341292... (prefix). The capture timestamp is IN THE FILENAME. The page states no processing time (read for the BRELA re-reads, docs/r28_reads_2026_12_07_batch11.md).',
        'superseded': False,
        'note': 'Regulator service page, not the instrument; no year label, effective date unknown.',
    },
    'brela/brela_services_licences_20261207T182818Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz /services/licences page at 2026-12-07T18:28:18Z',
        'edition_evidence': 'fetched with curl, 40305 bytes, sha256 b4696f5e084f987a... (prefix). The capture timestamp is IN THE FILENAME. The page states no processing time (read for the BRELA re-reads, docs/r28_reads_2026_12_07_batch11.md).',
        'superseded': False,
        'note': 'Regulator service page, not the instrument; no year label, effective date unknown.',
    },
    'tra/paying-taxes_20261215T105823Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz/sw/page/paying-taxes at 2026-12-15T10:58:23Z',
        'edition_evidence': "fetched with curl, 57499 bytes, sha256 1898545bcf6a6344... (prefix). The capture timestamp is IN THE FILENAME. Reads 'Tarehe Zipi ni Muafaka Kulipa Ushuru na Kodi?' (PAYE and SDL within 7 days after the month; VAT by the 20th; withholding within 7 days) and 'Kuongeza Muda wa Kulipa Kodi' (written request to the Commissioner General; a missed instalment makes the whole debt plus interest due). No payment channel is named on this page.",
        'note': 'Regulator summary page, not the instrument; no year label.',
        'superseded': False,
    },
    'tra/interest-penalties_20261215T105827Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz/sw/page/interest-penalties-offences at 2026-12-15T10:58:27Z',
        'edition_evidence': 'fetched with curl, 59149 bytes, sha256 1fc2eeb534d9930e... (prefix). The capture timestamp is IN THE FILENAME. Fetched for batch 2 (penalties and interest); NOT yet read for any statement.',
        'note': 'Read in batch 2 before use.',
        'superseded': False,
    },
    'tra/withholding-tax_20261215T105852Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz/sw/page/withholding-tax at 2026-12-15T10:52:52Z',
        'edition_evidence': "fetched with curl, 66198 bytes, sha256 8f1f6e0ccecf2f16... (prefix). The capture timestamp is IN THE FILENAME. Reads 'Hati ya Kodi ya Zuio inapatikana kwenye IDRAS/ Taxpayer Portal kwenye akaunti ya Mzuiaji au Mzuiwa baada ya malipo ya kodi ya zuio kulipwa'; remit by the 7th of the following month.",
        'note': 'Regulator summary page, not the instrument; no year label.',
        'superseded': False,
    },
    'bot/bot_mpc_244_2026_07_03.pdf': {
        'kind': 'gazette',
        'edition': 'Bank of Tanzania Monetary Policy Committee Statement, MPC No. 244, 3rd July 2026',
        'edition_evidence': "page 1 header 'MPC No. 244  3rd July 2026 Monetary Policy Committee Statement'; '1. Central Bank Rate: ... the MPC raised the Central Bank Rate (CBR) from 5.75 percent to 6.25 percent for the quarter ending September 2026'. Fetched from www.bot.go.tz 2026-12-15 (curl, 289987 bytes, sha256 e6a21c07...). The statement NEVER uses the words 'discount rate': it states the CBR only.",
        'note': 'States the Central Bank Rate. Does NOT establish the TAA s.3 "statutory rate" (the BoT discount rate): no percentage may be stated for the statutory rate from this file.',
        'superseded': False,
    },
    'tra/tra_act_cap399_re2019_mof.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2019 (revised up to and including 30th November 2019)',
        'edition_evidence': "cover: 'THE TANZANIA REVENUE AUTHORITY ACT [PRINCIPAL LEGISLATION] REVISED EDITION 2019 ... revised up to and including 30th November, 2019 ... Adelardus L. Kilangi, Attorney General'. Fetched 2026-12-15 from mof.go.tz (a Government ministry host, NOT in the founder's list of approved fetch hosts: flagged), curl, 154223 bytes, sha256 4ef30dff... First Schedule Part A lists the Income Tax Act Cap.332, the Value Added Tax Act Cap.148 and the Vocational Education and Training Act Cap.82.",
        'note': 'A 2019 print: the Minister may amend the First Schedule by Gazette order (s.5 subsection (6)); no later order is cached. Used only to show the three laws were listed as at 30 Nov 2019.',
        'superseded': False,
    },
    'tra/starting-business_20261215T105854Z.html': {
        'kind': 'portal',
        'edition': 'live capture of tra.go.tz/sw/page/starting-business-income-for-individuals-and-paying-taxes at 2026-12-15T10:58:54Z',
        'edition_evidence': 'fetched with curl, 61880 bytes, sha256 888942a6dd07fdb9... (prefix). The capture timestamp is IN THE FILENAME. Reads: an individual gets a TIN through the taxpayer portal / IDRAS, attaching a letter from the local government authority and a lease or title deed, within 15 days of starting business; for a company the BRELA number is the TIN and a director appoints a return filer in the system.',
        'note': 'Regulator summary page, not the instrument; no year label.',
        'superseded': False,
    },
    'nssf/payment-of-contributions_20261215T105855Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/pages/payment-of-contributions at 2026-12-15T10:58:55Z',
        'edition_evidence': "fetched with curl, 31815 bytes, sha256 d2ac1a84b97909af... (prefix). The capture timestamp is IN THE FILENAME. Reads 'Payment through GePG ... supporting document (NSSF/CON.05) reaches respective NSSF office immediately ... an area inspector ... within two working days'; its own text cites 'Cap. 50 R.E. 2018', which is a superseded print, so the page is used for PROCEDURE only and never for a figure or section.",
        'note': 'Page cites R.E. 2018; procedure only (founder rule 2026-12-15).',
        'superseded': False,
    },
    'nssf/benefit_funeral-grant_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/funeral-grant at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 31706 bytes, sha256 a3d9c6cc8b47a541... (prefix). The capture date is IN THE FILENAME. Page title 'Funeral Grant'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'nssf/benefit_maternity-benefits_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/maternity-benefits at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 33041 bytes, sha256 aba00617ce5a5597... (prefix). The capture date is IN THE FILENAME. Page title 'Maternity Benefits'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'nssf/benefit_old-age-pension_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/old-age-pension at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 34474 bytes, sha256 5ecf9ea730c61306... (prefix). The capture date is IN THE FILENAME. Page title 'Old Age Pension'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'nssf/benefit_survivors-pension_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/survivors-pension at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 31594 bytes, sha256 23b66aa4063bd9ed... (prefix). The capture date is IN THE FILENAME. Page title 'Survivors' Pension'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'nssf/benefit_unemployment-benefit_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/unemployment-benefit at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 30920 bytes, sha256 5de9d24740521df4... (prefix). The capture date is IN THE FILENAME. Page title 'Unemployment Benefit'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'nssf/benefit_social-health-insurance_20261216T0350Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/benefits/social-health-insurance at 2026-12-16 (about 03:50Z)',
        'edition_evidence': "fetched with curl, 31123 bytes, sha256 a266d20039a42c87... (prefix). The capture date is IN THE FILENAME. Page title 'Social Health Benefit'; no edition or instrument is stated on the page; used as the authority's own dated statement (strength B) where the NSSF Act defers to regulations or the Board.",
        'note': 'Authority page (B), dated capture; not the instrument.',
        'superseded': False,
    },
    'brela/brela_services_registration-of-business-names_20261216T0118Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz/services/registration-of-business-names at 2026-12-16 (about 01:18Z)',
        'edition_evidence': "fetched with curl, 34198 bytes, sha256 179bb4e5752c7a3a... (prefix). The capture date is IN THE FILENAME. Business name registration page (Swahili): who may register, criteria, the 10 steps; no edition or instrument is stated on the page (strength B, the authority's own dated statement).",
        'note': 'Authority page (B), dated capture; procedure and criteria as BRELA states them.',
        'superseded': False,
    },
    'brela/brela_services_trade-and-service-marks_20261216T0118Z.html': {
        'kind': 'portal',
        'edition': 'live capture of brela.go.tz/services/trade-and-service-marks at 2026-12-16 (about 01:18Z)',
        'edition_evidence': "fetched with curl, 33031 bytes, sha256 29663ea07036d7de... (prefix). The capture date is IN THE FILENAME. page served at that URL is the industrial-licence (Utoaji wa Leseni za Viwanda) page, not trademarks; no edition or instrument is stated on the page (strength B, the authority's own dated statement).",
        'note': 'Authority page (B), dated capture; procedure and criteria as BRELA states them.',
        'superseded': False,
    },
    'wcf/contribution_20261215T105912Z.html': {
        'kind': 'portal',
        'edition': 'live capture of wcf.go.tz/pages/contribution at 2026-12-15T10:59:12Z',
        'edition_evidence': "fetched with curl, 98280 bytes, sha256 1e8d23265edd0575... (prefix). The capture timestamp is IN THE FILENAME. Reads 'Mwajiri anaweza kulipa ... kwa njia ya mtandao (portal.wcf.go.tz) baada ya kupata kumbukumbu namba ya malipo (control number)' and that an employer registers on the portal or with forms WCR-1 and WCR-2 at the nearest WCF office; it also states the 2% interest, read in batch 2.",
        'note': 'Regulator page; no edition on the page.',
        'superseded': False,
    },
    'brela/bos-home_20261215T110049Z.html': {
        'kind': 'portal',
        'edition': 'live capture of bos.brela.go.tz at 2026-12-15T11:00:49Z',
        'edition_evidence': "fetched with curl, 61044 bytes, sha256 1d0c7c6e135f7f83... (prefix). The capture timestamp is IN THE FILENAME. Reads 'Welcome to BRELA Online Services' and 'How to Pay for E-Services: Mobile Money Tigo Pesa, M-Pesa, Airtel Money; Bank Payment CRDB, NMB & other banks; Online Cards Visa, Mastercard accepted'.",
        'note': 'BRELA own portal home; no edition.',
        'superseded': False,
    },
    'brela/ors-home_20261215T110051Z.html': {
        'kind': 'portal',
        'edition': 'live capture of ors.brela.go.tz at 2026-12-15T11:00:51Z',
        'edition_evidence': "fetched with curl, 11346 bytes, sha256 cd88eef44556b324... (prefix). The capture timestamp is IN THE FILENAME. Old ORS front page, still served on this date; 'Mode of payment for e-services: Tigo pesa or MPesa directly at CRDB or NMB'. Older than the BOS page; BRELA's own 2026-12-07 services page says bos.brela.go.tz.",
        'note': 'Older system page; do not prefer over the BOS capture.',
        'superseded': False,
    },
    'osha/ohs_act_cap297_20231231_tanzlii.pdf': {
        'kind': 'statute',
        'edition': 'Cap. 297 as at 31 December 2023 (TanzLII)',
        'edition_evidence': "cover: 'Tanzania Occupational Health and Safety Act Chapter 297 Legislation as at 31 December 2023. There may have been updates since this file was created. PDF created on 13 March 2026'; p.1 '[This is the version of this document at 31 December 2023.] ... revised and consolidated as at 31 July 2002 and 30 November 2019 ... [Amended by Finance Act, 2017 (Act 4 of 2017) on 1 July 2017] [GN. No. 240 of 2003; Acts Nos. 5 of 2003; 5 of 2022]'; the note under s.17 reads '[Acts Nos. 4 of 2017 s. 40; 5 of 2022 s. 91]'.",
        'source_url': 'https://tanzlii.org/akn/tz/act/2003/5/eng@2023-12-31 (from the FRBR URI printed on the cover; supplied by the founder on 2026-12-29)',
        'edition_risk': "EDITION RISK (founder, 2026-12-29): TanzLII marks this Act as the 2003 version with outstanding amendments. The FILE does not carry that mark: it states 31 December 2023 with Acts 4 of 2017 and 5 of 2022 applied, and also 'Collection last checked for updates: 31 July 2002'. The two do not agree, and nothing after 31 December 2023 was checked. A TanzLII reproduction, not the official R.E. 2023 print: compare with that print before a figure from it is served as new.",
        'note': "s.11(1) is internally inconsistent as printed: 'more than twenty employees' in the opening words, 'exceeds four' in paragraph (c).",
        'superseded': False,
    },
    'brela/business_names_act_cap213_re2023.pdf': {
        'kind': 'statute',
        'edition': 'R.E. 2023',
        'edition_evidence': "running page header: 'THE BUSINESS NAMES ACT [CAP. 213 R.E. 2023]'; cover 'CHAPTER 213 THE BUSINESS NAMES ACT ... Acts Nos. 4 of 1975, 13 of 1991, 3 of 2012, 5 of 2021, 5 of 2022'. Official print hosted by BRELA, fetched with curl (HTTP 200, 606180 bytes) on 2026-12-29T15:38Z.",
        'source_url': 'https://www.brela.go.tz/uploads/documents/sw-1758107506-THE%20BUSINESS%20NAMES%20ACT,%20CAP%20213%20R.E%202023.pdf',
        'note': "s.4(a) reads 'every firm having a place of business in Tanzania' with no condition on the partners' surnames. Older texts found on the web still carry that condition; the margin notes name Act 5 of 2022 s.10 as an amendment of s.4. Do not verify against an older copy.",
        'superseded': False,
    },
    'brela/gn434_2021_business_names_deputy_registrars_notice.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 434, published 11/6/2021',
        'edition_evidence': "page 1: 'GOVERNMENT NOTICE No. 434 Published On. 11/6/2021 THE BUSINESS NAMES (REGISTRATION) ACT, (CAP. 213) NOTICE (Made under section 3(1) and (2))'.",
        'source_url': 'tanzlii.org, publication document of GN 434 of 2021 (supplied by the founder on 2026-12-29 as tz-act-gn-2021-434-publication-document.pdf)',
        'note': 'NOT the Act: it only appoints three deputy registrars of business names. It says nothing about who must register.',
        'superseded': False,
    },
    'brela/gn127_2014_business_names_registration_rules_tanzlii.pdf': {
        'kind': 'gazette',
        'edition': 'GN No. 127 of 2014, as at 25 April 2014 (TanzLII)',
        'edition_evidence': "cover: 'Business Names Act Business Names (Registration) Rules, 2014 Government Notice 127 of 2014 Legislation as at 25 April 2014'.",
        'source_url': 'https://tanzlii.org/akn/tz/act/gn/2014/127/eng@2014-04-25 (from the FRBR URI printed on the cover; supplied by the founder on 2026-12-29)',
        'note': 'NOT the Act: five short rules on forms, paper size and the revocation of the 1930 Rules. The forms are not reproduced. It says nothing about who must register.',
        'superseded': False,
    },
    'nssf/nssf_page_employers_20261228T1515Z.html': {
        'kind': 'portal',
        'edition': 'live capture of nssf.go.tz/pages/employers (Registration of Employers) at 2026-12-28T15:15Z',
        'edition_evidence': "fetched with curl (HTTP 200, 95173 bytes) on 2026-12-28 for v21 G1; the capture timestamp is IN THE FILENAME. Reads 'All contributing employers are registered by filling form NSSF/R.1. The NSSF/R1 form shall be attached with a copy of Certificate of incorporation/registration, TIN Certificate, Business license and Certificate of Business name.' The same sentence is in the older archive copy nssf_go_employers.html. The sibling page nssf.go.tz/pages/registration returned HTTP 500 (28 bytes) on the same day and was not kept.",
        'superseded': False,
    },
    'nssf/nssf_mobile_taarifa.html': {
        'kind': 'portal',
        'edition': "NSSF 'Mobile Taarifa' page, footer 'Copyright 2018 National Social Security Fund'; contact e-mail on the retired nssf.or.tz domain",
        'edition_evidence': "Reads the M-PESA payment steps (*150*00 menu) with an example contribution month of 2014. Footer and domain date the page to 2018 or earlier.",
        'note': 'STALE: not used for any statement (v19 batch 1 rejects it); the live nssf.go.tz mobile page returned HTTP 500 on 2026-12-15.',
        'superseded': True,
        'do_not_verify_against': True,
    },
    # 2026-12-20, v20 clean fact session (founder decision 7): the four files named by the sealed-gold session.
    # Capture dates come from the local file mtime (recorded in the manifest as captured_local_mtime_utc), which
    # is the only date evidence these files have; the pages themselves carry no capture stamp.
    'tra/tra_withholding_tax_sw.html': {
        'kind': 'portal',
        'edition': 'capture of tra.go.tz/kodi-ya-zuio (Swahili withholding-tax page) made on or after 2026-06-29 and before 2026-07-01 (local file mtime 2026-06-30T22:50:43Z)',
        'edition_evidence': "The page embeds news items dated '29 June, 2026' and '28 June, 2026' and the banner '30th Anniversary 1 Julai 2026', so it was fetched no earlier than 2026-06-29; the file mtime is 2026-06-30. It carries no capture stamp of its own, so the date is bounded, not read.",
        'note': 'A living page: use for what TRA states on that date, not as the instrument that sets a rate.',
        'superseded': False,
    },
    'tra/tra_vat_registration_sw.html': {
        'kind': 'portal',
        'edition': 'capture of the tra.go.tz Swahili VAT page (registration section) made on or after 2026-06-29 and before 2026-07-01 (local file mtime 2026-06-30T13:46:34Z)',
        'edition_evidence': "Same embedded news items ('29 June, 2026', '28 June, 2026') and '30th Anniversary 1 Julai 2026' banner as the withholding page; file mtime 2026-06-30. Carries no capture stamp of its own, so the date is bounded, not read.",
        'note': 'A living page: it pre-dates the VAT threshold and rate instruments read later; use GN 448Y of 2023 and the Finance Acts for any figure.',
        'superseded': False,
    },
    'osha/osha_faq_full.html': {
        'kind': 'portal',
        'edition': 'capture of the OSHA (osha.go.tz) Swahili FAQ page, 17 questions, local file mtime 2026-06-30T13:22:37Z',
        'edition_evidence': "The page body has no date or year at all (footer: 'Copyright (c) Occupational Safety and Health Authority'); the only date evidence is the local file mtime, 2026-06-30. Item 17 states that OSHA pays no compensation and refers to WCF.",
        'note': 'No document date: weakest tier. Not a source for any OSH Act section number or threshold.',
        'superseded': False,
    },
    'brela/brela_faq_official.pdf': {
        'kind': 'portal',
        'edition': "BRELA 'Maswali yanayoulizwa mara kwa mara' booklet (Wizara ya Uwekezaji, Viwanda na Biashara), undated; printed no earlier than mid-2022; local file mtime 2026-06-30T13:23:57Z",
        'edition_evidence': "The booklet has no edition or date on its pages. It refers to 'kabla ya tarehe 01 Julai 2022' as a past deadline for the annual-return form 14b, and so was written after that date. The capture date is the local file mtime only.",
        'note': 'Undated booklet: its fees and procedures may pre-date the BRELA schedule captured 2026-10-06 and 2026-12-05; never settle a figure from it.',
        'superseded': False,
    },
}

# Files whose edition is simply "the capture", with no in-document marker to quote. Declared as
# a CLASS rather than individually, because inventing a per-file date we do not have would be
# worse than saying plainly that we do not have one.
UNDATED_PORTAL_CAPTURE = (
    "A portal/press capture with no edition or date marker in the document. The honest edition "
    "is 'whenever this was fetched', and that is NOT recorded anywhere -- so it may not be used "
    "to settle a figure on its own. Capture provenance was not kept when these were saved; "
    "re-fetch with a dated record if one of them needs to carry a claim.")


def _hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _walk():
    out = []
    for root, _, files in os.walk(ROOT):
        for f in sorted(files):
            if f in (".gitkeep", "MANIFEST.json"):
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, ROOT).replace("\\", "/")
            out.append((rel, full))
    return sorted(out)


def kept_capture(old, sha, mtime):
    """The recorded capture time of a file whose bytes are unchanged. A fresh clone gives every file a new mtime: rebuilding from one must not overwrite the only capture-date evidence (it did, once, on 2026-12-29; caught before the commit)."""
    return old["captured_local_mtime_utc"] if old and old.get("sha256") == sha else mtime


def build():
    entries = {}
    old = load_manifest()["files"] if os.path.exists(MANIFEST) else {}
    for rel, full in _walk():
        d = DECLARED.get(rel)
        size = os.path.getsize(full)
        # THE LOCAL MTIME IS THE ONLY CAPTURE-DATE EVIDENCE MOST OF THESE HAVE, and it lives on
        # one laptop. Committing it into the manifest is the whole point: it is the difference
        # between "fetched at some time" and a date the next reader can reason about. It also
        # exposed that brela_ada_kampuni_v2.html was fetched 12 HOURS after its sibling and
        # returned identical bytes -- a genuine re-fetch that found no change, not a mislabel.
        entries[rel] = {
            "sha256": _hash(full),
            "bytes": size,
            "captured_local_mtime_utc": kept_capture(old.get(rel), _hash(full), __import__("datetime").datetime.utcfromtimestamp(
                os.path.getmtime(full)).strftime("%Y-%m-%dT%H:%M:%SZ")),
            "kind": d["kind"] if d else "portal",
            "edition": d["edition"] if d else "UNDECLARED",
            "edition_evidence": d["edition_evidence"] if d else UNDATED_PORTAL_CAPTURE,
            "superseded": bool(d and d.get("superseded")),
        }
        for opt in ("superseded_by", "do_not_verify_against", "note", "source_url", "edition_risk"):
            if d and d.get(opt):
                entries[rel][opt] = d[opt]
    payload = {
        "_what": "Edition manifest for every cached source document. An edition is a property "
                 "of the DOCUMENT, read from it and quoted -- never inferred from a filename.",
        "_why": "fine_limit said TZS 100,000 because it was read from nssf_act_cap50.pdf, which "
                "is R.E.2015. Checking a citation against a cached PDF CAN CERTIFY AN ERROR "
                "when the edition renumbered: Cap.50's offences clause is s.72 in R.E.2015 and "
                "s.76 in R.E.2023, and R.E.2015's s.76 is a different provision entirely.",
        "_contract": "Any check that reads a cached source MUST call assert_edition(path, "
                     "expected) first. A file whose edition is UNDECLARED may not be used to "
                     "settle a figure.",
        "_generated_by": "scripts/check_source_editions.py --build",
        "counts": {
            "files": len(entries),
            "declared": sum(1 for e in entries.values() if e["edition"] != "UNDECLARED"),
            "undeclared": sum(1 for e in entries.values() if e["edition"] == "UNDECLARED"),
            "superseded": sum(1 for e in entries.values() if e["superseded"]),
        },
        "files": entries,
    }
    with io.open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return payload


def load_manifest():
    with io.open(MANIFEST, encoding="utf-8") as fh:
        return json.load(fh)


def assert_edition(path, expected):
    """THE CONTRACT. Call this BEFORE reading a cached source to settle anything.

    `path` may be absolute, repo-relative, or relative to data/source_documents/.
    Raises AssertionError if the file is unknown, if its bytes no longer match the manifest
    (someone swapped the file under its name), or if the declared edition does not contain
    `expected`.
    """
    man = load_manifest()["files"]
    norm = str(path).replace("\\", "/")
    for cand in (norm, norm.split("data/source_documents/")[-1]):
        if cand in man:
            rel = cand
            break
    else:
        raise AssertionError(
            f"{path} is not in the source manifest. An undeclared cached source has no known "
            f"edition, and an unknown edition is how the fine_limit 100x error happened. Add it "
            f"to DECLARED in scripts/check_source_editions.py, with the edition QUOTED from the "
            f"document.")
    entry = man[rel]
    full = os.path.join(ROOT, rel)
    actual = _hash(full)
    assert actual == entry["sha256"], (
        f"{rel} no longer matches the manifest (sha256 {actual[:12]} vs {entry['sha256'][:12]}) "
        f"-- the FILE CHANGED UNDER ITS NAME, so its declared edition is not a claim about "
        f"these bytes. Re-read the document and rebuild the manifest before using it.")
    assert expected.lower() in entry["edition"].lower(), (
        f"{rel} is edition {entry['edition']!r}, not {expected!r}.\n"
        f"  evidence: {entry['edition_evidence']}\n"
        + (f"  ⛔ {entry['do_not_verify_against']}\n"
           if entry.get("do_not_verify_against") else "")
        + "Reading a renumbered edition returns a CONFIDENT WRONG confirmation, not an error.")
    return entry


def check():
    if not os.path.exists(MANIFEST):
        print("[FATAL] no MANIFEST.json -- run with --build")
        return 2
    man = load_manifest()
    declared_files = man["files"]
    on_disk = {rel for rel, _ in _walk()}
    problems = []

    for rel in sorted(on_disk - set(declared_files)):
        problems.append(("UNMANIFESTED", rel, "present on disk, absent from the manifest"))
    for rel in sorted(set(declared_files) - on_disk):
        problems.append(("MISSING", rel, "in the manifest, absent from disk"))
    for rel in sorted(on_disk & set(declared_files)):
        actual = _hash(os.path.join(ROOT, rel))
        if actual != declared_files[rel]["sha256"]:
            problems.append(("CHANGED", rel,
                             f"sha256 {actual[:12]} != manifest {declared_files[rel]['sha256'][:12]}"))

    undeclared = sorted(r for r, e in declared_files.items() if e["edition"] == "UNDECLARED")
    superseded = sorted(r for r, e in declared_files.items() if e["superseded"])

    print(f"source documents: {len(on_disk)}")
    print(f"  edition declared : {len(declared_files) - len(undeclared)}")
    print(f"  UNDECLARED       : {len(undeclared)}  (may NOT settle a figure on their own)")
    print(f"  SUPERSEDED       : {len(superseded)} -> {superseded}")
    if problems:
        print("\nPROBLEMS:")
        for kind, rel, why in problems:
            print(f"  [{kind}] {rel}: {why}")
        return 1
    print("\nMANIFEST OK -- every cached source accounted for and unchanged.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    a = ap.parse_args()
    if a.build:
        p = build()
        print(json.dumps(p["counts"], indent=2))
        print(f"[built] {MANIFEST}")
        return 0
    return check()


if __name__ == "__main__":
    sys.exit(main())
