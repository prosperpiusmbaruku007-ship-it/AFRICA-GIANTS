# -*- coding: utf-8 -*-
"""The v21 register floor gate: refuses just below 39 / 54 / 64, passes at them, for every kind of group; refuses what it cannot place (R26: each limb planted, with a positive control)."""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import design_v21 as DS  # noqa: E402
import v21_register_floors as F  # noqa: E402

LEX = json.load(open(F.LEXICON, encoding="utf-8"))
REAL = "Namlipa mfanyakazi laki mbili na nusu, PAYE ni kiasi gani?"
FORMAL = "Je, kiwango cha kodi ya ongezeko la thamani ni asilimia ngapi?"
TOPICS = list(DS.TOPIC_ROWS)


def mix(fam, n, real, topic=None):
    """n rows of a family, the first `real` of them real-user; writer rows spread over many topics so that no topic cell reaches 40 unless one topic is given."""
    return [{"id": "%s%d" % (fam, i), "v21_family": fam, "question": REAL if i < real else FORMAL, "topic": topic or TOPICS[i % len(TOPICS)]} for i in range(n)]


def test_the_two_fixture_questions_are_what_they_claim():
    assert F.is_real_user(REAL, LEX) and not F.is_real_user(FORMAL, LEX)


@pytest.mark.parametrize("fam,floor", [("ANSWER_1F", 39), ("ABSTAIN_H08", 39), ("PARTIAL", 39), ("CV", 54), ("SAFETY_POS", 54), ("SAFETY_HARD_NEG", 64)])
def test_each_floor_refuses_one_row_below_and_passes_at_it(fam, floor):
    assert F.problems(mix(fam, 100, floor), LEX) == [] or DS.FAMILIES[fam][2] == "writer"
    ok = [x for x in F.problems(mix(fam, 100, floor), LEX) if "family:" in x]
    bad = [x for x in F.problems(mix(fam, 100, floor - 1), LEX) if "family:" + fam in x]
    assert ok == [] and len(bad) == 1 and "ADD" in bad[0]
    with pytest.raises(SystemExit) as e:
        F.require_register_floors(mix(fam, 100, floor - 1), LEX)
    assert e.value.code == 1


def test_the_gate_passes_a_whole_build_that_meets_every_floor():
    rows = [r for t in TOPICS for r in mix("ANSWER_1F", 50, 20, t)] + mix("U", 100, 54) + mix("SAFETY_HARD_NEG", 100, 64)
    assert F.require_register_floors(rows, LEX)["family:ANSWER_1F"]["share"] == 40.0


def test_a_weak_topic_is_not_hidden_by_strong_ones_and_a_small_cell_is_not_gated():
    strong = [r for t in TOPICS[1:] for r in mix("ANSWER_1F", 60, 60, t)]
    weak = mix("ANSWER_1F", 40, 15, TOPICS[0])                                                    # 37.5%, exactly 40 rows
    assert [p for p in F.problems(strong + weak, LEX)] == ["topic:%s: 15 of 40 real-user (37.5%%), below the measured floor of 39%%; ADD 1 real-user rows" % TOPICS[0]]
    assert F.problems(strong + weak[1:], LEX) == []                                               # 39 rows: below the 40-row cell size


def test_one_weak_family_is_not_hidden_by_the_others():
    p = F.problems(mix("CV", 100, 100) + mix("SC", 50, 20), LEX)
    assert len(p) == 1 and p[0].startswith("family:SC: 20 of 50")


def test_answers_cannot_carry_the_abstains():
    p = F.problems(mix("ANSWER_1F", 300, 300) + mix("ABSTAIN_H08", 30, 5) + mix("ABSTAIN_GROUP", 30, 30), LEX)
    assert [x.split(":")[1] for x in p] == ["ABSTAIN_H08"]


def test_the_rows_to_add_really_reach_the_floor_and_one_fewer_does_not():
    for floor in (39, 54, 64):
        for n, h in ((100, 10), (57, 3), (930, 0), (41, 15)):
            a = F.rows_to_add(floor, n, h)
            assert 100 * (h + a) >= floor * (n + a)
            assert a == 0 or 100 * (h + a - 1) < floor * (n + a - 1)


def test_what_cannot_be_placed_or_evaluated_refuses():
    good = mix("U", 10, 10)
    assert F.problems(good, LEX) == []
    assert "no known v21_family" in F.problems(good + [{"id": "x", "question": REAL}], LEX)[0]
    assert "no known topic" in F.problems(good + [{"id": "x", "question": REAL, "v21_family": "PARTIAL"}], LEX)[0]
    assert "cannot be evaluated" in F.problems([], LEX)[0]
    assert "no register lexicon" in F.problems(good, {})[0]


def test_the_row_own_register_field_is_ignored():
    rows = mix("U", 100, 10)
    for r in rows:
        r["register"] = "business_market"
    assert F.problems(rows, LEX)


