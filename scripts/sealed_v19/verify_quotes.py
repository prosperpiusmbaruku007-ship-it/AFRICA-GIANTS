# -*- coding: utf-8 -*-
"""Sealed answer set v19: verify that EVERY gold's quoted primary-source line appears in the cached source text (edition asserted FIRST, R-section-4 contract).
Reads the PRIVATE items file (path argument; never in git). Writes nothing but a report to stdout; exit 1 if any quote fails or any edition assertion fails.
    python -X utf8 scripts/sealed_v19/verify_quotes.py <items.jsonl>
Each item carries: src (a key of SOURCES), source_line (the verbatim quote), section (the provision), and optionally src2/source_line2. Text is extracted the same way for every run (pypdf for PDFs, tag-stripped text for the HTML captures) and both sides are normalised (NFKC, case, whitespace, dashes, quotes, list bullets).
A source whose manifest edition is UNDECLARED cannot settle a figure alone: such items are COUNTED and listed, not failed (the founder sees the number)."""
import html, json, os, re, sys, unicodedata
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
SD = os.path.join(REPO, "data", "source_documents")
SOURCES = {
    "GLANCE": ("tra/tra_taxes_and_duties_at_a_glance_2025_26.pdf", "Taxes and Duties at a Glance 2025/26"),
    "VATACT": ("tra/vat_act_cap148_re2023.pdf", "R.E. 2023"), "ITA": ("tra/income_tax_act_cap332_re2023.pdf", "R.E. 2023"),
    "TAA": ("tra/tax_administration_act_cap438_re2023.pdf", "R.E. 2023"), "NSSFACT": ("nssf/nssf_act_cap50_re2023.pdf", "R.E. 2023"),
    "WCA": ("wcf/wca_cap263_re2023_osg.pdf", "R.E. 2023"), "GN185": ("wcf/gn185_2016_workers_compensation_regulations.pdf", "GN No. 185"),
    "ELRA": ("elra/ELRA_Cap366_2025-03-14.pdf", "14 March 2025"), "GN605A": ("labour/gn605a_2025_kazi_go_tz_official.pdf", "GN No. 605A"),
    "GN487A": ("immigration/gn487a_official_gazette.pdf", "GN No. 487A"), "COMPANIES": ("brela/companies_act_cap212_re2023.pdf", "R.E. 2023"),
    "BLA": ("brela/business_licensing_act_cap101_re2023.pdf", "R.E. 2023"), "FA2025": ("tra/finance_act_2025_no11.pdf", "Finance Act 2025"),
    "FA2026": ("tra/finance_act_2026_no2.pdf", "Finance Act 2026"), "FA2024": ("tra/finance_act_2024_no6.pdf", "Finance Act 2024"),
    "GN448Y": ("tra/gn448y_2023_vat_general_amendment_regulations.pdf", "GN No. 448Y"), "GN352J": ("tra/gn352j_2025_tax_administration_general_amendment_regulations.pdf", "GN No. 352J"),
    "LGFA": ("general/local_government_finance_act_cap290_re2023_tra.pdf", "R.E. 2023"), "VETA": ("tra/veta_act_cap82_re2023.pdf", "R.E. 2023"),
    "TRAVAT": ("tra/tra_vat_page_2026_11_16.html", "tra.go.tz/page/value-added-tax-vat"), "TRAINC": ("tra/tra_income_tax_for_individuals_2026_12_04.html", "income-tax-for-individuals"),
    "TRASDL": ("tra/tra_sdl_page_sw_2026_11_23.html", "skills-development-levy"), "WCFCON": ("wcf/wcf_contribution_2026_11_24.html", "captured 2026-11-24"),
    "NSSFPAY": ("nssf/nssf_go_contributions.html", "payment-of-contributions"), "BRELACOMP": ("brela/brela_ada_kampuni_20261205T193934Z.html", "live capture"),
    "BRELANAME": ("brela/brela_ada_majina_20261206.html", "Ada za Majina"), "BRELATM": ("brela/brela_ada_alama_20261207T234115Z.html", "live capture"),
    "BRELAPAT": ("brela/brela_ada_hataza_20261207T234129Z.html", "live capture"), "OSHAFAQ": ("osha/osha_faq_full.html", None),
    "OSHAMAS": ("osha/osha_maswali.html", None), "TRAWHT": ("tra/tra_withholding_tax_sw.html", None), "TRAVATREG": ("tra/tra_vat_registration_sw.html", None),
}
_cache = {}
def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-").replace("•", " ").replace("", " ")
    s = re.sub(r"[­​]", "", s)
    return re.sub(r"\s+", " ", s).strip()
def text_of(key):
    if key in _cache: return _cache[key]
    rel = SOURCES[key][0]; p = os.path.join(SD, rel)
    if rel.endswith(".pdf"):
        import pypdf
        t = "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(p).pages)
    else:
        t = open(p, encoding="utf-8", errors="ignore").read()
        t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t); t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t)
    _cache[key] = norm(t); return _cache[key]
def main(path):
    from check_source_editions import assert_edition, load_manifest
    man = load_manifest()["files"]
    items = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    bad, undeclared, n = [], [], 0
    for it in items:
        for sfx in ("", "2"):
            key = it.get("src" + sfx); q = it.get("source_line" + sfx)
            if not key: continue
            n += 1
            rel, ed = SOURCES[key]
            if ed is None or str(man.get(rel, {}).get("edition", "")).startswith("UNDECLARED"):
                undeclared.append((it["id"], key))
            else:
                try: assert_edition(rel, ed)
                except Exception as e: bad.append((it["id"], key, "EDITION: %s" % str(e)[:120])); continue
            if not it.get("section"): bad.append((it["id"], key, "NO SECTION")); continue
            if norm(q) not in text_of(key): bad.append((it["id"], key, "QUOTE NOT FOUND: " + q[:90]))
    noscope = [it["id"] for it in items if not it.get("src") and it.get("no_source_reason")]
    nosrc_bad = [it["id"] for it in items if not it.get("src") and not it.get("no_source_reason")]
    for i in nosrc_bad: bad.append((i, "-", "NO SOURCE AND NO no_source_reason"))
    print("items %d, quotes checked %d, failures %d, undeclared-source quotes %d, scope-only items (no source, reason recorded) %d" % (len(items), n, len(bad), len(undeclared), len(noscope)))
    for b in bad: print("FAIL", *b)
    for u in undeclared: print("UNDECLARED", *u)
    return 1 if bad else 0
if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
