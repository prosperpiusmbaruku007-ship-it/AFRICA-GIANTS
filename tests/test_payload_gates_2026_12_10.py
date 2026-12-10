# -*- coding: utf-8 -*-
"""The three rows revised in place by the stage-2 index-gap read (2026-12-10) are held by payload gates that FIRE: the old wording of each fails its gate, the new wording passes (R26: planted both ways)."""
import importlib.util
import os

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def built():
    P = _load("scripts/precompute_rag_embeddings.py", "precompute_rag_embeddings_t1210")
    G = _load("scripts/rag_payload_gates.py", "rag_payload_gates_t1210")
    texts, keys, _ = P.build_fact_texts()
    return G, list(keys), list(texts)


def _runs(G, keys, texts):
    try:
        G.run_payload_gates(keys, texts)
        return True
    except (AssertionError, SystemExit):
        return False


def test_the_real_package_passes_all_gates(built, capsys):
    G, keys, texts = built
    assert _runs(G, keys, texts) is True
    assert G.run_payload_gates(keys, texts) >= 48


@pytest.mark.parametrize("key,old", [
    ("gn487a_nature", "gn487a nature: GN487A is a BUSINESS PROHIBITION ORDER listing 15 activities non-citizens cannot conduct. It is NOT about immigration or residence permits."),
    ("vat_withholding_certificate_timing", "Cheti cha VAT ya zuio kinatolewa lini na kiasi kilichozuiwa kinalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes payable. Kiasi kilichozuiwa kinalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95)."),
    ("nssf_coverage_scope", "NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri, wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF)."),
])
def test_the_old_wording_of_each_row_fails_its_gate(built, capsys, key, old):
    G, keys, texts = built
    planted = list(texts)
    planted[keys.index(key)] = old
    assert _runs(G, keys, planted) is False, "the gate did not fire on the old wording of %s: it is inert" % key


def test_the_nssf_row_never_says_compulsory_or_voluntary(built):
    G, keys, texts = built
    row = texts[keys.index("nssf_coverage_scope")]
    assert "ya lazima" not in row and "ya hiari" not in row
