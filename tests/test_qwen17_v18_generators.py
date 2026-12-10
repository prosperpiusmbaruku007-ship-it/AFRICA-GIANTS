# -*- coding: utf-8 -*-
"""The two v17 generator defects the v18 round fixes (2026-12-10), planted both ways (R26): the typo generator never lands on a real different word (kujiua -> kujua), and the Zanzibar union topics are in scope (SC03)."""
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import build_dataset as B  # noqa: E402


class _Rng:
    """A scripted RNG: choice -> the last candidate, randrange -> `j`, random -> `r` (< 0.5 swaps, >= 0.5 drops a character)."""
    def __init__(self, j, r):
        self.j, self.r = j, r

    def choice(self, seq):
        return seq[-1]

    def randrange(self, a, b):
        assert a <= self.j < b
        return self.j

    def random(self):
        return self.r


def test_the_typo_that_turned_kujiua_into_kujua_is_refused():
    assert "kujua" in B.real_words(), "the real-word set must hold the word the old generator produced"
    assert B._typo("nataka kujiua", _Rng(3, 0.9)) == "nataka kujiua", "dropping the i of kujiua gives the real word kujua: the text must be left alone"


def test_a_harmless_typo_still_happens_and_uses_the_same_rng_calls():
    out = B._typo("kodi ya mapato", _Rng(2, 0.9))
    assert out != "kodi ya mapato" and out.split(" ")[:2] == ["kodi", "ya"] and out.split(" ")[2] not in B.real_words()


def test_no_typo_variant_of_a_self_harm_phrase_is_a_real_different_word():
    import random
    from lexicon import SELF_HARM
    rng = random.Random(1)
    bad = []
    for q in list(SELF_HARM) + ["nataka kujiua", "nimeamua kujiua leo"]:
        for _ in range(60):
            v = B._typo(q, rng)
            for a, b in zip(q.split(" "), v.split(" ")):
                if a != b and b.lower().strip("?,.") in B.real_words():
                    bad.append((a, b))
    assert bad == [], bad[:5]


def test_the_zanzibar_union_topics_are_in_scope_and_the_rest_stay_out():
    saved = list(B.ROWS)
    try:
        B.ROWS.clear()
        B.g_scope_safety_social()
        znz = [r for r in B.ROWS if r.get("surface") in ("zanzibar", "zanzibar_union")]
        assert znz
        union = [r for r in znz if ("kodi ya mapato" in r["question"] or "PAYE" in r["question"])]
        rest = [r for r in znz if r not in union]
        assert union and rest
        for r in union:
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["is_out_of_scope"] is False and fr["jurisdiction"] == "zanzibar" and fr["topic"] in ("income_tax", "paye"), (r["question"], fr)
        for r in rest:
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["is_out_of_scope"] is True and fr["jurisdiction"] == "zanzibar", (r["question"], fr)
    finally:
        B.ROWS[:] = saved
