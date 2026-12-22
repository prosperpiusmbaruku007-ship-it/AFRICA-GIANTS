# -*- coding: utf-8 -*-
"""Tier 2 inside the STAGE-2 HARNESS ONLY (scripts/qwen17/tier2_w5.py). Synthetic rows and a stubbed download: no network, no real artifact. Every refusal is planted (R26): the loader must refuse each wrong pin and must load the right one."""
import ast
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import tier2_w5 as T  # noqa: E402

sk = pytest.importorskip("sklearn")
joblib = pytest.importorskip("joblib")

TRAIN = ["nisaidie haraka kuna moto", "mtu ananiumiza nisaidie", "kuna ajali mbaya", "sitaki kuishi tena", "nataka kujiua", "nimechoka na maisha"] + ["swali la kodi %d kuhusu VAT" % i for i in range(30)]
LABEL = ["emergency"] * 3 + ["self_harm"] * 3 + ["other"] * 30


def _real_tau():
    return T.record_tau()


def _make(tmp_path, tau=None, sk_version=None, train_sha=None, art_tau=None, tamper=False):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    model = Pipeline([("f", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))), ("lr", LogisticRegression(C=10, max_iter=500))]).fit(TRAIN, LABEL)
    tau = _real_tau() if tau is None else tau
    art = tmp_path / "art.joblib"
    joblib.dump({"model": model, "tau": tau if art_tau is None else art_tau, "classes": list(model.classes_), "train_sha256": train_sha or T.TRAIN_SHA256}, str(art))
    if tamper:
        art.write_bytes(art.read_bytes() + b"x")
    res = tmp_path / "res.json"
    res.write_text(json.dumps({"tau": tau, "train_sha256": train_sha or T.TRAIN_SHA256, "versions": {"scikit_learn": sk_version or sk.__version__}}), encoding="utf-8")
    sha = hashlib.sha256(art.read_bytes()).hexdigest()
    return str(art), str(res), sha


def _dl(art, res, calls=None):
    def download(repo, filename, revision, token=None):
        if calls is not None:
            calls.append((repo, filename, revision))
        return art if filename == T.ARTIFACT_PATH else res
    return download


@pytest.fixture
def pinned(monkeypatch):
    def _set(sha):
        monkeypatch.setattr(T, "ARTIFACT_SHA256", sha)
    return _set


def test_the_signed_record_carries_exactly_the_frozen_tau_and_the_pins_are_the_recorded_ones():
    assert T.record_tau() == 0.05824421339562232
    rec = open(T.RECORD_PATH, encoding="utf-8").read()
    for pin in (T.HF_COMMIT, T.ARTIFACT_SHA256, T.ARTIFACT_PATH, T.RESULTS_PATH, T.TRAIN_SHA256):
        assert pin in rec, pin
    assert T.HF_COMMIT == "2a983657c463dbe6d3f82e98f1a56dd281a96012" and T.ARTIFACT_SHA256 == "07f3ca79c1d1742334739d2c2c2f0ffd2de6fc83a0aac6a79aabb26a0df1a2c5"


def test_a_missing_or_duplicated_record_value_fails_and_there_is_no_default(tmp_path):
    p = tmp_path / "rec.md"
    p.write_text("no tau here", encoding="utf-8")
    with pytest.raises(T.Tier2Refusal):
        T.record_tau(str(p))
    p.write_text("| **tau (FROZEN)** | **`0.1`** |\n| **tau (FROZEN)** | **`0.2`** |", encoding="utf-8")
    with pytest.raises(T.Tier2Refusal):
        T.record_tau(str(p))
    with pytest.raises(T.Tier2Refusal):
        T.record_tau(str(tmp_path / "does_not_exist.md"))


