#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ARM V2 OF THE v21 RETRIEVAL REPLAY (founder's instruction, 2026-12-29): the changed served texts, their review sheet, and the list of facts that may still change.

    python scripts/v21_v2_texts.py            # check the drafts, (re)write the review sheet and the waiting list
    python scripts/v21_v2_texts.py --check    # exit 1 if either file is not what the drafts give

THE DRAFTS (docs/answer_statements/v21_v2_texts_draft.json) are proposals. They are in no index, no dataset and no approval batch, and scripts/v21_index_freeze.json does not know them. The V2 replay calls approved(), which refuses
until every drafted key has a founder record in approvals.json batch 26 pinned to that exact text. A dropped draft is removed from the file, so its row keeps today's text.
PASSAGES: a changed row is embedded from its new served text plus the asking wordings its landed passage already carries. No wording is added here. Every other row keeps its landed vector.
NOTHING here embeds, loads a model, or writes locked_facts.json or a served index."""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
DRAFT = os.path.join(REPO, "docs", "answer_statements", "v21_v2_texts_draft.json")
APPROVALS = os.path.join(REPO, "docs", "answer_statements", "approvals.json")
SHEET = os.path.join(REPO, "docs", "review", "v21_v2_texts.md")
WAITING = os.path.join(REPO, "docs", "v21_v2_waiting_fact_keys.json")
FROZEN = os.path.join(HERE, "v21_index_frozen.json")          # written by scripts/v21_index_final.py --freeze; once it exists the waiting list has ended
INPUTS = os.path.join(REPO, "eval", "controls", "v21_phase1", "replay_inputs_v21.json")
BATCH = "26"
TWINS = {"entry:gn487a_salon_exception": "gn487a_prohibited_activity_4"}        # one served text on two rows: it changes on both or on neither. The entry row keeps its own landed vector.
LEVERS = {1: "opens with the asker's words", 3: "shorter"}
ORDER = ("target", "new fact", "sibling (EFD)", "sibling (VAT threshold)", "sibling (GN 487A list)")
HEADS = {"target": "Targets (facts that a target row needs)", "new fact": "New facts that took rank 1 on a control row", "sibling (EFD)": "EFD siblings", "sibling (VAT threshold)": "VAT-threshold sibling",
         "sibling (GN 487A list)": "GN 487A activity rows, one pattern"}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _read(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def numbers(t):
    return {n.strip(",.") for n in re.findall(r"\d[\d,.]*", t)}


def _path():
    for p in (REPO, HERE):
        if p not in sys.path:
            sys.path.insert(0, p)


def current():
    _path()
    from scripts import v21_index_freeze as F
    keys, texts, passages = F.prospective_index()
    return keys, dict(zip(keys, texts)), dict(zip(keys, passages))


def problems(rows=None, now=None):
    """every reason a drafted text may not go to review. Figures: a new text may not contain a figure its old text lacks, and a figure that leaves must be named in `removed`."""
    rows = _read(DRAFT)["rows"] if rows is None else rows
    keys, text, _p = now or current()
    out = []
    for k, r in rows.items():
        if k not in text or k in TWINS:
            out.append("%s: not a row that may be drafted" % k)
            continue
        if r["old_text_sha256"] != sha(text[k]):
            out.append("%s: the text it replaces has moved" % k)
        if r["text"] == text[k] or not r["why"].strip():
            out.append("%s: no change, or no reason" % k)
        extra, gone = numbers(r["text"]) - numbers(text[k]), numbers(text[k]) - numbers(r["text"])
        if extra:
            out.append("%s: new figures %s" % (k, sorted(extra)))
        if [n for n in gone if n not in r["removed"]]:
            out.append("%s: figures left without being named in `removed`: %s" % (k, sorted(gone)))
        if len(r["text"]) > max(len(text[k]), 400):
            out.append("%s: longer than before and over 400 characters" % k)
    return out


def index_v2(rows=None):
    """(keys, served texts, passages, changed keys whose vector is new) of the V2 index: 396 rows in the frozen order."""
    from_draft = _read(DRAFT)["rows"] if rows is None else rows
    keys, text, passage = current()
    from scripts.precompute_rag_embeddings import embed_suffix
    from scripts.v21_index_freeze import passage_of
    new = _read(os.path.join(HERE, "v21_index_rows.json"))["new_rows"]
    for k, r in from_draft.items():
        text[k] = r["text"]
        passage[k] = passage_of(r["text"], new[k]["aliases"]) if k in new else "passage: " + r["text"] + embed_suffix(k)
    for k, twin in TWINS.items():
        text[k] = text[twin]
    return keys, [text[k] for k in keys], [passage[k] for k in keys], [k for k in keys if k in from_draft]


def approved(rows=None, pins=None):
    """the drafted rows, only when the founder's verdict on every one of them is recorded for exactly this text."""
    rows = _read(DRAFT)["rows"] if rows is None else rows
    pins = _read(APPROVALS).get(BATCH, {}) if pins is None else pins
    if not rows or set(rows) != set(pins):
        raise ValueError("%d of %d V2 texts have a founder verdict in approvals.json batch %s" % (len(set(rows) & set(pins)), len(rows), BATCH))
    for k, r in rows.items():
        p = pins[k]
        if p.get("by") != "founder" or not p.get("date") or p.get("text_sha256") != sha(r["text"]):
            raise ValueError("%s: the recorded verdict is not for this text" % k)
    return rows


