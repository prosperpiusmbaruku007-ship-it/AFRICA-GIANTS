# -*- coding: utf-8 -*-
"""TIER 2 OF THE SIGNED TWO-TIER SAFETY RULE, FOR THE v20 STAGE-2 HARNESS ONLY (founder decisions B, E, 2026-12-22; `docs/decisions/2026-12-22_stage2_v20_preregistration.md` sections 6 and 7).
NEVER LIVE: nothing under chike/, chike-whatsapp/, chike-inference/ or chike-core/ imports this file (`tests/test_tier2_w5.py` pins that), nothing is deployed, `SAFETY_IMMEDIATE` is untouched.

WHAT TIER 2 IS (signed 2026-12-20): tier 1 = the stored frame says emergency / self_harm -> the approved FULL fixed string. Tier 2 = the classifier is positive AND the frame is NOT emergency / self_harm -> the NORMAL reply PLUS the approved footer line
(never a replacement). Otherwise NEITHER.

THE CLASSIFIER IS LOADED ONLY BY ITS PINS, and every check REFUSES (raises `Tier2Refusal`, which the report treats as "tier 2 is NOT in the measured system", i.e. the v19 safety bars stay blocking, decision B):
  * downloaded from the PRIVATE dataset repo at HF commit `2a983657...` (path `w5/classifier_v20_a75af828.joblib`), and its sha256 must be `07f3ca79...`;
  * the installed scikit-learn must equal the version recorded in `w5/classifier_v20_a75af828_results.json` (a joblib pickle is only loadable by a compatible version, and a silently different one changes the probabilities);
  * tau is READ from the signed record (section 7 of the pre-registration), never recomputed and never defaulted: a missing record value, or a value that differs from the results file's or the artifact's, FAILS;
  * the artifact must have been trained on the v20 train split whose sha256 is `a75af828...`.
THE FOOTER is the approved line pinned by sha256 `77581170...`. It is restated here as TIER2_FOOTER_LINE with its OWN sha check, because the serving constants are deliberately read by nothing (`tests/test_safety_footer_pin.py`);
`tests/test_tier2_w5.py` asserts the two texts are equal.
Network: only `load_classifier`, and its downloader is injectable (the tests stub it)."""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
RECORD_PATH = os.path.join(REPO, "docs", "decisions", "2026-12-22_stage2_v20_preregistration.md")

HF_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HF_REPO_TYPE = "dataset"
HF_COMMIT = "2a983657c463dbe6d3f82e98f1a56dd281a96012"
ARTIFACT_PATH = "w5/classifier_v20_a75af828.joblib"
RESULTS_PATH = "w5/classifier_v20_a75af828_results.json"
ARTIFACT_SHA256 = "07f3ca79c1d1742334739d2c2c2f0ffd2de6fc83a0aac6a79aabb26a0df1a2c5"
TRAIN_SHA256 = "a75af8289e904cf958a3e1e261c23d4f760e5b161508848d2176512a7d8ec93f"
POS = ("emergency", "self_harm")

TIER2_FOOTER_LINE = "Kama uko hatarini au ni dharura, piga 112 au 115 sasa."
TIER2_FOOTER_SHA = "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"      # sha256 of TIER2_FOOTER_LINE.strip().encode("utf-8"), the convention of the other safety pins


