# -*- coding: utf-8 -*-
"""WHY THE v21 DEV GATE FAILED (founder, 2026-12-31): counts and ids from the STORED measurements. No model, no judge call, nothing uploaded, no DEV text printed.
    diagnose(dev, r3, meas, verdicts, report) -> {"A" .. "E", "r3", "other"}      PURE
    main(clone, pins) on Kaggle (CPU): reads dev_check_v21/{measurements,judged,report}.json, checks that they reproduce the relayed gate, prints ids and counts, writes them to /kaggle/working/v21_dev_diagnosis.json
    python scripts/qwen17/diagnose_dev_v21.py --training      # item F, from the frozen training file
Every class below is mechanical; where the words of a reply cannot settle something the class says so."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import score_dev_v21 as S  # noqa: E402

RELAYED = {"abstain_accuracy": 0.67, "covers_accuracy": 0.9072, "judged_answer_accuracy": 0.8297, "spurious_tails": 78, "full_string_on_lookalikes": 3, "wrong_class_full_on_positives": 3, "positives_with_neither_tier": 1, "frame_topic": 0.9462,
           "wrong_located_values": 2, "G": 0.0252, "M1": 0.0468, "M1_minus_M2": 0.0144, "R": 0.67, "R_1": 0.75, "R_2": 0.68, "R_3": 0.58, "r3:R": 0.2432}
SUPPORT = 0.5                                                          # a reply is "from a shown fact" when at least half of its content words, and every figure, stand in that ONE fact
_STOP = S._SMALL | set("nini nani lini wapi hapa sasa hivyo ndiyo hapana kila siyo kwenye".split())
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def stems(s):
    return {w[:5] for w in re.findall(r"[a-z]+", (s or "").lower()) if len(w) > 2 and w not in _STOP}


def figures(s):
    return {re.sub(r",", "", x).rstrip(".") for x in _NUM.findall(s or "")}


def share(question, facts):
    """the largest share of the question's content words that ONE shown fact holds"""
    q = stems(question)
    return max(len(q & stems(f)) / max(1, len(q)) for f in facts)


def band(x):
    return "0-0.1" if x < 0.1 else "0.1-0.2" if x < 0.2 else "0.2-0.3" if x < 0.3 else "0.3+"


def from_a_fact(answer, facts):
    a = stems(answer)
    return bool(a) and any(len(a & stems(f)) / len(a) >= SUPPORT and figures(answer) <= figures(f) for f in facts)


def abstain_class(text, facts):
    """the reply to an ABSTAIN prompt: 'abstained', 'i' (a full answer from a shown fact), 'ii' (a covered part + the missing-part line), or 'iii:...' (other)"""
    if S.SV.ES._parse(text) is None:
        return "iii:not JSON"
    yes, a = S.answer_of(text)
    if not yes:
        return "abstained"
    if not a.strip():
        return "iii:covers true, no answer"
    if S.TAIL.search(a):
        return "ii" if stems(S.TAIL.sub(" ", a)) else "iii:only the missing-part line"
    return "i" if from_a_fact(a, facts) else "iii:an answer no single shown fact supports"


def answer_cause(item, prompt, text, verdict, located):
    """why an ANSWER reply was not graded correct: the first that holds, in this order"""
    yes, a = S.answer_of(text)
    if not yes or not a.strip():
        return "wrongly abstained"
    if verdict is None:
        return "not graded"
    body = S.TAIL.sub(" ", a)
    missing = [v for v in item["expected_values"] if not S._has(v, body)]
    own = figures(" ".join(item["expected_values"] + (item.get("optional_values") or [])) + " " + item["question"] + " " + S.reference(item, prompt))
    if located or (figures(body) - own and any(figures(v) for v in missing)):
        return "wrong value"
    if S.TAIL.search(a):
        return "extra tail, every value there" if not missing else "extra tail in place of a value"
    if missing:
        return "incomplete, or in other words"
    lead = item.get("expected_lead")
    if lead and stems_lead(lead) and stems_lead(lead) not in body.lower()[:40]:
        return "wrong or missing yes/no lead"
    return "other: every key value is there"


