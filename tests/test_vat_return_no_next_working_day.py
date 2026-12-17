# -*- coding: utf-8 -*-
"""THE VAT RETURN HAS NO "NEXT WORKING DAY" RULE (founder, 2026-12-17).

The weekend / holiday rule was VAT Act Cap.148 s.70(7) in the R.E.2023 print; Finance Act 2025 (No. 11) s.131(b) DELETED it (in operation 1 July 2025). The approved statement
now says to file the working day BEFORE the 20th. TRA's older pages still state the old rule and are kept as audit trail (data/raw, rejected, extracts); they are NOT served or trained.

This test scans every SERVED and TRAINED layer for a sentence that ties a weekend / holiday to the VAT return 20th AND says the deadline moves to the next / following working day.
It has a positive control (the old sentence is flagged) and a clean control (the new sentence is not), so it cannot pass by matching nothing (R20, R26)."""
import glob
import io
import os
import re

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SENT = re.compile(r"(?<=[.!?])\s+")
WEEK = re.compile(r"jumamosi|jumapili|sikukuu|weekend|holiday|saturday|sunday", re.I)
D20 = re.compile(r"tarehe\s*20|\b20(?:th)?\b|ishirini", re.I)
NEXT = re.compile(r"siku\s+ya\s+kazi\s+inayofuata|siku\s+inayofuata\s+ya\s+kazi|next\s+working\s+day|following\s+working\s+day|next\s+business\s+day", re.I)
RET = re.compile(r"ritani|ritni|return", re.I)

LAYERS = ["chike-inference/*.json", "kaggle/*.json", "scripts/locked_facts.json", "scripts/v19_index_rows.json", "scripts/qwen17/answer_statements.py", "docs/answer_statements/*.md",
          "docs/answer_cards/**/*", "cards/**/*.json", "datasets/qwen17*/*.jsonl", "datasets/tier1a/sft/*.jsonl"]


def claim(sentence):
    return bool(WEEK.search(sentence) and D20.search(sentence) and RET.search(sentence) and NEXT.search(sentence))


def test_detector_flags_the_old_sentence_and_passes_the_new_one():
    old = "Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, ritani inawasilishwa siku ya kazi inayofuata."
    new = "Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake."
    assert claim(old) and not claim(new)
    assert claim("If the 20th falls on a weekend or holiday, the VAT return is due the next working day.")


def test_no_served_or_trained_layer_ties_the_vat_20th_to_the_next_working_day():
    scanned, hits = 0, []
    for pat in LAYERS:
        for fp in glob.glob(os.path.join(REPO, pat), recursive=True):
            if not os.path.isfile(fp) or os.path.getsize(fp) > 120_000_000:
                continue
            scanned += 1
            for line in io.open(fp, encoding="utf-8", errors="ignore"):
                for s in SENT.split(line.replace("\n", " ")):
                    if claim(s):
                        hits.append((os.path.relpath(fp, REPO).replace("\\", "/"), s.strip()[:200]))
    assert scanned >= 10, scanned                                    # the population is real: a layer list that matches nothing would pass vacuously
    assert not hits, hits[:5]
