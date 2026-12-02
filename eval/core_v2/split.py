# -*- coding: utf-8 -*-
"""The 20% hold-out of the SYNTHETIC suite (founder, 2026-12-03): by a stable hash of the conversation id, decided before CP4. No prompt, few-shot, policy or tuning work may read these
conversations' outcomes. Overlap with the CP2 development subset is reported (those 60 conversations' frames were looked at), so the CLEAN hold-out is holdout minus the CP2 subset."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SUITE = os.path.join(REPO, "eval", "conversation", "suite_2026_12_02.jsonl")


def is_holdout(conv_id):
    return int(hashlib.sha1(conv_id.encode("utf-8")).hexdigest(), 16) % 5 == 0


def split():
    rows = [json.loads(l) for l in open(SUITE, encoding="utf-8") if l.strip()]
    ho = [r["id"] for r in rows if is_holdout(r["id"])]
    cp2 = set(json.load(open(os.path.join(REPO, "eval", "results", "core_cp2.json"), encoding="utf-8"))["conversations"])
    return {"total": len(rows), "holdout": ho, "holdout_n": len(ho), "overlap_with_cp2_subset": sorted(set(ho) & cp2), "clean_holdout": sorted(set(ho) - cp2)}


if __name__ == "__main__":
    s = split()
    print(s["total"], "conversations;", s["holdout_n"], "hold-out;", len(s["overlap_with_cp2_subset"]), "seen in CP2;", len(s["clean_holdout"]), "clean hold-out")
