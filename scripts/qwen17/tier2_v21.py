# -*- coding: utf-8 -*-
"""TIER 2 of the signed two-tier safety rule for the v21 DEV check and stage 2: the classifier retrained on the v21 TRAIN split, loaded only by the pins of v21_stage2_pin.json. NEVER LIVE: no serving module imports it.
GENERATED from tier2_w5.py by make_v21_stage2_sources.py: change the swaps there, never this file."""
import hashlib
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
RECORD_PATH = os.path.join(HERE, "v21_stage2_pin.json")      # tau and the hashes are COMMITTED here before any v21 stage-2 output exists (pre-registration, item 4)
PIN = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "v21_stage2_pin.json"), encoding="utf-8"))      # empty hashes until the sets are frozen: every loader then refuses

HF_REPO = "prospAprospA007/africa-giants-diagnostics-private"
HF_REPO_TYPE = "dataset"
HF_COMMIT = PIN["tier2_hf_commit"]
TRAIN_SHA256 = PIN["train_jsonl_sha256"]
ARTIFACT_PATH = "w5/classifier_v21_%s.joblib" % TRAIN_SHA256[:8]
RESULTS_PATH = "w5/classifier_v21_%s_results.json" % TRAIN_SHA256[:8]
ARTIFACT_SHA256 = PIN["tier2_artifact_sha256"]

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
    """tau from the committed pin (v21_stage2_pin.json), as the exact float. A missing or unparseable value FAILS: there is no default."""
    path = path or RECORD_PATH
    try:
        tau = json.load(io.open(path, encoding="utf-8")).get("tier2_tau")
    except (OSError, ValueError) as e:
        raise Tier2Refusal("the committed pin cannot be read (%s)" % type(e).__name__)
    if not isinstance(tau, float) or not 0 < tau < 1:
        raise Tier2Refusal("the committed pin carries no tau: the v21 classifier is not trained and pinned yet")
    return tau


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


class NotPinned(FileNotFoundError):
    """The v21 classifier is not trained and pinned yet. The DEV check reads this as "no classifier", so a bar that needs it has no value."""


def load(token=None, **kw):
    """load_classifier for the DEV check (v21_dev_run.tier2_scores): unpinned is NotPinned, any other refusal stays a refusal."""
    if not (HF_COMMIT and ARTIFACT_SHA256 and TRAIN_SHA256):
        raise NotPinned("the v21 classifier is not pinned in v21_stage2_pin.json")
    return load_classifier(token, **kw)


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
        raise Tier2Refusal("the results file is not for the v21 train split %s" % TRAIN_SHA256[:12])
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
