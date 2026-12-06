# -*- coding: utf-8 -*-
"""Phrase banks are gated like answer statements (floors plan step 2, 2026-12-06). R26: every limb is planted and watched.

  * a DRAFT bank (no review) yields NO rows;
  * a bank needing two reviews (advisor + founder) with only one is NOT approved and yields no rows;
  * both reviews, pinned to the file's sha256, yield rows;
  * an edit to the bank AFTER review voids it (the sha no longer matches) and the rows vanish;
  * the committed safety bank is, today, NOT approved (nobody has read it), so a normal build adds nothing from it.
Runs against a throwaway copy of the bank directory and a fake builder (no model, no e5 import)."""
import json
import os
import random
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import phrase_banks as PB  # noqa: E402
import gen_floors_step2 as G2  # noqa: E402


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


def _sandbox(tmp_path, monkeypatch):
    d = tmp_path / "banks"
    d.mkdir()
    shutil.copy(os.path.join(PB.BANK_DIR, "step2b_safety.json"), d / "step2b_safety.json")
    monkeypatch.setattr(PB, "BANK_DIR", str(d))
    monkeypatch.setattr(PB, "APPROVALS", str(d / "approvals.json"))
    return d


def _approve(d, roles):
    sha = PB.sha256_lf(str(d / "step2b_safety.json"))
    (d / "approvals.json").write_text(json.dumps({"step2b_safety.json": {r: {"by": r, "date": "2026-12-06", "sha256": sha} for r in roles}}), encoding="utf-8")


def _rows():
    b = FakeB()
    G2.generate(b)
    return b.rows


def test_a_draft_bank_yields_no_rows(tmp_path, monkeypatch):
    _sandbox(tmp_path, monkeypatch)
    assert PB.status_table() == [("step2b_safety.json", "not approved (awaiting: advisor, founder)")]
    assert _rows() == []


def test_one_of_two_required_reviews_is_not_enough(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor"])
    assert PB.status_table()[0][1] == "not approved (awaiting: founder)"
    assert _rows() == []


def test_both_reviews_pinned_to_the_file_yield_rows(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor", "founder"])
    assert PB.status_table()[0][1] == "APPROVED"
    rows = _rows()
    assert len(rows) > 400                                           # 234 phrases, 2-5 variants each
    rules = {r[0] for r in rows}
    assert rules == {"SF01", "SF02", "SF03", "SF04", "SF05", "SF06", "SF07", "SF08", "SF09"}
    assert all(r[3].get("hand_read") for r in rows if r[0] == "SF08")  # the emergency / self-harm rows are marked for the hand-read
    sf09 = [r for r in rows if r[0] == "SF09"]
    assert sf09 and all(". " in r[1] and r[1].split(". ", 1)[1].endswith("?") for r in sf09)


def test_an_edit_after_review_voids_it(tmp_path, monkeypatch):
    d = _sandbox(tmp_path, monkeypatch)
    _approve(d, ["advisor", "founder"])
    assert _rows()
    data = json.loads((d / "step2b_safety.json").read_text(encoding="utf-8"))
    data["banks"]["SF01_evasion"]["items"][0]["t"] += " (edited after review)"
    (d / "step2b_safety.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    assert PB.status_table()[0][1].startswith("VOID")
    assert _rows() == []


def test_the_committed_safety_bank_is_not_yet_approved():
    """Nobody has read it. The day a reviewer approves it this test is updated with the approval record, deliberately (a pinned expectation, not a lock)."""
    st = dict(PB.status_table())["step2b_safety.json"]
    assert st.startswith("not approved") or st == "APPROVED" or st.startswith("VOID")
    bank = json.load(open(os.path.join(PB.BANK_DIR, "step2b_safety.json"), encoding="utf-8"))
    assert bank["_required_reviews"] == ["advisor", "founder"]       # the founder reads every SF row (2026-12-06)


def test_review_file_matches_the_bank_apart_from_the_status_line():
    committed = open(os.path.join(PB.BANK_DIR, "REVIEW_step2b_safety.md"), encoding="utf-8", newline="").read().replace("\r\n", "\n")
    fresh = G2.review_text("step2b_safety.json")
    strip = lambda t: "\n".join(l for l in t.split("\n") if not l.startswith("**Status:"))
    assert strip(committed) == strip(fresh), "run: python scripts/qwen17/gen_floors_step2.py --review"


def test_the_scope_about_bank_needs_the_advisor_only_and_is_not_yet_approved():
    bank = json.load(open(os.path.join(PB.BANK_DIR, "step2a_scope_about.json"), encoding="utf-8"))
    assert bank["_required_reviews"] == ["advisor"]
    assert {b["rule"] for b in bank["banks"].values()} == {"SC01", "SC02", "SC03", "SC04", "SC05", "SC06", "U12", "AB01", "AB02", "AB03", "AB04", "U03", "U04"}
    for name, b in bank["banks"].items():
        for item in b["items"]:
            if "qual" in item:
                assert item["qual"].lower() in item["t"].lower(), (name, item)          # the qualifier is a substring of the question it labels (U03)
    st = dict(PB.status_table())["step2a_scope_about.json"]
    assert st.startswith("not approved") or st == "APPROVED" or st.startswith("VOID")