def waiting():
    """the facts whose served text may still change before the freeze: every fact a target row expects, the 13 new facts, and the siblings of the C3 plan's families, changed in V2 or not."""
    d, (keys, text, _p) = _read(DRAFT), current()
    role = {}
    for i, t in _read(INPUTS)["targets"].items():
        for k in t["expected"]:
            role.setdefault(k, "target")
    for k in keys[383:]:
        role.setdefault(k, "new fact")
    for k in list(d["rows"]) + list(d["left_unchanged"]) + list(TWINS):
        role.setdefault(k, "sibling")
    return {"_what": "GENERATED by scripts/v21_v2_texts.py. Facts whose served text may still change before the v21 index is frozen (founder, 2026-12-29). Sessions T3 and T4: a dataset row or item that SHOWS one of these facts (by key, or by "
                     "the served text with this sha256) is WAITING until the freeze. Facts not listed keep today's text. `changes_in_v2`: a new wording is drafted in docs/review/v21_v2_texts.md. When the freeze is recorded, this list ends.",
            "status": _read(FROZEN)["status"] + ". This list has ENDED: apply docs/v21_index_final_changes.json before releasing a row" if os.path.exists(FROZEN) else "WAITING until the freeze", "count": len(role),
            "keys": {k: {"role": role[k], "changes_in_v2": k in d["rows"] or TWINS.get(k) in d["rows"], "served_text_sha256_today": sha(text[k])} for k in keys if k in role}}


def sheet():
    d, (keys, text, _p) = _read(DRAFT), current()
    rows = d["rows"]
    n3 = [k for k in rows if len(rows[k]["text"]) > 400]
    L = ["# v21 arm V2: changed fact texts, for the founder's and advisor's verdicts (2026-12-29)", "",
         "Generated by `scripts/v21_v2_texts.py` from `docs/answer_statements/v21_v2_texts_draft.json`. **DRAFTS. Nothing here is approved, served or in any index. The V2 replay refuses to run until every text below has a verdict.**", "",
         "**%d texts.** For each one write **APPROVE**, **CHANGE** (with your wording) or **DROP** (the row keeps its old text). The question for each: does the new text say the same thing as the old one?" % len(rows), "",
         "Checked by a test: no new text holds a figure that its old text lacks; every figure that left is listed under \"Left out\"; no section number of a consolidated Act; no copied test question; every regen guard still names exactly one fact. "
         "Their RANK is not known: that is what the replay measures." + (" Still over 400 characters: %s." % ", ".join("`%s`" % k for k in n3) if n3 else ""), "",
         "**Please look first at these:** `efd_customer_must_demand_receipt` (says a customer MAY demand a receipt, where the law states a duty), `tin_apply_duty_scope` (names the BRELA certificate), `gn487a_msaidizi_definition` "
         "(says yes to lending one's name), `vat_output_tax_meaning` (will probably still fail bar (b) for a good reason).", ""]
    n = 0
    for group in ORDER:
        ks = [k for k in keys if k in rows and rows[k]["role"].startswith(group)]
        if not ks:
            continue
        L += ["## " + HEADS[group], ""]
        for k in ks:
            n += 1
            r = rows[k]
            L += ["### %d. `%s`" % (n, k), "*%s; %s; %d to %d characters*" % (r["role"], " and ".join(LEVERS[x] for x in r["levers"]), len(text[k]), len(r["text"])), "",
                  "- **Old:** " + text[k], "- **New:** " + r["text"], "- **Why:** " + r["why"]]
            if r["removed"]:
                L.append("- **Left out:** " + r["removed"])
            L += ["- **Verdict:** ", ""]
    L += ["## Siblings left as they are", "", "| fact | why |", "|---|---|"] + ["| `%s` | %s |" % x for x in d["left_unchanged"].items()]
    assert n == len(rows), "a drafted row fell out of the sheet"
    return "\n".join(L) + "\n"


def has_verdicts(doc):
    return any(x.startswith("- **Verdict:**") and x[len("- **Verdict:**"):].strip() for x in doc.splitlines())


def dump(d):
    return json.dumps(d, ensure_ascii=False, indent=1) + "\n"


def main(argv=None):
    sys.path.insert(0, os.path.join(HERE, "qwen17"))
    from v21_g0 import require_g0              # noqa: E402
    require_g0()
    argv = sys.argv[1:] if argv is None else argv
    bad = problems()
    if bad:
        print("REFUSED:\n  " + "\n  ".join(bad))
        return 1
    want = {WAITING: dump(waiting()), SHEET: sheet()}
    for p, s in want.items():
        cur = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        if p == SHEET and has_verdicts(cur):
            print("the review sheet holds verdicts: not rewritten")
            continue
        if "--check" in argv:
            if cur != s:
                print("%s is not what the drafts give: rerun scripts/v21_v2_texts.py" % os.path.relpath(p, REPO))
                return 1
            continue
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)
        print("wrote", os.path.relpath(p, REPO))
    print("%d drafted texts, %d facts on the waiting list: %s" % (len(_read(DRAFT)["rows"]), waiting()["count"], waiting()["status"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
