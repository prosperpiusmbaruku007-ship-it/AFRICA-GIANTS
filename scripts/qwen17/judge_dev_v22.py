# -*- coding: utf-8 -*-
"""THE JUDGE OF THE v22 DEV CHECK: v21's judge, unchanged (judge_v21.load: chike/judge.py plus the sentence the founder signed on 2026-12-27). It grades the written replies to fully answerable items (w1-w6 and the answered halves of w9), each reply alone, against score_dev_v22.reference().
SETUP is checked before the first call: a changed model, provider, seed, vote count or instruction refuses. Nothing here runs on import (R40)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
PLANTS = "eval/controls/v22_dev_judge_controls.json"
SETUP = {"model": "qwen/qwen3-32b", "provider": "DeepInfra", "seed": 42, "votes": 5, "instructions_sha256": "03ed774bb537eb9ee31d06129c137f62a056f330fc5ed2542ad844bbc72ed0d9", "question_template_sha256": "b2cfe3d2b237d3d92d40f69ba47f0285e863b70d480b2fc73ccbf29f2dcc6cd3"}


def load():
    import judge_v21
    m = judge_v21.load()
    sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()                                     # noqa: E731
    got = {"model": m.DEFAULT_MODEL, "provider": m.DEFAULT_PROVIDER, "seed": m.DEFAULT_SEED, "votes": m.DEFAULT_N, "instructions_sha256": sha(m.JUDGE_SYS), "question_template_sha256": sha(m.build_user_prompt("Q", "R", "G"))}
    if got != SETUP:
        raise SystemExit("REFUSED: the judge is not the pinned one: %s" % sorted(k for k in SETUP if got[k] != SETUP[k]))
    return m


def _ask(judge, key, todo, workers):
    """{id: verdict or None}; None when half the votes or more were API errors"""
    from concurrent.futures import ThreadPoolExecutor

    def one(x):
        v = judge.judge_majority(x[1], x[2], judge.clean_for_judge(x[3]), api_key=key)
        return x[0], None if v["err_count"] * 2 >= v["n"] else v["verdict"]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(ex.map(one, todo))


def answers(items, texts, replies, key, have=None, judge=None, workers=8):
    """{"status", "verdicts"}: a reply that has a verdict is never asked again"""
    import score_dev_v22 as S
    out = dict((have or {}).get("verdicts") or {})
    todo = [(p, i["question"], S.reference(i, texts), a) for p, i, a in S.to_judge(items, replies, out)]
    got = _ask(judge or load(), key, todo, workers) if todo else {}
    out.update({k: v for k, v in got.items() if v})
    lost = sum(v is None for v in got.values())
    return {"status": "%d replies not graded (API errors)" % lost if lost else "ok", "verdicts": out}


def plants(repo, key, judge=None, workers=8):
    """invented items only: one right and one wrong reply each. REPORTED, no bar."""
    import score_dev_v22 as S
    with open(os.path.join(repo, PLANTS), encoding="utf-8") as f:
        rows = json.load(f)["rows"]
    todo, want = [], {}
    for r in rows:
        ref = S.reference(r["item"], r["facts"])
        for which, verdict in (("right", "correct"), ("wrong", "wrong")):
            k = "%s:%s" % (r["id"], which)
            todo.append((k, r["item"]["question"], ref, r[which]))
            want[k] = verdict
    got = _ask(judge or load(), key, todo, workers)
    bad = ["%s graded %s" % (k, got[k] or "API error") for k in want if got[k] != want[k]]
    return {"n": len(want), "as_planted": len(want) - len(bad), "not_as_planted": bad}
