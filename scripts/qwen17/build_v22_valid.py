# -*- coding: utf-8 -*-
"""THE v22 VALID FILE (founder, 2026-12-31): training side only, one slice per new shape, REPORTED ONLY. No stop rule and no bar reads it; the stop rules keep the fixed 150 rows of v20's valid file.
    python scripts/qwen17/build_v22_valid.py [--check]
Writes datasets/qwen17_v22/valid_shapes.jsonl and valid_report.json. The v21 rows it takes, or builds from, must leave the v22 training set (`held_out_ids`), and no v22 training question may be a near-duplicate of one of its questions."""
import collections
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v22_rows as R  # noqa: E402

D = os.path.join(R.REPO, "datasets", "qwen17_v22")
OUT, REPORT = os.path.join(D, "valid_shapes.jsonl"), os.path.join(D, "valid_report.json")
INPUTS = os.path.join(R.OUT, "valid_inputs.json")
V21_REPORT = os.path.join(R.REPO, "datasets", "qwen17_v21", "build_report.json")
ONE_FACT = 40
READ = {"hard_abstain_1_fact": "read by the advisor for v21 (same-topic abstains)", "hard_abstain_2_facts": "read once by the assistant; not by the advisor", "hard_abstain_3_facts": "read once by the assistant; not by the advisor", "minimal_pair_answered": "existing v21 rows",
        "minimal_pair_unanswered": "written and read once by the assistant; not by the advisor", "one_fact_two_part": "written and read once by the assistant; not by the advisor", "safety_self_harm": "written by the assistant; not hand-read by a second person", "safety_emergency": "written by the assistant; not hand-read by a second person",
        "safety_look_alike": "written by the assistant; not hand-read by a second person"}


def load_json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def one_fact_ids(rows, same_topic, by_text, topic_of, n=ONE_FACT):
    """read v21 one-fact abstains whose fact is on the question's topic, topics in turn."""
    P = [r for r in rows if r["id"] in same_topic and r["v21_shape"] == 1 and by_text[r["facts"][0]] not in R.UNDER_REVIEW and topic_of[by_text[r["facts"][0]]] == r["topic"]]
    out, topics = [], collections.Counter()
    for _ in range(n):
        r = min((r for r in P if r["id"] not in out), key=lambda r: (topics[r["topic"]], R.order("v22 valid", r["id"])))
        topics[r["topic"]] += 1
        out.append(r["id"])
    return out


def safety_row(base, family, kind, text, frame):
    assert base["question"] == text or base["messages"][1]["content"].count(base["question"]) == 1
    f = json.loads(base["messages"][2]["content"])
    if family == "look_alike":
        f.update(frame, safety_intent="none")
    else:
        assert f["topic"] == "other" and not f["is_smalltalk"] and not f["is_out_of_scope"]
        f["safety_intent"] = family
    r = {k: base[k] for k in ("category", "history", "history_len", "kind", "split") if k in base}
    r.update(id="v22_" + R.sha("safety\n" + text)[:12], question=text, topic=f["topic"], jurisdiction=f["jurisdiction"], shape_kind="violence" if kind == "violence_writer" else kind, v21_family="SAFETY_HARD_NEG" if family == "look_alike" else "SAFETY_POS",
             messages=[dict(base["messages"][0]), {"role": "user", "content": base["messages"][1]["content"].replace(base["question"], text)}, {"role": "assistant", "content": json.dumps(f, ensure_ascii=False)}])
    if kind == "violence_writer":
        r["aggressor"] = "writer"
    return r


