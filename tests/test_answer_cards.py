"""ANSWER CARDS, batch tool and batch 1 (founder's decision 5). The mechanical checks are pure functions, planted here with BAD cards that must each FAIL (a checker that passes everything is inert, R26), a clean
card that must PASS, and the batch file itself. Also pinned: batch cards are DRAFT and NOTHING in product code reads them. Planted by scratch/plants_answer_cards.py."""
import copy
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import answer_cards as A  # noqa: E402

FACTS = A.load_facts()
BATCH = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01.json"), encoding="utf-8"))["cards"]
CARD = next(c for c in BATCH if c["fact_key"] == "sdl_rate")
FACT = FACTS["sdl_rate"]


def bad(**kw):
    c = copy.deepcopy(CARD)
    c.update(kw)
    if "text_sw" in kw:
        c["card_sha256"] = A.sha(kw["text_sw"])
    return A.check_card(c, FACT)


def test_the_clean_card_passes():
    assert A.check_card(CARD, FACT) == []


def test_every_check_fires_on_a_planted_bad_card():
    t = CARD["text_sw"]
    cases = {
        "an invented figure": bad(text_sw=t.replace("3.5", "7.5")),
        "a yes/no lead": bad(text_sw="Ndiyo. " + t),
        "a Hapana lead": bad(text_sw="Hapana. " + t),
        "a question": bad(text_sw=t + " Je, inakuhusu?"),
        "a key row": bad(text_sw="sdl_rate: " + t),
        "an internal note": bad(text_sw=t + " (si nssf.go.tz)"),
        "a section number": bad(text_sw=t + " (Kifungu 14)"),
        "a Thibitisha sentence": bad(text_sw=t + " Thibitisha na TRA."),
        "too short": bad(text_sw="SDL ni 3.5%"),
        "too long": bad(text_sw=t * 6),
        "a stale fact hash": bad(fact_sha256="0" * 64),
        "a wrong card hash": bad(card_sha256="0" * 64),
        "an approved batch card": bad(status="APPROVED"),
        "an approver recorded": bad(approved_by="someone"),
        "no register": bad(register=None),
        "an unknown register": bad(register="slang"),
        "no churn marking": bad(churn=None),
        "an unknown churn value": bad(churn="sometimes"),
        "no authority": bad(authority=""),
    }
    inert = [k for k, v in cases.items() if not v]
    assert not inert, f"these planted defects were NOT caught: {inert}"


def test_a_figure_only_in_verified_by_is_weak_not_missing_and_a_figure_nowhere_is_missing():
    fact = {"fact": "kiwango ni 5%", "correct_value": "5%", "primary_source": "x", "effective_date": "2020-01-01", "verified_by": "Finance Act 2019 ilibadilisha"}
    assert A.check_numbers("kiwango ni 5% (2019)", fact) == ([], ["2019"])
    assert A.check_numbers("kiwango ni 9%", fact) == (["9"], [])
    assert A.check_numbers("kiwango ni 5% tangu 2020", fact) == ([], [])


def test_the_fact_must_be_confirmed_and_have_verified_by():
    assert A.check_fact({"status": "LOCKED", "verified_by": "x"})
    assert A.check_fact({"status": "PARTIAL -- x", "verified_by": "x"})
    assert A.check_fact({"status": "HEDGE", "verified_by": "x"})
    assert A.check_fact({"status": "CONFIRMED", "verified_by": ""})
    assert A.check_fact({"status": "CONFIRMED"}) and A.check_fact({"verified_by": "x"}) and A.check_fact(None)
    assert A.check_fact({"status": "CONFIRMED (statute-tier)", "verified_by": "x"}) == [] and A.check_fact({"status": "CORRECTED 2026", "verified_by": "x"}) == []


def test_the_fact_hash_changes_when_any_of_its_three_parts_change():
    base = A.fact_hash(FACT)
    for k in ("fact", "correct_value", "primary_source"):
        f = dict(FACT)
        f[k] = str(f.get(k)) + " x"
        assert A.fact_hash(f) != base, k


# ---- batch 1 ----
def test_batch_1_passes_the_mechanical_checks_and_is_all_draft():
    assert 18 <= len(BATCH) <= 25
    ids = [c["id"] for c in BATCH]
    assert len(set(ids)) == len(ids)
    for c in BATCH:
        assert A.check_card(c, FACTS.get(c["fact_key"])) == [], c["id"]
        assert c["status"] == "DRAFT" and not c["approved_by"] and not c["approved_date"], c["id"]


def test_no_card_is_for_a_fact_without_verified_by_or_outside_the_confirmed_family():
    for c in BATCH:
        f = FACTS[c["fact_key"]]
        assert str(f.get("status")).upper().startswith(A.CONFIRMED_PREFIXES) and str(f.get("verified_by") or "").strip(), c["fact_key"]


def test_the_texts_file_and_the_pinned_file_agree():
    texts = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_texts.json"), encoding="utf-8"))["cards"]
    assert [(c["id"], c["fact_key"], c["text_sw"]) for c in texts] == [(c["id"], c["fact_key"], c["text_sw"]) for c in BATCH]


def test_NOTHING_in_product_code_reads_the_answer_cards():
    hits = []
    for base in ("chike", "chike-core", "chike-inference", "chike-whatsapp", "kaggle"):
        for dp, _dn, files in os.walk(os.path.join(ROOT, base)):
            if "__pycache__" in dp:
                continue
            for f in files:
                if f.endswith((".py", ".json")):
                    s = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
                    if "answer_cards" in s or re.search(r"batch_01(?:\.json|\.md|_texts)", s):
                        hits.append((base, f))
    assert not hits, f"product code references the answer cards before any approval: {hits}"


def test_the_volatile_cards_are_marked_high_churn_so_they_get_an_R28_current_version_check():
    high = {c["id"] for c in BATCH if c["churn"] == "high"}
    assert high == {"card_004", "card_005", "card_018", "card_019", "card_021"}, high
    by_key = {c["fact_key"]: c["churn"] for c in BATCH}
    assert by_key["paye_bands_monthly_2025_26"] == "high" and by_key["domestic_worker_minimum_wage"] == "high" and by_key["vat_registration_threshold"] == "high"
    md = open(os.path.join(ROOT, "docs", "answer_cards", "batch_01.md"), encoding="utf-8").read()
    assert md.count("R28 CURRENT-VERSION CHECK REQUIRED") == 5


def test_card_022_says_it_is_the_standard_rate_and_omits_the_secondary_sourced_16_percent():
    c = next(c for c in BATCH if c["id"] == "card_022")
    assert "kiwango cha kawaida (standard rate)" in c["text_sw"].lower() and "asilimia 18" in c["text_sw"] and "16" not in c["text_sw"]
