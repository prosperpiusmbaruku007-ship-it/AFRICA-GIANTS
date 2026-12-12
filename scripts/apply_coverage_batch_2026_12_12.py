# -*- coding: utf-8 -*-
"""Apply the founder-approved coverage statement batch (2026-12-12; docs/answer_statements/coverage_batch_2026_12_12.md, founder decisions of the same day): nine facts that had no approved statement, ten statements (education materials split in two).
Idempotent. What it does:
  1. appends ONE new locked fact (vat_exempt_education_materials_other, the second half of the split) to scripts/locked_facts.json (CRLF textual append) and registers it in scripts/precompute_rag_embeddings.py (_COVERAGE_NEW_KEYS + CONCISE_BILINGUAL_FACTS), NOT served until the held regen package;
  2. adds `"jurisdiction": "mainland"` to the eight Mainland facts (an ADDED field only: R27, nothing else in those objects is touched);
  3. adds BATCH_12 (ten statements) to scripts/qwen17/answer_statements.py, wires it into statement_rows.py / statements_status.py, and records the founder's approval of each exact text (pinned by sha256) in docs/answer_statements/approvals.json.
    python scripts/apply_coverage_batch_2026_12_12.py"""
import hashlib
import io
import json
import os
import re

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATE = "2026-12-12"
CAP148 = "VAT Act Cap.148 R.E.2023 (data/source_documents/tra/vat_act_cap148_re2023.pdf), Schedule Part I, the education-material item; Finance Act 2025 narrows 'newspapers' (sub-item 3); Finance Acts 2024 and 2026: no change (read in full 2026-12-07, docs/decisions/2026-12-07_scope_facts_r28.md)"

# key -> (statement, number in the batch file, how the founder ruled, jurisdiction)
STATEMENTS = {
    "tmda_replaces_tfda": ("Jina la sasa la mamlaka ya dawa na vifaa tiba Tanzania ni TMDA (Tanzania Medicines and Medical Devices Authority).", 1, "read-and-approved: Finance Act 2019 (Act No.8 of 2019, in operation 1 July 2019) s.25 renames the Authority in s.4 of the Tanzania Food, Drugs and Cosmetics Act Cap.219 and s.40 adds s.124A (any reference to TFDA is a reference to TMDA); text read from tra.go.tz on 2026-12-12", "mainland"),
    "paye_bands_with_examples": ("PAYE kwa mshahara wa TZS 800,000 kwa mwezi ni TZS 78,000 (TZS 68,000 kwa mshahara hadi TZS 760,000, pamoja na asilimia 25 ya TZS 40,000 inayozidi).", 2, "approved as drafted", "union"),
    "sdl_calculation_example": ("Mfano: kwa mwajiri mwenye wafanyakazi 10 au zaidi, SDL ni asilimia 3.5 ya mishahara; mfanyakazi mwenye mshahara wa TZS 600,000 kwa mwezi ni TZS 21,000, na wafanyakazi 12 wenye mshahara huo ni TZS 252,000 kwa mwezi.", 3, "approved with the founder's wording (the threshold first)", "mainland"),
    "osha_registration_before_operations": ("Sajili mahali pako pa kazi OSHA kabla ya kuanza shughuli.", 4, "read-and-approved: Occupational Health and Safety Act No.5 of 2003, Part III, s.16(1) (owner or occupier shall, before operating, be required to register) and s.16(2) (before a person occupies or uses premises as a factory or workplace, that person shall apply for registration), read from the Act's own scanned print on osha.go.tz on 2026-12-12", "mainland"),
    "presumptive_excluded_services": ("Kodi ya makadirio haitumiki kwa wataalamu huru wala watoa huduma za kitaalamu, uendeshaji, ujenzi na mafunzo; hawa hutozwa kodi kwa viwango vya kawaida vya mtu binafsi.", 5, "read-and-approved: Income Tax Act Cap.332 R.E.2023 First Schedule para 2(1)(a) ('income independent professions and providers of technical, management, construction and training services'; amendment list ends '5 of 2022 s.72'); R.E.2023 includes Act 7 of 2023; Finance Acts 2024, 2025 and 2026 read: none amends para 2(1)(a) (FA2026 s.27(a) touches sub-paragraphs (2), the Table, a new (4) and class A only)", "mainland"),
    "gn487a_shareholder_vs_operator_distinction": ("GN 487A inamkataza mgeni kufanya au kuendesha shughuli zilizoorodheshwa; kuwa mwanahisa au mwekezaji tu katika kampuni inayoendeshwa na Watanzania hakujakatazwa waziwazi, lakini mgeni anayeendesha au kusimamia biashara hiyo anahusika. Kwa mpangilio maalum, muulize mwanasheria.", 6, "approved with ONE change: 'muulize wakili wa uhamiaji' became 'muulize mwanasheria' (GN 487A is business licensing, not immigration); the hedge 'hakujakatazwa waziwazi' kept exactly, never 'ruhusiwa'", "mainland"),
    "market_dues_exemptions": ("Halmashauri hazitozi ushuru wa soko kwa wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, wala wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukidaiwa ukiwa katika kundi hilo, omba maelezo kwa maandishi.", 7, "approved as drafted", "mainland"),
    "market_dues_no_national_amount": ("Hakuna kiwango kimoja cha kitaifa cha ushuru wa soko; kiasi hupangwa na sheria ndogo za kila halmashauri na hubadilika. Uliza meneja wa soko au ofisi ya mapato ya halmashauri yako.", 8, "approved as drafted (the Cap.101 citation correction of 2026-12-12 stands)", "mainland"),
    "vat_exempt_education_materials": ("Hazina VAT: kamusi, ensaiklopidia, vitabu vilivyochapishwa na magazeti (kuanzia Sheria ya Fedha 2025, magazeti tu yanayochapishwa nchini na mwenye leseni chini ya Sheria ya Huduma za Habari).", 9, "approved as part (a) of the SPLIT of statement 9 (no length waiver; each half within 360 characters)", "mainland"),
    "vat_exempt_education_materials_other": ("Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.", 9, "approved as part (b) of the SPLIT of statement 9", "mainland"),
}
KEYS = list(STATEMENTS)
EXTRA = {"paye_bands_with_examples": ["paye_bands_monthly_2025_26"], "sdl_calculation_example": ["sdl_threshold", "sdl_rate"]}      # figures that trace to the approved band / rate / threshold facts
NEW_KEYS = ["vat_exempt_education_materials_other"]


