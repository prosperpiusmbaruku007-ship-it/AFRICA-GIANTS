# -*- coding: utf-8 -*-
"""ASK-TYPE LINT (2026-12-06, advisor item 6): applies the UNAMBIGUOUS cases of docs/ask_type_guide.md to every phrase in every phrase bank and every training/valid row.
It checks CONTRADICTIONS only (a question that says "adhabu" labelled rate_amount). Each rule has a planted positive and a planted negative (R26) and the script refuses to report until they pass.

    python eval/controls/lint_ask_types_2026_12_06.py    ->  eval/results/ask_type_lint_2026_12_06.json ; exit 1 if any bank phrase violates (training-row violations are reported, not exit-coded)
"""
import collections
import io
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = os.path.join(REPO, "eval", "results", "ask_type_lint_2026_12_06.json")

PENALTY_W = r"\badhabu\b|\bfaini\b|nitatozwa|\bpenalty\b|\bfine\b|(?:kuachishwa|kufukuzwa|kufukuza|isivyo haki|bila haki|unfair)[^?]*\bfidia\b|\bfidia\b[^?]*(?:kuachishwa|kufukuzwa|isivyo haki|bila haki|unfair)"
RULES = [  # (id, regex on the lower-cased question, labels the question may NOT carry, guide line)
    ("L1_penalty_word", PENALTY_W, {"rate_amount", "deadline_when", "who_pays", "how_process", "threshold_count"}, "a fine, penalty or compensation is `penalty`"),
    ("L2_rate_phrase", r"asilimia ngapi|kiwango gani|kiasi gani|shilingi ngapi|how much|rate ya|ni asilimia", {"deadline_when", "who_pays", "how_process"}, "a rate or amount is `rate_amount` (or `threshold_count` for 'sales of what amount must I register')"),
    ("L3_when_word", r"\blini\b|tarehe ngapi|mwisho wa kulipa|when do|when is|deadline", {"rate_amount", "who_pays", "penalty", "how_process"}, "WHEN is `deadline_when`"),
    ("L4_who_pays", r"nani (?:analipa|anahusika|anawajibika|analipia)|analipwa na nani|who pays|bosi analipa|mwajiri analipa au", {"rate_amount", "deadline_when", "penalty", "how_process"}, "WHO pays is `who_pays`"),
    ("L5_entitlement_days", r"(?:likizo|notisi|saa za kazi|off ya|maternity leave|paternity leave|annual leave|notice period)[^?]*(?:siku ngapi|saa ngapi|miezi mingapi|days)|(?:siku ngapi|saa ngapi|how many days)[^?]*(?:likizo|notisi|maternity|paternity|annual leave|notice)", {"deadline_when", "rate_amount", "who_pays", "how_process", "other"},
     "days of LEAVE, a NOTICE period or working hours are entitlements/limits: `threshold_count`"),
    ("L6_applicability", r"\binanihusu|\bnasajili\b|\bnisajili\b|ni lazima kwa|\binahusika na", {"rate_amount", "how_process", "who_pays", "penalty"}, "whether a rule applies to me is `threshold_count`"),
    ("L7_how", r"naombaje|naipataje|jinsi ya|nitafanyaje|nifanyeje|fomu gani|how do i", {"rate_amount", "deadline_when", "threshold_count", "penalty"}, "HOW to do something is `how_process`"),
]
_RX = [(i, re.compile(rx, re.I), bad, g) for i, rx, bad, g in RULES]
CODE = {"R": "rate_amount", "D": "deadline_when", "W": "who_pays", "P": "penalty", "T": "threshold_count", "H": "how_process", "O": "other"}


_COMPOUND = re.compile(r"nani[^?]*\blini\b|\blini\b[^?]*\bnani\b|na lini\b|by when|na kwa muda gani|na ndani ya muda gani|na vipi\?|wapi na vipi|na inanihusu|na kizingiti|wangapi\?|na (?:mimi )?mwajiri|na mimi mwajiri|asilimia ngapi[^?]*na[^?]*nalipa|how much na|na kwa fomu gani")


ALLOWED = {  # adjudicated borderline phrases, with the reason (a reviewer may overrule)
    "visa ya mgeni kufutwa gn 487a lini": "asks WHEN a penalty consequence (revocation) happens; labelled `penalty` because the answer is the consequence, not a deadline to act. Borderline, kept.",
}


def violations(question, ask):
    """A question that asks TWO things (a compound) is the reviewer's call, not the lint's: only a single-ask question can contradict its label."""
    q = (question or "").lower()
    if q in ALLOWED or _COMPOUND.search(q):
        return []
    out = []
    penalty_present = bool(re.search(PENALTY_W, q))
    for i, rx, bad, g in _RX:
        if ask in bad and rx.search(q):
            if i == "L2_rate_phrase" and penalty_present:       # "faini ni kiasi gani" is a penalty question: L1 decides
                continue
            out.append(i)
    return out


