"""The four 2026-12-05 payload gates (rows 31, 39, 45, 64 revised in place): each must PASS on the text this tree builds and REFUSE the superseded wording (R26: watched to pass AND to block)."""
import os
import sys

import re
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as pre  # noqa: E402
import rag_payload_gates as G  # noqa: E402

OLD = {   # the served text of each row before this package (the planted superseded wording)
    "vat_late_registration_penalty": "vat late registration penalty: Penalty for failure to register VAT: fine up to TZS 200,000 AND/OR imprisonment 2-12 months PLUS interest on unpaid VAT. NO 2.5% monthly rate exists in the VAT Act.",
    "GN605A_sector_count": "Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16 na sekta ndogo 46. Mkulima / sekta ya kilimo ina kiwango chake tofauti na sekta nyingine.",
    "GN605A_key_sector_rates": "GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Hotel bars/restaurants: TZS 195,000. Mining (prospecting): TZS 695,000.",
    "objection_extension_statutory_right": "objection extension statutory right: Extension of the 30-day objection period is a STATUTORY RIGHT - NOT very rare. Apply within 7 days before expiry.",
    "vat_withholding_certificate_timing": "vat withholding certificate timing: VAT withholding certificate must be issued NOT LATER THAN the date on which VAT becomes payable under section 15 of the VAT Act - NOT on the 20th of the following month. The 20th deadline applies to filing the VAT return and remitting the withheld amount, which are separate obligations.",
    "brela_share_transfer_legal_effect": "brela share transfer legal effect: Share transfer without BRELA notification MAY LACK LEGAL EFFECT AGAINST THIRD PARTIES - it is not absolutely void",
    "wcf_new_employer_registration": "wcf new employer registration: A new employer must register with WCF within 30 days of hiring their first employee",
    "paye_bands_monthly_2025_26": "paye bands monthly 2025 26: PAYE monthly bands 2025/26: Band 1: 0-270,000=0%; Band 2: 270,001-520,000=8%; Band 3: 520,001-760,000=20%; Band 4: 760,001-1,000,000=25%; Band 5: above 1,000,000=30%.",
}


@pytest.fixture(scope="module")
def built():
    r = pre.build_fact_texts()
    return list(r[1]), list(r[0])        # build_fact_texts() -> (texts, keys, dropped); the gates take (keys, texts)


def test_the_gates_pass_on_the_text_this_tree_builds(built):
    keys, texts = built
    assert G.run_payload_gates(keys, texts) >= 20, "the count must include the five 2026-12-05 gates and the two 2026-12-06 gates (12 before them)"


@pytest.mark.parametrize("key", sorted(OLD))
def test_each_gate_refuses_the_superseded_text(built, key):
    keys, texts = built
    texts = list(texts)
    texts[keys.index(key)] = OLD[key]
    with pytest.raises(AssertionError, match=key):
        G.run_payload_gates(keys, texts)


@pytest.mark.parametrize("key,drop", [
    ("objection_extension_statutory_right", "haki ya kisheria"),
    ("brela_share_transfer_legal_effect", "siku 28"),
    ("wcf_new_employer_registration", "WCR-1"),
    ("paye_bands_monthly_2025_26", "TZS 68,000 + 25%"),
    ("vat_withholding_certificate_timing", "ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi"),    # 2026-12-21 (v20): re-pinned to the Swahili rewrite
    ("vat_late_registration_penalty", "alama 100 hadi 200"),    # 2026-12-21 (v20): re-pinned to the Swahili figures of the rewritten row
    ("GN605A_sector_count", "hakina kiwango kimoja"),
    ("GN605A_key_sector_rates", "hoteli na nyumba za wageni za nyota moja na mbili"),    # 2026-12-21 (v20): re-pinned to the Swahili wording
])
def test_each_gate_refuses_a_row_that_drops_its_claim(built, key, drop):
    keys, texts = built
    texts = list(texts)
    i = keys.index(key)
    assert drop in texts[i]
    texts[i] = texts[i].replace(drop, "xxx")
    with pytest.raises(AssertionError, match=key):
        G.run_payload_gates(keys, texts)


def test_the_new_rows_follow_r44_and_leave_the_guard_anchor_alone(built):
    keys, texts = built
    for k in OLD:
        t = texts[keys.index(k)]
        t = re.sub(r"Sheria ya Fedha 20\d\d,? Kifungu \d+", "", t)    # 2026-12-21: R44 rule 2 KEEPS the section number of a FINANCE ACT ("Sheria ya Fedha 2026 Kifungu 95"); the test said "consolidated Act" and now removes exactly that form before it checks
        assert "Kifungu" not in t and "Vifungu" not in t, (k, "R44: no consolidated-Act section number in served Swahili text")
    assert "mfanyakazi wa kwanza" not in texts[keys.index("wcf_new_employer_registration")], "anchor of the accepted-ambiguous OSHA/WCF guard"
    assert len(texts) == 382, "2026-12-21: 373 -> 382 (the v20 package: 21 new rows, 12 removed). Earlier: revised in place, plus SIXTEEN new rows (7 ELRA of 2026-12-07 on top of the nine) in the pending package (R48): zanzibar_individual_income_tax_same_bands and the eight scope facts of 2026-12-07"
