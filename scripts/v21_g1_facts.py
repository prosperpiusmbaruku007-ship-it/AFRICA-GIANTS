#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v21 T1: the G1 facts sheet (docs/review/v21_g1_facts.md) and its verifier.

    python scripts/v21_g1_facts.py verify    # every quote is in its cached source, every edition is asserted, every text rule holds (exit 1 on any problem)
    python scripts/v21_g1_facts.py sheet     # verify, then write docs/review/v21_g1_facts.md

Source data: docs/answer_statements/v21_g1_facts_draft.json. NOTHING here writes locked_facts.json, the served index or any training row (the founder's
G1 verdicts of 2026-12-28 are recorded in the draft itself and pinned in approvals.json batch 25; scripts/v21_index_rows.py carries them forward). A Phase 1 build step: main() calls require_g0() first (never at import time, R40).

The quote check is the point (R34, R26): a quote that is not in its source, or that sits in a file whose edition is not the one asserted, fails the run. Matching is on the
letters and digits only (lower case), because pdftotext glues words in this repo's gazette scans and a line break must not decide a verdict.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
SRC_ROOT = os.path.join(REPO, "data", "source_documents")
DRAFT = os.path.join(REPO, "docs", "answer_statements", "v21_g1_facts_draft.json")
SHEET = os.path.join(REPO, "docs", "review", "v21_g1_facts.md")

MAX_TEXT = 460          # served rows measured best when short (R15: 172 chars rank 1, 415 rank 4); this is a stop, the replay is the measure
MIN_ALIASES = 3         # plan C1: "3 or more asking-wordings"
GRADES = ("A", "B")
_SECTION_NUMBER = re.compile(r"\b(?:kifungu|vifungu|sehemu\s+ya)\s*(?:cha\s+)?\d|\bs\.\s?\d|\bss\.\s?\d|\bsection\s+\d", re.I)   # R44: no consolidated-Act section number in answer text


_LIGATURES = {0xFB00: "ff", 0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi", 0xFB04: "ffl"}     # poppler keeps the PDF's single glyph where other pdftotext builds print the letters


def _norm(s):
    return re.sub(r"[^0-9a-z]", "", s.translate(_LIGATURES).lower())


def _strip_html(raw):
    import html
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return html.unescape(re.sub(r"<[^>]+>", " ", raw))


def source_text(rel):
    """the text of a cached source, by kind: pdf (pdftotext -raw, else pypdf), html, txt, doc (8-bit runs)."""
    p = os.path.join(SRC_ROOT, rel)
    ext = os.path.splitext(rel)[1].lower()
    if ext == ".pdf":
        if shutil.which("pdftotext"):
            r = subprocess.run(["pdftotext", "-raw", p, "-"], capture_output=True)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.decode("utf-8", "replace")
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(p).pages)
    raw = open(p, "rb").read()
    if ext in (".html", ".htm"):
        return _strip_html(raw.decode("utf-8", "replace"))
    if ext == ".doc":
        return raw.decode("latin-1")
    return raw.decode("utf-8", "replace")


def check_fact(key, fact, texts, assert_edition):
    """problems for one fact. `texts` is a cache dict rel -> normalised text (filled here). Pure apart from reading sources."""
    out = []
    t = fact.get("text", "")
    if not t.strip():
        out.append("%s: empty text" % key)
    if len(t) > MAX_TEXT:
        out.append("%s: text is %d chars (stop at %d; shorter ranks better, R15)" % (key, len(t), MAX_TEXT))
    if _SECTION_NUMBER.search(t):
        out.append("%s: a consolidated-Act section number is in the answer text (R44): %r" % (key, _SECTION_NUMBER.search(t).group(0)))
    if len([a for a in fact.get("aliases", []) if a.strip()]) < MIN_ALIASES:
        out.append("%s: fewer than %d asking wordings" % (key, MIN_ALIASES))
    if fact.get("grade") not in GRADES:
        out.append("%s: grade must be one of %s" % (key, GRADES))
    if not fact.get("note", "").strip():
        out.append("%s: no note (the reader needs the limits of the evidence)" % key)
    srcs = fact.get("sources", [])
    if not any(s.get("role", "governing") == "governing" for s in srcs):
        out.append("%s: no governing source (a corroboration alone cannot settle a fact)" % key)
    for s in srcs:
        rel = s.get("file", "")
        q = s.get("quote", "")
        role = s.get("role", "governing")
        if not q.strip():
            out.append("%s: a source has an empty quote (%s)" % (key, rel))
            continue
        if s["edition"] == "UNDECLARED" and role != "corroboration":
            # assert_edition(rel, "UNDECLARED") passes on an undeclared file BY CONSTRUCTION, so without this line a governing quote could rest on a source with no known edition
            out.append("%s: %s has no declared edition, so it may only be corroboration (Section 4: an UNDECLARED source may not settle a figure alone)" % (key, rel))
            continue
        try:
            assert_edition(rel, s["edition"])    # for a corroboration of an UNDECLARED page this still fails loudly the day the manifest declares an edition: the claim must then be updated
        except AssertionError as e:
            out.append("%s: edition not asserted for %s: %s" % (key, rel, str(e).splitlines()[0][:200]))
            continue
        if rel not in texts:
            texts[rel] = _norm(source_text(rel))
        if _norm(q) not in texts[rel]:
            out.append("%s: QUOTE NOT FOUND in %s: %r" % (key, rel, q[:90]))
    return out


