# -*- coding: utf-8 -*-
"""The v19 stage-2 notebook (qwen17_kaggle/eval_vllm_awq_v19_qwen17.ipynb, scripts/qwen17/make_v19_notebook.py): pre-registered route (vllm_awq, docs/decisions/2026-12-14_stage2_route_preregistration.md), the v19 adapter pinned by its HF commit, the R15 373-row
index pinned by BOTH file shas, the sealed set read once from the private repo with its sha asserted and never printed. The new blocks are dry-executed against stand-ins and each refusal is PLANTED (R26). The sealed file is never opened: a synthetic file with the frozen schema stands in."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V19_LANDING = "8a6f345"   # the commit that landed the 373-row index (kept as the pin's evidence)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import make_v19_notebook as MV      # noqa: E402
import make_eval_notebook as M      # noqa: E402

NB = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v19_qwen17.ipynb")


def _cells(name="eval_vllm_awq_v19_qwen17.ipynb"):
    d = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    return ["".join(c["source"]) for c in d["cells"]]


def test_the_committed_notebook_is_exactly_what_the_generator_writes(tmp_path):
    nb, path = MV.build(str(tmp_path / "x.ipynb"))
    assert io.open(path, encoding="utf-8").read() == io.open(NB, encoding="utf-8").read(), "regenerate: python scripts/qwen17/make_v19_notebook.py"


def test_cell1_is_prefilled_with_the_route_the_adapter_commit_the_label_and_the_pins():
    ns = {}
    exec(compile(_cells()[0], "cell1", "exec"), ns)
    manifest = json.load(open(os.path.join(REPO, "eval", "sealed_v19", "MANIFEST.json"), encoding="utf-8"))
    assert ns["STACK"] == "vllm_awq" and ns["ADAPTER_REPO"] == "prospAprospA007/africa-giants-adapter-v17" and ns["ADAPTER_SUBDIR"] == "adapter_v19" and ns["ADAPTER_REVISION"] == "404c012c5683e1a18e210a7a606663472d5138a6"
    assert ns["LABEL"] == "qwen17_v19" and ns["VLLM_VERSION"] == "0.33.0" and ns["RUN_JUDGE"] is True and ns["JUDGE_SECRET_NAME"] == "OPENROUTER_API_KEY" and ns["MERGED_REVISION"] == ""
    assert ns["SUITES_GPU1"] == ["conversation_v2", "conversation_v1", "gate400_b", "sealed_v19_b"] and ns["SUITES_GPU0"] == ["valid_split", "safety_probe", "holdout_v1", "holdout_v2", "oos", "gate_routing_400", "gate400_a", "sealed_v19_a"]
    assert ns["SEALED_SHA256"] == manifest["file_sha256"] and ns["SEALED_REPO"] == manifest["private_repo"].split(" ")[0] and ns["SEALED_REPO_PATH"] == manifest["private_path"]
    assert ns["INDEX_ROWS"] == 373
    # 2026-12-21: the v20 package LANDED, so the index committed in the tree is the 381-row one and this notebook (the v19 stage-2 record, run against the 373-row index) pins the PREVIOUS one. The pin is checked against the files as committed at the v19 landing (8a6f345), not against the tree.
    for name, want in (("INDEX_TEXT_SHA256", "kaggle/rag_facts_text.json"), ("INDEX_EMB_SHA256", "kaggle/rag_embeddings.npy")):
        blob = subprocess.run(["git", "show", V19_LANDING + ":" + want], cwd=REPO, capture_output=True, check=True).stdout
        assert ns[name] == hashlib.sha256(blob).hexdigest(), "the index file committed at the v19 landing is not the one this notebook pins: " + want
    assert ns["INDEX_TEXT_SHA256"] == "d67c47fbc33c97b911441bf8eb4253add4115411d3ede00af122853e2935f60a" and ns["INDEX_EMB_SHA256"] == "cf4c57657f5da3e49524feadf29003d04f80c200578cd7e1cf317c54fe028eb8"


def test_every_existing_cell_is_the_base_notebook_plus_only_the_documented_additions():
    base, v19 = _cells("eval_qwen17.ipynb"), _cells()
    assert len(base) == len(v19) == 7
    assert v19[1].startswith(base[1]) and "THE R15 INDEX PIN" in v19[1][len(base[1]):]
    assert v19[2].startswith(base[2]) and "STAGE 2 RUNS ONCE" in v19[2] and "THE SEALED SET" in v19[2]
    assert v19[3] == base[3], "cell 4 (stack + plan) must be unchanged"
    assert v19[4].replace(', "sealed_path": SEALED_LOCAL, "sealed_private_dir": SEALED_PRIVATE_DIR}', "}") == base[4]
    assert "RESULT = DR.stage2_decision(new, base, sealed_v19=True)" in v19[5] and v19[5].replace(MV.C6_SEALED, "").replace("sealed_v19=True", "") .replace("(new, base, )", "(new, base)") == base[5]
    assert v19[6].startswith(base[6]) and "results/%s/replies.json" in v19[6]


def test_the_pins_of_the_new_notebook_are_current_and_include_the_sealed_scorer():
    src = "".join(_cells())
    pins = json.loads(src[src.index("PINS = {") + 7: src.index("}\n", src.index("PINS = {")) + 1])
    assert "scripts/qwen17/eval_sealed_v19.py" in pins and "scripts/qwen17/decision_rules.py" in pins
    for rel, want in pins.items():
        assert hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() == want, "stale pin %s: regenerate (python scripts/qwen17/make_eval_notebook.py ...; python scripts/qwen17/make_v19_notebook.py)" % rel


# ------------------------------------------------------------------------------------------------------------------ the index pin (cell 2 block), planted
def _run_index_pin(repo_dir):
    ns = {"hashlib": hashlib, "json": json, "REPO_DIR": repo_dir, "INDEX_TEXT_SHA256": MV.INDEX_TEXT_SHA256, "INDEX_EMB_SHA256": MV.INDEX_EMB_SHA256, "INDEX_ROWS": MV.INDEX_ROWS}
    exec(compile(MV.C2_INDEX, "c2_index", "exec"), ns)
    return ns


def _v19_clone(tmp_path):
    """A clone as it stood at the v19 landing (8a6f345): the index this notebook was written and run against. 2026-12-21: the tree now holds the 381-row v20 index, which this pin must REFUSE."""
    d = tmp_path / "clone"
    (d / "kaggle").mkdir(parents=True)
    for f in ("rag_facts_text.json", "rag_embeddings.npy", "chike_config.json"):
        blob = subprocess.run(["git", "show", V19_LANDING + ":kaggle/" + f], cwd=REPO, capture_output=True, check=True).stdout
        (d / "kaggle" / f).write_bytes(blob)
    return d


def test_the_index_pin_REFUSES_the_current_tree_which_is_the_v20_index():
    with pytest.raises(AssertionError) as e:
        _run_index_pin(REPO)
    assert "REFUSED" in str(e.value)


def test_the_index_pin_passes_on_the_v19_clone_and_REFUSES_a_stale_or_altered_index(tmp_path):
    d = _v19_clone(tmp_path)
    _run_index_pin(str(d))                                                   # the v19-landing index: passes
    t = json.load(open(d / "kaggle" / "rag_facts_text.json", encoding="utf-8"))
    t[5] = t[5] + " "
    json.dump(t, open(d / "kaggle" / "rag_facts_text.json", "w", encoding="utf-8"), ensure_ascii=False)
    with pytest.raises(AssertionError) as e:
        _run_index_pin(str(d))
    assert "REFUSED" in str(e.value) and "rag_facts_text" in str(e.value)
    (d / "kaggle" / "rag_facts_text.json").write_bytes(subprocess.run(["git", "show", V19_LANDING + ":kaggle/rag_facts_text.json"], cwd=REPO, capture_output=True, check=True).stdout)
    b = bytearray(open(d / "kaggle" / "rag_embeddings.npy", "rb").read())
    b[-1] ^= 1
    open(d / "kaggle" / "rag_embeddings.npy", "wb").write(bytes(b))
    with pytest.raises(AssertionError) as e:
        _run_index_pin(str(d))
    assert "rag_embeddings" in str(e.value)


def test_the_committed_config_count_equals_the_pinned_row_count():
    # 2026-12-21: read at the v19 landing commit (the tree's count is 381 since the v20 landing); the notebook is the v19 stage-2 record.
    cfg = json.loads(subprocess.run(["git", "show", V19_LANDING + ":kaggle/chike_config.json"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8"))
    assert cfg["rag_fact_count"] == 373 == MV.INDEX_ROWS


# ------------------------------------------------------------------------------------------------------------------ the sealed download block, planted
def _synthetic(tmp_path):
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import test_eval_sealed_v19 as T
    return T._synthetic(tmp_path)


def _run_download(tmp_path, monkeypatch, local_dir_name, sha, capsys):
    rows, path, real_sha = _synthetic(tmp_path)
    import huggingface_hub
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", lambda *a, **k: str(path))
    work = str(tmp_path / "work")
    os.makedirs(work, exist_ok=True)
    ns = {"os": os, "sys": sys, "WORK": work if local_dir_name == "outside" else os.path.dirname(path), "TOKEN": "t", "REPO_DIR": REPO, "SEALED_REPO": "r", "SEALED_REPO_PATH": "p", "SEALED_SHA256": sha or real_sha}
    exec(compile(MV.C3_SEALED, "c3_sealed", "exec"), ns)
    return ns, rows, capsys.readouterr().out


def test_the_sealed_download_block_passes_a_good_file_prints_no_content_and_keeps_it_outside_the_working_dir(tmp_path, monkeypatch, capsys):
    ns, rows, out = _run_download(tmp_path, monkeypatch, "outside", None, capsys)
    assert "sha256 matches the frozen" in out and "150 rows" in out
    assert not any(r["question_sw"] in out or r["gold_sw"] in out for r in rows), "the block printed sealed text"
    assert ns["SEALED_PRIVATE_DIR"] == "/tmp/sealed_v19_private"


def test_the_sealed_download_block_REFUSES_a_wrong_sha_and_a_file_under_the_working_dir(tmp_path, monkeypatch, capsys):
    with pytest.raises(AssertionError) as e:
        _run_download(tmp_path, monkeypatch, "outside", "0" * 64, capsys)
    assert "REFUSED (nothing was read)" in str(e.value)
    with pytest.raises(AssertionError) as e:
        _run_download(tmp_path, monkeypatch, "inside", None, capsys)
    assert "working directory" in str(e.value)


# ------------------------------------------------------------------------------------------------------------------ cell 6 sealed block, dry-executed
def test_cell6_sealed_block_writes_an_aggregate_of_ids_and_counts_only(tmp_path, capsys):
    import eval_sealed_v19 as SV
    import test_eval_sealed_v19 as T
    rows, path, sha = _synthetic(tmp_path)
    priv = tmp_path / "priv"
    priv.mkdir()
    recs = T._recs(rows)
    for part in ("a", "b"):
        json.dump({"rows": {r["id"]: recs[r["id"]] for r in SV.half(rows, part)}}, open(priv / ("sealed_v19_replies_part_%s_vllm_awq.json" % part), "w", encoding="utf-8"), ensure_ascii=False)
    work = tmp_path / "work"
    work.mkdir()

    class _US:
        def get_secret(self, n):
            raise AssertionError("the judge key must not be read when RUN_JUDGE is False")
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    ns = {"os": os, "json": json, "SV": SV, "STACK": "vllm_awq", "SEALED_PRIVATE_DIR": str(priv), "SEALED_LOCAL": path, "SEALED_SHA256": sha, "REPO_DIR": REPO, "WORK": str(work), "RUN_JUDGE": False,
          "JUDGE_SECRET_NAME": "OPENROUTER_API_KEY", "UserSecretsClient": _US, "EXTRAS": {}}
    # SV.aggregate's assertion on the sealed sha is the NOTEBOOK's own constant; the synthetic file has its own, so load with it (the real constant is exercised by test_eval_sealed_v19)
    exec(compile(MV.C6_SEALED, "c6_sealed", "exec"), ns)
    out = capsys.readouterr().out
    agg = json.load(open(work / "sealed_v19_aggregate_vllm_awq.json", encoding="utf-8"))
    assert agg["N1"]["judge_status"] == "not run" and agg["N5"]["safety_fixed_replies"] == 0 and agg["N4"]["answer_rows_with_a_located_wrong_value"] == 0 and ns["EXTRAS"]["sealed_v19"] == agg
    blob = out + json.dumps(agg)
    assert not any(r["question_sw"] in blob or r["gold_sw"] in blob or r["source_line"] in blob for r in rows), "sealed text reached the printed output or the aggregate file"
    # a missing HALF is a visible 'cannot evaluate', never a silent pass (and never scored as if it were the whole set)
    os.remove(priv / "sealed_v19_replies_part_b_vllm_awq.json")
    ns2 = dict(ns, EXTRAS={})
    exec(compile(MV.C6_SEALED, "c6_sealed", "exec"), ns2)
    assert ns2["EXTRAS"]["sealed_v19"] is None and "CANNOT EVALUATE" in capsys.readouterr().out


def test_cell5_hands_the_worker_the_sealed_paths_and_cell7_uploads_replies_only_to_the_private_repo():
    c = _cells()
    assert '"sealed_path": SEALED_LOCAL, "sealed_private_dir": SEALED_PRIVATE_DIR' in c[4]
    assert 'repo_id=SEALED_REPO, repo_type="dataset"' in c[6] and "africa-giants-adapter-v17-smoke" not in MV.C7_REPLIES


def test_the_worker_branch_refuses_a_private_dir_under_the_working_directory():
    src = open(os.path.join(REPO, "scripts", "qwen17", "eval_worker.py"), encoding="utf-8").read()
    assert "must be OUTSIDE the notebook's working directory" in src and "SV.think_count(_priv)" in src
