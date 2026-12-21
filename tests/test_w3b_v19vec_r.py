# -*- coding: utf-8 -*-
"""The W3b v20_v19vec_r arm (2026-12-21): retrieval-only entries, selection dedupes by served text (a fact never fills two slots), and the one-cell measurement are pinned. OFFLINE (no e5)."""
import io
import json
import os
import random
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P  # noqa: E402
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402
import w3b_v19vec_2026_12_21 as V  # noqa: E402
import w3b_v19vec_r_2026_12_21 as R  # noqa: E402
from chike.core_v2 import phrase as PH  # noqa: E402
from chike.core_v2 import selection as SEL  # noqa: E402


def _j(p):
    return json.load(open(os.path.join(REPO, p), encoding="utf-8"))


def _old_select_facts(scored, min_score):
    """The select_facts of 27ad91e, verbatim (no dedupe): the reference the new one must equal whenever no text repeats."""
    pairs = [(it[0], float(it[1])) for it in scored]
    best = max(s for _t, s in pairs)
    ordered = sorted(pairs, key=lambda x: -x[1])
    return [t for i, (t, s) in enumerate(ordered) if s >= min_score and (i == 0 or s >= best - PH.SECOND_FACT_MARGIN)][:PH.MAX_FACTS], best


def test_select_facts_is_unchanged_when_no_text_repeats_and_never_fills_two_slots_with_one_text():
    rnd = random.Random(7)
    for _ in range(500):
        n = rnd.randint(1, 6)
        scored = [("t%d" % i, round(rnd.uniform(0.70, 0.95), 4)) for i in range(n)]
        assert PH.select_facts(scored, 0.80) == _old_select_facts(scored, 0.80)
    # a repeated text (a retrieval-only entry serving another row's text) takes ONE slot, at its best score
    got, best = PH.select_facts([("A", 0.90), ("A", 0.895), ("B", 0.89), ("C", 0.885)], 0.80)
    assert got == ["A", "B", "C"] and best == 0.90
    assert PH.select_facts([("A", 0.90), ("A", 0.89)], 0.80)[0] == ["A"]
    assert PH.select_facts([("B", 0.89), ("A", 0.90), ("A", 0.895)], 0.80)[0] == ["A", "B"]
    assert PH.distinct_texts(["a", "b", "a", "c", "b"]) == ["a", "b", "c"] and PH.distinct_by_text([("a", 1), ("a", 0.5), ("b", 0.2)]) == [("a", 1), ("b", 0.2)]
    # fail-closed behaviour is untouched
    assert PH.select_facts([], 0.8) == ([], None) and PH.select_facts([("a", True)], 0.8) == ([], None)
    # the same rule in the selection module
    assert SEL.candidates([("A", 0.9), ("A", 0.89), ("B", 0.88)], 0.8) == (["A", "B"], 0.9)


def test_the_planted_defect_is_caught_without_the_dedupe_a_text_would_fill_two_slots():
    """R26: the test above must be able to fail. The OLD formula on a repeated text returns the text twice."""
    assert _old_select_facts([("A", 0.90), ("A", 0.895), ("B", 0.89)], 0.80)[0] == ["A", "A", "B"]


