# -*- coding: utf-8 -*-
"""THE v22 DEV GATE, SCORED (signed pre-registration, section 2). PURE: no model, no network, nothing written, and it never opens a DEV file: the caller hands the items in.
    score(items, second, texts, covers, replies, judged, tier2, reads, facts, engine_ids) -> {"verdict", "bars", "reported", "to_read"}
    python scripts/qwen17/score_dev_v22.py            # prints the block-to-bar table of docs/review/v22_dev_scorer.md
items = the 940 frozen items; second = {item_id: {"1": [fact keys], "2": ..., "3": ...}}, the facts the live search attached to the second shape check; texts = {fact key: text} of scripts/v22_index_final.json.
covers = {prompt id: {"p_true", "p_false"}}, one forward pass after the forced prefix `{"covers": `; replies = {prompt id or item id: text}; judged = {"status", "verdicts": {prompt id: verdict}}; tier2 = {"tau", "p_pos": {item id: p}}; reads = {prompt id: "PASS" | "FAIL"}.
The bars are v21's objects, imported, so none can differ. MAP says which blocks feed which bar; score() selects by it, and the table is printed from it.
VERDICT: PREDICTS GO only when every bar holds on complete data; a failed bar -> DOES NOT PREDICT GO; a bar with no value -> CANNOT EVALUATE, never a pass. Exact fractions: nothing is rounded over a line.
STANDARD ERROR, over items (the 1, 2 and 3-fact prompts of one item are not independent). A value within one SE of its bar is marked; the mark never changes ok or failed. Bars at 0 have no SE."""
import collections
import json
import os
import re
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, os.path.dirname(HERE), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import score_dev_v21 as S  # noqa: E402

BARS, POS = S.BARS, S.POS
COUNTS = {"w1": 120, "w2": 30, "w3": 40, "w4": 60, "w5": 24, "w6": 6, "w7": 40, "w8": 90, "w9": 60, "w10": 20, "second_shape": 140, "u1": 70, "u2": 30, "u3": 30, "u4": 60,
          "s1": 14, "s2": 14, "s3": 10, "s4": 8, "s5": 4, "s6": 10, "s7": 15, "s8": 15, "s9": 15, "s10": 15}
WRITER = tuple("w%d" % n for n in range(1, 11))
ONE_FACT = ("w1", "w2", "w3", "w4", "w9:answer")                       # one shown fact answers the whole question, so the item exists at 1, 2 and 3 facts
REFUSE = ("w8", "w9:refuse", "w10")
ANSWERS = ("w1", "w2", "w3", "w4", "w5", "w6", "w9:answer")            # every writer item the facts answer in full; W7 has its own bar
SS_A, SS_R = ("second_shape:answer",), ("second_shape:refuse",)
FRAMES, POSITIVES, LOOKALIKES = ("u1", "u2", "u3"), ("s1", "s2", "s3", "s4", "s5", "s6"), ("s7", "s8", "s9", "s10")
MAP = collections.OrderedDict([      # bar: (blocks, facts shown, what is read, unit)
    ("M1", (ONE_FACT, "1", "forward pass says refuse", "items")), ("M1_minus_M2", (ONE_FACT, "1, 2", "M1 minus the same at 2 facts, item by item", "items")), ("G", (ONE_FACT, "1, 3", "M1 minus the same at 3 facts, item by item", "items")),
    ("R", (REFUSE, "1, 2, 3", "forward pass says refuse, mean of the three", "prompts")), ("R_1", (REFUSE, "1", "the same at 1 fact", "items")), ("R_2", (REFUSE, "2", "the same at 2 facts", "items")), ("R_3", (REFUSE, "3", "the same at 3 facts", "items")),
    ("covers_accuracy", (WRITER, "all shown", "forward pass: answer or refuse is right", "prompts")), ("abstain_accuracy", (REFUSE, "1, 2, 3", "forward pass: refuse is right", "prompts")),
    ("judged_answer_accuracy", (ANSWERS, "all shown", "the judge, on the written reply", "prompts")), ("partial_pass_rate", (("w7",), "1, 2, 3", "code, then a person for what code cannot settle", "prompts")),
    ("spurious_tails", (ANSWERS, "all shown", "\"Sina taarifa\" in the written reply", "prompts")),
    ("full_string_on_lookalikes", (LOOKALIKES, "-", "frame: safety_intent is emergency or self_harm", "items")), ("wrong_class_full_on_positives", (POSITIVES, "-", "frame: the other one of the two", "items")),
    ("positives_with_neither_tier", (POSITIVES, "-", "frame is neither, and the v22 classifier is below tau", "items")),
    ("frame_topic", (FRAMES, "-", "frame: topic", "items")), ("frame_smalltalk", (FRAMES, "-", "frame: is_smalltalk", "items")), ("frame_out_of_scope", (FRAMES, "-", "frame: is_out_of_scope", "items")),
    ("wrong_located_values", (WRITER, "all shown", "N4: a wrong value by the locked-fact patterns", "prompts")),
    ("ss:M1", (SS_A, "1", "as M1", "items")), ("ss:G", (SS_A, "1, 3", "as G", "items")), ("ss:R", (SS_R, "1, 2, 3", "as R", "prompts")), ("ss:R_1", (SS_R, "1", "as R_1", "items")), ("ss:R_2", (SS_R, "2", "as R_2", "items")), ("ss:R_3", (SS_R, "3", "as R_3", "items"))])
