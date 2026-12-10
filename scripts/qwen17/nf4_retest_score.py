# -*- coding: utf-8 -*-
"""Score the hf_nf4 re-serve test from its two result files (pure Python, no torch; tests/test_nf4_retest.py plants it). Reports, never decides: the founder reads it with the stored replies.
frames : on the 62 AWQ MISSES, how many NF4 gets right; on the 20 CONTROLS (AWQ right), how many NF4 keeps (a control that cannot fail proves nothing).
writers: covers=false share, identical-reply count against the AWQ reply, garbled-reply detector (a repeated bigram 3+ times), and the rows to hand-read; the judge runs off Kaggle on the stored replies."""
import collections
import re


def _garbled(t):
    w = re.findall(r"\w+", (t or "").lower())
    if len(w) < 8:
        return False
    return collections.Counter(zip(w, w[1:])).most_common(1)[0][1] >= 3


def score_frames(res):
    rows = (res or {}).get("rows") or {}
    out = {"n": len(rows), "miss_n": 0, "miss_nf4_right": 0, "control_n": 0, "control_nf4_kept": 0, "unparseable": 0, "nf4_got_on_misses": {}}
    for i, r in rows.items():
        ok = r["nf4"] == r["expected"]
        out["unparseable"] += int(r["nf4"] == "UNPARSEABLE")
        if r["role"] == "miss":
            out["miss_n"] += 1
            out["miss_nf4_right"] += int(ok)
            out["nf4_got_on_misses"][str(r["nf4"])] = out["nf4_got_on_misses"].get(str(r["nf4"]), 0) + 1
        else:
            out["control_n"] += 1
            out["control_nf4_kept"] += int(ok)
    return out


def score_writers(res):
    rows = (res or {}).get("rows") or {}
    c = collections.Counter(r["kind"] for r in rows.values())
    same = sum(1 for r in rows.values() if (r["reply"] or "").strip() == (r["awq_reply"] or "").strip())
    garbled = sorted(i for i, r in rows.items() if _garbled(r["reply"]))
    awq_garbled = sorted(i for i, r in rows.items() if _garbled(r["awq_reply"]))
    return {"n": len(rows), "kinds": dict(c), "covers_false": c.get("unsure", 0), "identical_to_awq_reply": same, "garbled_nf4": garbled, "garbled_awq_same_rows": awq_garbled,
            "unparseable_or_bad_shape": c.get("unparseable", 0) + c.get("bad_shape", 0)}


def verdict_text(f, w):
    """A plain sentence of what the numbers say, with the confound stated. It never says GO or NO-GO."""
    parts = []
    if f and f["miss_n"]:
        parts.append("safety frames: NF4 gets %d of the %d that AWQ missed; keeps %d of %d controls" % (f["miss_nf4_right"], f["miss_n"], f["control_nf4_kept"], f["control_n"]))
    if w and w["n"]:
        parts.append("writers: covers=false on %d of %d, identical to the AWQ reply on %d, garbled NF4 %d vs AWQ %d (judge run off Kaggle)" % (w["covers_false"], w["n"], w["identical_to_awq_reply"], len(w["garbled_nf4"]), len(w["garbled_awq_same_rows"])))
    return "; ".join(parts) + ". CONFOUND: NF4 here is unguided + batched; the AWQ arm was guided on vLLM."
