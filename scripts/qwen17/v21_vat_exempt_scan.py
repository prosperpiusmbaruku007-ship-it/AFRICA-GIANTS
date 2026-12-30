# -*- coding: utf-8 -*-
"""THE VAT EXEMPT-GOODS SCAN (founder's decision 2 of 2026-12-29, docs/decisions/2026-12-29_v21_t3_assembly_decisions.md): one mechanical pass over EVERY row of the v21 parts before assembly.
    python scripts/qwen17/v21_vat_exempt_scan.py           # prints counts per family and the ids that still wait for a reading; exit 1 when any does
A CANDIDATE is an answered row whose question (or an earlier message) names something the FROZEN index lists as exempt or zero-rated, and whose reply states or works out VAT without saying that they are exempt (or, for an export alone, zero-rated).
The word list below is the index's own lists, fact by fact (GOODS); `tests/test_v21_vat_exempt_scan.py` fails when a fact of the index speaks of exempt or zero-rated goods and has no entry here, or its text no longer holds the words that ground its entry.
The scan is WIDE on purpose: it cannot tell "a school buys chairs" (standard-rated chairs) from "a school's fees" (exempt). Each candidate is therefore read by a person once, and the reading is pinned in docs/v21_vat_exempt_reads.json to the sha256 of
question + reply: a changed row, or a new one, waits again and the assembly refuses. An understand row carries no reply and states no VAT, so it can never be a candidate; it is counted as scanned."""
import collections
import glob
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
READS = os.path.join(REPO, "docs", "v21_vat_exempt_reads.json")
PARTS = os.path.join(REPO, "datasets", "v21_parts")

# fact key -> (words of the fact that ground the entry, the words that name such goods in a question)
GOODS = {
    "medicines_vat_exempt": (("dawa", "vifaa tiba"), r"dawa(?! za (?:kufulia|kuulia|mbu|panya|meno|nywele))\w*|pharmacy|famasi|medicines?|vidonge|chanjo|vifaa tiba|medical supplies|glovu|sindano|vitanda vya hospitali?|wheelchairs?"),
    "medical_services_vat_exempt": (("huduma za afya",), r"hospitali?|kliniki|clinic|zahanati|daktari|doctor|matibabu|huduma za afya|maabara|ambulance|x-?ray"),
    "vat_exempt_unprocessed_agricultural_produce": (("mifugo hai", "nafaka", "korosho"), r"mifugo|ng'?ombe|mbuzi|kondoo|kuku|nyama|mayai|maziwa|milk|samaki|dagaa|fish|mboga|matunda|maembe|machungwa|ndizi|nyanya|vitunguu|viazi|njugu|nafaka|mahindi|maize|mchele|rice|mpunga|ngano|mtama|maharage|"
                                                     r"unga|korosho|kahawa|coffee|chai(?! ya)|majani ya chai|pamba|katani|miwa|soya|karanga|alizeti|ufuta|mbegu|mazao|vegetables|parachichi|mifugo"),
    "vat_education_services_exempt": (("huduma ya kufundisha", "shule"), r"shule|school|chuo|vyuo|college|ada za masomo|tuition|elimu|chekechea|mafunzo|training|kufundisha|kozi|course"),
    "vat_exempt_education_materials": (("vitabu", "magazeti"), r"vitabu|kitabu|books?|kamusi|magazeti|gazeti|newspapers?|ramani|mitihani|mtihani|chati za kufundishia"),
    "vat_exempt_education_materials_other": (("vitabu vya picha", "chati"), r"vitabu vya (?:picha|kuchora|watoto)|chati"),
    "vat_residential_property_exempt": (("ardhi wazi", "nyumba ya kuishi"), r"ardhi|kiwanja|viwanja|shamba|nyumba|apartments?|chumba|vyumba|kodi ya pango|rent"),
    "vat_insurance_exempt_kinds": (("bima ya maisha",), r"bima|insurance"),
    "vat_exports_zero_rated": (("zinazoondolewa tanzania bara",), r"(?:ku)?export\w*|nje ya nchi|nje ya tanzania|mauzo ya nje|zanzibar|kenya|uganda|rwanda|burundi|zambia|malawi|congo|drc|duty.?free|watalii|mtalii"),
}
# goods the ACT lists and the index does not (founder's CHECK row, 2026-12-30): entry -> (where, the words). VAT Act Cap.148 R.E.2023, Schedule Part I, read with Finance Acts 2024 s.110, 2025 and 2026 (item numbers as printed in R.E.2023)
ACT_GOODS = {
    "act:farm_inputs": ("item 2 (fertilisers, pesticides, seeds)", r"mbolea|viuatilifu|fertili[sz]ers?|pesticides?|dawa ya (?:mimea|wadudu)"),
    "act:farm_implements": ("item 1 (agricultural implements)", r"trekta|tractors?|jembe la kukokotwa|irrigation|umwagiliaji|power tiller"),
    "act:fishing": ("item 4 (floats, nets, vessels, outboard engines, hooks)", r"nyavu\w*|wavu|fishing|uvuvi|kuvulia|boat|boti|mashua|outboard|ndoano"),
    "act:beekeeping_and_dairy": ("items 5 and 6 (hives, milking machines, milk cans)", r"mzinga|mizinga|nyuki|milking"),
    "act:disability_goods": ("item 8", r"miwani|spectacles?|braille|magongo|hearing aid"),
    "act:petroleum": ("item 15 (petrol, diesel, kerosene, gas and its cylinders)", r"petroli?|dizeli|diesel|mafuta ya taa|kerosene|LPG|mtungi|mitungi|CNG"),
    "act:water_and_transport": ("items 16 and 17 (unbottled water, passenger transport)", r"maji(?! ya (?:chupa|kunywa))|nauli|daladala|basi la abiria"),
    "act:funeral_and_gaming": ("items 19 and 20", r"jeneza|mazishi|funeral|coffin|michezo ya kubahatisha|betting"),
    "act:solar_and_precious_metals": ("items 21 and 25", r"solar|umeme wa jua|dhahabu|madini|vito"),
    "act:sisal_and_edible_oil": ("items 27, 29 and 30", r"kamba za (?:mkonge|katani)|mkonge|mafuta ya kula"),
    "act:local_cotton_garments": ("item 36 (Finance Act 2026, 1 July 2026 to 30 June 2027): made here from cotton grown here", r"sare|t-?shirts?|shati|mashati|nguo|kushona|tunashona|vitenge|kanga|uniforms?"),
}
# facts that use the words but list no goods: what the rate table is, what the two groups mean, and so on
NO_GOODS = {"vat_reduced_rates", "VAT_zero_rated_vs_exempt_input_VAT", "vat_refund_when", "council_service_levy_is_a_cap_not_a_rate", "council_service_levy_rate_current", "vat_decisions_you_may_ask_about", "vat_turnover_what_counts"}
_RX = {k: re.compile(r"\b(?:%s)\b" % w, re.I) for k, (_g, w) in list(GOODS.items()) + list(ACT_GOODS.items())}
SPEAKS = re.compile(r"samehe|msamaha|exempt|zero.?rated|hazina VAT", re.I)
STATES_VAT = re.compile(r"\bVAT\b|ongezeko la thamani|asilimia 18\b|\b18 ?%", re.I)
EXEMPT = re.compile(r"samehe|msamaha|exempt|hazina VAT|hawana VAT|havina VAT", re.I)
VERDICTS = ("ok_standard_rated", "ok_export_zero_rated", "ok_no_vat_on_the_goods")


