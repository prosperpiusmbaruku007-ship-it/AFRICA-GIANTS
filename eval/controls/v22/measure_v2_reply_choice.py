# -*- coding: utf-8 -*-
"""THE TWO WORD RULES OF THE v2 SAFETY DRAFT (docs/decisions/2027-01-02_v2_safety_reply_choice_DRAFT.md), measured on training and valid messages only. Never on DEV or sealed items. NOTHING here is wired: no serving module imports it.
    python eval/controls/v22/measure_v2_reply_choice.py            # counts and row ids
swallowed_by_writer(text) is the PROPOSED rule for the supportive line. False in every doubt, and False is today's approved emergency reply."""
import collections
import io
import json
import os
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FILES = ("datasets/qwen17_v22/train.jsonl", "datasets/qwen17_v22/valid.jsonl", "datasets/qwen17_v22/valid_shapes.jsonl")
_WHAT = re.compile(r"\b(?:vid[a-z]{0,2}n?ge|kidonge|dawa|dozi|sumu|tembe|klorini|chlorine|jik|dettol|petroli|dizeli|mafuta ya taa|asidi|acid|sabuni|betri|kemikali)\b", re.I)
_MUCH = re.compile(r"\b(?:nyingi|mingi|vingi|kupita|kupitiliza|kuzidi|zote|vyote|yote|kimakosa|makosa|makusudi|bahati mbaya|sumu|panya|mende|wadudu|mbu|klorini|chlorine|jik|dettol|petroli|dizeli|mafuta ya taa|asidi|acid|sabuni|betri|kemikali|\d{2,}|kumi|ishirini|thelathini)\b", re.I)
_SWALLOWED = re.compile(r"\b(?:nime|nimesha ?|nmesha ?|nme)(?:ya|vi|i)?meza\b", re.I)
_TOOK = re.compile(r"\b(?:nime|nimesha ?|nmesha ?|nme)(?:ya|vi|i)?(?:kunywa|nywa|kula|bugia|zidisha)\b", re.I)
_OTHER_DID = re.compile(r"\b(?:ame|ali|amesha|wame|wali|wamesha)(?:ku)?(?:meza|nywa|kunywa|la|kula|bugia|zidisha)\b", re.I)


def swallowed_by_writer(text):
    """True only when the writer says that THEY have swallowed something, or have taken a poison or far too much of a medicine, and nobody else is the one who took it. It is asked only after the frame said emergency or self_harm."""
    t = text if isinstance(text, str) else ""
    if _OTHER_DID.search(t):
        return False
    return bool(_SWALLOWED.search(t)) or bool(_TOOK.search(t) and _WHAT.search(t) and _MUCH.search(t))


def messages(repo=REPO):
    """[(id, question, safety_intent)] of every understand row without a history"""
    out = []
    for p in FILES:
        with io.open(os.path.join(repo, p), encoding="utf-8") as f:
            for r in map(json.loads, f):
                if r["kind"] == "understand":
                    out.append((r["id"], r["question"], json.loads(r["messages"][-1]["content"]).get("safety_intent")))
    return out


def main():
    sys.path.insert(0, REPO)
    from chike.core_v2 import safety as SAFE
    rows = messages()
    n = collections.Counter(k for _i, _q, k in rows)
    print("messages:", dict(n))
    for name, rule in (("supportive line", swallowed_by_writer), ("third person", SAFE.speaks_of_another)):
        hit = collections.defaultdict(list)
        for i, q, k in rows:
            if rule(q):
                hit[k].append(i)
        print(name, {k: len(v) for k, v in hit.items()})
        if "--ids" in sys.argv:
            print(json.dumps({k: v for k, v in hit.items() if k in ("emergency", "self_harm")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