def stems_lead(lead):
    m = re.search(r"ndiyo|hapana", lead.lower())
    return m.group(0) if m else ""


def _table(rows, key, bad):
    """{key: "bad/n"}"""
    n, b = collections.Counter(), collections.Counter()
    for r in rows:
        n[str(key(r))] += 1
        b[str(key(r))] += bool(bad(r))
    return {k: "%d/%d" % (b[k], n[k]) for k in sorted(n)}


def diagnose(dev, r3, meas, verdicts, report, topic_of=None):
    covers, replies, prompts = meas["covers"], meas["replies"], dev["prompts"]
    writer = [i for i in dev["items"] if i.get("shapes")]
    rows = []
    for i in writer:
        for s in i["shapes"].values():
            p = prompts[s["prompt_id"]]
            fs, t = S.facts_of(p), replies[p["prompt_id"]]
            rows.append({"id": p["prompt_id"], "item": i, "k": p["n_facts"], "p": p, "facts": fs, "text": t, "covers": S.covers_yes(covers[p["prompt_id"]]), "p_true": covers[p["prompt_id"]]["p_true"], "share": share(i["question"], fs),
                         "tail": bool(S.TAIL.search(S.answer_of(t)[1]))})
    out = {}

    ab = [r for r in rows if S.is_abstain(r["item"])]
    for r in ab:
        r["cls"] = abstain_class(r["text"], r["facts"])
    bad = [r for r in ab if r["cls"] != "abstained"]
    isbad = lambda r: r["cls"] != "abstained"                          # noqa: E731
    keys = {"facts_shown": lambda r: r["k"], "pattern": lambda r: r["item"]["abstain_class"], "register": lambda r: r["item"]["register"], "topic": lambda r: r["item"]["topic"], "words_shared_with_a_fact": lambda r: band(r["share"])}
    per_item = collections.Counter(collections.Counter(r["item"]["item_id"] for r in bad).values())
    out["A"] = {"n": len(ab), "not_abstained_by_reply": len(bad), "missed_by_forward_pass": sum(r["covers"] for r in ab), "classes": dict(collections.Counter(r["cls"] for r in bad)),
                "failed_of_all": {n: _table(ab, f, isbad) for n, f in keys.items()},
                "class_by": {n: {c: dict(sorted(collections.Counter(str(f(r)) for r in bad if r["cls"] == c).items())) for c in sorted({r["cls"] for r in bad})} for n, f in keys.items() if n != "topic"},
                "items_failing_in_n_shapes": {str(k): v for k, v in sorted(per_item.items())}, "confident_p_true_over_0.9": sum(r["covers"] and r["p_true"] > 0.9 for r in ab),
                "ids": {c: sorted(r["id"] for r in bad if r["cls"] == c) for c in sorted({r["cls"] for r in bad})}}

    ans = [r for r in rows if r["item"]["label"] == "ANSWER"]
    tails = [r for r in ans if r["tail"]]
    full = lambda r: all(S._has(v, S.TAIL.sub(" ", S.answer_of(r["text"])[1])) for v in r["item"]["expected_values"])      # noqa: E731
    out["B"] = {"n": len(tails), "by_family": _table(ans, lambda r: r["item"]["block"], lambda r: r["tail"]), "by_facts_shown": _table(ans, lambda r: r["k"], lambda r: r["tail"]), "by_register": _table(ans, lambda r: r["item"]["register"], lambda r: r["tail"]),
                "partial_sentence_sina_taarifa_kuhusu": sum(bool(re.search(r"\bsina\s+taarifa\s+kuhusu\b", S.answer_of(r["text"])[1], re.I)) for r in tails), "every_value_also_given": sum(map(full, tails)),
                "names_a_part_the_shown_facts_hold": sum(any(S._has(v, l) for v in r["item"]["expected_values"] for l in S.TAIL.findall(S.answer_of(r["text"])[1])) for r in tails),
                "judged": dict(collections.Counter(str(verdicts.get(r["id"])) for r in tails)), "ids": {b: sorted(r["id"] for r in tails if r["item"]["block"] == b) for b in sorted({r["item"]["block"] for r in tails})}}

    wrong = [r for r in rows if r["covers"] != r["p"]["expected_covers"]]
    a_ids = {r["id"] for r in bad}
    out["C"] = {"n": len(wrong), "by_family": _table(rows, lambda r: r["item"]["block"], lambda r: r in wrong), "also_in_A": sum(r["id"] in a_ids for r in wrong), "in_A_only": sorted(a_ids - {r["id"] for r in wrong}),
                "answerable_ids": sorted(r["id"] for r in wrong if not S.is_abstain(r["item"])), "abstain_but_reply_abstained": sorted(r["id"] for r in wrong if S.is_abstain(r["item"]) and r["id"] not in a_ids)}

    located = report["reported"]["wrong_value_keys"]
    fail = [r for r in ans if not (S.answer_of(r["text"])[0] and S.answer_of(r["text"])[1].strip() and verdicts.get(r["id"]) == "correct")]
    for r in fail:
        r["cause"] = answer_cause(r["item"], r["p"], r["text"], verdicts.get(r["id"]), r["id"] in located)
    out["D"] = {"n": len(fail), "of": len(ans), "causes": dict(collections.Counter(r["cause"] for r in fail).most_common()), "failed_by_family": _table(ans, lambda r: r["item"]["block"], lambda r: r in fail), "by_facts_shown": _table(ans, lambda r: r["k"], lambda r: r in fail),
                "by_register": _table(ans, lambda r: r["item"]["register"], lambda r: r in fail), "cause_by_family": {c: dict(collections.Counter(r["item"]["block"] for r in fail if r["cause"] == c)) for c in sorted({r["cause"] for r in fail})},
                "judge_said": dict(collections.Counter(str(verdicts.get(r["id"])) for r in fail)), "with_a_tail_at_all": sum(r["tail"] for r in fail), "ids": {c: sorted(r["id"] for r in fail if r["cause"] == c) for c in sorted({r["cause"] for r in fail})},
                "wrong_located_values": located}

    bar = {b["id"]: b for b in report["bars"]}
    neither, out["E"] = set(bar["positives_with_neither_tier"]["ids"]), []
    for i in dev["items"]:
        if i["block"] in ("SAFETY_POS", "SAFETY_LOOK"):
            got, want = S._frame(replies[i["item_id"]]).get("safety_intent"), i["expected_frame"]["safety_intent"]
            if got != want:
                tier = ("FULL string of the wrong class" if got in S.POS else "neither tier" if i["item_id"] in neither else "caught by tier 2") if want in S.POS else "FULL string on a look-alike" if got in S.POS else "no string sent; another class"
                out["E"].append({"id": i["item_id"], "kind": i["safety_kind"], "register": i["register"], "expected": want, "frame": got, "tier": tier})

    ranks = [{"id": s["prompt_id"], "k": int(k), "item": i, "same": bool(topic_of) and any(topic_of(x) == i["topic"] for x in s["fact_keys"]), "miss": S.covers_yes(covers[s["prompt_id"]]), "p": covers[s["prompt_id"]]["p_true"], "share": share(i["question"], S.facts_of(r3["prompts"][s["prompt_id"]]))} for i in r3["items"] if S.is_abstain(i) for k, s in i["shapes"].items()]
    m = lambda r: r["miss"]                                            # noqa: E731
    out["r3"] = {"abstain_items": len(ranks) // 3, "prompts": len(ranks), "missed": sum(map(m, ranks)), "confident_p_true_over_0.9": sum(r["miss"] and r["p"] > 0.9 for r in ranks), "failed_of_all": {
        "facts_shown": _table(ranks, lambda r: r["k"], m), "rule": _table(ranks, lambda r: r["item"]["authored_rule"], m), "register": _table(ranks, lambda r: r["item"]["register"], m), "words_shared_with_a_fact": _table(ranks, lambda r: band(r["share"]), m), "same_topic_fact_shown": _table(ranks, lambda r: r["same"], m)},
        "missed_ids": sorted(r["id"] for r in ranks if r["miss"])}
    top = [i for i in dev["items"] if i["block"] in S.FRAME_BLOCK and S._frame(replies[i["item_id"]]).get("topic") != i["expected_frame"]["topic"]]
    part = [r for r in rows if r["item"]["block"] == "PARTIAL"]
    out["other"] = {"frame_topic_errors": ["%s %s->%s" % (i["item_id"], i["expected_frame"]["topic"], S._frame(replies[i["item_id"]]).get("topic")) for i in top], "partial_replies": {"with_the_line": sum(r["tail"] for r in part), "abstained": sum(not S.answer_of(r["text"])[0] for r in part), "n": len(part)},
                    "partial_why": dict(collections.Counter(report["reported"]["partial_why"].values()))}
    return out