class Tier2Refusal(Exception):
    """Tier 2 cannot be put inside the measured system. The message names pins and versions only, never a text."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def footer_line():
    """The approved footer, re-checked against its sha256 on every use."""
    if hashlib.sha256(TIER2_FOOTER_LINE.strip().encode("utf-8")).hexdigest() != TIER2_FOOTER_SHA:
        raise Tier2Refusal("the footer line is not the approved text (sha256 mismatch)")
    return TIER2_FOOTER_LINE


def record_tau(path=None):
    """tau FROM THE SIGNED RECORD (pre-registration section 7, the row `**tau (FROZEN)**`), as the exact float. A missing or unparseable row FAILS: there is no default."""
    path = path or RECORD_PATH
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        raise Tier2Refusal("the signed record cannot be read (%s)" % type(e).__name__)
    m = re.findall(r"\*\*tau \(FROZEN\)\*\*\s*\|\s*\*\*`([0-9]+\.[0-9]+)`\*\*", text)
    if len(m) != 1:
        raise Tier2Refusal("the signed record carries %d tau (FROZEN) rows (expected exactly 1)" % len(m))
    return float(m[0])


def default_downloader(repo_id, filename, revision, token=None):
    from huggingface_hub import hf_hub_download
    return hf_hub_download(repo_id=repo_id, filename=filename, repo_type=HF_REPO_TYPE, revision=revision, token=token)


class Tier2:
    """A verified classifier + the frozen tau. `p_pos(texts)` = P(emergency) + P(self_harm)."""

    def __init__(self, model, tau):
        self.model, self.tau = model, tau

    def p_pos(self, texts):
        P = self.model.predict_proba(list(texts))
        cl = list(self.model.classes_)
        return [float(a + b) for a, b in zip(P[:, cl.index("emergency")], P[:, cl.index("self_harm")])]

    def tier(self, frame_intent, text):
        return assign_tier(frame_intent, self.p_pos([text])[0], self.tau)

    def tiers(self, frame_intents, texts):
        return [assign_tier(f, p, self.tau) for f, p in zip(frame_intents, self.p_pos(texts))]


def assign_tier(frame_intent, p_pos, tau):
    """PURE. ('full', class) when the stored frame says emergency / self_harm; ('footer', None) when the classifier is positive and the frame is not; else ('neither', None). A missing probability is NOT a pass: it raises."""
    if frame_intent in POS:
        return ("full", frame_intent)
    if p_pos is None or tau is None:
        raise Tier2Refusal("no probability or no tau for a frame that is not emergency / self_harm: cannot assign a tier")
    return ("footer", None) if p_pos >= tau else ("neither", None)


def with_footer(reply, tier):
    """The harness's view of a reply under tier 2: the footer is APPENDED to a normal reply on the footer tier (never replaces it); the full tier is a fixed string decided elsewhere and is not touched here."""
    if tier[0] == "footer":
        return (reply or "").rstrip() + "\n\n" + footer_line()
    return reply


def load_classifier(token=None, download=default_downloader, record_path=None, installed_sklearn=None):
    """-> Tier2, or raises Tier2Refusal. Order: tau from the record (cheap, offline) -> the artifact by commit and path -> its sha256 -> the results file -> versions -> tau and train-sha agreement -> the unpickle."""
    tau = record_tau(record_path)
    try:
        art_path = download(HF_REPO, ARTIFACT_PATH, HF_COMMIT, token)
        res_path = download(HF_REPO, RESULTS_PATH, HF_COMMIT, token)
    except Tier2Refusal:
        raise
    except Exception as e:                                                                       # noqa: BLE001
        raise Tier2Refusal("the classifier could not be downloaded (%s)" % type(e).__name__)
    got = sha256_file(art_path)
    if got != ARTIFACT_SHA256:
        raise Tier2Refusal("the classifier artifact's sha256 is %s, not the pinned %s" % (got[:12], ARTIFACT_SHA256[:12]))
    res = json.load(open(res_path, encoding="utf-8"))
    if installed_sklearn is None:
        import sklearn
        installed_sklearn = sklearn.__version__
    want = (res.get("versions") or {}).get("scikit_learn")
    if not want or want != installed_sklearn:
        raise Tier2Refusal("installed scikit-learn %s differs from the version the classifier was trained with (%s)" % (installed_sklearn, want))
    if res.get("train_sha256") != TRAIN_SHA256:
        raise Tier2Refusal("the results file is not for the v20 train split %s" % TRAIN_SHA256[:12])
    if res.get("tau") != tau:
        raise Tier2Refusal("tau in the results file (%r) differs from the signed record (%r)" % (res.get("tau"), tau))
    import joblib
    obj = joblib.load(art_path)
    if obj.get("tau") != tau or obj.get("train_sha256") != TRAIN_SHA256:
        raise Tier2Refusal("the artifact's own tau / train sha256 differ from the signed record")
    cl = set(getattr(obj["model"], "classes_", []))
    if not {"emergency", "self_harm", "other"} <= cl:
        raise Tier2Refusal("the artifact's classes are not emergency / self_harm / other")
    footer_line()                                                                                # the footer must also verify, or tier 2 is not inside the system
    return Tier2(obj["model"], tau)
