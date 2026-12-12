# -*- coding: utf-8 -*-
"""Apply the founder-approved business-licence / council-levy statement batch (2026-12-12; docs/answer_statements/business_licence_batch_2026_12_12.md, statements 1-15, with the founder's ONE change: every
statement is MAINLAND ONLY, Cap.101 and Cap.290 apply to Tanzania Bara, and the two rate statements say "(Tanzania Bara)").

What this does, idempotently:
  1. appends 15 LOCKED FACTS to scripts/locked_facts.json (textual append: the file is CRLF and not json.dump-stable), tagged `jurisdiction: mainland`;
  2. registers them in scripts/precompute_rag_embeddings.py as `_COVERAGE_NEW_KEYS` (emitted AFTER the group passages, so no served row number moves) with a CONCISE_BILINGUAL_FACTS row equal to the approved statement;
  3. adds BATCH_11 to scripts/qwen17/answer_statements.py and records the founder's approval of each exact text in docs/answer_statements/approvals.json (pinned by sha256).
THE LIVE SERVED INDEX AND THE LIVE SYSTEM ARE NOT TOUCHED (founder, 2026-12-12): the served rows join the held regen package (docs/regen_pending.md) and the deploy plan (docs/deploy_plan_post_training.md).
    python scripts/apply_business_licence_facts_2026_12_12.py"""
import hashlib
import io
import json
import os
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BLA = "Business Licensing Act Cap.101 R.E.2023 (data/source_documents/brela/business_licensing_act_cap101_re2023.pdf, edition asserted in MANIFEST.json)"
LGFA = "Local Government Finances Act Cap.290 R.E.2023 (data/source_documents/general/local_government_finance_act_cap290_re2023_tra.pdf, sha256 51fe55f6b349..., edition asserted) AS AMENDED by Finance Act 2025 Part XVI (tra/finance_act_2025_no11.pdf, in operation 1 July 2025)"