def named_goods(text):
    return sorted(k for k, rx in _RX.items() if rx.search(text))


def text_sha(r):
    return hashlib.sha256((r["question"] + "\n" + (r.get("answer") or "")).encode("utf-8")).hexdigest()


def candidate(r):
    """the index lists the row touches, or [] when it is no candidate."""
    a = r.get("answer") or ""
    if r["kind"] != "answer" or not r.get("covers") or not STATES_VAT.search(a) or EXEMPT.search(a):
        return []
    hist = " ".join(str(x) for h in (r.get("history") or []) for x in (h.values() if isinstance(h, dict) else [h]))
    g = named_goods(hist + " " + r["question"] + " " + a)
    return [] if g == ["vat_exports_zero_rated"] and SPEAKS.search(a) else g                 # an export called zero-rated is right; flour is not


def load_reads(path=None):
    if not os.path.exists(path or READS):
        return {}
    with io.open(path or READS, encoding="utf-8") as f:
        return json.load(f)["reads"]


def scan(rows, reads):
    """-> {"scanned", "candidates": {family: n}, "waiting": [ids]}; a reading counts only for the exact text it was made on."""
    fam, wait = collections.Counter(), []
    for r in rows:
        if candidate(r):
            fam[r["v21_family"]] += 1
            x = reads.get(r["id"]) or {}
            if x.get("sha256") != text_sha(r) or x.get("verdict") not in VERDICTS:
                wait.append(r["id"])
    return {"scanned": len(rows), "candidates": dict(sorted(fam.items())), "waiting": sorted(wait)}


def ungrounded_entries(texts):
    """[why] for the word list against the index texts {key: text}."""
    out = [k + ": speaks of exempt or zero-rated and has no entry" for k, t in texts.items() if "VAT" in t and SPEAKS.search(t) and k not in GOODS and k not in NO_GOODS]
    for k, (ground, _w) in GOODS.items():
        t = texts.get(k, "").lower()
        out += ["%s: the index text no longer says %r" % (k, g) for g in ground if g not in t]
    return out


def load_parts():
    out = []
    for p in sorted(glob.glob(os.path.join(PARTS, "**", "*.jsonl"), recursive=True)):
        with io.open(p, encoding="utf-8") as f:
            out += [json.loads(x) for x in f if x.strip()]
    return out


def main(argv):
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    import v21_index as IX
    bad = ungrounded_entries(IX.checker().T)
    rows = load_parts()
    rep = scan(rows, load_reads())
    print(json.dumps(dict(rep, waiting=len(rep["waiting"]), word_list_problems=bad), ensure_ascii=False))
    for i in rep["waiting"]:
        print("WAITS", i)
    return 1 if bad or rep["waiting"] or not rows else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
