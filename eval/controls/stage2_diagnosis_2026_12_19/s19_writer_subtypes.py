# -*- coding: utf-8 -*-
"""W1 of docs/decisions/2026-12-20_round_v20_plan.md: sub-type the 27 'writer' rows of the v19 retrieval replay (right fact shown, answer wrong or partial). Writes IDS AND COUNTS ONLY.
Order fixed in the plan, first match wins: 1 wrong_number, 2 echo_nonanswering, 3 wrong_limb, 4 partial_or_missing_part, 5 other. Rules 1-2 are mechanical (this file); 3-5 need a person reading the reply against the gold:
those are the diagnosis session's hand labels in s19_writer_subtypes_hand.json (id -> label, nothing quoted). Needs the replay file in scratch/ (private Hub copy, gitignored) and the committed run record."""
import json, os, re, sys, collections
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
REPLAY = os.path.join(REPO, "scratch", "replay_dl", "stage2_v19", "retrieval_replay_2026_12_19.json")
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z", "eval_out_gpu1", "gate400_vllm_awq.json")
LIVE = os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json")
_NUM = re.compile(r"\d[\d,\.]*\d|\d")


def figures(text):
    return {re.sub(r"[,\.]+$", "", m.group(0)).replace(",", "") for m in _NUM.finditer(text or "")}


def words(text):
    return set(re.findall(r"[\w']{4,}", (text or "").lower()))


def mechanical(reply, question, expected_texts, other_texts):
    """-> 'wrong_number' | 'echo_nonanswering' | None. PURE."""
    allowed = set()
    for t in list(expected_texts) + [question]:
        allowed |= figures(t)
    extra = figures(reply) - allowed
    extra = {f for f in extra if not (len(f) <= 2 and f in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "12"))}   # list numerals / small counts are not figures
    if extra:
        return "wrong_number"
    rw = words(reply)
    e = max([len(rw & words(t)) / (len(words(t)) or 1) for t in expected_texts] or [0])
    o = max([len(rw & words(t)) / (len(words(t)) or 1) for t in other_texts] or [0])
    if other_texts and o > e:
        return "echo_nonanswering"
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rp = json.load(open(REPLAY, encoding="utf-8"))["rows"]
    texts = json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8"))
    run = json.load(open(RUN, encoding="utf-8"))["rows"]
    live = {r["id"]: r for r in json.load(open(LIVE, encoding="utf-8"))["rows"]}
    from scripts.precompute_rag_embeddings import build_fact_texts
    keys = list(build_fact_texts()[1])
    ids = sorted(i for i, v in rp.items() if v["category"] == "writer")
    hand = json.load(open(os.path.join(D, "s19_writer_subtypes_hand.json"), encoding="utf-8")) if os.path.exists(os.path.join(D, "s19_writer_subtypes_hand.json")) else {}
    out = {}
    for i in ids:
        v = rp[i]
        exp = set(v["expected_keys"])
        exp_txt = [texts[j] for j in v["shown_rows"] if keys[j] in exp]
        oth_txt = [texts[j] for j in v["shown_rows"] if keys[j] not in exp]
        m = mechanical(run[i].get("reply", ""), live[i]["question_sw"], exp_txt, oth_txt)
        out[i] = {"mechanical": m, "label": m or hand.get(i), "n_shown": len(v["shown_rows"]), "n_other_shown": len(oth_txt)}
    return out


if __name__ == "__main__":
    sys.path.insert(0, REPO)
    o = main()
    print(collections.Counter(v["label"] or "NEEDS_READING" for v in o.values()))
    print({i: v["label"] or "?" for i, v in o.items()})