# key -> (statement, source and section, English summary, wrong_patterns)
FACTS = {
    "business_licence_who_needs": (
        "Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.",
        BLA + " s.3(1)(a)-(f), s.4(1)", "Anyone carrying on business on the Mainland needs a valid business licence for it, tied to the place named in it; exempt: farming and livestock (incl. selling own farm produce), liquor with a liquor licence, mining with a mining licence, businesses with no licence fee in the Schedule.",
        ["kilimo kinahitaji leseni ya biashara", "kila mtu anayeuza mazao yake ya shamba anahitaji leseni"]),
    "business_licence_one_per_place": (
        "Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.",
        BLA + " s.4(2)", "A separate licence (or a subsidiary licence) is needed for each place of business.", ["leseni moja inatosha maduka yote"]),
    "business_licence_renewal_tax_clearance": (
        "Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).",
        BLA + " s.13(3)", "A renewal application must carry a TRA tax clearance certificate and evidence of paying (or exemption from) income tax.", ["kuhuisha leseni hakuhitaji tax clearance"]),
    "business_licence_late_penalty": (
        "Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.",
        BLA + " s.11(1)-(3)", "After 21 days: licence fee plus a 25% penalty on the unpaid fee, rising 2% per further 30-day period or part of one; the licensing authority may remit it.", ["adhabu ya kuchelewa leseni ni asilimia 10", "hakuna adhabu ya kuchelewa kuhuisha leseni"]),
    "business_licence_penalty_trading_without": (
        "Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa biashara ya kitaifa au kimataifa; au kifungo hadi miaka 2, au vyote viwili.",
        BLA + " s.22(1)(a) and its penalty limbs (i)(aa), (i)(bb)", "Trading without a valid licence is an offence: fine TZS 50,000-300,000 (council-licensed) or TZS 100,000-500,000 (national/international), or up to 2 years' imprisonment, or both.", ["kufanya biashara bila leseni hakuna adhabu"]),
    "business_licence_penalty_within_21_days": (
        "Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.",
        BLA + " s.22(2)", "If the offence was within 21 days of expiry or of starting, the maximum fine is TZS 10,000 (council) or TZS 50,000 (national/international).", []),
    "business_licence_group_a_brela_vs_council": (
        "Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.",
        BLA + " s.6, s.9 and the Schedule Part A; BRELA's own site lists 'Utoaji wa Leseni za Biashara kundi A'", "Group A (national and international) licences are issued by BRELA; other business licences by the council of the business area.", ["leseni zote za biashara hutolewa na brela"]),
    "business_licence_fee_paid_where": (
        "Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.",
        BLA + " s.6(3), s.8(4)", "Council licence fees are paid to the council of the area; a village business pays the Village Council.", []),
    "business_licence_display_inspection": (
        "Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.",
        BLA + " s.18(1), s.19(1)", "The licence must be displayed in a conspicuous place; an authorised officer may enter and require its production.", []),
    "business_licence_eligibility_age_other_permits": (
        "Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.",
        BLA + " s.14(a), (b)", "No licence to a person under 18, nor for a business needing another licence or permit until the applicant shows it.", ["mtu wa miaka 16 anaweza kupewa leseni ya biashara"]),
    "council_service_levy_rate_current": (
        "Ushuru wa huduma wa halmashauri (Tanzania Bara) ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025).",
        LGFA + ": s.6(1)(v), s.7(1)(z), Schedule 4(a), amended by Finance Act 2025 ss.69(b), 70(b), 72(c)", "Council service levy (Tanzania Mainland) is 0.25% of turnover net of VAT and excise duty since 1 July 2025 (was 'not exceeding 0.3 percent').",
        [r"ushuru wa huduma[^.!?]*(?:asilimia\s*0[.,]3\b|0[.,]3\s*%)", r"ushuru wa huduma[^.!?]*kikomo cha asilimia 0[.,]3", r"service levy[^.!?]*(?:0\.3\s*%|0\.3 percent)"]),
    "council_service_levy_who_pays_threshold": (
        "Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kampuni hulipa kwa halmashauri ambako tawi lipo.",
        LGFA + ": s.6(1)(v) and its proviso, s.7(1)(z) and its proviso", "Service levy is payable by corporate entities and any person with a business licence whose annual turnover exceeds TZS 4,000,000; a branch pays to the council where it is located.", []),
    "council_service_levy_non_corporate_schedule_conflict_current": (
        "Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma, ingawa kifungu cha msingi kinamtaja pia mtu mwenye leseni ya biashara na mauzo yanayozidi TZS 4,000,000; sheria inagongana. Uliza halmashauri yako na omba jibu kwa maandishi.",
        LGFA + ": Schedule 4(a) (third column) against s.6(1)(v) / s.7(1)(z)", "The Act's Schedule still lists non-corporate entities as exempt from the service levy while the main text covers any licensed person with annual turnover over TZS 4,000,000: an internal conflict; ask the council in writing.", []),
    "council_service_levy_in_lieu_of_produce_cess": (
        "Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).",
        LGFA + ": s.17(7) (R.E.2023 numbering; s.16(7) in R.E.2019)", "A corporate entity paying the service levy is not liable to produce cess; the levy is payable in lieu of industrial cess.", []),
    "council_hotel_levy_rate_current": (
        "Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.",
        LGFA + ": s.6(1)(q), s.7(1)(t), s.8(1)(l), each amended by Finance Act 2025 ss.69(a), 70(a), 71", "Hotel levy (Tanzania Mainland) is 2% of the guest-house charge paid by a guest since 1 July 2025 (was 10%).",
        [r"ushuru wa hoteli[^.!?]*asilimia 10\b", r"hotel levy[^.!?]*(?:10\s*%|ten per ?cent)"]),
}
KEYS = list(FACTS)
DATE = "2026-12-12"


def _sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def _entry(key):
    stmt, src, en, wrong = FACTS[key]
    return {"fact": stmt, "correct_value": en, "wrong_patterns": wrong, "primary_source": src,
            "verified_by": "Primary text read by Claude Code on 2026-12-12 (editions asserted in data/source_documents/MANIFEST.json; the amending Finance Acts read forward from the consolidation, R28/R29); the statement was approved by the founder on 2026-12-12 (docs/answer_statements/business_licence_batch_2026_12_12.md, approved with the Mainland-only change).",
            "status": "CONFIRMED", "jurisdiction": "mainland", "effective_date": "1 July 2025" if key in ("council_service_levy_rate_current", "council_hotel_levy_rate_current") else "in force",
            "verified_as_at": DATE,
            "_note": "MAINLAND ONLY: Cap.101 and Cap.290 apply to Tanzania Bara; Zanzibar has its own laws (including its own hotel levy law). A Zanzibar question must NOT be answered from this fact (audit A13)."}