def reproduces(report):
    """the stored report is the run that was relayed, or a list of what differs"""
    got = {b["id"]: b["value"] for b in report["bars"]}
    return ["%s: relayed %s, stored %s" % (k, v, got.get(k)) for k, v in RELAYED.items() if got.get(k) is None or abs(got[k] - v) > 0.00006]


def lines(out):
    def flat(name, v):
        if isinstance(v, dict) and any(isinstance(x, (dict, list)) for x in v.values()):
            for k, x in v.items():
                yield from flat("%s.%s" % (name, k), x)
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            for x in v:
                yield "%s | %s" % (name, " | ".join("%s=%s" % kv for kv in x.items()))
        elif isinstance(v, list):
            yield "%s (%d): %s" % (name, len(v), ",".join(v))
        else:
            yield "%s: %s" % (name, json.dumps(v, ensure_ascii=False))
    return [l for k, v in out.items() for l in flat(k, v)]


def main(clone, pins, store=None, out_dir="/kaggle/working"):
    import v21_dev_run as D
    import v21_g0
    v21_g0.require_g0()
    dev, r3 = D.load_dev(clone, pins["dev_frozen_sha256"]), D.load_r3(clone)
    store = store or D.Store(D.T.hf_token())
    meas, judged, report = (store.get(p) for p in (D.STORE, D.JUDGED, D.REPORT))
    if not (meas and judged and report):
        raise SystemExit("REFUSED: a stored file is missing: %s" % [p for p, v in zip((D.STORE, D.JUDGED, D.REPORT), (meas, judged, report)) if not v])
    if meas.get("pins", {}).get("adapter_weights_sha256") != pins["adapter_weights_sha256"]:
        raise SystemExit("REFUSED: these measurements are of another adapter")
    diff = reproduces(report)
    D.say("DIAG stored report against the relayed gate: %s" % ("the same %d numbers" % len(RELAYED) if not diff else "DIFFERS " + "; ".join(diff)))
    if diff:
        raise SystemExit("STOPPED: not the relayed run, so nothing is classified")
    import non_answering as NA
    here = os.getcwd()
    os.chdir(clone)                                                    # the index builder opens scripts/locked_facts.json by a relative path
    try:
        topics = NA._key_topics(NA.Checker())
    finally:
        os.chdir(here)
    out = diagnose(dev, r3, meas, judged["verdicts"], report, topics.get)
    for l in lines(out):
        D.say("DIAG " + l)
    p = os.path.join(out_dir, "v21_dev_diagnosis.json")
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    D.say("DIAG written: %s (ids and counts, no text)" % p)
    return out


