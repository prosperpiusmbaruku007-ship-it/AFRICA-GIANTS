"""The founder's hold-out v2 (eval/conversation/holdout_founder/holdout_v2.jsonl, 2026-12-03) is FROZEN: pinned sha256, typos verbatim, independent of the suite, the few-shot examples and hold-out v1, and none of its
messages may appear in the product code or prompt. NEVER used for few-shot, prompt tuning or development. Scored ONCE per system, live, after the covers gate and the out-of-scope topic terms are deployed."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
D = os.path.join(ROOT, "eval", "conversation", "holdout_founder")
HO = os.path.join(D, "holdout_v2.jsonl")
PIN = os.path.join(D, "holdout_v2.SHA256")
sys.path.insert(0, D)
import check_holdout as C  # noqa: E402


def _rows():
    return [json.loads(l) for l in open(HO, encoding="utf-8") if l.strip()]


def _messages():
    return [t["u"] for r in _rows() for t in r["turns"]]


def test_the_holdout_v2_file_is_byte_for_byte_the_one_that_was_frozen():
    raw = open(HO, "rb").read().replace(b"\r\n", b"\n")      # line endings are not content: a Windows checkout may convert them
    assert hashlib.sha256(raw).hexdigest() == open(PIN).read().strip(), "hold-out v2 was edited: it is no longer the set the founder wrote"


def test_the_holdout_v2_has_the_founders_34_items_and_keeps_typos_verbatim():
    rows = _rows()
    assert len(rows) == 34 and sum(len(r["turns"]) for r in rows) == 41
    msgs = set(_messages())
    for typo in ("mashine ya risiti ikiharibika na fsnyaje", "retani ya brela inawasilisha lini kwa kampuni ndigo", "mwananume anapata likizo ya usasi", "laki 3"):
        assert typo in msgs, typo


def test_the_independence_checker_passes_and_there_is_no_overlap_with_holdout_v1():
    rows, errs = C.load(HO)
    assert errs == [] and len(rows) == 34
    v1 = {C.norm(t["u"]) for l in open(os.path.join(D, "holdout_v1.jsonl"), encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]}
    assert not [m for m in _messages() if C.norm(m) in v1]


# A message that already sat in the code as an EXAMPLE before the hold-out was written is not development on it. Each entry names the commit that introduced it; anything new fails.
PREEXISTING = {("routing.py", "vat ni lazima kwangu"): "comment in chike/routing.py since c738cad (2026-11-12), three weeks before hold-out v2: an example of the object-concord class. H2_B04 turn 1 is therefore NOT an independent test of that phrasing."}


def test_no_holdout_v2_message_appears_in_the_product_code_or_the_prompt():
    msgs = [m for m in _messages() if len(m) >= 14]
    hits = []
    for base in ("chike", "chike-core", "chike-inference", "chike-whatsapp"):
        for dp, _dn, files in os.walk(os.path.join(ROOT, base)):
            if "__pycache__" in dp:
                continue
            for f in files:
                if f.endswith((".py", ".json", ".txt", ".md")):
                    s = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read().lower()
                    hits += [(f, m) for m in msgs if m.lower() in s]
    hits = [h for h in hits if h not in PREEXISTING]
    assert not hits, f"hold-out v2 text found in product code (development on the hold-out): {hits[:5]}"
