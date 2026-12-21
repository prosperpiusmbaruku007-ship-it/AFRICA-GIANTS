# -*- coding: utf-8 -*-
"""The W6 clean-session brief (2026-12-21) and the NEW-rows random-30 tool. The brief carries rules, floors and procedures only, never a burned id or text; its numbers equal the code's; the sampler is reproducible, draws NEW rows
only and fails on nothing to sample (R26: each limb planted both ways). OFFLINE."""
import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import audit_dataset as AD  # noqa: E402
import outputs as OUT  # noqa: E402
import w6_new_rows_sample as WS  # noqa: E402

BRIEF = open(os.path.join(REPO, "docs", "decisions", "2026-12-21_w6_clean_session_brief.md"), encoding="utf-8").read()


def test_the_brief_lists_the_rules_by_id_with_the_floors_the_code_enforces_and_the_binding_amendments():
    for rid in ("H10", "H11", "H12", "H13", "H14", "SC07", "SF14", "SF15", "SF16"):
        assert "| **%s** |" % rid in BRIEF, rid
    assert OUT.FLOOR_OVERRIDES["H10"] == 200 and OUT.FLOOR_OVERRIDES["SF14"] == 100 and "floor **200**" in BRIEF and "floor **100**" in BRIEF
    assert AD.ABSTAIN_CEILING == 0.20 and "<= 20%" in BRIEF and "abstain_ceiling" in BRIEF
    for needle in ("QUAD", "TRIPLE", "COUNTED AND REPORTED SEPARATELY", ">= 40%", "one-fact ANSWER rows >= one-fact abstain rows", "V2 and V3 reported together per sub-pattern", "naomba msaada", "NON-SAFETY", "BINDING ANTI-BIAS",
                   "distractor", "ADJACENT_ASPECT >= 50%", "UNRELATED_SAME_DOMAIN >= 20%", "SCOPE_TRAP >= 10%", "overlap >= 0.4", "fidia", "WCF-versus-OSHA", "laki 8", "30k", "wafanyakazi kama watano",
                   "served index", "never the v19 retrieval passages", "TRAIN SPLIT ONLY FOR NEW ROWS", "VALID split is untouched", "test_v18_round3", "test_valid_relabel", "no xfail left", "random-30", "seed",
                   "overlap_check.py", "REMOVED", "Stop point", "No GPU", "W5", "NOT part of this step", "SAFETY_IMMEDIATE"):
        assert needle.lower() in BRIEF.lower(), needle
    # the spec carries the same rules the brief names
    spec = open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    for rid in ("H10", "H11", "H12", "H13", "H14", "SC07", "SF14", "SF15", "SF16"):
        assert re.search(r"^\| %s \|" % rid, spec, re.M), rid


def test_the_forbidden_list_is_complete_and_the_brief_passes_on_no_burned_id_or_text():
    forbidden = BRIEF.split("**NEVER OPEN, IN ANY FORM")[1].split("**No GPU")[0]
    for needle in ("`eval/`", "`datasets/`", "`PROGRESS.md`", "`docs/decisions/*`", "judge400", "hold-outs", "conversation suites", "sealed", "W3b", "diagnosis output", "ACCESS_LOG"):
        assert needle in forbidden, needle
    assert "WAIVED" in BRIEF and "PROGRESS.md" in BRIEF
    assert not re.search(r"\beval_\d{3}\b", BRIEF) and not re.search(r"\bq1[89]_\d{4,5}\b", BRIEF) and not re.search(r"\bnp_\d+\b|\bs2_\d+\b|\bth_\d+\b", BRIEF), "a burned row id leaked into the brief"
    assert "passes on no question text" in BRIEF and "no number from any burned set" in BRIEF


def test_the_stop_points_and_the_open_questions_are_in_the_brief():
    for needle in ("1. **After the spec-to-rows PLAN", "1b", "2. **After the BUILD + AUDIT", "3. **After the RANDOM-30 file", "OPEN QUESTIONS FOR THE FOUNDER", "withheld_h13.jsonl", "ACCESS_LOG"):
        assert needle in BRIEF, needle


