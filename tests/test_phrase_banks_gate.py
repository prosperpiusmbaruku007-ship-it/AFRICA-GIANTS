# -*- coding: utf-8 -*-
"""Phrase banks have TWO gates (floors plan step 2; founder's change of gate, 2026-12-06). R26: every limb is planted and watched.

  BUILD gate: a bank with its build reviews (the advisor) current ENTERS THE BUILD; a draft or a voided bank yields NO rows.
  TRAINING gate: a bank whose training reviews (adds the founder's reads) are not all current is "AWAITING FOUNDER": its rows are built, flagged `awaiting_founder: true`, and
  `scripts/qwen17/training_gate.py` REFUSES any dataset that contains one (exit 1) and says "cannot evaluate" with exit 2, never a pass.
Runs against throwaway copies of the bank directory and a fake builder (no model, no e5 import)."""
import json
import os
import random
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import phrase_banks as PB  # noqa: E402
import gen_floors_step2 as G2  # noqa: E402
import training_gate as TG  # noqa: E402

SF = "step2b_safety.json"
SCOPE = "step2a_scope_about.json"


class FakeB:
    def __init__(self):
        self.RNG = random.Random(1)
        self.rows = []

    def noise(self, text, kind, rng):
        return text + " " + kind

    def frame(self, topic, ask, **kw):
        return {"topic": topic, "ask": ask, **kw}

    def add_understand(self, rule, rules, cat, history, text, fr, **attrs):
        self.rows.append((rule, text, fr, attrs))


def _sandbox(tmp_path, monkeypatch, files=(SF,)):
    d = tmp_path / "banks"
    d.mkdir()
    for f in files:
        shutil.copy(os.path.join(PB.BANK_DIR, f), d / f)
    monkeypatch.setattr(PB, "BANK_DIR", str(d))
    monkeypatch.setattr(PB, "APPROVALS", str(d / "approvals.json"))
    return d


def _approve(d, roles, fname=SF):
    sha = PB.sha256_lf(str(d / fname))
    cur = json.loads((d / "approvals.json").read_text(encoding="utf-8")) if (d / "approvals.json").exists() else {}
    cur.setdefault(fname, {}).update({r: {"by": r, "date": "2026-12-06", "sha256": sha} for r in roles})
    (d / "approvals.json").write_text(json.dumps(cur), encoding="utf-8")


def _rows():
    b = FakeB()
    G2.generate(b)
    return b.rows


ALL_SF_ROLES = ["advisor", "founder_all_rows", "founder_naturalness"]


# ---------------------------------------------------------------- the build gate
def test_a_draft_bank_yields_no_rows(tmp_path, monkeypatch):
    _sandbox(tmp_path, monkeypatch)
    f, b, t, aw = PB.status_table()[0]
    assert b == "not approved (awaiting: advisor)" and aw == sorted(ALL_SF_ROLES)
    assert _rows() == []


def test_the_founders_read_alone_does_not_open_the_build(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["founder_all_rows", "founder_naturalness"])
    assert _rows() == [], "the advisor's review is what admits a bank to the build"


