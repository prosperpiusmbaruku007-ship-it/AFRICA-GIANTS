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
    assert "WAIVER CONFIRMED by the founder, 2026-12-20" in b and "do NOT read `PROGRESS.md`" in b and "GOLD-WRITING session" in b and "Founder to confirm the waiver" not in b, "the waiver is recorded as confirmed, for both clean sessions"


def test_the_brief_lists_are_the_real_served_keys_with_the_founders_counts():
    # 2026-12-21 (v20 package, R48): the brief describes the SERVED index the clean session was given (373 rows). The BUILT index now rewrites the English rows (the whole point of W3b), so the lists are checked against the SERVED texts, by key slug; the 12 keys removed by the package still count as served keys.
    from scripts.precompute_rag_embeddings import build_fact_texts
    import w1c_fact_language as W
    from scripts.check_facts_index_sync import _key_slug
    _bt, _bk, _ = build_fact_texts()
    # 2026-12-21 (v20 landing): the brief is a record of the 373-row index the clean session was given, so it is checked against that index AS COMMITTED at the v19 landing (8a6f345); the tree's served index is now the 381-row Swahili one.
    import subprocess
    served_texts = json.loads(subprocess.run(["git", "show", "8a6f345:kaggle/rag_facts_text.json"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8"))
    assert len(served_texts) == 373
    served = set(_bk) | set(json.load(open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))["removed"])
    by_slug = {t.split(":")[0].strip().lower(): t for t in served_texts}
    # a key with no "key:" slug in the served index is a row already served in Swahili-first form: take the SERVED row by its first words (2026-12-21: the build now REWRITES vat_withholding_certificate_timing, so the build no longer carries the served text)
    _built = dict(zip(_bk, _bt))
    _built["vat_withholding_certificate_timing"] = next(t for t in served_texts if t.startswith("Certificate ya VAT withholding (cheti cha VAT ya zuio)"))
    b = open(BRIEF, encoding="utf-8").read()
    en = _keys(b, "**English (97):**")
    mx = _keys(b, "**Mixed (3):**")
    assert len(en) == 97 and len(mx) == 3 and set(en) <= served and set(mx) <= served
    assert all(W.fact_class(by_slug.get(_key_slug(k)) or _built[k]) == "english" for k in en) and all(W.fact_class(by_slug.get(_key_slug(k)) or _built[k]) == "mixed" for k in mx), "the brief's lists are exactly what the committed rule classifies"
    # a row served in Swahili-first form already (no "key:" prefix, e.g. vat_withholding_certificate_timing, rewritten 2026-12-10) is taken from the build, where it is unchanged by the v20 package
    cls = [W.fact_class(t) for t in served_texts]
    assert cls.count("english") == 97 and cls.count("mixed") == 3, "no English or mixed row is missing from the brief"
    q = re.findall(r"^- \*\*Q(\d+):\*\*", b, re.M)
    assert len(q) == 17
    uq = _keys(b, "**Distinct keys (35):**")
    assert len(set(uq)) == 35 and set(uq) <= served
    for topic in ("vat_registration 5", "vat_withholding 4", "efd_compliance 3", "nssf_contributions 3", "sdl_compliance 2", "gn487a 2", "brela_registration 1"):
        assert topic in b, topic


def test_the_w6_rules_are_in_the_spec_as_approved_and_no_rows_exist_yet():
    """2026-12-20: the founder approved the W6 rules with amendments and the spec was edited; rows come only after that. The rules are in the spec in the builder's row format (the report scans `| H10 |`), the amendments are folded in, and no v20 / W6 dataset file exists."""
    d = open(DRAFT, encoding="utf-8").read()
    spec = open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    for rid in ("H10", "H11", "H12", "H13", "H14", "SC07", "SF14", "SF15", "SF16"):
        assert re.search(r"^\| %s \|" % rid, spec, re.M), "%s is not in the spec in the builder's `| ID |` row format" % rid
    row = lambda rid: [l for l in spec.split(chr(10)) if l.startswith("| %s |" % rid)][0]
    assert "QUAD" in row("H10") and "F_B" in row("H10") and "TRIPLE" in row("H10") and "COUNTED AND REPORTED SEPARATELY" in row("H10") and "matched ANSWER" in row("H10")
    assert "at least 40% of the new answer rows" in row("H11").lower() and "one-fact ANSWER rows" in row("H12") and "at least as many" in row("H12")
    assert "OVER-abstain" in row("H13") and "UNDER-abstain" in row("H13") and "neither may hide the other" in row("H13")
    assert "20%" in row("H14") and "654 of 3,896" in row("H14")
    assert "PAYE-BANDS CONTROL" in row("SC07") and "zanzibar_individual_income_tax_same_bands" in row("SC07")
    assert "NON-SAFETY" in row("SF14") and "CLARIFYING" in row("SF14") and "footer" in row("SF14")
    assert "APPROVED WITH AMENDMENTS" in d and "NO ROWS were authored" in d and "never copied into the spec" in d
    for dp, _d, fs in os.walk(os.path.join(REPO, "datasets")):
        for f in fs:
            assert "w6" not in f.lower() and "v20" not in f.lower(), "a v20 / W6 dataset file exists before the rows are authorised: " + os.path.join(dp, f)
