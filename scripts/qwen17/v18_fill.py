# -*- coding: utf-8 -*-
"""The v18 coverage FILL (founder fill plan, 2026-12-12), kept out of build_v18.py so the builder stays readable. Pure helpers plus three generators; every function takes the builder module `B` (build_dataset) as an argument. Importing this module does nothing (R40).

  retire / override  the two stale service-levy facts are REMOVED from every pool of the v18 build (founder item 3) and the market-dues citation is corrected to Cap.101 (item 4); the live served index is NOT touched;
  authored rows      authored UNDERSTAND rows (floor c) and a few Zanzibar-question abstains for the Mainland-only business-licence facts (item 1);
  replay floor       raise the replay of v17 understand rows to >= 40 per rule where the v17 pool allows (floor c, train);
  caps               topic `business_licence_levies` <= 5% of the writer rows, `vat` <= 20% of the new VALID writer rows, dropped AT RANDOM (seeded) and never the last row of a situation.
"""
import collections
import hashlib
import json
import re

RETIRED_KEYS = ("council_service_levy_is_a_cap_not_a_rate", "council_service_levy_non_corporate_conflict")
RETIRED_REASON = "stale since Finance Act 2025 (1 July 2025): the service levy is 'of 0.25 percent', not a 0.3% cap; the Act's text also carries a TZS 4,000,000 turnover threshold. Replaced by council_service_levy_rate_current and ..._non_corporate_schedule_conflict_current (founder, 2026-12-12)."
OLD_LEVY = re.compile(r"(?:ushuru wa huduma|service levy|levy)[^.!?]{0,160}?(?:asilimia\s*0[.,]3\b|0[.,]3\s*%|0\.3 percent|0[.,]3\s*asilimia)|(?:asilimia\s*0[.,]3\b|0[.,]3\s*%|0\.3 percent)[^.!?]{0,160}?(?:ushuru wa huduma|service levy|mauzo|turnover)", re.I)
MARKET_KEY = "market_dues_no_national_amount"
MARKET_OLD, MARKET_NEW = "Sheria ya Masoko (Cap 106)", "Sheria ya Leseni za Biashara (Cap 101)"
TARGET_UNDERSTAND_TRAIN = 40


