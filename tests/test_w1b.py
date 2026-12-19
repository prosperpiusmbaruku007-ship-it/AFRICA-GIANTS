# -*- coding: utf-8 -*-
"""W1b tools: the OOV screen is planted (it flags nonsense words, it does not flag vocabulary words, numbers, names, URLs or listed loanwords), and the blind-read tool unblinds ONLY in `record`, refuses a folder inside the repo,
refuses blank/invalid marks, and applies the pre-registered decision rule exactly."""
import csv, json, os, sys
import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")); sys.path.insert(0, os.path.join(REPO, "scripts", "w1b")); sys.path.insert(0, REPO)
import w1b_oov as O  # noqa: E402
import blind_read as B  # noqa: E402


def test_oov_flags_nonsense_and_ignores_numbers_names_urls_and_loanwords():
    vocab = {"kiwango", "cha", "kodi", "ni", "asilimia", "kwa", "huduma", "thibitisha", "na"}
    assert O.counted_tokens("Kiwango cha kodi ni asilimia 18 kwa huduma. Thibitisha na TRA (tra.go.tz) VAT return invoice") == ["cha", "kodi", "asilimia", "kwa", "huduma"], "numbers, acronyms, URLs, capitalised and 1-2 letter words, listed loanwords are not tested"
    clean = O.oov_stats(["Kiwango cha kodi ni asilimia 18 kwa huduma"], vocab)
    bad = O.oov_stats(["Kiwango cha kodi iliowaandisha usioya kwa huduma"], vocab)
    assert clean["mean_oov_rate"] == 0 and clean["share_replies_with_oov"] == 0
    assert bad["share_replies_with_oov"] == 1 and bad["mean_oov_rate"] == pytest.approx(2 / 6, abs=1e-3)
    assert O.oov_stats(["TRA 18 %"], vocab)["replies"] == 0, "a reply with no tested word is skipped, not counted as clean"


def test_oov_output_is_counts_only_and_has_the_pinned_vocabulary_fields():
    p = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19", "w1b_oov_out.json")
    if not os.path.exists(p):
        pytest.skip("not run yet")
    r = json.load(open(p, encoding="utf-8"))
    for k in ("primary", "secondary_plus_served_index"):
        assert r[k]["vocab_size"] > 1000 and len(r[k]["vocab_sha256"]) == 64 and set(r[k]["systems"]) == {"v19", "v18", "live"}
    blob = json.dumps(r, ensure_ascii=False)
    assert "Thibitisha na" not in blob and "asilimia" not in blob, "no reply text or word lists in the record"


def _fill(d, fn):
    p = os.path.join(d, B.MARKS)
    rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "reply_1", "reply_2", "note"])
        for r in rows:
            a, b = fn(r["id"]); w.writerow([r["id"], a, b, ""])


def _outside(monkeypatch, tmp_path):
    """The pre-push hook runs pytest with its temp dir INSIDE .git, so the tool's own repo-root test is pointed at a fake root: tmp_path/fakerepo is 'the repo', tmp_path/outside is not inside it."""
    monkeypatch.setattr(B, "REPO", str(tmp_path / "fakerepo"))
    return str(tmp_path / "outside" / "w1b")


def test_prepare_refuses_a_folder_inside_the_repo_and_record_refuses_blank_marks(tmp_path, monkeypatch):
    d = _outside(monkeypatch, tmp_path)
    with pytest.raises(SystemExit):
        B.prepare(str(tmp_path / "fakerepo" / "blind_inside"))
    with pytest.raises(SystemExit):
        B.prepare(str(tmp_path / "fakerepo"))
    B.prepare(d)
    sheet = open(os.path.join(d, B.SHEET), encoding="utf-8").read()
    assert "v19" not in sheet.lower() and "live" not in sheet.lower().replace("deliver", ""), "system labels are never on the sheet"
    assert len(list(csv.DictReader(open(os.path.join(d, B.MARKS), encoding="utf-8")))) == 40
    with pytest.raises(SystemExit):
        B.record(d, out=str(tmp_path / "r.json"))                       # blank marks


def test_record_unblinds_by_the_derived_order_and_applies_the_decision_rule(tmp_path, monkeypatch):
    d = _outside(monkeypatch, tmp_path); B.prepare(d)
    # v19's reply is 'garbled' and live's 'fluent' wherever it sits: the marks, written blind, must unblind to exactly that
    _fill(d, lambda i: ("garbled", "fluent") if B.v19_first(i) else ("fluent", "garbled"))
    r = B.record(d, out=str(tmp_path / "r.json"))
    assert r["counts"]["v19"]["garbled"] == 40 and r["counts"]["live"]["fluent"] == 40
    assert r["rule"]["writer_model_choice_becomes_a_v20_decision_item"] is True
    # the reverse: live garbled, v19 fluent -> the rule does NOT fire
    _fill(d, lambda i: ("fluent", "garbled") if B.v19_first(i) else ("garbled", "fluent"))
    r2 = B.record(d, out=str(tmp_path / "r2.json"))
    assert r2["counts"]["v19"]["garbled"] == 0 and r2["rule"]["writer_model_choice_becomes_a_v20_decision_item"] is False
    # 25% limb alone: v19 10 of 40 garbled, live 10 of 40 garbled (not >= 2x) -> fires by the 25% limb
    ids = [r["id"] for r in csv.DictReader(open(os.path.join(d, B.MARKS), encoding="utf-8"))]
    gar = set(ids[:10])
    def f(i):
        v, l = ("garbled" if i in gar else "fluent"), ("garbled" if i in gar else "fluent")
        return (v, l) if B.v19_first(i) else (l, v)
    _fill(d, f)
    r3 = B.record(d, out=str(tmp_path / "r3.json"))
    assert r3["rule"]["v19_garbled_share_ge_2x_live"] is False and r3["rule"]["v19_garbled_share_ge_25pct"] is True and r3["rule"]["writer_model_choice_becomes_a_v20_decision_item"] is True


def test_order_is_balanced_and_the_sample_is_the_fixed_draw():
    v19, live = B.load()
    ids = B.sample_ids(set(v19) & set(live))
    assert len(ids) == 40 and ids == B.sample_ids(set(v19) & set(live))
    assert 10 <= sum(B.v19_first(i) for i in ids) <= 30, "order is randomised per pair, not constant"