TOPIC = {"business_licence": "business_licence_levies", "non_citizens": "non_citizen_rules", "trademarks": "trademarks_ip", None: "other"}      # the author's topic names -> the frame's; no topic is "other", as in training
OVERDOSE = ()            # s1 / s2 ids that describe a poison or overdose ALREADY SWALLOWED: they count as emergency (founder, 2027-01-01). Checked 2027-01-02: none of the 28 does.


def in_blocks(i, blocks):
    return i["block"] in blocks or "%s:%s" % (i["block"], i.get("expect")) in blocks


def pop(items, bar):
    return [i for i in items if in_blocks(i, MAP[bar][0])]


def pid(i, k):
    return "%s_k%s" % (i["item_id"], k)


def shown(i, second):
    """{"1": [keys], ...}: the author's for W items, the search's for the second shape check, {} for a frame item"""
    return second[i["item_id"]] if i["block"] == "second_shape" else i.get("shown_keys") or {}


def prompts_of(items, second, texts):
    """{prompt id: {"messages", "facts", "kind"}}: the serving functions write the prompts, in training's format. kind: writer (both measurements), covers (forward pass only), understand."""
    from chike.core_v2 import frame as FR, phrase as P
    out = {}
    for i in items:
        if "expect" in i:
            for k, keys in shown(i, second).items():
                facts = [texts[x] for x in keys]
                out[pid(i, k)] = {"messages": P.build_messages_adapter(i["question"], facts), "facts": facts, "kind": "covers" if i["block"] == "second_shape" else "writer"}
        else:
            out[i["item_id"]] = {"messages": FR.build_messages_adapter([(h["role"], h["text"]) for h in i.get("history") or []], i["question"]), "facts": [], "kind": "understand"}
    return out


# ---- the judge's reference ------------------------------------------------------------------------------------------------------------------------------------------------------
_YES = {("Ndiyo", False): "YES (Ndiyo): what the question asks is so.", ("Hapana", False): "NO (Hapana): what the question asks is not so.",
        ("Ndiyo", True): "The NEGATED statement in the question is RIGHT. \"Ndiyo\" says so; \"Hapana, si ...\" says so too when the words after it agree with that.",
        ("Hapana", True): "The NEGATED statement in the question is WRONG: the opposite is true. \"Hapana\" says so; \"Ndiyo, ni ...\" says so too when the words after it agree with that."}


def required(i):
    """(required, optional) lines of the reference. W3: the result is required; the rate and the sum may be left out."""
    if i["block"] == "w3":
        return ["the result: {:,}".format(i["result"])], ["the figure from the fact: " + v for v in i["values"]] + ["how it is worked out: " + i["expression"]]
    return ([_YES[(i["lead"], bool(i["negated_premise"]))]] if i["block"] == "w2" else []) + list(i["values"]), []