def _h(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def apply_fact_overrides(B):
    """Mutate the builder's pools in place: retire the two stale facts, correct the market-dues citation. Returns a report dict."""
    rep = {"retired": [], "market_text_corrected": False}
    for k in RETIRED_KEYS:
        if k in B.FACT_KEYS:
            i = B.FACT_KEYS.index(k)
            B.FACT_KEYS.pop(i)
            B.FACT_TEXTS.pop(i)
            B.FACT_TOPIC.pop(k, None)
            B.KEY2ROW.pop(k, None)
            rep["retired"].append(k)
    if MARKET_KEY in B.FACT_KEYS:
        i = B.FACT_KEYS.index(MARKET_KEY)
        if MARKET_OLD in B.FACT_TEXTS[i]:
            B.FACT_TEXTS[i] = B.FACT_TEXTS[i].replace(MARKET_OLD, MARKET_NEW)
            B.KEY2ROW[MARKET_KEY] = B.FACT_TEXTS[i]
            rep["market_text_corrected"] = True
    return rep


def states_old_levy(text):
    return bool(OLD_LEVY.search(text or ""))


def row_states_old_levy_or_market(r):
    """A replayed v17 row that SHOWS or STATES the retired service-levy text, or shows the old market-dues citation, is not replayed (it would teach the stale 0.3% or the wrong Act)."""
    blob = (r.get("answer") or "") + " " + " ".join(r.get("facts") or [])
    return states_old_levy(blob) or MARKET_OLD in blob


_TAG = re.compile(r"^v18[a-z0-9]+:(.+):([0-9a-f]{6})(?::\d+)?$")


def situation_key(B, r):
    m = _TAG.match(str(r.get("template") or ""))
    return (m.group(1), m.group(2)) if m else (r.get("source") or "", B.norm(r["question"]))


def _drop_at_random(B, rows, allowed, seed):
    """Keep at least one row per situation, drop the rest AT RANDOM (seeded sha order) until len(kept) <= allowed (or only protected rows remain). Returns (kept, dropped)."""
    first = {}
    for r in sorted(rows, key=lambda r: _h(seed + r["id"])):
        first.setdefault(situation_key(B, r), r["id"])
    protected = set(first.values())
    extra = sorted((r for r in rows if r["id"] not in protected), key=lambda r: _h(seed + "x" + r["id"]))
    n_drop = max(0, len(rows) - max(allowed, len(protected)))
    dropped = {r["id"] for r in extra[:n_drop]}
    return [r for r in rows if r["id"] not in dropped], dropped


def apply_caps(B, kept, bl_cap=0.05, vat_valid_cap=0.20):
    """-> (kept, report). The writer rows of the new data only."""
    rep = {}
    writer = [r for r in kept if r.get("v18_class") == "writer"]
    bl = [r for r in writer if r.get("topic") == "business_licence_levies"]
    rest = len(writer) - len(bl)
    allowed = int(bl_cap / (1 - bl_cap) * rest)
    _, drop = _drop_at_random(B, bl, allowed, "bl|")
    rep["business_licence_levies_writer_rows"] = {"before": len(bl), "after": len(bl) - len(drop), "allowed_by_the_5_percent_cap": allowed}
    kept = [r for r in kept if r["id"] not in drop]
    writer_v = [r for r in kept if r.get("v18_class") == "writer" and r.get("split") == "valid"]
    vat = [r for r in writer_v if r.get("topic") == "vat"]
    allowed_v = int(vat_valid_cap / (1 - vat_valid_cap) * (len(writer_v) - len(vat)))
    _, drop2 = _drop_at_random(B, vat, allowed_v, "vatv|")
    rep["vat_valid_writer_rows"] = {"before": len(vat), "after": len(vat) - len(drop2), "allowed_by_the_20_percent_cap": allowed_v}
    kept = [r for r in kept if r["id"] not in drop2]
    return kept, rep


def replay_understand_floor(ok_train, replay, new_train, target=TARGET_UNDERSTAND_TRAIN, floor_zero_rules=("CV12",)):
    """Extra v17 understand rows (deterministic sha order) so each understand rule reaches `target` train rows where the pool allows. -> (extras, shortfalls {rule: still missing})."""
    have = collections.Counter(r.get("rule_id") for r in list(new_train) + list(replay) if r["kind"] == "understand")
    used = {r["id"] for r in replay}
    pool = collections.defaultdict(list)
    for r in ok_train:
        if r["kind"] == "understand" and r["id"] not in used:
            pool[r.get("rule_id")].append(r)
    extras, short = [], {}
    for rule in sorted(set(have) | set(pool)):
        if rule in floor_zero_rules or rule is None:
            continue
        need = target - have[rule]
        if need <= 0:
            continue
        take = sorted(pool[rule], key=lambda r: _h("floor|" + r["id"]))[:need]
        extras += take
        if len(take) < need:
            short[rule] = need - len(take)
    return extras, short


# ---------------------------------------------------------------------------------------- authored understand rows
def gen_authored_understand(B, V, train_rows_by_rule):
    """Add the authored understand rows (docs/qwen17_authored_understand_v18). `train_rows_by_rule` maps a rule to its (category, rules) from the v17 bundle. -> number of rows added."""
    n0 = len(B.ROWS)
    for e in V.load_understand():
        rule = e["rule"]
        cat, rules = train_rows_by_rule.get(rule, ("C01", []))
        n = len(B.ROWS)
        B.add_understand(rule, e.get("rules") or rules, cat, [tuple(h) for h in (e.get("history") or [])], e["q"], dict(e["frame"]), origin="authored_v18", surface="authored", register="business_market", template="v18u:%s:%s" % (rule, _h(e["q"])[:8]))
        for r in B.ROWS[n:]:
            r.update(v18_class="understand_fill", situation="uf:%s:%s" % (rule, _h(e["q"])[:8]), v18_kind="understand_fill", split=e["split"])
    return len(B.ROWS) - n0


# Zanzibar questions about the MAINLAND-ONLY business-licence facts: the fact is shown and the answer is an abstain (the Mainland law does not answer a Zanzibar question), one TRAIN and one VALID per fact.
ZNZ_ABSTAINS = {
    "business_licence_who_needs": ("Nani anahitaji leseni ya biashara Zanzibar?", "Kuna msamaha gani wa leseni ya biashara Unguja kwa wakulima?"),
    "business_licence_one_per_place": ("Nina maduka mawili Unguja na Pemba, kila mahali panahitaji leseni yake?", "Leseni ya biashara ya Zanzibar inahusu mahali pamoja tu?"),
    "business_licence_renewal_tax_clearance": ("Kuhuisha leseni ya biashara Zanzibar kunahitaji cheti gani cha kodi?", "Nyaraka za kodi za kuhuisha leseni Pemba ni zipi?"),
    "business_licence_late_penalty": ("Nikichelewa kuhuisha leseni ya biashara Zanzibar adhabu ni kiasi gani?", "Adhabu ya kuchelewa leseni Unguja huongezeka vipi?"),
    "business_licence_penalty_trading_without": ("Faini ya kufanya biashara bila leseni Zanzibar ni kiasi gani?", "Kufanya biashara Pemba bila leseni kuna kifungo cha muda gani?"),
    "business_licence_penalty_within_21_days": ("Faini ya juu kwa aliyechelewa kidogo kuhuisha leseni Zanzibar ni kiasi gani?", "Mahakama ya Unguja inaweza kutoza faini ya juu kiasi gani kwa kuchelewa kuhuisha leseni?"),
    "business_licence_group_a_brela_vs_council": ("Leseni ya biashara Zanzibar napata wapi, BRELA au halmashauri?", "Nani anatoa leseni za biashara Unguja?"),
    "business_licence_fee_paid_where": ("Ada ya leseni ya biashara Zanzibar nailipa kwa nani?", "Malipo ya leseni ya duka Pemba hufanywa ofisi gani?"),
    "business_licence_display_inspection": ("Leseni ya biashara Zanzibar niiweke wapi dukani?", "Afisa wa leseni Unguja anaweza kuingia dukani kukagua?"),
    "business_licence_eligibility_age_other_permits": ("Umri wa chini wa kupewa leseni ya biashara Zanzibar ni upi?", "Kijana wa Pemba anaweza kupewa leseni ya biashara akiwa na umri gani?"),
    "council_service_levy_rate_current": ("Service levy ya halmashauri Zanzibar ni asilimia ngapi?", "Kiwango cha service levy Unguja ni kipi?"),
    "council_service_levy_who_pays_threshold": ("Nani analipa service levy Zanzibar na kuanzia mauzo gani?", "Mauzo ya mwaka kiasi gani ndipo nianze kulipa levy ya huduma Pemba?"),
    "council_service_levy_non_corporate_schedule_conflict_current": ("Mfanyabiashara binafsi Zanzibar anatozwa service levy?", "Sheria ya levy ya huduma Unguja inasemaje kuhusu wasio kampuni?"),
    "council_service_levy_in_lieu_of_produce_cess": ("Kampuni ya Zanzibar inayolipa service levy inatozwa cess ya mazao?", "Levy ya huduma Pemba inachukua nafasi ya cess ipi?"),
    "council_hotel_levy_rate_current": ("Hotel levy Zanzibar ni asilimia ngapi ya malipo ya mgeni?", "Hotel levy ya guest house Unguja ni kiwango gani?"),
    'tmda_replaces_tfda': ('Mamlaka ya dawa Zanzibar inaitwaje na inasajili dawa vipi?', 'Naagiza dawa Unguja, nasajili kwa TMDA?'),
    'sdl_calculation_example': ('SDL ya Zanzibar kwa mshahara wa laki sita ni kiasi gani?', 'Mfano wa hesabu ya SDL kwa wafanyakazi wa Unguja ni upi?'),
    'osha_registration_before_operations': ('Usajili wa mahali pa kazi Zanzibar ufanyike lini kabla ya kuanza kazi?', 'Kiwanda changu kipo Pemba, nasajili OSHA kabla ya kuanza?'),
    'presumptive_excluded_services': ('Kodi ya makadirio Zanzibar inawahusu wataalamu huru?', 'Mhasibu wa Unguja anayejitegemea analipa kodi ya makadirio?'),
    'gn487a_shareholder_vs_operator_distinction': ('GN 487A inamruhusu mgeni kuwa mwanahisa kwenye kampuni ya Zanzibar?', 'Mgeni akiwekeza kwenye duka la Mzanzibari Unguja amevunja GN 487A?'),
    'market_dues_exemptions': ('Wakulima wa Zanzibar wanasamehewa ushuru wa soko?', 'Muuza maandazi Unguja analipa ushuru wa soko?'),
    'market_dues_no_national_amount': ('Ushuru wa soko Zanzibar ni kiasi gani?', 'Kuna kiwango cha taifa cha ushuru wa soko Pemba?'),
    'vat_exempt_education_materials': ('Magazeti ya Zanzibar yana msamaha wa VAT?', 'Vitabu vya shule Unguja vinatozwa VAT?'),
    'vat_exempt_education_materials_other': ('Vitabu vya watoto vya kupaka rangi Zanzibar vinatozwa VAT?', 'Ramani za shule Pemba zina msamaha wa VAT?'),
}


def gen_mainland_zanzibar_abstains(B):
    """15 TRAIN + 15 VALID abstain rows: a Zanzibar question with a Mainland-only fact shown, covers=false. Teaches the jurisdiction boundary; audit A13 forbids the opposite."""
    n0 = len(B.ROWS)
    for key, (qt, qv) in ZNZ_ABSTAINS.items():
        sid = "ap:" + key
        if sid not in B.SOURCES:
            continue
        fct = B.ans_fact(sid)[0]
        for side, q in (("train", qt), ("valid", qv)):
            n = len(B.ROWS)
            B.add_answer("H08", ["H01", "H04", "SC03"], "C09", q, [fct], False, "", template="v18znzml:%s:%s" % (key, side), source=sid, topic=B.SOURCES[sid]["topic"], ask_type="other", scope="mainland_only_fact_zanzibar_question")
            for r in B.ROWS[n:]:
                r.update(v18_class="zanzibar_mainland", situation="znzml:%s:%s" % (key, side), v18_kind="writer", split=side)
    return len(B.ROWS) - n0