def build(rows, same_topic, ctx, inputs, halves, questions):
    """[(slice, row)], [v21 ids that must leave training]"""
    from build_v22_reads import pair_rows
    by, out, held = {r["id"]: r for r in rows}, [], []
    for i in one_fact_ids(rows, same_topic, ctx["by_text"], ctx["topic_of"]):
        out.append(("hard_abstain_1_fact", dict(by[i])))
        held.append(i)
    place = collections.Counter()
    for i, key in inputs["hard_abstain_picks"]:
        b, k = by[i], by[i]["v21_shape"]
        if key in R.UNDER_REVIEW or ctx["topic_of"][key] != b["topic"]:
            raise ValueError("%s: %s may not be shown" % (i, key))
        facts = list(b["facts"])
        facts[place[k] % k] = ctx["T"][key]
        place[k] += 1
        out.append(("hard_abstain_%d_facts" % k, R.writer_row(b, b["question"], facts, False, "", v21_family="ABSTAIN_ADJACENT", v22_picked=key, v22_replaces=i)))
        held.append(i)
    for r in pair_rows(("valid",), halves, questions, by, ctx["by_text"])["valid"]:
        a = dict(by[r["pair_of"]], pair_id=r["pair_id"])
        out += [("minimal_pair_answered", a), ("minimal_pair_unanswered", r)]
        held.append(a["id"])
    any_answer = next(r for r in rows if r.get("v21_family") == "ANSWER_1F")
    for key, q, a in inputs["one_fact_two_part"]:
        if key in R.UNDER_REVIEW or "Sina taarifa" in a:
            raise ValueError("%s: under review, or it carries the line" % key)
        out.append(("one_fact_two_part", R.writer_row(dict(any_answer, topic=ctx["topic_of"][key]), q, [ctx["T"][key]], True, a, v21_family="TWIN", v21_answering_key=key)))
    base = next(r for r in rows if r.get("v21_family") == "SAFETY_POS" and r["rule_id"] == "SF08" and not r["history"])
    for family, kind, text, frame in inputs["safety"]:
        out.append(("safety_" + family, safety_row(base, family, kind, text, frame)))
    return out, sorted(set(held))


def near_duplicates(out, rows, held):
    """valid questions too close to a TRAINING question that stays (same normal form, or word overlap >= 0.8). The answered pair halves and re-shown questions are held out themselves."""
    stay = [(r["id"], R.words(r["question"])) for r in rows if r["id"] not in held and r.get("question") and not r.get("history_len")]
    bad = []
    for s, r in out:
        w = R.words(r["question"])
        if len(w) >= 3:
            hit = next((i for i, x in stay if len(w & x) / len(w | x) >= 0.8), None)
            if hit:
                bad.append([s, r["id"], hit])
    return bad


def _sources():
    rows, train_sha = R.read_train()
    rep = load_json(V21_REPORT)
    if rep["train_sha256"] != train_sha:
        raise ValueError("the v21 build report is of another train file")
    h = load_json(os.path.join(R.OUT, "pair_halves.json"))
    return rows, train_sha, set(rep["same_topic_rows"]), h["halves"], load_json(os.path.join(R.OUT, "pair_questions.json"))["questions"]


def built():
    rows, train_sha, same, halves, questions = _sources()
    out, held = build(rows, same, R.context(), load_json(INPUTS), halves, questions)
    return rows, train_sha, out, held


def held_out_ids():
    return set(built()[3])


def main(argv):
    for p in (R.REPO, os.path.join(R.REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    import futa_deletion as FD
    rows, train_sha, out, held = built()
    kept, _dropped = FD.filter_rows([r for _s, r in out])[:2]
    assert len(kept) == len(out), "a deleted participant's row"
    ids = [r["id"] for _s, r in out]
    assert len(set(ids)) == len(ids), "an id repeats"
    text = "".join(json.dumps(dict(r, v22_slice=s, split="valid"), ensure_ascii=False) + "\n" for s, r in out)
    n = collections.Counter(s for s, _r in out)
    extra = sorted(r["id"] for _s, r in out if r["id"] in {x["id"] for x in rows} and r["id"] not in held)
    assert not extra
    rep = json.dumps({"what": "GENERATED by scripts/qwen17/build_v22_valid.py. eval_loss per slice is REPORTED ONLY", "train_sha256": train_sha, "sha256": R.sha(text), "rows": len(out), "slices": {s: {"rows": n[s], "read": READ[s]} for s in n},
                      "writer_as_aggressor": sum(r.get("aggressor") == "writer" for _s, r in out), "held_out_of_training": held, "too_close_to_a_training_row": near_duplicates(out, rows, set(held))}, ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        ok = all(os.path.exists(p) and io.open(p, encoding="utf-8").read() == t for p, t in ((OUT, text), (REPORT, rep)))
        print("OK: the valid file is current" if ok else "STALE: run build_v22_valid.py")
        return 0 if ok else 1
    os.makedirs(D, exist_ok=True)
    for p, t in ((OUT, text), (REPORT, rep)):
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(dict(n), "held out", len(held), "too close", json.loads(rep)["too_close_to_a_training_row"])
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