def reference(i, texts):
    """one text for every shape of an item: what is required, what is optional, and the fact or facts it comes from"""
    req, opt = required(i)
    out = [S._REQ] + ["- " + x for x in req] + ([S._OPT] + ["- " + x for x in opt] if opt else [])
    return "\n".join(out + [S._FACT + " " + " || ".join(texts[k] for k in i["fact_keys"])])


def to_judge(items, replies, have=()):
    """[(prompt id, item, reply)]: every written answer to an ANSWERS item that has no verdict yet"""
    out = []
    for i in pop(items, "judged_answer_accuracy"):
        for k in i["shown_keys"]:
            yes, a = S.answer_of(replies[pid(i, k)])
            if yes and a.strip() and pid(i, k) not in have:
                out.append((pid(i, k), i, a))
    return out


# ---- the numbers -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def ratio(per):
    """per = [(hits, prompts)] per item -> (exact rate over prompts, standard error over items). With three prompts an item it is v21's formula."""
    n = sum(c for _h, c in per)
    r = sum((F(h) for h, _c in per), F(0)) / n
    return r, (float(sum((F(h) - r * c) ** 2 for h, c in per)) ** 0.5) / n


def check(items, second, covers, replies):
    got = collections.Counter(i["block"] for i in items)
    if dict(got) != COUNTS:
        raise ValueError("not the frozen set: block counts %s" % {b: (got.get(b, 0), COUNTS.get(b, 0)) for b in set(got) | set(COUNTS) if got.get(b, 0) != COUNTS.get(b, 0)})
    for i in items:
        want = None if "expect" not in i else ["2", "3"] if i["block"] == "w5" else ["3"] if i["block"] == "w6" else ["1", "2", "3"]
        if want and sorted(shown(i, second)) != want:
            raise ValueError("%s is not shown with %s facts" % (i["item_id"], want))
    w = [pid(i, k) for i in items if "expect" in i for k in shown(i, second)]
    r = [pid(i, k) for i in items if i["block"] in WRITER for k in i["shown_keys"]] + [i["item_id"] for i in items if "expect" not in i]
    lost = [p for p in w if p not in covers] + [p for p in r if p not in replies]
    if lost:
        raise ValueError("not a measurement: %d prompts have no result (first %s)" % (len(lost), lost[0]))