def _landed_v20_381_emb():
    """The landed 381-row v20 embeddings, read from git (efc157e): after the v20.1 landing the working tree holds the 383-row index."""
    blob = subprocess.run(["git", "show", "efc157e:kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    return np.load(io.BytesIO(blob))


@pytest.fixture(scope="module")
def built():
    old = W.v19_keys_from_archive()
    blob = subprocess.run(["git", "show", W.V19_COMMIT + ":kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    emb19 = np.load(io.BytesIO(blob))
    emb20 = _landed_v20_381_emb()      # 2026-12-21 (v20.1 landing): the landed 381-row v20 index from git, not the working tree
    t20, k20, _ = P.build_fact_texts()
    mat, rep = V.build_v19vec(emb19, list(old["keys"]), emb20, list(k20))
    en = _j("eval/controls/w3b_retrieval_entries_2026_12_21.json")["entries"]
    mat_r, keys_r, texts_r = R.add_entries(mat, list(k20), list(t20), emb19, list(old["keys"]), en)
    return {"old": old, "emb19": emb19, "emb20": emb20, "t20": list(t20), "k20": list(k20), "mat": mat, "en": en, "mat_r": mat_r, "keys_r": keys_r, "texts_r": texts_r}


def test_the_entries_are_the_two_founder_named_v19_keys_serving_their_successors_text(built):
    en = built["en"]
    assert en == {"gn487a_salon_exception": "gn487a_prohibited_activity_4", "paye_all_bands_sequence": "paye_bands_monthly_2025_26"}
    assert all(k in set(built["old"]["keys"]) and k not in set(built["k20"]) for k in en) and all(s in set(built["k20"]) for s in en.values())
    assert built["mat_r"].shape == (383, 768) and len(built["keys_r"]) == len(built["texts_r"]) == 383
    pos19 = {k: j for j, k in enumerate(built["old"]["keys"])}
    for off, (ek, succ) in enumerate(en.items()):
        j = 381 + off
        assert built["keys_r"][j] == ek and np.array_equal(built["mat_r"][j], built["emb19"][pos19[ek]])            # the EXACT v19 vector
        assert built["texts_r"][j] == built["t20"][built["k20"].index(succ)]                                          # serves the landed text, no new wording
    assert np.array_equal(built["mat_r"][:381], built["mat"]) and built["texts_r"][:381] == built["t20"]
    assert R.check_entry_rows(built["mat_r"], built["keys_r"], built["texts_r"], built["mat"], built["emb19"], list(built["old"]["keys"]), built["t20"], built["k20"], en) == []
    assert len(built["texts_r"]) - len(set(built["texts_r"])) == 2


def test_check_entry_rows_fires_on_planted_defects(built):
    args = (built["mat"], built["emb19"], list(built["old"]["keys"]), built["t20"], built["k20"], built["en"])
    m = built["mat_r"].copy(); m[381] += 1e-3
    assert R.check_entry_rows(m, built["keys_r"], built["texts_r"], *args) == ["gn487a_salon_exception"]               # a wrong vector
    tx = list(built["texts_r"]); tx[382] = "new wording"
    assert R.check_entry_rows(built["mat_r"], built["keys_r"], tx, *args) == ["paye_all_bands_sequence"]               # a reworded served text
    m2 = built["mat_r"].copy(); m2[3] += 1e-3
    assert R.check_entry_rows(m2, built["keys_r"], built["texts_r"], *args) == ["<base rows changed>"]
    with pytest.raises(AssertionError):                                                                               # an entry key that v20 still serves is refused
        R.add_entries(built["mat"], built["k20"], built["t20"], built["emb19"], list(built["old"]["keys"]), {built["k20"][0]: built["k20"][1]})


def test_shown_rows_distinct_rank_and_guard_top3_count_a_repeated_text_once():
    texts = ["A", "B", "A", "C", "D"]
    assert R.shown_rows_of([0, 2, 1, 3], texts, ["A", "B"]) == [0, 2, 1]                  # both rows standing for the selected text A count; C was not selected
    assert R.shown_rows_of([0, 1, 3], ["A", "B", "x", "C"], ["A", "B"]) == [0, 1]         # no repeated text: the old behaviour
    order = [2, 0, 1, 3, 4]
    assert R.distinct_rank(order, texts, 0) == 1 and R.distinct_rank(order, texts, 2) == 1 and R.distinct_rank(order, texts, 1) == 2 and R.distinct_rank(order, texts, 3) == 3 and R.distinct_rank([0], texts, 4) is None
    rnd = np.random.RandomState(3)
    for _ in range(50):
        sc = rnd.rand(12)
        assert V.top3_distinct(sc, ["t%d" % i for i in range(12)]) == [int(i) for i in np.argsort(sc)[-3:][::-1]]    # no repeated text: exactly the regen's top-3
    sc = np.array([0.9, 0.89, 0.88, 0.5])
    assert V.top3_distinct(sc, ["A", "A", "B", "C"]) == [0, 2, 3]                                                      # the repeat is counted once


def test_arm_verdict_requires_all_four_limbs():
    assert R.arm_verdict(True, 0, True, True).startswith("PASS")
    for args in ((False, 0, True, True), (True, 1, True, True), (True, 0, False, True), (True, 0, True, False)):
        assert R.arm_verdict(*args).startswith("FAIL")


def test_the_recorded_result_the_adjudication_and_the_cell_text_are_pinned():
    en = _j("eval/controls/w3b_retrieval_entries_2026_12_21.json")
    assert en["recorded_v20_v19vec_result"]["b_double_prime_lost_ids"] == ["eval_064", "eval_259", "eval_317", "eval_342"]
    assert set(en["adjudicated_not_losses"]) == {"eval_064", "eval_259"} and set(en["real_losses_to_fix"]) == {"eval_317", "eval_342"}
    new_keys = _j("scripts/v20_index_rows.json")["new_rows"]
    probes = {}
    for fn in R.PROBE_FILES:
        probes.update(_j("docs/answer_statements/" + fn)["probes"])
    assert sum(len(probes[k]) for k in new_keys) == 44
    doc = open(os.path.join(REPO, "kaggle", "RUN_W3B_SELECTED_SET_2026_12_21.md"), encoding="utf-8").read()
    last = doc.split("# NEXT RUN 3:")[1]
    for needle in ("v20_v19vec_r", "gn487a_salon_exception", "paye_all_bands_sequence", "gn487a_prohibited_activity_4", "paye_bands_monthly_2025_26", "111", "44", "eval_064", "eval_259", "eval_317", "eval_342",
                   "ALREADY RUN", "SAFETY_IMMEDIATE", "NOT RUN"):
        assert needle in last or needle in doc, needle
    cell = last.split("```python")[1].split("```")[0]
    assert "w3b_v19vec_r_2026_12_21 as V" in cell and not any(ln.lstrip().startswith(("!", "%")) for ln in cell.splitlines())
    assert doc.count("ALREADY RUN") >= 2
    src = open(os.path.join(REPO, "eval", "controls", "w3b_v19vec_r_2026_12_21.py"), encoding="utf-8").read()
    assert src.count("raise SystemExit(3)") >= 5 and "np.save" not in src
    note = open(os.path.join(REPO, "docs", "decisions", "2026-12-21_w3b_measure_FAIL.md"), encoding="utf-8").read()
    for needle in ("58dd96abca", "ADOPTED in principle", "NOT A LOSS", "REAL LOSSES", "LANDING REGEN CHANGE", "distinct_by_text", "EXPECTED_SERVED_SHA256", "rag_fact_count"):
        assert needle in note, needle
