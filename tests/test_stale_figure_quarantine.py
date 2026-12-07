# -*- coding: utf-8 -*-
"""Stale-figure quarantine (2026-12-06, R36/R37): the claims moved to datasets/tier1a/rejected/stale_figures_quarantine_2026_12_06.jsonl are in NO live corpus stage, the qwen17 builder refuses to rebuild one,
and the signatures are narrow enough not to flag a row that REJECTS the claim. Each limb is planted."""
import glob
import io
import json
import os
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
import stale_figure_claims as C  # noqa: E402

T = os.path.join(_ROOT, "datasets", "tier1a")
LIVE = (sorted(glob.glob(T + "/cleaned_pairs/*.jsonl")) + sorted(glob.glob(T + "/sft_shaped_pairs/*.jsonl")) + [T + "/sft/train_sft.jsonl", T + "/sft/val_sft.jsonl"]
        + [os.path.join(_ROOT, "datasets", "qwen17", n) for n in ("train.jsonl", "valid.jsonl")])
QUAR = os.path.join(T, "rejected", "stale_figures_quarantine_2026_12_06.jsonl")


def test_signatures_have_no_control_characters():                           # R39: a non-raw \b compiles to a backspace and matches nothing
    for k, rx in C.CLAIMS.items():
        assert not any(ord(ch) < 32 for ch in rx.pattern), k


def test_PLANT_each_signature_fires_on_its_claim_and_not_on_a_rejection():
    fire = {
        "VAT_LATE_REGISTRATION_PENALTY_OLD": "Kuchelewa kusajili VAT: faini ya hadi TZS 200,000 na kifungo cha miezi 2 hadi 12.",
        "GN605A_46_SUBSECTORS": "GN 605A inashughulikia sekta 16 na sekta ndogo 46.",
        "WORK_PERMIT_CLASS_D_EXISTS": "Darasa D (utafiti) ni kibali cha watafiti.",
        "GN487A_NO_TRANSITION": "Hakukuwa na kipindi cha mpito kwa biashara zilizokuwepo.",
        "VAT_WITHHOLDING_REMITTANCE_ON_THE_20TH": "VAT withholding inalipwa TRA tarehe 20 ya mwezi unaofuata.",
        "WCF_THRESHOLD_DEPENDS_ON_SECTOR": "WCF inalipwa kwa wafanyakazi wote (kizingiti kinategemea sekta).",
        "ROYALTY_SPORTS_ENTITY_5_PERCENT": "Mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania ni asilimia 5.",
    }
    assert set(fire) == set(C.CLAIMS)
    for k, text in fire.items():
        assert k in C.claims_in(text), k
    clean = ["Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 tangu kuajiri mfanyakazi wa kwanza.",
             "Hakuna punguzo la kibinafsi tofauti la TZS 26,000 kwa mwezi katika PAYE.",
             "Kwa OSHA, kutojisajili huadhibiwa faini ya TZS 1,000,000 hadi 5,000,000 au kifungo cha hadi miezi 12.",
             "GN 605A inashughulikia sekta 16; kila sekta ina viwango vyake.",
             "Tanzania ina vibali vya Darasa A, B na C tu. Hakuna Darasa D.",
             "VAT return inawasilishwa tarehe 20 ya mwezi unaofuata.",
             "Mirabaha ya filamu ni asilimia 10; mirabaha inayolipwa kwa klabu ya michezo ni asilimia 15 kama mingine.",
             "The former carve-out for a resident sports entity was deleted by Finance Act 2026; those royalties are at the default 15%."]
    for t in clean:
        assert C.claims_in(t) == [], t


def test_no_live_corpus_row_carries_a_quarantined_claim():
    assert os.path.getsize(QUAR) > 0, "setup: the quarantine record must exist (R20)"
    bad = []
    for f in LIVE:
        for ln, raw in enumerate(io.open(f, encoding="utf-8"), 1):
            if raw.strip():
                o = json.loads(raw)
                text = json.dumps(o, ensure_ascii=False) if "messages" in o else " ".join(str(o.get(k, "")) for k in ("output", "answer_sw", "answer_en"))
                if C.claims_in(text):
                    bad.append((os.path.basename(f), ln, C.claims_in(text)))
    assert bad == [], bad[:5]


def test_the_quarantine_record_holds_the_rows_it_removed():
    recs = [json.loads(l) for l in io.open(QUAR, encoding="utf-8") if l.strip()]
    assert len(recs) >= 51
    assert all(r["claims"] and r["reasons"] and r["row_sha256"] for r in recs)


def test_the_qwen17_builder_refuses_a_row_carrying_a_quarantined_claim():
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
    import build_dataset as B
    base = {"kind": "answer", "question": "GN 605A ina sekta ngapi?", "facts": [], "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}, {"role": "assistant", "content": "{\"covers\": false, \"answer\": \"\"}"}]}
    assert "quarantined_claim" not in B.check_row(json.loads(json.dumps(base)))
    bad = json.loads(json.dumps(base))
    bad["messages"][1]["content"] = "UKWELI: sekta 16 na sekta ndogo 46."                      # a stale fact in the PROMPT (the served index) counts too
    assert "quarantined_claim" in B.check_row(bad)
