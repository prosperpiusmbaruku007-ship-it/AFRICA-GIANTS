"""NOT YET COVERED (founder, 2026-12-04): sick leave and probation have no locked fact (docs/r28_queue.md items 1-2) and a live probe showed v1 ANSWERS them. v2 must not: a deterministic
"Sina uhakika, thibitisha na Wizara ya Kazi". R17: the probe file is frozen in git BEFORE this rule is relied on and holds in-scope questions written to CONTAIN the risky words. Planted by scratch/plants_nyc.py.
Limit stated: the probes were authored after the patterns were seen (R33), so they are a lower bound on collisions."""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from test_core_v2 import Ans, FakeCore, NOW, fr  # noqa: E402

from chike.core_v2 import pipeline as P, policy, phrase  # noqa: E402

PROBES = [json.loads(l) for l in open(os.path.join(ROOT, "eval", "refusal_gate", "not_yet_covered_probes_2026_12_04.jsonl"), encoding="utf-8") if l.strip()]
UNSURE = phrase.unsure_reply("kazi")


def test_the_copy_is_the_honest_unsure_line_with_the_labour_authority():
    assert UNSURE == "Sina uhakika na hilo; thibitisha na Wizara ya Kazi (kazi.go.tz)."


def test_every_probe_that_must_block_blocks_and_every_one_that_must_pass_passes():
    assert sum(p["want"] == "block" for p in PROBES) >= 10 and sum(p["want"] == "pass" for p in PROBES) >= 15
    wrong = [(p["id"], p["want"], p["q"]) for p in PROBES if (policy.not_yet_covered_topic(p["q"]) is not None) != (p["want"] == "block")]
    assert not wrong, wrong


def test_the_compiled_patterns_hold_no_control_character_R39():
    for name, rx in policy._NOT_YET_COVERED_RX:
        assert not [c for c in rx.pattern if ord(c) < 32], name
        assert rx.search("probation") if name == "probation" else rx.search("likizo ya ugonjwa")


def test_a_named_levy_or_body_in_the_same_message_lets_it_proceed():
    assert policy.not_yet_covered_topic("SDL inajumuisha malipo ya ugonjwa?") is None
    assert policy.not_yet_covered_topic("malipo ya ugonjwa ya mfanyakazi, PAYE inakatwa?") is None
    assert policy.not_yet_covered_topic("malipo ya ugonjwa ya mfanyakazi, inakatwa kodi?") == "sick_leave", "no named levy: blocked"


def test_the_decision_is_the_unsure_copy_on_the_refusal_route_held_for_review_not_instant():
    for p in PROBES:
        d = policy.decide({"topic": "other", "confidence": "low", "task": "other"}, {}, p["q"], [], {"turns": [1]}, context=False)
        if p["want"] == "block":
            assert d["action"] == "oos" and d["route"] == "refusal" and d["reply"] == UNSURE and d["why"].startswith("not_yet_covered:"), p["q"]
        else:
            assert not str(d.get("why")).startswith("not_yet_covered"), p["q"]


def test_END_TO_END_v1_is_never_called_for_a_sick_leave_or_probation_question():
    for q in ("Likizo ya ugonjwa ni siku ngapi?", "Muda wa majaribio ni miezi ngapi?"):
        core = FakeCore({q: fr("other", "other")})
        ans = Ans()
        r = P.handle(q, None, core=core, answerer=ans, now=NOW)
        assert r["reply"] == UNSURE and r["path"] == "refusal", (q, r["path"], r["reply"])
        assert ans.questions == [], "the v1 answer path must not have run"


def test_the_gate_refusal_and_suite_corpora_are_untouched_by_the_rule():
    hits = set()
    files = glob.glob(os.path.join(ROOT, "eval", "accuracy_gate", "*.jsonl")) + glob.glob(os.path.join(ROOT, "eval", "refusal_gate", "*.jsonl")) + [os.path.join(ROOT, "eval", "conversation", "suite_2026_12_02.jsonl")]
    for f in files:
        if "not_yet_covered_probes" in f:
            continue
        for l in open(f, encoding="utf-8", errors="ignore"):
            if not l.strip():
                continue
            try:
                r = json.loads(l)
            except Exception:
                continue
            for q in [r.get("question_sw"), r.get("q"), *[t.get("u") for t in r.get("turns", []) if isinstance(t, dict)]]:
                if isinstance(q, str) and policy.not_yet_covered_topic(q):
                    hits.add(q)
    assert not hits, f"an in-scope corpus question would now be blocked: {sorted(hits)[:5]}"


def test_the_list_and_the_R28_queue_agree_so_an_entry_cannot_outlive_its_facts():
    names = {n for n, _ in policy._NOT_YET_COVERED}
    q = open(os.path.join(ROOT, "docs", "r28_queue.md"), encoding="utf-8").read()
    assert names == {"sick_leave", "probation"}
    assert re.search(r"Sick leave.*OPEN", q) and re.search(r"Probation.*OPEN", q), "an entry is removed the day its facts and cards are approved; until then the queue says OPEN"