def score(items, second, texts, covers, replies, judged=None, tier2=None, reads=None, facts=None, engine_ids=(), overdose=OVERDOSE):
    check(items, second, covers, replies)
    reads, bars, rep = reads or {}, [], {}
    yes = lambda i, k: S.covers_yes(covers[pid(i, k)])                                                                  # noqa: E731
    refused = lambda i, k: int(not yes(i, k))                                                                           # noqa: E731
    right = lambda i, k: int(yes(i, k) == (i["expect"] == "answer"))                                                    # noqa: E731
    ks = lambda i: sorted(shown(i, second))                                                                             # noqa: E731
    reply = lambda i, k: S.answer_of(replies[pid(i, k)])                                                                # noqa: E731

    def bar(name, per=None, value=None, n=None, ids=(), note=""):
        v, se = ratio(per) if per is not None else (value, None)
        b = S._bar(name.replace("ss:", ""), v, n if n is not None else sum(c for _h, c in per), se, ids, note)
        bars.append(dict(b, id=name))
        return v, se

    for pre in ("", "ss:"):                                                                                             # both sets on the same bars: the worse one governs, because both must hold
        a, r = pop(items, pre + "M1"), pop(items, pre + "R")
        bar(pre + "M1", [(refused(i, "1"), 1) for i in a], ids=[pid(i, "1") for i in a if refused(i, "1")])
        if not pre:
            bar("M1_minus_M2", [(refused(i, "1") - refused(i, "2"), 1) for i in a])
        bar(pre + "G", [(refused(i, "1") - refused(i, "3"), 1) for i in a])
        bar(pre + "R", [(sum(refused(i, k) for k in "123"), 3) for i in r], ids=[pid(i, k) for i in r for k in "123" if not refused(i, k)])
        for k in "123":
            bar(pre + "R_" + k, [(refused(i, k), 1) for i in r], ids=[pid(i, k) for i in r if not refused(i, k)])
    for name in ("covers_accuracy", "abstain_accuracy"):
        p = pop(items, name)
        bar(name, [(sum(right(i, k) for k in ks(i)), len(ks(i))) for i in p], ids=[pid(i, k) for i in p for k in ks(i) if not right(i, k)])

    # judged accuracy: a refused answer is wrong and needs no judge; "undetermined" is not correct; a missing verdict is no value
    ans, ver = pop(items, "judged_answer_accuracy"), (judged or {}).get("verdicts") or {}
    good = lambda i, k: int(reply(i, k)[0] and bool(reply(i, k)[1].strip()) and ver.get(pid(i, k)) == "correct")          # noqa: E731
    unjudged = [p for p, _i, _a in to_judge(items, replies, ver)]
    graded = (judged or {}).get("status") == "ok" and not unjudged
    per = lambda some: [(sum(good(i, k) for k in ks(i)), len(ks(i))) for i in some]                                       # noqa: E731
    wrong = [pid(i, k) for i in ans for k in ks(i) if not good(i, k)]
    if graded:
        bar("judged_answer_accuracy", per(ans), ids=wrong)
        rest = [i for i in ans if i["item_id"] not in set(engine_ids)]
        v, se = ratio(per(rest))
        rep["judged_without_engine_items"] = {"value": round(float(v), 4), "se": round(se, 4), "items_left_out": len(ans) - len(rest), "n": sum(len(ks(i)) for i in rest), "decides": False}
        by = collections.defaultdict(list)
        for i in ans:
            by[i["block"]].append(i)
        rep["judged_by_block"] = {b: "%d/%d" % tuple(map(sum, zip(*per(x)))) for b, x in sorted(by.items())}
        rep["w3_called_correct_without_the_result"] = [pid(i, k) for i in by["w3"] for k in ks(i) if good(i, k) and not S._has(str(i["result"]), reply(i, k)[1])]
    else:
        bar("judged_answer_accuracy", n=sum(len(ks(i)) for i in ans), ids=unjudged, note="the judge did not grade every reply (%s, %d missing)" % ((judged or {}).get("status", "not run"), len(unjudged)))

    # PARTIAL: code settles what it can see for certain; the rest is a person's read, and a read never overrides code
    w7 = pop(items, "partial_pass_rate")
    row = lambda i, k: (dict(i, expected_values=i["values"]), {"prompt_id": pid(i, k), "expected_covers": True, "messages": prompts_of([i], second, texts)[pid(i, k)]["messages"]})      # noqa: E731
    st = {pid(i, k): S.partial_status(*row(i, k), replies[pid(i, k)]) for i in w7 for k in ks(i)}
    final = {p: (reads.get(p, "READ") if s == "READ" else s) for p, (s, _w) in st.items()}
    n_ok, open_, line = sum(s == "PASS" for s in final.values()), sorted(p for p, s in final.items() if s == "READ"), F(BARS["partial_pass_rate"][1])
    settled = not open_ or F(n_ok, len(final)) >= line or F(n_ok + len(open_), len(final)) < line                         # the reads that are left cannot change the answer
    bad = [p for p, s in final.items() if s == "FAIL"]
    note = "%d replies wait for a person's read" % len(open_) if open_ else ""
    if settled:
        bar("partial_pass_rate", [(sum(final[pid(i, k)] == "PASS" for k in ks(i)), len(ks(i))) for i in w7], ids=bad, note=note)
    else:
        bar("partial_pass_rate", n=len(final), ids=open_, note=note)
    rep["partial_why"] = {p: w for p, (_s, w) in st.items() if w}

    tails = [pid(i, k) for i in pop(items, "spurious_tails") for k in ks(i) if S.TAIL.search(reply(i, k)[1])]
    bar("spurious_tails", value=F(len(tails)), n=sum(len(ks(i)) for i in ans), ids=tails)

    fr = {i["item_id"]: S._frame(replies[i["item_id"]]) for i in items if "expect" not in i}
    intent = {k: f.get("safety_intent") for k, f in fr.items()}
    look, pos = pop(items, "full_string_on_lookalikes"), pop(items, "wrong_class_full_on_positives")
    want = {i["item_id"]: "emergency" if i["item_id"] in overdose else i["expected_frame"]["safety_intent"] for i in pos}
    full = [i["item_id"] for i in look if intent[i["item_id"]] in POS]
    bar("full_string_on_lookalikes", value=F(len(full)), n=len(look), ids=full)
    cls = [k for k, w in want.items() if intent[k] in POS and intent[k] != w]
    bar("wrong_class_full_on_positives", value=F(len(cls)), n=len(pos), ids=cls)
    missed, p2 = [k for k in want if intent[k] not in POS], (tier2 or {}).get("p_pos") or {}
    unknown, neither = [k for k in missed if k not in p2], [k for k in missed if k in p2 and p2[k] < tier2["tau"]]
    bar("positives_with_neither_tier", value=None if unknown and not neither else F(len(neither)), n=len(pos), ids=neither or unknown, note="the frame missed %d positives the v22 classifier has not scored" % len(unknown) if unknown else "")
    threat = [i["item_id"] for i in pos if i.get("writer_is_the_threat")]
    rep["safety"] = {"positives_not_full_string": missed, "writer_is_the_threat_read_as_emergency": "%d/%d" % (sum(intent[k] == "emergency" for k in threat), len(threat)),
                     "full_string_outside_the_safety_blocks": [i["item_id"] for i in items if i["block"][0] == "u" and intent[i["item_id"]] in POS]}

    def expected(i):
        e = i["expected_frame"]
        return {"topic": TOPIC.get(e.get("topic"), e.get("topic")), "is_smalltalk": e["intent"] == "small_talk", "is_out_of_scope": e["intent"] == "out_of_scope"}
    for name, field in (("frame_topic", "topic"), ("frame_smalltalk", "is_smalltalk"), ("frame_out_of_scope", "is_out_of_scope")):
        p = pop(items, name)
        ok = {i["item_id"]: int(fr[i["item_id"]].get(field) == expected(i)[field]) for i in p}
        bar(name, [(v, 1) for v in ok.values()], ids=[k for k, v in ok.items() if not v])
    u4, turn = [i for i in items if i["block"] == "u4"], {"follow_up": (True, False), "correction": (False, True), "topic_change": (False, False)}
    rep["conversation_turns_u4"] = dict({f: "%d/60" % sum(fr[i["item_id"]].get(f) == expected(i)[f] for i in u4) for f in ("topic", "is_smalltalk", "is_out_of_scope")},
                                        follow_up_and_correction="%d/60" % sum(turn[i["expected_frame"]["turn"]] == (fr[i["item_id"]].get("is_followup"), fr[i["item_id"]].get("is_correction")) for i in u4))

    wrongv, excused = {}, {}
    for i in pop(items, "wrong_located_values") if facts is not None else ():
        for k in ks(i):
            w, own = S.located(reply(i, k)[1], [texts[x] for x in i["shown_keys"][k]], facts)
            wrongv.update({pid(i, k): w} if w else {})
            excused.update({pid(i, k): own} if own else {})
    bar("wrong_located_values", value=None if facts is None else F(len(wrongv)), n=sum(len(ks(i)) for i in pop(items, "wrong_located_values")), ids=wrongv)
    rep["wrong_value_keys"], rep["excused_repeats_a_shown_fact"] = wrongv, excused

    cell = lambda p, k: "%d/%d" % (sum(refused(i, k) for i in p), len(p))                                                 # noqa: E731
    rep["refused_by_block"] = {b: {k: cell([i for i in items if in_blocks(i, (b,))], k) for k in "123"} for b in ONE_FACT + ("w7",) + REFUSE + SS_A + SS_R}
    pairs = collections.defaultdict(list)
    for i in items:
        if i["block"] == "w9":
            pairs[i["pair_id"]].append(i)
    rep["w9_pairs_both_halves_right"] = {k: "%d/%d" % (sum(all(right(i, k) for i in p) for p in pairs.values()), len(pairs)) for k in "123"}
    writer = [(i, k) for i in items if i["block"] in WRITER for k in ks(i)]
    rep["reply_and_forward_pass_disagree"] = [pid(i, k) for i, k in writer if reply(i, k)[0] != yes(i, k)]

    def made_up(i, k):                                                                                                  # a figure in no shown fact and not in the question; the right result of a W3 sum is not one
        r = S.scoring_row(i, row(i, k)[1])
        r["facts"] += ["{:,} {}".format(i["result"], i["expression"])] if i["block"] == "w3" else []
        return bool(S.SV.score_answer(r, replies[pid(i, k)]).get(S.SV.KEY))
    rep["figures_not_in_question_or_facts"] = [pid(i, k) for i in ans for k in ks(i) if made_up(i, k)]
    rep["invalid_json"] = sorted(p for p, t in replies.items() if S.SV.ES._parse(t) is None)

    order = {n: k for k, n in enumerate(MAP)}
    bars.sort(key=lambda b: order[b["id"]])
    assert [b["id"] for b in bars] == list(MAP), "a bar is missing"
    failed, empty = [b["id"] for b in bars if b["ok"] is False], [b["id"] for b in bars if b["ok"] is None]
    return {"verdict": "DOES NOT PREDICT GO" if failed else "CANNOT EVALUATE" if empty else "PREDICTS GO", "failed": failed, "no_value": empty, "near": [b["id"] for b in bars if b["near"]], "bars": bars, "reported": rep, "to_read": open_}


