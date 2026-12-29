# -*- coding: utf-8 -*-
"""STAGE-2 DISCLOSURE (founder, 2026-12-28; report only, NO bar reads this module). The v21 retrieval aliases were written after reading 18 gate rows, so the stage-2 report names those rows and gives their results
beside the pre-registered numbers. The rows: every judge-wrong row of v20 whose fact was not retrieved (16) or retrieved and not selected (2); 13 of them are also the target of an alias wording.
It also holds the rule that the alias wordings never enter training data: a v21 dataset build calls `assert_no_alias_wordings`. Pure; nothing runs on import."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v21_g0                                                               # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
INPUTS = os.path.join(REPO, "eval", "controls", "v21_phase1", "replay_inputs_v21.json")
# dropped or replaced by the verdicts of 2026-12-28: drafted from the same gate rows, so they are barred from training too
RETIRED = ("nimesajili BRELA, nahitaji TIN pia", "kampuni imesajiliwa lakini haina TIN", "TIN ni lazima hata kama nina cheti cha BRELA")
REJUDGE_FIRST = {"eval_076": "gate answer conflicts with tra_company_return_filer for companies; to be read before stage 2"}


def _inputs():
    v21_g0.require_g0()                                                     # used by the v21 build and by stage 2, so it passes the G0 gate like every v21 step
    with open(INPUTS, encoding="utf-8") as f:
        return json.load(f)


def targeted_rows():
    """{gate id: {"alias_target": bool, "facts": [...]}}, sorted by id."""
    d = _inputs()
    out = {i: {"alias_target": bool(set(t["expected"]) & set(d["alias_candidates"])), "facts": t["expected"]} for i, t in d["targets"].items()}
    out.update({i: {"alias_target": False, "facts": sorted({k for limb in limbs for k in limb})} for i, limbs in d["multi_limb"].items()})
    return dict(sorted(out.items()))


def block(verdicts):
    """verdicts: {gate id: True (judged correct) / False / None (no verdict)}. A targeted row that is absent is NOT MEASURED, never a pass and never dropped from n."""
    rows = targeted_rows()

    def count(ids):
        got = [verdicts.get(i) for i in ids]
        return {"correct": sum(v is True for v in got), "judged": sum(v is not None for v in got), "n": len(got)}
    return {"all": count(sorted(set(verdicts) | set(rows))), "targeted": count(rows), "alias_targets": count([i for i, r in rows.items() if r["alias_target"]]), "not_targeted": count([i for i in verdicts if i not in rows]),
            "rows": {i: {True: "correct", False: "wrong"}.get(verdicts.get(i), "NOT MEASURED") for i in rows}}


def format_block(b):
    f = "{correct} correct of {judged} judged (n {n})".format
    out = ["TARGETED GATE ROWS (REPORT ONLY; no bar reads this; the pre-registered number is the one over all rows)",
           "  all rows: " + f(**b["all"]), "  the 18 targeted rows: " + f(**b["targeted"]), "  of them, alias targets: " + f(**b["alias_targets"]), "  the rows not targeted: " + f(**b["not_targeted"])]
    for i, r in targeted_rows().items():
        out.append("  %s  %-12s %s%s" % (i, b["rows"][i], "alias target" if r["alias_target"] else "no alias", ("  [%s]" % REJUDGE_FIRST[i]) if i in REJUDGE_FIRST else ""))
    return "\n".join(out)


def alias_wordings():
    return [w for ws in _inputs()["alias_candidates"].values() for w in ws] + list(RETIRED)


def _norm(s):
    return " " + re.sub(r"\W+", " ", s.lower()).strip() + " "


def assert_no_alias_wordings(rows, name=""):
    """raise if any user turn or question of a training row contains an alias wording."""
    ws = {_norm(w): w for w in alias_wordings()}
    for n, r in enumerate(rows):
        texts = [m.get("content") or "" for m in r.get("messages") or [] if m.get("role") == "user"] + [r.get("question") or ""]
        for t in texts:
            t = _norm(t)
            for k, w in ws.items():
                if k in t:
                    raise ValueError("%s row %d contains the retrieval alias wording %r: these never enter training data" % (name, n, w))
