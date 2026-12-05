# -*- coding: utf-8 -*-
"""ANSWER STATEMENTS for the 191 PENDING_TEACHER facts (founder, 2026-12-05): ONE short Swahili statement per fact, WhatsApp length, figure first, no history, no section numbers, no authority line, every figure
traceable to the fact. DRAFTS: NOT USED by the dataset or by production until the founder approves a batch (advisor reviews each batch from GitHub first). Rendered to docs/answer_statements/batch_NN.md.
    python scripts/qwen17/answer_statements.py 01"""
import io
import json
import os
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precompute_rag_embeddings as P  # noqa: E402
import topics as T  # noqa: E402

_T, _K, _ = P.build_fact_texts()
ROW = dict(zip(_K, _T))
FACTS = json.load(io.open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
FACTS = FACTS.get("facts", FACTS)

# key -> (swahili statement, note or "")
BATCH_01 = {
    "paye_band_2_rate": ("Kiwango cha PAYE cha mabano ya pili ni asilimia 8 ya mapato kuanzia TZS 270,001 hadi TZS 520,000 kwa mwezi.", ""),
    "paye_penalty_rate": ("Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, au alama 5 kwa mtu binafsi au alama 15 kwa kampuni, kinachozidi.", "from the Swahili index row"),
    "paye_p9_deadline": ("Cheti cha mwaka cha mapato ya ajira yaliyozuiwa kodi kinatolewa ifikapo tarehe 30 Januari ya mwaka unaofuata.", "the fact's 'P9 is Kenyan' remark is a rebuttal and is not carried"),
    "sdl_full_name": ("SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi.", "the Swahili name is the one approved in card_001"),
    "nssf_retirement_age": ("Umri wa kustaafu wa NSSF ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 kufikia umri huo na aliyechangia angalau miezi 180. Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango.", ""),
    "vat_reduced_rates": ("Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT.", "the fact's 16% carve-out is OMITTED on purpose: card_022 / R28 record that its application awaits a Commissioner General notice"),
    "vat_withholding_goods": ("VAT ya zuio kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 15 iliyobaki ya VAT ya asilimia 18.", ""),
    "gn487a_nature": ("GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya.", "the fact's 'NOT about immigration' remark is a rebuttal and is not carried"),
    "gn487a_effective_date": ("GN 487A ilianza kutumika tarehe 28 Julai 2025.", ""),
    "gn487a_penalty_noncitizen": ("Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa.", "from the Swahili index row (the Order: fine OR imprisonment, with revocation added)"),
    "gn487a_penalty_citizen_facilitator": ("Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3.", "from the Swahili index row"),
    "gn487a_license_lending_is_facilitation": ("Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN 487A; raia anayefanya hivyo anaadhibiwa kama msaidizi wa mgeni.", "from the Swahili index row"),
    "gn605a_average_increase": ("Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 358,322 kwa mwezi.", "the fact's earlier (revoked 2022) average is NOT quoted (R5)"),
    "royalties_wht_rate": ("Zuio la kodi la mirabaha ni asilimia 15 kwa wakazi na wasio wakazi. Mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10; mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania ni asilimia 5.", ""),
    "provisional_tax_instalments": ("Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.", "from the Swahili index row"),
    "minimum_turnover_tax": ("Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025. Haitumiki kwa kampuni za kilimo, afya na elimu, wala kampuni za usindikaji chai hadi Juni 2027.", "the earlier 0.5% is NOT carried (history)"),
    "commissioner_objection_deadline": ("Kamishna wa TRA anapaswa kuamua pingamizi ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa.", ""),
    "trab_appeal_two_steps": ("Rufaa kwa TRAB ina hatua mbili: notisi ya nia ndani ya siku 30, kisha taarifa ya rufaa ndani ya siku 45.", ""),
    "objection_deposit_requirement": ("Kabla pingamizi la kodi halijakubaliwa, mlipakodi hulipa kiasi kikubwa zaidi kati ya kodi isiyopingwa au theluthi moja ya kodi iliyokadiriwa, ndani ya siku 30 zilezile za kuwasilisha pingamizi.", "section numbers of the Act are not carried (R44)"),
    "objection_extension_statutory_right": ("Kuongezewa muda wa siku 30 za pingamizi ni haki ya kisheria; omba ndani ya siku 7 kabla muda haujaisha.", ""),
    "permit_class_b_employed": ("Kibali cha ukazi Class B ni cha wageni walioajiriwa na kampuni.", ""),
    "permit_class_a_investor": ("Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.", ""),
    "permit_class_c_categories": ("Kibali cha ukazi Class C ni cha watafiti, wastaafu, wamisionari, waliokuwa waajiriwa wanaomaliza mambo yao, wanaopata matibabu, wajitolea, wanafunzi wa mafunzo kwa vitendo, wanaohusika mahakamani, wanunuzi wa mali isiyohamishika na makundi mengine yanayofanana.", ""),
    "corporate_tax_rate": ("Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE zenye angalau asilimia 25 ya hisa kwa umma hulipa asilimia 25 kwa miaka mitatu tangu kuorodheshwa.", "from the Swahili index row"),
    "wht_deadline": ("Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.", ""),
    "loss_carryforward_finance_act_2024": ("Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara (Sheria ya Fedha 2024).", ""),
    "brela_share_transfer_legal_effect": ("Uhamisho wa hisa usiojulishwa BRELA unaweza kukosa nguvu ya kisheria dhidi ya wahusika wengine.", ""),
    "paye_all_bands_sequence": ("Mabano ya PAYE kwa mwezi: asilimia 0 hadi TZS 270K; asilimia 8 kwa TZS 270K-520K; asilimia 20 kwa TZS 520K-760K; asilimia 25 kwa TZS 760K-1M; asilimia 30 juu ya TZS 1M.", "uses the fact's own K/M notation so every figure traces"),
    "paye_nonresident_flat_rate": ("Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho.", "the fact's paragraph numbers are not carried"),
    "brela_striking_off_non_filing": ("Kampuni isiyowasilisha ritani za mwaka inaweza kuhesabiwa haifanyi kazi na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa. Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.", "from the Swahili index row; the chapter number is not carried (R44)"),
    "wcf_disease_reporting_deadline": ("Ugonjwa wa kazini huripotiwa kwa hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu agunduliwe, kisha mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa. Kifo kazini kiripotiwe WCF ndani ya miezi 12, na madai ya fidia yawasilishwe ndani ya miezi 12.", "regulation numbers are not carried"),
    "gn605a_increment_range": ("Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.", ""),
    "rent_wht_rate": ("Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango kabla ya kumlipa mwenye nyumba, kwa mkazi na kwa asiye mkazi.", "from the Swahili index row; the fact has no status field (R29): read `verified_by`"),
    "wcf_accident_reporting": ("Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa au ajue ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi.", "R2 stricter-deadline rule: 'siku 7' (Act) over 'siku 7 za kazi' (Regulation) for the employer's report; the fact has no status field (R29)"),
    "osha_registration_threshold_b004": ("Kila mwajiri anasajili mahali pa kazi na OSHA; sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.", "from the Swahili index row"),
    "dse_25_rate_three_years_only": ("Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.", ""),
    "gn487a_transitional_provision": ("Wasio raia wenye leseni halali tarehe 28 Julai 2025 wanaruhusiwa kuendelea hadi leseni itakapoisha; hakuna kuhuisha, na hakuna leseni mpya kwa shughuli zilizokatazwa.", ""),
    "efd_threshold_tzs_11m": ("Mashine ya EFD haina kizingiti cha mauzo kwa mwaka.", "the fact's rebuttals of TZS 200,000,000 and TZS 11,000,000 are not carried (R2)"),
    "efd_not_every_business": ("Kila biashara inatakiwa kutumia mashine ya EFD kwa kawaida, bila kujali kiasi cha mauzo na hata bila namba ya VAT; msamaha ni kwa taarifa rasmi ya TRA inayokutaja wewe au kundi lako tu.", "from the Swahili index row; the fact has no status field (R29)"),
    "efd_receipt_per_transaction_no_minimum": ("Kila muamala unahitaji risiti ya mashine ya EFD, bila kujali kiasi; hakuna kiwango cha chini. Kuandika kwa mkono kunaruhusiwa tu kwa aliyeondolewa na taarifa rasmi ya TRA.", "from the Swahili index row; the fact has no status field (R29)"),
    "vat_withholding_remittance_deadline": ("VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.", "the fact's earlier 20th-of-month rule is NOT carried (history)"),
}

_SECTION = re.compile(r"\b(?:kifungu|vifungu|section|sec\.|s\.)\s*\d", re.I)
_AUTH = re.compile(r"thibitisha|\.go\.tz|\.or\.tz", re.I)
_REBUT = re.compile(r"\bsi\s+(?:TZS\s+|asilimia\s+)?\d|\bsi\s+sahihi\b|\bilikuwa\b|\bzamani\b|\bawali\b|ilibadilishwa|ilishusha|hakujawahi|\bsi\s+kweli\b", re.I)
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def nums(s):
    return {n.replace(",", "").rstrip(".") for n in _NUM.findall(s or "")}


def checks(key, stmt):
    flags = []
    pool = nums(ROW.get(key, "")) | nums(" ".join(str(FACTS.get(key, {}).get(k) or "") for k in ("fact", "correct_value")))
    untraced = sorted(nums(stmt) - pool)
    if untraced:
        flags.append("UNTRACED FIGURES " + ",".join(untraced))
    if _SECTION.search(stmt):
        flags.append("section number")
    if _AUTH.search(stmt):
        flags.append("authority line")
    if _REBUT.search(stmt):
        flags.append("rebuttal/history")
    if len(stmt) > 360:
        flags.append(f"long ({len(stmt)} chars)")
    m = _NUM.search(stmt)
    if m and m.start() > 110:
        flags.append("figure not near the front")
    return flags


def render(batch, items):
    out = [f"# Answer statements, batch {batch} ({len(items)} facts) — DRAFT, NOT APPROVED, NOT USED", "",
           "One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text "
           "(`scripts/qwen17/answer_statements.py`). **Nothing here is used by the dataset or by production until the founder approves a batch; the advisor reviews first.** "
           "Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.", ""]
    bad = 0
    for n, (key, (stmt, note)) in enumerate(items.items(), 1):
        fx = FACTS.get(key, {})
        fl = checks(key, stmt)
        bad += bool(fl)
        out += [f"### {n}. `{key}` ({T.topic_of(key)})", "",
                f"- **Fact (served index row):** {ROW[key][:520].replace(chr(10), ' ')}",
                f"- **Swahili statement:** {stmt}",
                f"- **Source:** {str(fx.get('primary_source'))[:230]} | status: {str(fx.get('status'))[:40]} | verified_by: {'yes' if str(fx.get('verified_by') or '').strip() else 'NO'}",
                f"- **Note:** {note or '-'}",
                f"- **Checks:** {'OK' if not fl else '; '.join(fl)}", "", "APPROVED: &nbsp; CHANGES: &nbsp; REJECT:", ""]
    out.append(f"*Mechanical checks failing: {bad} of {len(items)}.*")
    os.makedirs(os.path.join(REPO, "docs", "answer_statements"), exist_ok=True)
    io.open(os.path.join(REPO, "docs", "answer_statements", f"batch_{batch}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return bad


if __name__ == "__main__":
    b = sys.argv[1] if len(sys.argv) > 1 else "01"
    items = {"01": BATCH_01}[b]
    missing = [k for k in items if k not in ROW]
    assert not missing, missing
    bad = render(b, items)
    print(len(items), "statements,", bad, "failing mechanical checks")
