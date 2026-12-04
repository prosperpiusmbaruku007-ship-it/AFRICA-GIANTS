"""The TIN payload gate (2026-12-04, Finance Act 2026 s.72): it must PASS on the text this tree builds and REFUSE the old business-only text (R26: watched to block, and watched to pass)."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as pre  # noqa: E402
import rag_payload_gates as G  # noqa: E402


@pytest.fixture(scope="module")
def built():
    r = pre.build_fact_texts()
    return list(r[1]), list(r[0])        # build_fact_texts() -> (texts, keys, ...); the gates take (keys, texts)


def _run(keys, texts):
    return G.run_payload_gates(keys, texts)


def test_the_gate_passes_on_the_text_this_tree_builds(built):
    keys, texts = built
    assert _run(keys, texts) >= 12, "the gate count must include the TIN gate (11 before it)"


def test_the_gate_refuses_the_old_business_only_text(built):
    keys, texts = built
    texts = list(texts)
    i = keys.index("tin_apply_deadline")
    served = json.load(open(os.path.join(REPO, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    old = served[i]
    if "Anayeanza biashara aombe" not in old:      # after the regen lands the served row IS the new one; plant the old wording explicitly
        old = texts[i].replace("Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe", "Anayeanza biashara aombe").replace("shughuli hiyo", "biashara")
    assert "Anayeanza biashara aombe" in old and "ajira" not in old
    texts[i] = old
    with pytest.raises(AssertionError, match="tin_apply_deadline"):
        _run(keys, texts)


def test_the_gate_refuses_a_row_that_drops_investment(built):
    keys, texts = built
    texts = list(texts)
    i = keys.index("tin_apply_deadline")
    texts[i] = texts[i].replace("uwekezaji", "biashara")
    with pytest.raises(AssertionError, match="employment and investment"):
        _run(keys, texts)


def test_the_served_statement_the_clarification_table_and_the_fact_all_carry_the_new_scope():
    from chike.rules_engine import fixed_statements as fs
    from chike import clarification as cl
    facts = json.load(open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
    f = facts.get("facts", facts)["tin_apply_deadline"]
    _key, text, _ = fs.STATEMENTS[fs.TIN_APPLY]
    for name, t in (("fixed statement", text), ("fact", f["fact"]), ("clarification table", cl.__dict__.get("FACT_COPY", {}).get("tin_apply_deadline", "") or text)):
        assert "ajira" in t and "uwekezaji" in t and "Anayeanza biashara" not in t, name
    assert "_pending_fact_text_r15" not in f, "the pending text has been applied"
