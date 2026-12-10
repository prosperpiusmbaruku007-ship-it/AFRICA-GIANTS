# -*- coding: utf-8 -*-
"""Stage 2 runs the 400-question gate as TWO shards, one per GPU (2026-12-10: GPU 0 sat idle for 5.3 h while GPU 1 ran all 400 rows alone). The shards must partition the 400 exactly; a merge that is not 400 unique ids is refused; planted both ways (R26)."""
import io
import json
import os
import sys
import types

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import eval_gate400 as G       # noqa: E402
import eval_suites as SU       # noqa: E402


def _nb_src():
    nb = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "eval_qwen17.ipynb"), encoding="utf-8"))
    return "".join("".join(c["source"]) for c in nb["cells"])


def test_the_two_shards_partition_the_400_exactly():
    src = io.open(os.path.join(REPO, "scripts", "qwen17", "eval_worker.py"), encoding="utf-8").read()
    assert "rows_slice=(0, 160) if part == \"a\" else (160, 400)" in src
    a, b = list(range(400))[0:160], list(range(400))[160:400]
    assert sorted(a + b) == list(range(400)) and not set(a) & set(b)


def test_the_registry_and_the_notebook_assign_one_shard_to_each_gpu_and_no_whole_gate():
    ids = {s["id"] for s in SU.SUITES}
    assert {"gate400_a", "gate400_b"} <= ids and "gate400_answers" not in ids
    assert SU.check_registry() == []
    src = _nb_src()
    assert '"gate_routing_400", "gate400_a"]' in src and '"conversation_v1", "gate400_b"]' in src
    calls = {s["id"]: s["gpu_calls"] for s in SU.SUITES}
    assert calls["gate400_a"] + calls["gate400_b"] == 400 * 2, "the shards together must carry the whole gate's call estimate"


def test_the_notebook_refuses_a_merge_that_is_not_400_unique_ids():
    src = _nb_src()
    assert "len(_rows) == 400 and len(_a[\"rows\"]) + len(_b[\"rows\"]) == 400" in src
    assert "DO NOT MAKE 400 UNIQUE IDS" in src and "a gate shard file is missing" in src


def test_a_sharded_run_writes_only_its_rows_and_a_whole_run_still_works(tmp_path, monkeypatch):
    class _Remote:
        def remote(self, question, history=None, **flags):
            return {"reply": "Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).", "path": "fact:v2:unsure", "action": "answer", "v2": {}}
    model = types.SimpleNamespace(run_v2=_Remote())
    out = str(tmp_path / "part.json")
    G.run(model, REPO, out, rows_slice=(0, 3), log=lambda *a: None)
    d = json.load(open(out, encoding="utf-8"))
    ids = list(d["rows"])
    assert len(ids) == 3 and ids == [r["id"] for r in G.load_questions(REPO)[:3]]
    out2 = str(tmp_path / "part2.json")
    G.run(model, REPO, out2, rows_slice=(3, 5), log=lambda *a: None)
    assert not set(json.load(open(out2, encoding="utf-8"))["rows"]) & set(ids)