def plant():
    """R26: every rule fires on a planted violation and stays quiet on a planted clean case."""
    cases = [("L1_penalty_word", "adhabu ni asilimia ngapi?", "rate_amount", True), ("L1_penalty_word", "adhabu ni ipi?", "penalty", False),
             ("L2_rate_phrase", "SDL ni asilimia ngapi?", "deadline_when", True), ("L2_rate_phrase", "SDL ni asilimia ngapi?", "rate_amount", False),
             ("L3_when_word", "PAYE inalipwa lini?", "rate_amount", True), ("L3_when_word", "PAYE inalipwa lini?", "deadline_when", False),
             ("L4_who_pays", "nani analipa SDL?", "rate_amount", True), ("L4_who_pays", "nani analipa SDL?", "who_pays", False),
             ("L5_entitlement_days", "likizo ya baba ni siku ngapi?", "other", True), ("L5_entitlement_days", "likizo ya baba ni siku ngapi?", "threshold_count", False),
             ("L6_applicability", "SDL inanihusu?", "rate_amount", True), ("L6_applicability", "SDL inanihusu?", "threshold_count", False),
             ("L7_how", "TIN naipataje?", "rate_amount", True), ("L7_how", "TIN naipataje?", "how_process", False)]
    for rule, q, ask, expect in cases:
        got = rule in violations(q, ask)
        assert got == expect, (rule, q, ask, expect, got)
    assert violations("faini ni kiasi gani?", "penalty") == []          # penalty beats the rate phrase
    assert violations("nani alitoa GN 605A na lini?", "who_pays") == []   # a compound asks two things
    assert violations("mchango wa mfuko wa fidia ni asilimia ngapi?", "rate_amount") == []   # "mfuko wa fidia" is the WCF, not a penalty
    assert "L1_penalty_word" in violations("fidia ya kufukuzwa ni kiasi gani?", "rate_amount")   # compensation for a wrongful dismissal IS a penalty question
    return len(cases)


def main():
    n = plant()
    print(f"planted limbs: {n} cases, all behave")
    res = {"bank_violations": [], "row_violations": collections.Counter(), "row_examples": {}}
    bank_dir = os.path.join(REPO, "docs", "qwen17_phrase_banks")
    n_bank = 0
    for f in sorted(os.listdir(bank_dir)):
        if f.startswith("step2") and f.endswith(".json"):
            data = json.load(io.open(os.path.join(bank_dir, f), encoding="utf-8"))
            for bn, bank in data["banks"].items():
                for i, item in enumerate(bank["items"], 1):
                    ask = item.get("ask") or bank["frame"].get("ask")
                    if not ask:
                        continue
                    n_bank += 1
                    q = item["t"] + (" " + item["q"] if "q" in item else "")
                    v = violations(q, ask)
                    if v:
                        res["bank_violations"].append({"file": f, "bank": bn, "n": i, "ask": ask, "phrase": q, "rules": v})
    # authored questions (codes)
    n_auth = 0
    for fn in sorted(os.listdir(os.path.join(REPO, "docs", "qwen17_authored_questions"))):
        if fn.endswith(".json"):
            for k, qs in json.load(io.open(os.path.join(REPO, "docs", "qwen17_authored_questions", fn), encoding="utf-8")).items():
                if k.startswith("_"):
                    continue
                for qd in qs:
                    n_auth += 1
                    v = violations(qd["q"], CODE.get(qd.get("ask"), "other"))
                    if v:
                        res["bank_violations"].append({"file": fn, "bank": k, "n": 0, "ask": qd.get("ask"), "phrase": qd["q"], "rules": v})
    # every training / valid row
    n_rows = 0
    for fn in ("train.jsonl", "valid.jsonl"):
        p = os.path.join(REPO, "datasets", "qwen17", fn)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding="utf-8"):
            r = json.loads(line)
            ask = r.get("ask_type")
            q = r.get("question")
            if not ask or not q or r.get("rule_id") == "U10":          # a multi-part row asks two things by design
                continue
            n_rows += 1
            for rid in violations(q, ask):
                res["row_violations"][rid] += 1
                res["row_examples"].setdefault(rid, []).append({"q": q, "ask": ask, "rule": r.get("rule_id")})
    out = {"planted_cases": n, "bank_phrases_checked": n_bank, "authored_questions_checked": n_auth, "training_rows_checked": n_rows,
           "bank_and_authored_violations": res["bank_violations"], "training_row_violations_by_rule": dict(res["row_violations"]),
           "training_row_examples": {k: v[:8] for k, v in res["row_examples"].items()}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("bank phrases", n_bank, "| authored questions", n_auth, "| training rows", n_rows)
    print("bank/authored violations:", len(res["bank_violations"]))
    for v in res["bank_violations"][:60]:
        print("  ", v["file"], v["bank"], v["n"], v["ask"], "|", v["phrase"], "|", v["rules"])
    print("training-row violations by rule:", dict(res["row_violations"]))
    return 1 if res["bank_violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
