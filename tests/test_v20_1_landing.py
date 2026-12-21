# -*- coding: utf-8 -*-
"""The v20.1 landing (2026-12-21; repo-only, NOT deployed): the landed files, the digest, the count, the standing no-deploy rule and the xfail record are pinned. OFFLINE."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P  # noqa: E402


def _j(*p):
    return json.load(open(os.path.join(REPO, *p), encoding="utf-8"))


def _t(*p):
    return open(os.path.join(REPO, *p), encoding="utf-8").read()


def test_both_copies_are_the_verified_383_row_index_and_match_the_passage_file_row_for_row():
    pf = _j("scripts", "v20_retrieval_passages.json")
    col = [r["served_text"] for r in pf["rows"]]
    t_ci, t_k = _j("chike-inference", "rag_facts_text.json"), _j("kaggle", "rag_facts_text.json")
    assert t_ci == t_k == col and len(col) == 383 and len(col) - len(set(col)) == 2
    e_ci, e_k = np.load(os.path.join(REPO, "chike-inference", "rag_embeddings.npy")), np.load(os.path.join(REPO, "kaggle", "rag_embeddings.npy"))
    assert e_ci.shape == e_k.shape == (383, 768) and np.array_equal(e_ci, e_k)
    built, _keys, _ = P.build_fact_texts()
    assert t_ci[:381] == built
    # (the file's own sha256 can differ by line endings on a CRLF checkout, so the pin is the digest of the PARSED rows plus the verification record below)
    rows_digest = hashlib.sha256(json.dumps(t_ci, ensure_ascii=False).encode("utf-8")).hexdigest()
    assert rows_digest == "7ab9d15bbce4182cbb712b9333f67ad23518d4377789d9dc9cecac5722cd4100"
    ver = _j("eval", "results", "regen_landing_verification_v20_1_2026_12_21.json")
    assert ver["verdict"] == "VERIFIED" and ver["row_digest_sha256"] == rows_digest and ver["reproduction"]["below_0.9999"] == [] and ver["payload_gates_run"] == 48
    assert ver["sha256"]["rag_facts_text.json"].startswith("41d99e93") and ver["sha256"]["rag_embeddings.npy"].startswith("4578f20f")


def test_every_row_vector_still_matches_its_run3_reference():
    pf = _j("scripts", "v20_retrieval_passages.json")
    refs = {"v19": np.load(io.BytesIO(subprocess.run(["git", "show", "8a6f345:kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout)),
            "v20": np.load(io.BytesIO(subprocess.run(["git", "show", "efc157e:kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout))}
    emb = np.load(os.path.join(REPO, "kaggle", "rag_embeddings.npy"))
    for j, r in enumerate(pf["rows"]):
        ref = refs[r["ref"]["source"]][r["ref"]["row"]]
        c = float(np.dot(emb[j] / np.linalg.norm(emb[j]), ref / np.linalg.norm(ref)))
        assert c >= 0.9999, (r["key"], c)


def test_the_count_and_the_digest_pins_are_383_with_the_old_values_kept_for_rollback():
    assert _j("kaggle", "chike_config.json")["rag_fact_count"] == 383
    src = _t("tests", "test_inference_health_endpoint.py")
    assert 'EXPECTED_ROWS = 383' in src and '"7ab9d15bbce4182cbb712b9333f67ad23518d4377789d9dc9cecac5722cd4100")' in src
    assert "18a309a12370b64341819665114950a1bda8cfe24d01e4cca1b31104a0d3e525" in src and "92122edec4eb3bff01b427831b321778e2df605e06139f549d0069d9389e6c4b" in src       # the 381 and 373 values, for rollback
    assert "EXPECTED_FACT_COUNT = 383" in _t("kaggle", "eval_gate_production_2026_10_09.py")


def test_the_standing_no_deploy_rule_is_recorded_where_the_founder_asked_and_the_old_wording_is_gone():
    for rel in (("docs", "decisions", "2026-12-21_r15_v20_1_landing.md"), ("docs", "regen_pending.md"), ("kaggle", "RUN_REGEN_V20_1_2026_12_21.md")):
        t = _t(*rel)
        assert "STANDING FOUNDER RULE" in t and "full v2 system change" in t and "explicit GO" in t, rel
    rp = _t("docs", "regen_pending.md")
    assert "deploy pending the founder's GO" not in rp and rp.index("STANDING FOUNDER RULE") < rp.index("DEPLOY LIST")
    for needle in ("SAFETY_IMMEDIATE", "BRELA drifts", "vat_reduced_rates", "token-fallback", "eval_079", "eval_194", "GOLD RE-CHECK QUEUE", "cleared for W6"):
        assert needle in rp, needle
    note = _t("docs", "decisions", "2026-12-21_r15_v20_1_landing.md")
    for needle in ("8a50652257aa30be628be2cd287b0fb897508e45", "7ab9d15bbce4182cbb712b9333f67ad23518d4377789d9dc9cecac5722cd4100", "18a309a1", "92122ede", "57b872655a", "2e9ca5036a", "58dd96abca", "1c346cc9ef", "5879ac0095",
                   "NOT DEPLOYED", "xfail list", "Bar (b'')", "FROZEN", "eval_079", "eval_194", "eval_064", "eval_259", "eval_317", "eval_342", "self-retrieval 5 failures"):
        assert needle in note, needle
    assert "@@XFAIL@@" not in note


def test_no_xfail_is_tied_to_the_served_index_and_the_owned_ones_name_owner_and_deadline():
    owned = set()   # EMPTY since the W6 build (2026-12-21): test_step3_banks.py left on the H03 #19 replacement; test_v18_round3.py and test_valid_relabel.py left when their dataset audits were resolved (brief section 5: no xfail left)
    for name in ("test_v18_round3.py", "test_valid_relabel.py", "test_step3_banks.py"):
        assert "mark.xfail(" not in _t("tests", name), name + ": the owned xfail set is closed, no xfail may come back"
    for name in owned:
        src = _t("tests", name)
        assert "OWNER: the founder" in src and "DEADLINE: the v20 dataset build (W6)" in src, name
    banned = ("pending the regen", "PRE-EXISTING pin cascade", "until the held regen")
    for fn in sorted(os.listdir(os.path.join(REPO, "tests"))):
        if not fn.endswith(".py"):
            continue
        for m in re.finditer(r"xfail\(([^)]{0,600})", _t("tests", fn)):
            assert not any(b in m.group(1) for b in banned), (fn, "an xfail still waits on the regen")