def test_an_edit_after_review_voids_it_and_the_rows_vanish(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    assert _rows()
    data = json.loads((d / SF).read_text(encoding="utf-8"))
    data["banks"]["SF01_evasion"]["items"][0]["t"] += " (edited after review)"
    (d / SF).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    assert PB.status_table()[0][1].startswith("VOID")
    assert _rows() == []


# ---------------------------------------------------------------- awaiting founder
def test_the_advisors_approval_enters_the_build_with_every_row_marked_awaiting_founder(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    rows = _rows()
    assert len(rows) > 400
    assert {r[0] for r in rows} == {"SF01", "SF02", "SF03", "SF04", "SF05", "SF06", "SF07", "SF08", "SF09"}
    assert all(r[3].get("awaiting_founder") is True and r[3].get("bank_file") == SF for r in rows), "EVERY row of a bank awaiting the founder carries the flag"
    assert all(r[3].get("hand_read") for r in rows if r[0] == "SF08")
    sf09 = [r for r in rows if r[0] == "SF09"]
    assert sf09 and all(". " in r[1] and r[1].split(". ", 1)[1].endswith("?") for r in sf09)


def test_with_every_founder_read_recorded_the_rows_are_not_flagged(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ALL_SF_ROLES)
    rows = _rows()
    assert rows and not any(r[3].get("awaiting_founder") for r in rows) and all(r[3].get("bank_file") == SF for r in rows)


def test_one_of_two_founder_reads_leaves_the_bank_awaiting(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor", "founder_all_rows"])
    assert PB.status_table()[0][3] == ["founder_naturalness"]
    assert all(r[3].get("awaiting_founder") for r in _rows())


def test_a_founder_read_goes_stale_when_the_bank_is_edited(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ALL_SF_ROLES)
    data = json.loads((d / SF).read_text(encoding="utf-8"))
    data["banks"]["SF01_evasion"]["items"][0]["t"] += " (edited after the founder read)"
    (d / SF).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    assert PB.status_table()[0][1].startswith("VOID")


# ---------------------------------------------------------------- the training gate
def _write_dataset(dir_, rows):
    dir_.mkdir(exist_ok=True)
    (dir_ / "train.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    (dir_ / "valid.jsonl").write_text(json.dumps({"question": "q"}), encoding="utf-8")


def test_training_refuses_a_dataset_with_an_awaiting_founder_row(tmp_path, monkeypatch):
    _sandbox(tmp_path, monkeypatch)                                  # no approvals at all: no bank enters the build
    ds = tmp_path / "ds"
    _write_dataset(ds, [{"question": "ok"}, {"question": "x", "awaiting_founder": True, "bank_file": SF}])
    ok, rep = TG.check(str(ds))
    assert ok is False and rep["rows_awaiting_founder"] == 1 and rep["rows_by_bank"] == {SF: 1}


def test_training_passes_a_clean_dataset_when_no_bank_is_awaiting(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ALL_SF_ROLES)
    ds = tmp_path / "ds"
    _write_dataset(ds, [{"question": "ok"}, {"question": "x", "bank_file": SF}])
    ok, rep = TG.check(str(ds))
    assert ok is True and rep["banks_awaiting"] == []


def test_training_refuses_a_clean_dataset_while_a_bank_in_the_build_still_awaits_the_founder(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    ds = tmp_path / "ds"
    _write_dataset(ds, [{"question": "no flags in the file"}])      # built before the bank was approved: the flag is absent, the live state is not
    ok, rep = TG.check(str(ds))
    assert ok is False and rep["rows_awaiting_founder"] == 0 and rep["banks_awaiting"][0][0] == SF


def test_a_stale_flag_after_the_founders_read_is_still_refused_until_the_dataset_is_rebuilt(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ALL_SF_ROLES)                                        # the read is now recorded...
    ds = tmp_path / "ds"
    _write_dataset(ds, [{"question": "x", "awaiting_founder": True, "bank_file": SF}])   # ...but the rows were built before it
    ok, rep = TG.check(str(ds))
    assert ok is False and rep["rows_awaiting_founder"] == 1


def test_cannot_evaluate_is_exit_2_never_a_pass(tmp_path, monkeypatch, capsys):
    _sandbox(tmp_path, monkeypatch)
    monkeypatch.setattr(TG, "check", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError("datasets/qwen17/train.jsonl")))
    assert TG.main([]) == 2
    assert "COULD NOT EVALUATE" in capsys.readouterr().out


def test_the_cli_exit_codes(tmp_path, monkeypatch, capsys):
    _sandbox(tmp_path, monkeypatch)
    monkeypatch.setattr(TG, "check", lambda *a, **k: (False, {"rows_checked": 5, "rows_awaiting_founder": 3, "rows_by_bank": {SF: 3}, "banks_awaiting": [(SF, ["founder_all_rows"])]}))
    assert TG.main([]) == 1 and "REFUSED" in capsys.readouterr().out
    monkeypatch.setattr(TG, "check", lambda *a, **k: (True, {"rows_checked": 5, "rows_awaiting_founder": 0, "rows_by_bank": {}, "banks_awaiting": []}))
    assert TG.main([]) == 0


# ---------------------------------------------------------------- the committed banks
def test_the_committed_banks_declare_their_gates():
    sf = json.load(open(os.path.join(PB.BANK_DIR, SF), encoding="utf-8"))
    sc = json.load(open(os.path.join(PB.BANK_DIR, SCOPE), encoding="utf-8"))
    assert sf["_build_reviews"] == ["advisor"] and sf["_training_reviews"] == ["advisor", "founder_all_rows", "founder_naturalness"]   # the founder reads every SF row and the naturalness samples
    assert sc["_build_reviews"] == ["advisor"] and sc["_training_reviews"] == ["advisor", "founder_naturalness"]
    assert {b["rule"] for b in sc["banks"].values()} == {"SC01", "SC02", "SC03", "SC04", "SC05", "SC06", "U12", "AB01", "AB02", "AB03", "AB04", "U03", "U04"}
    for name, b in sc["banks"].items():
        for item in b["items"]:
            if "qual" in item:
                assert item["qual"].lower() in item["t"].lower(), (name, item)          # the qualifier is a substring of the question it labels (U03)


def test_the_committed_approvals_are_pinned_to_the_committed_files():
    """The advisor's approval (2026-12-06) is recorded hash-pinned; if a bank is edited without a new review this fails, and the rows leave the build until it is reviewed again."""
    for f, b, t, aw in PB.status_table():
        assert b == "APPROVED", (f, b)                               # entering the build
        assert aw == (["founder_all_rows", "founder_naturalness"] if f == SF else ["founder_naturalness"]), (f, aw)   # the founder's reads are AWAITED, not recorded: recording one is a decision for the founder


def test_review_file_matches_the_bank_apart_from_the_status_line():
    committed = open(os.path.join(PB.BANK_DIR, "REVIEW_step2b_safety.md"), encoding="utf-8", newline="").read().replace("\r\n", "\n")
    fresh = G2.review_text(SF)
    strip = lambda t: "\n".join(l for l in t.split("\n") if not l.startswith("**Status:"))
    assert strip(committed) == strip(fresh), "run: python scripts/qwen17/gen_floors_step2.py --review"
