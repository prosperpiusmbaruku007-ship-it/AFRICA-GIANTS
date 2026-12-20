# -*- coding: utf-8 -*-
"""The W6 spec-rules DRAFT and the clean fact session BRIEF (2026-12-20): the draft is not silently applied (the signed spec has none of its ids and no rows exist), the brief carries keys and counts but no burned row id, its lists are the real served keys, and the session cannot start before the sealed v20 freeze."""
import json, os, re, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19"))
BRIEF = os.path.join(REPO, "docs", "decisions", "2026-12-20_clean_fact_session_brief.md")
DRAFT = os.path.join(REPO, "docs", "decisions", "2026-12-20_w6_spec_rules_draft.md")
ID_RX = re.compile(r"\b(?:eval_\d{3}|q1[789]_\d{5}|sp_\d{3}|H2?_?[A-Z]?\d{2}/\d)\b")


def _keys(md, label):
    i = md.index(label)
    j = md.find("\n\n", i)
    j = len(md) if j < 0 else j
    return re.findall(r"`([^`]+)`", md[i:j])


def test_the_brief_has_the_start_gate_and_no_burned_row_id():
    b = open(BRIEF, encoding="utf-8").read()
    assert "DOES NOT START until the founder confirms" in b and "sealed v20 set is FROZEN" in b
    assert not ID_RX.findall(b), ID_RX.findall(b)[:5]
    for forbidden in ("eval/results/*", "eval/controls/stage2_diagnosis_*", "2026-12-20_round_v20_plan.md", "2026-12-20_w6_spec_rules_draft.md", "sealed-v20"):
        assert forbidden in b, forbidden
    assert "It authors NO training rows" in b and "re-flag the EFD TZS 11,000,000" in b


def test_the_brief_lists_are_the_real_served_keys_with_the_founders_counts():
    from scripts.precompute_rag_embeddings import build_fact_texts
    import w1c_fact_language as W
    texts, keys, _ = build_fact_texts()
    served = set(keys)
    b = open(BRIEF, encoding="utf-8").read()
    en = _keys(b, "**English (97):**")
    mx = _keys(b, "**Mixed (3):**")
    assert len(en) == 97 and len(mx) == 3 and set(en) <= served and set(mx) <= served
    cls = {k: W.fact_class(t) for k, t in zip(keys, texts)}
    assert all(cls[k] == "english" for k in en) and all(cls[k] == "mixed" for k in mx), "the brief's lists are exactly what the committed rule classifies"
    assert sum(1 for c in cls.values() if c == "english") == 97 and sum(1 for c in cls.values() if c == "mixed") == 3, "no English or mixed row is missing from the brief"
    q = re.findall(r"^- \*\*Q(\d+):\*\*", b, re.M)
    assert len(q) == 17
    uq = _keys(b, "**Distinct keys (35):**")
    assert len(set(uq)) == 35 and set(uq) <= served
    for topic in ("vat_registration 5", "vat_withholding 4", "efd_compliance 3", "nssf_contributions 3", "sdl_compliance 2", "gn487a 2", "brela_registration 1"):
        assert topic in b, topic


def test_the_w6_draft_is_a_draft_with_free_ids_and_no_rows():
    d = open(DRAFT, encoding="utf-8").read()
    spec = open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    for rid in ("H10", "H11", "H12", "H13", "SC07", "SF14", "SF15", "SF16"):
        assert "| **%s** |" % rid in d, rid
        assert not re.search(r"^\| %s \|" % rid, spec, re.M), "%s is already in the signed spec: the draft must not have been applied silently" % rid
    assert "NO ROWS" in d and "DRAFT FOR THE FOUNDER'S APPROVAL" in d and "never copied into the spec" in d
    for dp, _d, fs in os.walk(os.path.join(REPO, "datasets")):
        for f in fs:
            assert "w6" not in f.lower() and "v20" not in f.lower(), "a v20 / W6 dataset file exists before the spec is approved: " + os.path.join(dp, f)
