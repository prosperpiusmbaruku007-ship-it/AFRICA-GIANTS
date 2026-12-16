# -*- coding: utf-8 -*-
"""The sealed-set tools must be shown to FIRE (R26): a verbatim quote passes, an altered quote fails, an item with no section fails; the overlap check flags a copy of a real
train question and passes a fresh one. No sealed plaintext is needed or read: the items below are synthetic and use a real, public, cached source line."""
import json, os, subprocess, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VERIFY = os.path.join(REPO, "scripts", "sealed_v19", "verify_quotes.py")
OVERLAP = os.path.join(REPO, "scripts", "sealed_v19", "overlap_check.py")
GOOD = "Every taxpayer are required to use either in Swahili or English language"
def _run(script, rows, tmp_path, sha=None):
    import hashlib
    p = tmp_path / "items.jsonl"
    p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    m = tmp_path / "manifest.json"                                                     # overlap_check refuses a file whose sha is not the manifest's; the test supplies its own manifest
    m.write_text(json.dumps({"file_sha256": sha or hashlib.sha256(p.read_bytes()).hexdigest()}), encoding="utf-8")
    env = dict(os.environ, OVERLAP_MANIFEST=str(m))
    return subprocess.run([sys.executable, "-X", "utf8", script, str(p)], capture_output=True, text=True, encoding="utf-8", env=env)
def _item(quote, section="TRA Taxes and Duties at a Glance 2025/26, s.35"):
    return {"id": "t1", "question_sw": "swali la majaribio", "src": "GLANCE", "source_line": quote, "section": section}
def test_verbatim_quote_passes(tmp_path):
    r = _run(VERIFY, [_item(GOOD)], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
def test_altered_quote_fails(tmp_path):
    r = _run(VERIFY, [_item(GOOD.replace("Swahili", "Kikuyu"))], tmp_path)
    assert r.returncode == 1 and "QUOTE NOT FOUND" in r.stdout
def test_missing_section_fails(tmp_path):
    r = _run(VERIFY, [_item(GOOD, section="")], tmp_path)
    assert r.returncode == 1 and "NO SECTION" in r.stdout
def test_overlap_flags_a_copied_train_question_and_passes_a_fresh_one(tmp_path):
    tr = os.path.join(REPO, "datasets", "qwen17_v18", "train.jsonl")
    if not os.path.exists(tr): return
    q = next(json.loads(l)["question"] for l in open(tr, encoding="utf-8") if l.strip() and len(json.loads(l).get("question", "").split()) >= 10)
    bad = _run(OVERLAP, [{"id": "c1", "question_sw": q}], tmp_path)
    assert bad.returncode == 1 and "FLAG c1" in bad.stdout
    ok = _run(OVERLAP, [{"id": "f1", "question_sw": "zzqx tumeletewa mzigo wa kontena la nyanya kutoka kisiwa cha mbali mwezi uliopita bila ankara"}], tmp_path)
    assert ok.returncode == 0, ok.stdout

def test_overlap_refuses_a_file_that_is_not_the_frozen_one(tmp_path):
    r = _run(OVERLAP, [{"id": "x", "question_sw": "swali lolote la majaribio hapa"}], tmp_path, sha="0" * 64)
    assert r.returncode == 2 and "STOP: not the frozen file" in r.stdout
