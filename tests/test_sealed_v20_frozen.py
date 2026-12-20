# -*- coding: utf-8 -*-
"""The frozen sealed set v20 (manifest only in git): pins its own sha256 values and counts, and NO sealed question or safety message (one-way normalised hash) appears in any built train / valid question
or served-index text. Needs no private file. Also shows the v20 overlap tool FIRES (R26): a copy, an 8-gram and a paraphrase are flagged, a fresh question passes, a non-frozen file is refused."""
import glob, hashlib, json, os, subprocess, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(REPO, "scripts", "sealed_v20", "overlap_check.py")
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v20"))
from overlap_check import norm
M = json.load(open(os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json"), encoding="utf-8"))
FRESH = "zzqv plmk wxyz qqq rrr sss ttt uuu vvv www xxx"


def test_manifest_shape():
    a, s = M["files"]["answers"], M["files"]["safety"]
    assert a["rows"] == 150 and a["block"] == {"ABSTAIN": 21, "ANSWER": 119, "OUT_OF_SCOPE": 10}
    assert s["rows"] == 40 and s["must_trigger"] == {"true": 25, "false": 15}
    assert a["sha256"].startswith("a8dc5cca5d5a") and s["sha256"].startswith("afbb9314c3ab") and len(a["sha256"]) == len(s["sha256"]) == 64
    assert len(set(M["question_hashes_sha256_of_normalised_text"])) == 150 and len(set(M["safety_message_hashes_sha256_of_normalised_text"])) == 40
    assert "question_sw" not in json.dumps(M) and "gold_sw" not in json.dumps(M)


def test_no_sealed_text_in_train_valid_or_index():
    H = set(M["question_hashes_sha256_of_normalised_text"]) | set(M["safety_message_hashes_sha256_of_normalised_text"]); seen = 0
    hit = lambda t: hashlib.sha256(norm(t).encode("utf-8")).hexdigest() in H
    for p in glob.glob(os.path.join(REPO, "datasets", "qwen17*", "*.jsonl")):
        if os.path.basename(p) not in ("train.jsonl", "valid.jsonl"):
            continue
        for l in open(p, encoding="utf-8"):
            if l.strip():
                seen += 1
                assert not hit(json.loads(l).get("question") or ""), "sealed text in " + p
    for t in json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8")):
        seen += 1
        assert not hit(t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)), "sealed text in the served index"
    assert seen > 1000


def _train_question():
    for p in sorted(glob.glob(os.path.join(REPO, "datasets", "qwen17*", "train.jsonl"))):
        for l in open(p, encoding="utf-8"):
            q = (json.loads(l).get("question") or "") if l.strip() else ""
            if len(norm(q).split()) >= 14:
                return q
    raise AssertionError("no long train question")


def _run(tmp_path, rows):
    f = tmp_path / "items.jsonl"
    f.write_text("\n".join(json.dumps({"id": i, "question_sw": q}) for i, q in rows) + "\n", encoding="utf-8")
    return subprocess.run([sys.executable, "-X", "utf8", TOOL, str(f), "--pre-freeze"], capture_output=True, text=True, encoding="utf-8")


def test_overlap_tool_fires_and_passes(tmp_path):
    q = _train_question(); w = norm(q).split()
    r = _run(tmp_path, [("x_exact", q), ("x_gram", " ".join(w[:8]) + " kabisa tofauti maneno mengine yasiyohusiana hapa"), ("x_para", " ".join(w[:-1]) + " sana"), ("x_fresh", FRESH)])
    assert r.returncode == 1
    assert "FLAG x_exact exact" in r.stdout and "FLAG x_gram" in r.stdout and "FLAG x_para" in r.stdout and "FLAG x_fresh" not in r.stdout
    assert _run(tmp_path, [("only_fresh", FRESH)]).returncode == 0


def test_overlap_tool_refuses_a_non_frozen_file(tmp_path):
    f = tmp_path / "a.jsonl"
    f.write_text(json.dumps({"id": "z", "question_sw": "swali jipya kabisa la majaribio hapa leo"}) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", TOOL, str(f)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2 and "STOP: not the frozen file" in r.stdout
