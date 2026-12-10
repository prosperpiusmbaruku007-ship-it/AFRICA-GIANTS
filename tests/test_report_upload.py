# -*- coding: utf-8 -*-
"""The run report goes to the -smoke repo in ONE commit (the 2026-12-10 upload hit HF's 128-commits/hour limit: one commit per file, a repo clone included). Pinned: exactly one create_commit, an allowlist that never takes the clone / venv / adapter, the notebooks end with the upload cell, and the fetch side finds the latest run."""
import datetime
import json
import os
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import fetch_run_report as FR  # noqa: E402
import report_upload as RU  # noqa: E402


def _work(tmp_path):
    w = tmp_path / "working"
    for rel, body in {"serving_smoke_report.json": "{}", "eval_report.json": "{}", "judge_gate400_vllm_awq.json": "{}", "smoke_hf_nf4.log": "log", "arm_gpu0.log": "log", "smoke_cfg_hf_nf4.json": "{}",
                      "smoke_out/smoke_hf_nf4.json": "{}", "eval_out_gpu0/report_vllm_awq.json": "{}", "eval_out_gpu1/gate400_vllm_awq.json": "{}", "eval_out_gpu0/harness_artifacts/x.json": "{}",
                      # everything below must NEVER be uploaded
                      "AFRICA-GIANTS/docs/answer_statements/approvals.json": "{}", "AFRICA-GIANTS/eval/results/big.json": "{}", "venv_vllm/lib/x.json": "{}", "adapter/adapter_model.safetensors": "w", "adapter/adapter_config.json": "{}",
                      "notes.txt": "x", "random.json": "{}"}.items():
        p = w / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return str(w)


def test_the_allowlist_takes_the_reports_and_replies_and_never_the_clone_venv_or_adapter(tmp_path):
    rels = [rel for _p, rel in RU.collect_files(_work(tmp_path))]
    assert {"serving_smoke_report.json", "eval_report.json", "judge_gate400_vllm_awq.json", "smoke_hf_nf4.log", "arm_gpu0.log", "smoke_cfg_hf_nf4.json", "smoke_out/smoke_hf_nf4.json",
            "eval_out_gpu0/report_vllm_awq.json", "eval_out_gpu1/gate400_vllm_awq.json"} <= set(rels)
    assert not [r for r in rels if r.startswith(("AFRICA-GIANTS", "venv_vllm", "adapter")) or r in ("notes.txt", "random.json")], rels
    assert len(rels) == len(set(rels))


def test_a_file_over_the_size_cap_is_left_out(tmp_path, monkeypatch):
    w = _work(tmp_path)
    monkeypatch.setattr(RU, "MAX_BYTES", 2)
    rels = [rel for _p, rel in RU.collect_files(w)]
    assert "smoke_hf_nf4.log" not in rels and "serving_smoke_report.json" in rels, "only files over the cap are dropped (the 2-byte {} reports stay)"


class _Api:
    def __init__(self): self.calls = []
    def create_commit(self, **kw):
        self.calls.append(kw)
        return type("Info", (), {"oid": "abc123"})()


def test_exactly_one_commit_carries_every_file_under_reports_label_timestamp(tmp_path):
    api, files = _Api(), RU.collect_files(_work(tmp_path))
    now = datetime.datetime(2026, 12, 10, 14, 30, 5)
    ops = []
    out = RU.upload_one_commit(api, "o/smoke", files, RU.prefix_for("smoke1", now), "msg", op_factory=lambda path, local: ops.append((path, local)) or (path, local))
    assert len(api.calls) == 1, "ONE commit, never one per file"
    assert out == {"n_files": len(files), "repo": "o/smoke", "prefix": "reports/smoke1/20261210T143005Z", "commit": "abc123"}
    assert api.calls[0]["repo_id"] == "o/smoke" and len(api.calls[0]["operations"]) == len(files) > 5
    assert all(p.startswith("reports/smoke1/20261210T143005Z/") for p, _l in ops)


def test_nothing_to_upload_is_an_error_not_an_empty_commit(tmp_path):
    with pytest.raises(ValueError, match="nothing to upload"):
        RU.upload_one_commit(_Api(), "o/smoke", [], "reports/x/1", "m", op_factory=lambda a, b: (a, b))
    assert RU.collect_files(str(tmp_path)) == []


@pytest.mark.parametrize("nb,label_expr", [("serving_smoke_qwen17.ipynb", "LABEL"), ("eval_qwen17.ipynb", "LABEL")])
def test_both_notebooks_end_with_the_one_commit_upload_and_it_cannot_fail_the_run(nb, label_expr):
    cells = ["".join(c["source"]) for c in json.load(open(os.path.join(REPO, "qwen17_kaggle", nb), encoding="utf-8"))["cells"]]
    last = cells[-1]
    assert "report_upload as RU" in last and "RU.upload_run(WORK, UPLOAD_LABEL, TOKEN)" in last and "try:" in last and "except Exception" in last
    assert "report_upload.py" in cells[1], "the module is pinned by sha256 with the other eval files"
    assert "create_commit" not in "\n".join(cells), "the notebook itself never commits file by file"
    assert "upload_file(" not in "\n".join(cells) and "upload_folder(" not in "\n".join(cells)


def test_the_fetch_side_finds_the_latest_timestamp_of_a_label():
    files = ["reports/smoke1/20261210T101010Z/a.json", "reports/smoke1/20261211T090000Z/b.json", "reports/smoke1/20261211T090000Z/sub/c.json", "reports/smoke12/20261212T000000Z/z.json",
             "reports/qwen17_final_vllm_awq/20261215T120000Z/eval_report.json", "checkpoints/latest/adapter_config.json"]
    assert FR.timestamps(files, "smoke1") == ["20261210T101010Z", "20261211T090000Z"]
    assert FR.latest(files, "smoke1") == "20261211T090000Z" and FR.latest(files, "smoke12") == "20261212T000000Z"
    assert FR.latest(files, "qwen17_final_vllm_awq") == "20261215T120000Z" and FR.latest(files, "nope") is None
