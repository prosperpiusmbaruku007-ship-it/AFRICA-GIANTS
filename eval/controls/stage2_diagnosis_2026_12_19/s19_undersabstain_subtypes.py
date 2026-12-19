# -*- coding: utf-8 -*-
"""W1, second population (valid-split V3 under-abstains, 81 rows): the five-way sub-type for an ANSWER GIVEN WHERE THE EXPECTED OUTPUT IS AN ABSTAIN, against its pre-registered bar ("other" share <= 20%).
Pre-registered in docs/decisions/2026-12-20_round_v20_plan.md section 8 item 3 / W1: same rule, ids and counts only. Applied to under-abstains (the writer answered, covers true, where the expected output has covers false):
  copy_verbatim            : the existing mechanical flag of s19_valid.py (the answer opens with a verbatim copy of a handed fact);
  echo_nonanswering_fact   : NOT a verbatim copy, but >= 70% of the answer's content words (4+ letters) occur in the union of the facts shown in the row's own prompt: the writer restated a handed fact that does not answer the question (mechanical);
  wrong_number             : the answer states a figure that occurs in no shown fact and not in the question (mechanical, checked before echo);
  other                    : none of the above (hand-read; counted, never dropped).
Reads the valid rows' own prompts and predictions (training-distribution rows, not sealed, not judge400). Writes ids and labels only."""
import collections, json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z")
OUT = os.path.join(D, "s19_undersabstain_subtypes_out.json")
_NUM = re.compile(r"\d[\d,\.]*\d|\d")


def words(t):
    return {w for w in re.findall(r"[\w']{4,}", (t or "").lower())}


def figures(t):
    return {re.sub(r"[,\.]+$", "", m.group(0)).replace(",", "") for m in _NUM.finditer(t or "")}


def subtype(answer, facts, question, copies_verbatim):
    """-> label. PURE."""
    if copies_verbatim:
        return "copy_verbatim"
    known = set()
    for t in list(facts) + [question]:
        known |= figures(t)
    if figures(answer) - known - {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "12"}:
        return "wrong_number"
    aw = words(answer)
    fw = set()
    for f in facts:
        fw |= words(f)
    if aw and len(aw & fw) / len(aw) >= 0.70:
        return "echo_nonanswering_fact"
    return "other"


def main(hand_other=None):
    sys.path.insert(0, D)
    import w1c_fact_language as W
    E = json.load(open(os.path.join(D, "s19_valid_out.json"), encoding="utf-8"))["covers_errors"]
    V = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8")}
    P = json.load(open(os.path.join(RUN, "eval_out_gpu0", "valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
    labels = {}
    for e in E:
        if e["dir"] != "under_abstain":
            continue
        r = V[e["id"]]
        user = next(m["content"] for m in r["messages"] if m["role"] == "user")
        q = (re.search(r"Swali:\s*(.*?)\n", user) or [None, ""])[1]
        pr = P[e["id"]]
        o = json.loads(pr) if isinstance(pr, str) else pr
        labels[e["id"]] = subtype(str(o.get("answer") or ""), W.parse_prompt_facts(user), q, bool(e["copies_a_handed_fact"]))
    for i, lab in (hand_other or {}).items():
        assert labels[i] == "other", (i, labels[i])
    c = collections.Counter(labels.values())
    by_rule = collections.defaultdict(collections.Counter)
    rule = {e["id"]: e["rule"] for e in E}
    for i, l in labels.items():
        by_rule[rule[i]][l] += 1
    return labels, c, {k: dict(v) for k, v in by_rule.items()}


if __name__ == "__main__":
    hand = {}
    hp = os.path.join(D, "s19_undersabstain_subtypes_hand.json")
    if os.path.exists(hp):
        hand = json.load(open(hp, encoding="utf-8"))["other_hand_read"]
    labels, c, br = main()
    res = {"_what": "W1 second population: five-way sub-type of the 81 valid-split under-abstains (mechanical), ids and labels only", "counts": dict(c), "n": len(labels), "other_share": round(c["other"] / len(labels), 4),
           "echo_family_share": round((c["copy_verbatim"] + c["echo_nonanswering_fact"] + c["wrong_number"]) / len(labels), 4), "by_rule": br, "other_ids": sorted(i for i, l in labels.items() if l == "other"), "labels": labels, "hand_read_other": hand}
    json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
    print(dict(c), "other share", res["other_share"], "| other ids:", res["other_ids"])
    print(br)