def verify(doc=None, assert_edition=None):
    if assert_edition is None:
        sys.path.insert(0, HERE)
        from check_source_editions import assert_edition as assert_edition      # noqa: E402
    doc = doc or json.load(io.open(DRAFT, encoding="utf-8"))
    facts = doc["facts"]
    problems = []
    texts = {}
    if not facts:
        problems.append("no facts in the draft")
    for k, f in facts.items():
        problems += check_fact(k, f, texts, assert_edition)
    return problems


def render_sheet(doc):
    facts = doc["facts"]
    batches = sorted({f["batch"] for f in facts.values()})
    L = []
    L.append("# v21 G1: the 13 sourceable missing facts, for the founder's and advisor's read (T1, 2026-12-28)\n")
    verdicts = [f.get("verdict") for f in facts.values()]
    if all(verdicts):
        L.append("**STATUS: G1 VERDICTS RECORDED (the founder's, with the advisor, 2026-12-28): %d approved as written, %d edited then approved, 0 rejected, 0 deferred.** Pinned by sha256 (text and asking wordings) in `docs/answer_statements/approvals.json` batch 25; decision record `docs/decisions/2026-12-28_v21_g1_verdicts.md`. Nothing here is in `locked_facts.json` or the served index: that is the batched regen, after the replay bars pass.\n" % (sum(v["verdict"] == "APPROVE" for v in verdicts), sum(v["verdict"] != "APPROVE" for v in verdicts)))
    else:
        L.append("**STATUS: DRAFT, NOT APPROVED. Nothing here is in `locked_facts.json`, the served index, a training row or an approval pin. The index is NOT frozen: it freezes only after every verdict below is recorded (plan C1, G1).**\n")
    L.append("How each fact was made: the primary instrument was read (edition asserted from `data/source_documents/MANIFEST.json` by `assert_edition`), the fact was authored Swahili-first with the asker's words in the lead, no consolidated-Act section number in the text (R44), and every quote below is **machine-checked to be in its cached source** (`python scripts/v21_g1_facts.py verify`). The gate QUESTION for each row was used only to know which fact was missing; no gate gold and no live answer was read or copied.\n")
    L.append("**Grades.** **A** = the text is stated in the primary instrument. **B** = the text is a composite or an inference from the instrument's structure, or rests on a page whose edition is weak; the note says exactly what is inferred.\n")
    if not all(verdicts):
        L.append("**Your verdict per fact:** `approve` / `edit: <what>` / `reject` / `defer (needs a person)`. Empty below.\n")
    na = doc.get("_not_authored", {})
    L.append("**Not authored (plan C1, G0 decision b), no change:** " + "; ".join("%s (%s)" % (k, v) for k, v in na.items()) + ".\n")
    n = 0
    for b in batches:
        rows = [(k, f) for k, f in facts.items() if f["batch"] == b]
        L.append("\n---\n## BATCH %d of %d (%d facts)\n" % (b, len(batches), len(rows)))
        for k, f in rows:
            n += 1
            L.append("### %d. `%s`  (topic %s, gate row %s, grade **%s**)\n" % (n, k, f["topic"], f["gate_row"], f["grade"]))
            L.append("**%s** (%d chars):\n\n> %s\n" % ("Approved text" if f.get("verdict") else "Proposed served text", len(f["text"]), f["text"]))
            L.append("**Asking wordings** (retrieval text only, never served):\n" + "\n".join("- %s" % a for a in f["aliases"]) + "\n")
            L.append("**Source lines quoted** (edition asserted):\n")
            for s in f["sources"]:
                tag = " (corroboration only)" if s.get("role") == "corroboration" else ""
                L.append("- `%s`, **%s**, %s%s:\n  > %s" % (s["file"], s["edition"], s["locator"], tag, s["quote"]))
            L.append("\n**Note:** %s\n" % f["note"])
            v, e = f.get("verdict"), f.get("founder_edit")
            L.append("**VERDICT:** %s\n" % ("%s (%s, %s)" % (v["verdict"], v["by"], v["date"]) if v else "______"))
            if e:
                L.append("**Founder's edit:** %s\n\n**Text before the edit:**\n\n> %s\n" % (e["instruction"], e["text_before"]))
    L.append("\n---\n## What happens next\nApproved texts are in `scripts/v21_index_rows.json` (`scripts/v21_index_rows.py`), pinned by sha256 like `approvals.json`; only then does the retrieval-fix plan and the Kaggle CPU replay (`docs/decisions/2026-12-28_v21_c3_retrieval_plan.md`) run on them. A rejected or deferred fact is NOT written; its questions stay ABSTAIN-with-authority rows.\n")
    return "\n".join(L)


def main(argv=None):
    sys.path.insert(0, os.path.join(HERE, "qwen17"))
    from v21_g0 import require_g0              # noqa: E402  (the module the G0 tests import, so one module object holds the signature path)
    require_g0()
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "verify"
    if cmd not in ("verify", "sheet"):
        print("usage: v21_g1_facts.py verify|sheet")
        return 2
    doc = json.load(io.open(DRAFT, encoding="utf-8"))
    problems = verify(doc)
    if problems:
        print("v21 G1 facts: %d PROBLEM(S)" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    nq = sum(len(f["sources"]) for f in doc["facts"].values())
    print("v21 G1 facts: OK: %d facts, %d quotes found in their cached sources with the edition asserted" % (len(doc["facts"]), nq))
    if cmd == "sheet":
        os.makedirs(os.path.dirname(SHEET), exist_ok=True)
        io.open(SHEET, "w", encoding="utf-8", newline="\n").write(render_sheet(doc))
        print("wrote " + os.path.relpath(SHEET, REPO))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