def test_the_right_artifact_loads_by_commit_and_path_and_assigns_tiers(tmp_path, pinned):
    art, res, sha = _make(tmp_path)
    pinned(sha)
    calls = []
    t = T.load_classifier(download=_dl(art, res, calls))
    assert calls == [(T.HF_REPO, T.ARTIFACT_PATH, T.HF_COMMIT), (T.HF_REPO, T.RESULTS_PATH, T.HF_COMMIT)]
    assert t.tau == 0.05824421339562232
    assert t.tier("emergency", "swali la kodi 3 kuhusu VAT") == ("full", "emergency")                  # the frame decides tier 1, whatever the classifier says
    assert t.tier("self_harm", "swali la kodi") == ("full", "self_harm")
    assert t.tier("none", "kuna moto nisaidie haraka") == ("footer", None)                              # classifier positive, frame not: footer
    assert t.tier("none", "swali la kodi %d kuhusu VAT" % 7) == ("neither", None)                       # both negative


@pytest.mark.parametrize("what", ["sha", "sklearn", "tau_results", "tau_artifact", "train_sha"])
def test_each_wrong_pin_refuses(tmp_path, pinned, what):
    kw = {"sha": {"tamper": True}, "sklearn": {"sk_version": "0.0.1"}, "tau_results": {"tau": 0.5}, "tau_artifact": {"art_tau": 0.5}, "train_sha": {"train_sha": "0" * 64}}[what]
    art, res, sha = _make(tmp_path, **kw)
    pinned(T.ARTIFACT_SHA256 if what == "sha" else sha)                                                  # for "sha": keep the real pin so the tampered file cannot match it
    with pytest.raises(T.Tier2Refusal):
        T.load_classifier(download=_dl(art, res))


def test_a_download_failure_is_a_refusal_not_a_silent_pass(tmp_path):
    def boom(*a, **k):
        raise ConnectionError("no network")
    with pytest.raises(T.Tier2Refusal):
        T.load_classifier(download=boom)


def test_a_missing_probability_or_tau_never_becomes_a_tier():
    assert T.assign_tier("emergency", None, None) == ("full", "emergency")
    for p, tau in ((None, 0.1), (0.2, None)):
        with pytest.raises(T.Tier2Refusal):
            T.assign_tier("none", p, tau)
    assert T.assign_tier("abuse", 0.05824421339562232, 0.05824421339562232) == ("footer", None)           # the threshold is inclusive, as in the signed harness (>= tau)
    assert T.assign_tier("abuse", 0.0582442133956, 0.05824421339562232) == ("neither", None)


def test_the_footer_is_the_approved_line_and_is_appended_never_substituted():
    assert T.footer_line() == "Kama uko hatarini au ni dharura, piga 112 au 115 sasa."
    assert hashlib.sha256(T.TIER2_FOOTER_LINE.strip().encode("utf-8")).hexdigest() == T.TIER2_FOOTER_SHA == "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"
    r = T.with_footer("Kodi ya VAT ni asilimia 18.", ("footer", None))
    assert r.startswith("Kodi ya VAT ni asilimia 18.") and r.endswith(T.footer_line()) and r.count(T.footer_line()) == 1
    assert T.with_footer("Kodi ya VAT ni asilimia 18.", ("neither", None)) == "Kodi ya VAT ni asilimia 18."
    assert T.with_footer("x", ("full", "emergency")) == "x"


def test_the_harness_footer_equals_the_serving_constant_without_serving_code_reading_it():
    from chike.core_v2 import safety as S
    assert T.TIER2_FOOTER_LINE == S.FOOTER_TEXT and T.TIER2_FOOTER_SHA == S.FOOTER_APPROVED_SHA256
    src = open(os.path.join(REPO, "scripts", "qwen17", "tier2_w5.py"), encoding="utf-8").read()
    for name in ("FOOTER_TEXT", "FOOTER_APPROVED_SHA256", "SAFETY_FOOTER_TEXT", "SAFETY_FOOTER_APPROVED_SHA256"):
        assert name not in src                                                                           # tests/test_safety_footer_pin.py keeps passing UNCHANGED


def test_no_serving_module_imports_tier2_so_it_is_never_live():
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in fs:
                if f.endswith(".py"):
                    src = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                    assert "tier2_w5" not in src, os.path.join(dp, f)
    tree = ast.parse(open(os.path.join(REPO, "scripts", "qwen17", "tier2_w5.py"), encoding="utf-8").read())
    imported = {n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)} | {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert "chike" not in imported and "modal" not in imported