def _sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def _new_fact():
    stmt = STATEMENTS["vat_exempt_education_materials_other"][0]
    return {"fact": stmt, "correct_value": "Children's picture, drawing and colouring books, maps and charts of the sea, examination question and answer papers, and teaching charts and diagrams are exempt from VAT (Mainland).",
            "wrong_patterns": ["vitabu vya watoto vya kuchora vinatozwa VAT", "ramani za kufundishia zinatozwa VAT"], "primary_source": CAP148,
            "verified_by": "Primary text read by Claude Code on 2026-12-07 (R28 scope read, all Finance Acts 2024-2026 checked for the item) and re-checked 2026-12-12 for 'examination question papers'; the founder approved the split statement on 2026-12-12.",
            "status": "CONFIRMED", "jurisdiction": "mainland", "effective_date": "in force", "verified_as_at": DATE,
            "_note": "MAINLAND ONLY: the VAT Act Cap.148 applies to Tanzania Bara. Second half of the split of the education-materials statement (the first half is vat_exempt_education_materials)."}


def main():
    p = os.path.join(REPO, "scripts", "locked_facts.json")
    raw = io.open(p, encoding="utf-8", newline="").read()
    have = json.loads(raw)
    add = [k for k in NEW_KEYS if k not in have]
    if add:
        body = raw.rstrip()[:-1].rstrip()
        chunks = [json.dumps({k: _new_fact()}, indent=2, ensure_ascii=False)[2:-2].replace("\n", "\r\n") for k in add]
        raw = body + ",\r\n" + ",\r\n".join(chunks) + "\r\n}"
        io.open(p, "w", encoding="utf-8", newline="").write(raw)
    # jurisdiction tag: an ADDED field on the existing Mainland facts (R27: nothing else in the object changes)
    raw = io.open(p, encoding="utf-8", newline="").read()
    tagged = 0
    for k in KEYS:
        if k in NEW_KEYS or STATEMENTS[k][3] != "mainland":
            continue
        i = raw.index('\n  "%s": {' % k) if ('\n  "%s": {' % k) in raw else raw.index('\r\n  "%s": {' % k)
        j = raw.index("{", i)
        end = raw.index("\n  }", j)
        block = raw[j:end]
        if '"jurisdiction"' in block:
            continue
        eol = "\r\n" if raw[j:j + 400].find("\r\n") >= 0 else "\n"
        last = block.rstrip()
        new_block = last + "," + eol + '    "jurisdiction": "mainland"'
        raw = raw[:j] + new_block + raw[j + len(last):]
        tagged += 1
    io.open(p, "w", encoding="utf-8", newline="").write(raw)
    json.loads(raw)
    # served-row registration (NOT served until the held regen package)
    pp = os.path.join(REPO, "scripts", "precompute_rag_embeddings.py")
    s = io.open(pp, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    if "vat_exempt_education_materials_other" not in s:
        anchor = "_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('business_licence_who_needs'"
        i = s.index(anchor)
        j = s.index(nl, i)
        s = s[:j] + nl + "# 2026-12-12 (founder-approved coverage batch): ONE new row AFTER every existing one, so no row number moves. NOT served until the held regen package (docs/regen_pending.md)." + nl + "_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('vat_exempt_education_materials_other',)" + s[j:]
        anchor2 = "CONCISE_BILINGUAL_FACTS = {"
        s = s.replace(anchor2, anchor2 + nl + "    # 2026-12-12 coverage batch (founder-approved split of the education-materials statement): the served row IS the approved statement" + nl + "    %r: %r," % ("vat_exempt_education_materials_other", STATEMENTS["vat_exempt_education_materials_other"][0]), 1)
        io.open(pp, "w", encoding="utf-8", newline="").write(s)
    # BATCH_12 + wiring + approvals
    ap = os.path.join(REPO, "scripts", "qwen17", "answer_statements.py")
    a = io.open(ap, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in a else "\n"
    if "BATCH_12" not in a:
        block = "BATCH_12 = {" + nl + nl.join("    %r: (%r, %r%s)," % (k, STATEMENTS[k][0], "founder-approved 2026-12-12 (" + STATEMENTS[k][2][:150] + ")", (", %r" % (EXTRA[k],)) if k in EXTRA else "") for k in KEYS) + nl + "}" + nl + nl
        anchor = "# Founder waiver (2026-12-08)"
        assert a.count(anchor) == 1
        a = a.replace(anchor, block + anchor, 1)
        a = a.replace('"11": BATCH_11}', '"11": BATCH_11, "12": BATCH_12}')
        io.open(ap, "w", encoding="utf-8", newline="").write(a)
    sp = os.path.join(REPO, "scripts", "qwen17", "statement_rows.py")
    t = io.open(sp, encoding="utf-8", newline="").read()
    t = t.replace('"11": AS.BATCH_11}', '"11": AS.BATCH_11, "12": AS.BATCH_12}')
    io.open(sp, "w", encoding="utf-8", newline="").write(t)
    stp = os.path.join(REPO, "scripts", "qwen17", "statements_status.py")
    t = io.open(stp, encoding="utf-8", newline="").read()
    t = t.replace('"BATCH_10", "BATCH_11")', '"BATCH_10", "BATCH_11", "BATCH_12")')
    io.open(stp, "w", encoding="utf-8", newline="").write(t)
    apv = os.path.join(REPO, "docs", "answer_statements", "approvals.json")
    d = json.load(io.open(apv, encoding="utf-8"))
    d.setdefault("12", {})
    for k in KEYS:
        txt, n, how, _j = STATEMENTS[k]
        d["12"][k] = {"by": "founder", "date": DATE, "number": n, "text_sha256": _sha(txt), "source": "statement batch coverage_batch_2026_12_12, founder decision 2026-12-12: " + how}
    io.open(apv, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("new facts:", len(add), "| jurisdiction tags added:", tagged, "| statements:", len(KEYS))


if __name__ == "__main__":
    main()
