# -*- coding: utf-8 -*-
"""v21 BUILDER 1 (track T3, task 3): the RESERVE rows. Every existing v17-v20 row that fills a designed cell after every gate, under the literal near-duplicate rule (reading A, the founder's, 2026-12-28).
    python scripts/qwen17/build_v21_reserve.py            # writes datasets/v21_parts/reserve_understand.jsonl, reserve_writer.jsonl, reserve_report.json (about one minute)
    python scripts/qwen17/build_v21_reserve.py --check    # exit 1 if the committed files are not what the code writes now
These are PARTS, not a training set: only build_v21_dataset.py assembles the dataset, with the floor, abstain-share, register and reading gates; no part reaches the register floors alone, because the reserve is short of real-user rows and those are written NEW.
A row keeps its old id in `v21_from`, says how it came (`v21_origin`: carried | re_rendered), and pins the sha256 of every fact it shows (`fact_sha256`), so a later change of one fact names exactly the rows that go stale. The draw is v21_reserve_fit's, so the counts and the rows cannot disagree."""
import collections
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import design_v21 as DS  # noqa: E402
import v21_index as IX  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

PARTS = os.path.join(REPO, "datasets", "v21_parts")
SWAPS = os.path.join(REPO, "docs", "v21_swapped_out.json")
FIXES = os.path.join(REPO, "docs", "v21_reply_fixes.json")
QUESTIONS = os.path.join(REPO, "docs", "v21_question_fixes.json")


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def part_row(family, u, n):
    src = u.made[n]
    r = {k: v for k, v in src.items() if k not in ("id", "split", "_round")}
    r.update(id="v21_" + sha("%s|%s|%d|%s" % (src["_round"], src["id"], n, src["question"]))[:12], split="train", v21_family=family, v21_origin="carried" if u.shapes[n] == "carry" else "re_rendered", v21_from="%s:%s" % (src["_round"], src["id"]), v21_real_user=u.real)
    if u.kind != "understand":
        r.update(topic=u.topic, v21_shape=n, v21_answering_key=u.key, fact_sha256=[sha(f) for f in r["facts"]])
    return r


def lines(rows):
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)


def counts(rows):
    out = {}
    for f in DS.FAMILIES:
        x = [r for r in rows if r["v21_family"] == f]
        c = collections.Counter(r["v21_origin"] for r in x)
        out[f] = {"target": DS.FAMILIES[f][1], "carried": c["carried"], "re_rendered": c["re_rendered"], "reply_renewed": c["reply_renewed"], "question_reworded": c["question_reworded"], "real_user": sum(r["v21_real_user"] for r in x), "still_to_write": DS.FAMILIES[f][1] - len(x)}
    return out


def swap_out(rows, swaps):
    """THE REAL-USER SWAP (founder, 2026-12-29, point C): the formal reserve rows named in docs/v21_swapped_out.json leave, and new real-user rows of the same rule and topic take their places. Refuses a name that is no reserve row, is real-user without the entry saying so, or sits in another cell than the file says."""
    by = {(r["v21_from"], r["kind"]): r for r in rows}
    out = set()
    for s in swaps:
        r = by.get((s["row"], s["kind"]))
        if r is None or r["v21_real_user"] != s.get("real_user", False) or (r["v21_family"], r["rule_id"], r["topic"]) != (s["family"], s["rule"], s["topic"]) or id(r) in out:
            raise ValueError("not a reserve row of that cell and register: %s" % s)
        out.add(id(r))
    return [r for r in rows if id(r) not in out]


def load_swaps():
    with io.open(SWAPS, encoding="utf-8") as f:
        return json.load(f)["rows"]