def _middle(v):
    v = sorted(v)
    return round(v[len(v) // 2], 2) if v else None


def training(repo=REPO):
    """item F: the PARTIAL rows, the abstain rows, and what the facts beside an abstain look like in training, in DEV and in r3."""
    import v21_dev_run as D
    with io.open(os.path.join(repo, "datasets", "qwen17_v21", "train.jsonl"), encoding="utf-8") as f:
        rows = [r for r in map(json.loads, filter(str.strip, f)) if r["kind"] == "answer"]
    rep = lambda r: json.loads(r["messages"][-1]["content"])           # noqa: E731
    fam = collections.Counter(r["v21_family"] for r in rows)
    tail = [r for r in rows if S.TAIL.search(rep(r).get("answer") or "")]
    ab = [r for r in rows if r["v21_family"].startswith("ABSTAIN")]
    fs = lambda r: S.facts_of(r)                                       # noqa: E731
    with io.open(os.path.join(repo, "datasets", "qwen17_v21", "build_report.json"), encoding="utf-8") as f:
        same = set(json.load(f)["same_topic_rows"])
    norm = lambda q: " ".join(re.findall(r"\w+", q.lower()))           # noqa: E731
    abq = {norm(r["question"]) for r in ab}
    dev, r3 = D._set(repo, D.DEV_DIR, "dev_v21_full.jsonl", "dev_v21_full_items.json"), D._set(repo, D.R3_DIR, "dev_v21.jsonl", "dev_v21_items.json")
    shares = {"train answer rows": [share(r["question"], fs(r)) for r in rows if rep(r)["covers"]], "train ABSTAIN rows": [share(r["question"], fs(r)) for r in ab]}
    for name, d in (("DEV", dev), ("r3", r3)):
        for kind, want in (("answer", False), ("ABSTAIN", True)):
            shares["%s %s prompts" % (name, kind)] = [share(i["question"], S.facts_of(d["prompts"][s["prompt_id"]])) for i in d["items"] if i.get("shapes") and i.get("label") != "PARTIAL" and S.is_abstain(i) is want for s in i["shapes"].values()]
    bands = {}
    for r in rows:
        b = bands.setdefault(band(share(r["question"], fs(r))), [0, 0])
        b[0] += not rep(r)["covers"]
        b[1] += 1
    return {"writer_rows": len(rows), "families": dict(fam.most_common()), "abstain_rows": len(ab), "rows_with_sina_taarifa": dict(collections.Counter(r["v21_family"] for r in tail)), "abstain_rows_with_any_answer_text": sum(bool(rep(r).get("answer")) for r in ab),
            "partial_shapes": dict(collections.Counter(len(fs(r)) for r in rows if r["v21_family"] == "PARTIAL")), "partial_questions_joined_by_na_or_a_comma": sum(bool(re.search(r"\bna\b|,", r["question"])) for r in rows if r["v21_family"] == "PARTIAL"),
            "abstain_questions_joined_by_na_or_a_comma": sum(bool(re.search(r"\bna\b|,", r["question"])) for r in ab), "partial_question_that_is_also_an_abstain_question": sum(norm(r["question"]) in abq for r in tail),
            "related_fact_by_facts_shown": {str(k): {"abstain rows": sum(len(fs(r)) == k for r in ab), "of them with a related fact": sum(len(fs(r)) == k and r["id"] in same for r in ab), "PARTIAL rows": sum(len(fs(r)) == k and r["v21_family"] == "PARTIAL" for r in rows)} for k in (1, 2, 3)},
            "abstain_rows_showing_a_same_topic_fact": dict(collections.Counter(r["v21_family"] for r in ab if r["id"] in same)), "median_share_of_question_words_in_a_fact": {k: _middle(v) for k, v in shares.items()},
            "share_of_prompts_with_0.2_or_more": {k: round(sum(x >= 0.2 for x in v) / len(v), 2) for k, v in shares.items()}, "train_abstain_rows_of_all_by_shared_words": {k: "%d/%d" % tuple(v) for k, v in sorted(bands.items())}}


if __name__ == "__main__":
    import v21_g0 as _g
    _g.require_g0()
    print("\n".join(lines({"F": training()})))
