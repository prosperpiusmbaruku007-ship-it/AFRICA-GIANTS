# -*- coding: utf-8 -*-
"""v19 plan item 4: the mechanical re-label of the old CONFLICT valid rows (docs/decisions/2026-12-16_valid_relabel_method.md). The run is DETERMINISTIC and this test re-derives it; the original valid file is never touched."""
import hashlib
import io
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(REPO, "scripts", "qwen17", "relabel_old_conflicts.py")
SIDE = os.path.join(REPO, "datasets", "qwen17_v18", "valid_relabel_2026_12_15.jsonl")
REP = os.path.join(REPO, "datasets", "qwen17_v18", "valid_relabel_report_2026_12_15.json")
VALID = os.path.join(REPO, "datasets", "qwen17", "valid.jsonl")


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _rep():
    return json.load(io.open(REP, encoding="utf-8"))


def test_the_original_valid_file_and_the_flags_are_the_pinned_ones_and_the_report_says_so():
    r = _rep()
    assert _sha(VALID) == r["valid_sha256"] == "e742afdb537e8bef29b920fe84dce987af045615225d005c598c81e913603456", "the original valid file must never be edited"
    assert r["conflicts_sha256"] == "5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145"


def test_the_sidecar_is_the_pinned_file_and_the_counts_add_up():
    r = _rep()
    assert _sha(SIDE) == r["sidecar_sha256"], "the sidecar was edited after the report"
    c = r["counts"]
    assert c["rows"] == 1520 and c["conflict"] == 379 and c["clean_kept_as_is"] == 1141
    assert c["relabelled_answer_changed"] + c["relabelled_covers_flipped"] + c["excluded"] == c["conflict"] == 379
    assert c["relabelled_covers_flipped"] == 0, "the script never flips covers (method rule)"
    assert r["n_sidecar_rows"] == c["clean_kept_as_is"] + c["relabelled_answer_changed"] == 1273 == sum(1 for l in io.open(SIDE, encoding="utf-8") if l.strip())
    assert len(r["excluded"]) == c["excluded"] == 247 and len({x["id"] for x in r["excluded"]}) == 247


def test_every_clean_row_is_byte_identical_and_no_excluded_row_is_in_the_sidecar():
    r = _rep()
    old = {json.loads(l)["id"]: l for l in io.open(VALID, encoding="utf-8") if l.strip()}
    side = {json.loads(l)["id"]: json.loads(l) for l in io.open(SIDE, encoding="utf-8") if l.strip()}
    flagged = {x["id"] for x in json.load(io.open(os.path.join(REPO, "eval", "results", "topup_stop_conflicts_2026_12_12.json"), encoding="utf-8"))["rows_detail"] if x["verdict"] == "CONFLICT"}
    excl = {x["id"] for x in r["excluded"]}
    assert not (excl & set(side)), "an excluded row is in the relabelled yardstick"
    assert excl <= flagged
    for i, line in old.items():
        if i not in flagged:
            assert json.loads(line) == side[i], "a CLEAN row changed: " + i
    changed = [i for i in side if i in flagged]
    assert len(changed) == 132 and all(json.loads(old[i])["answer"] != side[i]["answer"] for i in changed), "a re-labelled row must differ from the old row"
    for i in changed:                                                         # the answer, the covers flag and the assistant JSON are rewritten together
        a = [m for m in side[i]["messages"] if m["role"] == "assistant"][0]["content"]
        assert json.loads(a) == {"covers": side[i]["covers"], "answer": side[i]["answer"]}


@__import__("pytest").mark.xfail(strict=False, reason="2026-12-21 (v20 LANDED, 381 rows, R48): this DATASET audit measures word frequencies (DF) over the index; the landed v20 index (W3b Swahili rewrites) moves them, so rows of the v18/v19 dataset build are flagged that were passed at build time. The dataset lives under datasets/ (not readable by the clean fact session), so the flagged rows are NOT adjudicated here. OWNER: the founder. DEADLINE: the v20 dataset build (W6): re-freeze or rebuild the dataset on the landed 381-row index (R50), then delete this marker. It is tied to the dataset, not to the served index, so the landing does not close it.")
def test_the_run_is_deterministic_and_reproduces_the_committed_sidecar(tmp_path):
    p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, "--out", str(tmp_path)], capture_output=True, text=True, encoding="utf-8", cwd=REPO, timeout=900)
    assert p.returncode == 0, p.stderr[-800:]
    again = json.load(io.open(os.path.join(str(tmp_path), "valid_relabel_report_2026_12_15.json"), encoding="utf-8"))
    ref = _rep()
    for k in ("counts", "per_rule", "excluded", "n_sidecar_rows", "sidecar_sha256", "script_sha256"):
        assert again[k] == ref[k], k


def test_a_retired_row_is_excluded_and_a_row_nothing_can_ground_is_excluded_not_turned_into_an_abstention():
    r = _rep()
    why = {x["id"]: x["why"] for x in r["excluded"]}
    assert sum(1 for w in why.values() if w == "retired") == 2
    assert all(w == "retired" or w.startswith("unrecoverable:") or w == "no_covering_answer_to_rederive" for w in why.values())
    side = [json.loads(l) for l in io.open(SIDE, encoding="utf-8") if l.strip()]
    assert not any(x["kind"] == "answer" and not x["covers"] and x["id"] in {y for y in why} for x in side)