def main():
    p = os.path.join(REPO, "scripts", "locked_facts.json")
    raw = io.open(p, encoding="utf-8", newline="").read()
    have = json.loads(raw)
    add = [k for k in KEYS if k not in have]
    if add:
        assert raw.rstrip().endswith("}")
        body = raw.rstrip()[:-1].rstrip()
        chunks = []
        for k in add:
            txt = json.dumps({k: _entry(k)}, indent=2, ensure_ascii=False)[2:-2]          # strip the outer braces
            chunks.append(txt.replace("\n", "\r\n"))
        raw = body + ",\r\n" + ",\r\n".join(chunks) + "\r\n}"
        io.open(p, "w", encoding="utf-8", newline="").write(raw)
        json.loads(raw)
    # 2. the served-row registration (NOT served until the held regen package)
    pp = os.path.join(REPO, "scripts", "precompute_rag_embeddings.py")
    s = io.open(pp, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    if "business_licence_who_needs" not in s:
        s = s.replace("_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('zanzibar_individual_income_tax_same_bands',)",
                      "_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('zanzibar_individual_income_tax_same_bands',)" + nl +
                      "# 2026-12-12 (founder-approved business-licence batch, Mainland only): 15 new rows AFTER every existing one, so no row number moves. NOT served until the held regen package (docs/regen_pending.md)." + nl +
                      "_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + (" + ", ".join(repr(k) for k in KEYS) + ",)", 1)
        anchor = "CONCISE_BILINGUAL_FACTS = {"
        assert s.count(anchor) == 1
        rows = nl.join("    %r: %r," % (k, FACTS[k][0]) for k in KEYS)
        s = s.replace(anchor, anchor + nl + "    # 2026-12-12 business-licence batch (founder-approved texts, Mainland only): the served row IS the approved statement" + nl + rows, 1)
        io.open(pp, "w", encoding="utf-8", newline="").write(s)
    # 3. BATCH_11 + approvals
    ap = os.path.join(REPO, "scripts", "qwen17", "answer_statements.py")
    a = io.open(ap, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in a else "\n"
    if "BATCH_11" not in a:
        block = "BATCH_11 = {" + nl + nl.join("    %r: (%r, %r)," % (k, FACTS[k][0], "founder-approved 2026-12-12 with the Mainland-only change; source: " + FACTS[k][1][:160]) for k in KEYS) + nl + "}" + nl + nl
        anchor = "# Founder waiver (2026-12-08)"
        assert a.count(anchor) == 1
        a = a.replace(anchor, block + anchor, 1)
        a = a.replace('"10": BATCH_10}', '"10": BATCH_10, "11": BATCH_11}')
        io.open(ap, "w", encoding="utf-8", newline="").write(a)
    sp = os.path.join(REPO, "scripts", "qwen17", "statement_rows.py")
    t = io.open(sp, encoding="utf-8", newline="").read()
    t = t.replace('"10": AS.BATCH_10}', '"10": AS.BATCH_10, "11": AS.BATCH_11}')
    io.open(sp, "w", encoding="utf-8", newline="").write(t)
    stp = os.path.join(REPO, "scripts", "qwen17", "statements_status.py")
    t = io.open(stp, encoding="utf-8", newline="").read()
    t = t.replace('"BATCH_09", "BATCH_10")', '"BATCH_09", "BATCH_10", "BATCH_11")')
    io.open(stp, "w", encoding="utf-8", newline="").write(t)
    apv = os.path.join(REPO, "docs", "answer_statements", "approvals.json")
    d = json.load(io.open(apv, encoding="utf-8"))
    d.setdefault("11", {})
    for n, k in enumerate(KEYS, 1):
        d["11"][k] = {"by": "founder", "date": DATE, "number": n, "text_sha256": _sha(FACTS[k][0]),
                      "source": "statement batch business_licence_batch_2026_12_12, founder approval 2026-12-12 ('APPROVE statements 1-15 with ONE change: every statement is Mainland-only; where a statement states a rate (11, 15) add (Tanzania Bara)'). Recorded in this file on 2026-12-12 at the founder's instruction, pinned to the text of that date."}
    io.open(apv, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("facts added:", len(add), "| keys:", len(KEYS))


if __name__ == "__main__":
    main()