# ---- the NEW-rows sampler ----
def _rows(n_base=60, n_new=120):
    fams = ["U", "AN", "H", "SC", "SF", "CV", "AB", "TN"]
    base = [{"id": "base%03d" % i, "rule_id": "%s%02d" % (fams[i % len(fams)], i % 7), "kind": "answer", "question": "q"} for i in range(n_base)]
    new = [{"id": "new%03d" % i, "rule_id": "%s%02d" % (fams[i % len(fams)], i % 5), "kind": "answer", "question": "q"} for i in range(n_new)]
    return base, new


def test_the_sampler_draws_30_NEW_rows_only_reproducibly_with_every_family_and_at_least_three_safety_rows():
    base, new = _rows()
    out = WS.sample(base + new, {r["id"] for r in base})
    ids = [i for i, _f in out["picks"]]
    assert len(ids) == len(set(ids)) == 30 and all(i.startswith("new") for i in ids), "a base row or a duplicate was drawn"
    assert out["n_new"] == 120 and out["seed"] == int(out["new_ids_sha256"][:8], 16)
    assert WS.sample(new + base, {r["id"] for r in base}) == out                      # order of the input does not matter: reproducible
    fam = [f for _i, f in out["picks"]]
    assert set(fam) == {"U", "AN", "H", "SC", "SF", "CV", "AB", "TN"} and fam.count("SF") >= 3
    other = WS.sample(base + new[:-1], {r["id"] for r in base})                         # a different NEW set is a different seed: cannot be re-rolled by hand but changes with the data
    assert other["seed"] != out["seed"] and other["new_ids_sha256"] != out["new_ids_sha256"]


def test_the_sampler_refuses_when_there_is_nothing_new_and_cannot_evaluate_without_the_files(monkeypatch, capsys):
    base, _new = _rows()
    with pytest.raises(ValueError):
        WS.sample(base, {r["id"] for r in base})
    monkeypatch.setattr(WS, "TRAIN", os.path.join(REPO, "datasets", "does_not_exist", "train.jsonl"))
    assert WS.main(["draw"]) == 2 and "cannot evaluate" in capsys.readouterr().out
    assert WS.main([]) == 2


def test_the_sampler_is_a_tool_and_never_records_a_verdict():
    code = open(os.path.join(REPO, "scripts", "qwen17", "w6_new_rows_sample.py"), encoding="utf-8").read().split('"""', 2)[2]          # the code after the module docstring
    assert "def cmd_record" not in code and "approve" not in code and "reject" not in code.replace("rejects", "")
    assert "draw" in code and "argv[:1] != [\"draw\"]" in code


def test_the_h03_replacement_proposal_validates_against_the_landed_served_text_and_the_bank_is_not_yet_edited():
    import copy
    import json
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import answer_statements as AS
    import gen_floors_step3 as G3
    import phrase_banks as PB
    import statement_rows as SR
    import sw_quality as SQ
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-21_h03_replacement_proposal.md"), encoding="utf-8").read()
    cand = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", doc, re.S).group(1))
    bank = json.load(open(os.path.join(PB.BANK_DIR, "step3_answer_rules_ab.json"), encoding="utf-8"))
    st = SR.approved_statements()
    tx = {k: [st[k], AS.ROW.get(k, "")] for k in st}
    items = bank["banks"]["H03_partial_two_parts"]["items"]
    assert items[18]["fact"] in ("gn487a_penalty_noncitizen", cand["fact"]), "item #19 is neither the committed one nor the proposed one"
    fixed = copy.deepcopy(bank)
    fixed["banks"]["H03_partial_two_parts"]["items"][18] = cand
    assert G3.validate(fixed, st, tx, SQ.kenyan_markers, SQ.copies_answer, AS.ROW) == []                       # the proposal is sound under the landed text
    # R26: the validator can fail on the committed item #19 (the reason it is being replaced) when it is still there
    if items[18]["fact"] == "gn487a_penalty_noncitizen":
        bad = G3.validate(bank, st, tx, SQ.kenyan_markers, SQ.copies_answer, AS.ROW)
        assert len(bad) == 1 and bad[0][1] == 19 and "anayemsaidia" in bad[0][3]
    assert cand["fact"] == "gn487a_effective_date" and cand["twin"]["facts"] == ["gn487a_effective_date", "gn487a_penalty_noncitizen"]