def fix_replies(rows, fixes):
    """THE REPLY FIXES (founder with the advisor, 2026-12-30): the answered rows named in docs/v21_reply_fixes.json keep question, facts and id, get the corrected reply, and are counted and gated as reply_renewed. Refuses a name that is no answered row, a name twice, an empty reply, and a fix that changes nothing."""
    want = {f["row"]: f["reply"] for f in fixes}
    if len(want) != len(fixes):
        raise ValueError("a row is named twice in the reply fixes")
    out = []
    for r in rows:
        new = want.pop(r["v21_from"], None) if r["kind"] == "answer" and r.get("covers") is not False else None
        if new is not None:
            if not new.strip() or new == r["answer"]:
                raise ValueError("a reply fix changes nothing: %s" % r["v21_from"])
            said = dict(json.loads(r["messages"][-1]["content"]), answer=new)
            r = dict(r, v21_origin="reply_renewed", source="v21r:" + r["v21_answering_key"], answer=new, messages=r["messages"][:-1] + [dict(r["messages"][-1], content=json.dumps(said, ensure_ascii=False))])
        out.append(r)
    if want:
        raise ValueError("no answered reserve row for the reply fixes: %s" % sorted(want))
    return out


def load_fixes():
    with io.open(FIXES, encoding="utf-8") as f:
        return json.load(f)["rows"]


def fix_questions(rows, fixes):
    """THE QUESTION FIXES (founder with the advisor, R50 of 2026-12-30): the rows named in docs/v21_question_fixes.json keep id, history, frame, facts and reply and get the new message. They are no longer `carried`, so B5 reads them against every old question but their own. Refuses an entry that does not apply exactly once."""
    want = {(f["row"], f["kind"]): f for f in fixes}
    if len(want) != len(fixes):
        raise ValueError("a row is named twice in the question fixes")
    out = []
    for r in rows:
        f = want.pop((r["v21_from"], r["kind"]), None)
        if f is not None:
            m = r["messages"]
            if not f["question"].strip() or f["question"] == f["was"] or r["question"] != f["was"] or m[1]["content"].count(f["was"]) != 1:
                raise ValueError("a question fix does not apply: %s" % f["row"])
            r = dict(r, v21_origin="question_reworded", question=f["question"], messages=[m[0], dict(m[1], content=m[1]["content"].replace(f["was"], f["question"]))] + m[2:])
        out.append(r)
    if want:
        raise ValueError("no reserve row for the question fixes: %s" % sorted(want))
    return out


def load_question_fixes():
    with io.open(QUESTIONS, encoding="utf-8") as f:
        return json.load(f)["rows"]


def build():
    units, gates, fpt, _renew = V.build_units(print)
    drawn = []
    V.fit(units, V.STRICT, fpt, drawn)
    rows = swap_out([part_row(f, u, n) for f, u, n in drawn], load_swaps())
    rows = fix_questions(fix_replies(rows, load_fixes()), load_question_fixes())
    IX.refuse_unfrozen(rows)
    order = {f: i for i, f in enumerate(DS.FAMILIES)}
    rows.sort(key=lambda r: (order[r["v21_family"]], r["id"]))
    return {"reserve_understand.jsonl": lines(r for r in rows if r["kind"] == "understand"), "reserve_writer.jsonl": lines(r for r in rows if r["kind"] != "understand"),
            "reserve_report.json": json.dumps({"what": "v21 reserve rows per family (scripts/qwen17/build_v21_reserve.py); near-duplicate reading A", "rows": len(rows), "families": counts(rows), "gates_first_refusal": gates}, ensure_ascii=False, indent=1) + "\n"}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    files = build()
    if "--check" in argv:
        bad = [n for n, t in files.items() if not os.path.exists(os.path.join(PARTS, n)) or io.open(os.path.join(PARTS, n), encoding="utf-8", newline="").read() != t]
        print("OK: the committed reserve parts are what the code writes" if not bad else "STALE: %s" % bad)
        return 1 if bad else 0
    os.makedirs(PARTS, exist_ok=True)
    for n, t in files.items():
        with io.open(os.path.join(PARTS, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(files["reserve_report.json"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