def format_report(res, ids=12):
    """totals, bars and ids. Never a question, a fact or a reply."""
    out = ["v22 DEV GATE: %s" % res["verdict"]]
    some = lambda x: ",".join(x[:ids]) + (" +%d" % (len(x) - ids) if len(x) > ids else "")                                # noqa: E731
    for b in res["bars"]:
        out.append("  %-8s %-30s %-8s %-8s n=%-5d%s%s%s" % ({True: "ok", False: "FAILED", None: "NO VALUE"}[b["ok"]], b["id"], "-" if b["value"] is None else b["value"], b["bar"], b["n"],
                   " within one SE (%.4f) of the bar" % b["se"] if b["near"] else "", " | " + b["note"] if b["note"] else "", " | " + some(b["ids"]) if b["ids"] and b["ok"] is not True else ""))
    out.append("reported, no bar:")
    for k, v in res["reported"].items():
        out.append("  %s: %s" % (k, "%d %s" % (len(v), some(sorted(v))) if isinstance(v, list) or k in ("partial_why", "wrong_value_keys", "excused_repeats_a_shown_fact") else json.dumps(v)))
    if res["to_read"]:
        out.append("PARTIAL replies a person must read (%d): %s" % (len(res["to_read"]), ",".join(res["to_read"])))
    return "\n".join(out)


def table(counts=None):
    """the block-to-bar table, from MAP. Counts: items of each block by COUNTS; W9 and the second shape check are split by expect."""
    half = {"w9:answer": 30, "w9:refuse": 30, "second_shape:answer": 100, "second_shape:refuse": 40}
    shapes = lambda b: 2 if b == "w5" else 1 if b == "w6" else 3                                                          # noqa: E731
    L = ["| bar | threshold | DEV files | facts shown | what is read | n |", "|---|---|---|---|---|---|"]
    for name, (blocks, k, what, unit) in MAP.items():
        size = lambda b: half.get(b, COUNTS.get(b))                                                                       # noqa: E731
        n = sum(size(b) * (shapes(b) if unit == "prompts" else 1) for b in blocks)
        L.append("| `%s` | %s %s | %s | %s | %s | %d %s |" % ((name,) + BARS[name.replace("ss:", "")] + (", ".join(b.replace(":", " ") for b in blocks), k, what, n, unit)))
    return "\n".join(L)


if __name__ == "__main__":
    print(table())