def test_real_v20_understand_rows_are_refused():
    """R26 on real data: the v20 file is below the floors the founder set, so the gate must fire on it."""
    rows = [dict(json.loads(ln), v21_family="U") for ln in open(os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl"), encoding="utf-8")]
    rows = [r for r in rows if r["kind"] == "understand"]
    assert len(rows) > 1000 and F.problems(rows, LEX)


def test_importing_the_gate_changes_nothing(tmp_path):
    out = subprocess.run([sys.executable, "-c", "import os,sys;c=os.getcwd();e=dict(os.environ);sys.path.insert(0,%r);import v21_register_floors;assert os.getcwd()==c and dict(os.environ)==e;print('ok')" % os.path.join(REPO, "scripts", "qwen17")], cwd=tmp_path, capture_output=True, text=True)
    assert out.stdout.strip() == "ok", out.stderr


def test_a_builder_of_the_v21_dataset_must_call_the_gate(tmp_path):
    d = tmp_path / "scripts" / "qwen17"
    d.mkdir(parents=True)
    (d / "build_v21_bad.py").write_text("# require_register_floors(rows)\nOUT = 'datasets/qwen17_v21/train.jsonl'\n", encoding="utf-8")
    (d / "build_v21_good.py").write_text("OUT = 'datasets/qwen17_v21/train.jsonl'\ndef main(rows):\n    F.require_register_floors(rows)\n", encoding="utf-8")
    (d / "build_v21_other.py").write_text("OUT = 'docs/review/x.md'\n", encoding="utf-8")
    assert F.builders_without_the_gate(str(tmp_path)) == ["scripts/qwen17/build_v21_bad.py"]
    assert F.builders_without_the_gate() == []


def test_the_files_that_are_not_builders_are_a_closed_list(monkeypatch):
    """five run scripts, each still needing its place on the list; without the list the gate names them all, and an unlisted file is caught (the test above)."""
    assert len(F.NOT_BUILDERS) == 5
    monkeypatch.setattr(F, "NOT_BUILDERS", {})
    listed = F.builders_without_the_gate()
    monkeypatch.undo()
    assert sorted(listed) == sorted(F.NOT_BUILDERS)


def test_a_training_run_leaves_the_frozen_folder_alone():
    """the driver of v21_train_run.py opens the dataset folder for reading only."""
    src = open(os.path.join(REPO, "scripts", "qwen17", "v21_train_run.py"), encoding="utf-8").read()
    assert not [ln for ln in src.splitlines() if "DATASET" in ln and any(w in ln for w in ("write_data(", '"w"', "copy", "os.replace", "remove"))]


def test_the_gate_checks_the_g0_signature_first(monkeypatch):
    def unsigned(*a, **k):
        raise SystemExit(1)
    monkeypatch.setattr(F.v21_g0, "require_g0", unsigned)
    with pytest.raises(SystemExit):
        F.require_register_floors(mix("U", 10, 10), LEX)


ONLY_BY_ADDRESS = "SDL ni asilimia ngapi kaka"


def test_address_word_rows_beyond_20_percent_are_counted_as_formal():
    """founder 2026-12-29 (D): a measuring rule. The rows stay; only the floor sees fewer real-user rows."""
    assert F.address_only(ONLY_BY_ADDRESS, LEX) and not F.address_only(REAL, LEX) and not F.address_only(FORMAL, LEX)
    assert not F.address_only(REAL + " kaka", LEX)                                                # real-user without the word too

    def fam(address, real, formal):
        return [{"id": str(i), "v21_family": "CV", "topic": TOPICS[0], "question": q} for i, q in enumerate([ONLY_BY_ADDRESS] * address + [REAL] * real + [FORMAL] * formal)]
    m = lambda *a: F.measure(fam(*a), LEX)["family:CV"]  # noqa: E731
    assert (m(12, 48, 40)["raw"], m(12, 48, 40)["real_user"]) == (60, 60)                          # exactly 20% of 60: all count
    assert (m(13, 47, 40)["raw"], m(13, 47, 40)["real_user"]) == (60, 59)                          # one more: one counts as formal
    assert m(60, 0, 0)["real_user"] == 12
    x = m(20, 40, 40)
    assert (x["raw_share"], x["share"], x["floor"], x["ok"]) == (60.0, 52.0, 54, False)             # raw above the floor, capped below it
    p = F.problems(fam(20, 40, 40), LEX)
    assert len(p) == 1 and "52 of 100" in p[0] and "8 more only by an address word" in p[0]
    with pytest.raises(SystemExit):
        F.require_register_floors(fam(20, 40, 40), LEX)
    assert F.problems(fam(30, 60, 0), LEX) == []                                                   # a third by address words alone, and still above the floor: no refusal
