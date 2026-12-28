# -*- coding: utf-8 -*-
"""The v21 retrieval replay, OFFLINE with stub vectors: every bar is seen to fail on a planted fault and to pass on a clean case, and the R24 stop stops."""
import json
import os
import re
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "eval", "controls", "v21_phase1")
for _p in (REPO, os.path.join(REPO, "scripts"), D):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import replay_retrieval_v21 as R                                                # noqa: E402


def _q(*w):
    v = np.array(w, dtype=float)
    return v / np.linalg.norm(v)


def _ix(rows):
    """rows: {key: cosine to the query e0}. Each row sits on its own second axis."""
    n = len(rows)
    m = np.zeros((n, n + 1))
    for j, c in enumerate(rows.values()):
        m[j, 0], m[j, j + 1] = c, (1 - c * c) ** 0.5
    return R.Index(list(rows), ["text of " + k for k in rows], m), _q(1, *([0] * n))


def test_the_inputs_name_real_rows_and_the_register_wordings_are_not_in_any_passage():
    from scripts import v21_index_freeze as F
    d = R._read(R.INPUTS)
    keys, _t, passages = F.prospective_index()
    assert sorted(d["targets"]) == sorted("eval_" + n for n in "029 065 076 108 154 145 224 003 151 164 058 057 166 080".split())
    assert sorted(d["multi_limb"]) == ["eval_027", "eval_235", "eval_326", "eval_332"]
    used = {k for t in d["targets"].values() for k in t["expected"]} | {k for ls in d["multi_limb"].values() for l in ls for k in l} | set(d["alias_candidates"])
    assert used <= set(keys)
    assert set(d["register_wordings"]) == set(keys[383:]) and all(len(v) == 3 for v in d["register_wordings"].values())
    blob = " ".join(passages).lower()
    assert not [w for v in d["register_wordings"].values() for w in v if w.lower() in blob]
    gate = {r["question_sw"].lower() for r in R._read(R.LIVE_GATE)["rows"]}
    assert not [w for v in list(d["register_wordings"].values()) + list(d["alias_candidates"].values()) for w in v if w.lower() in gate], "no wording is a copied gate question"


def test_expected_keys_agree_with_the_recorded_map_wherever_it_has_one():
    d, rec = R._read(R.INPUTS), R._read(R.RECORDED)["rows"]
    for i, t in d["targets"].items():
        if i == "eval_145":      # the founder's correction of the target map, 2026-12-28, before any run: the citizen-penalty row no longer counts (a stricter target)
            assert set(t["expected"]) == {"gn487a_msaidizi_definition", "gn487a_license_lending_is_facilitation"} < set(rec[i]["expected_keys"])
        elif rec[i]["expected_keys"] and i != "eval_080":
            assert set(t["expected"]) == set(rec[i]["expected_keys"]), i


def test_same_top4_allows_only_a_rounding_tie():
    s = [0.9, 0.8655, 0.8655, 0.80]
    assert R.same_top4("abcd", s, "acbd", s)
    assert not R.same_top4("abcd", [0.9, 0.87, 0.86, 0.80], "acbd", [0.9, 0.87, 0.86, 0.80])
    assert not R.same_top4("abcd", s, "abce", s) and not R.same_top4("abcd", s, "abcd", [0.9, 0.8655, 0.8655, 0.79])


def test_bar_a_needs_the_fact_in_the_top_four_and_shown():
    ix, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "d": 0.925, "e": 0.90})
    t = {"r1": {"expected": ["b"]}}
    assert R.bar_a(ix, {"r1": q}, t)["pass"]
    for k, in4 in (("d", True), ("e", False)):                                   # d: rank 4, cut by the cap of three
        r = R.bar_a(ix, {"r1": q}, {"r1": {"expected": [k]}})
        assert not r["pass"] and r["rows"]["r1"]["in_top4"] is in4 and not r["rows"]["r1"]["shown"]


def test_bar_b_verdicts():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})
    qv = {"r": q}

    def b(rows, exp=("b",), guards=()):
        ix, _ = _ix(rows)
        return R.bar_b(old, ix, qv, {"r": list(exp)}, [], list(guards))
    assert b({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})["verdict"] == "PASS"
    assert b({"a": 0.95, "b": 0.96, "c": 0.93, "z": 0.10})["rank1_changed"] == ["r"]
    r = b({"a": 0.95, "b": 0.90, "c": 0.93, "z": 0.94})
    assert r["verdict"] == "FAIL" and r["lost_correct"] == [{"id": "r", "keys": ["b"]}] and r["gained"]
    r = b({"a": 0.95, "b": 0.94, "c": 0.90, "z": 0.93})
    assert r["verdict"] == "NEEDS_READING" and not r["pass"], "an unread loss is never a pass"
    g = [("g", q, ["text of b"])]
    r = R.bar_b(old, _ix({"a": 0.95, "b": 0.1, "c": 0.93, "z": 0.94})[0], qv, {}, [], g)
    assert r["guards_broken"] == ["g"] and r["verdict"] == "FAIL"


def test_bars_c_d_and_the_length_report():
    ix, q = _ix({"n": 0.95, "a": 0.94, "b": 0.93, "c": 0.92, "e": 0.91})
    far = _q(*[0, 0, 1, 1, 1, 1])                                               # n is last here
    assert R.bar_c(ix, {"n": [q] * 4 + [far]})["pass"] and not R.bar_c(ix, {"n": [q] * 3 + [far] * 2})["pass"]
    assert not R.bar_c(ix, {"a": [q] * 5})["pass"], "rank 2 everywhere: the best wording is not rank 1"
    assert R.bar_d(ix, {"n": [q, q, far]})["pass"] and not R.bar_d(ix, {"n": [q, far, far]})["pass"]
    long_ix = R.Index(["n", "a", "b", "c", "e"], ["x" * 401] + list("abce"), ix.nf)
    assert R.bar_f(long_ix, ["n"], {"n": [1]}, {"n": [4]})["shorten_first"] == ["n"]
    assert R.bar_f(long_ix, ["n"], {"n": [1]}, {"n": [3]})["shorten_first"] == []


def test_alias_lines_extend_the_production_passage():
    assert R.with_aliases("passage: X. Maneno ya kawaida ya swali: a; b.", ["c"]) == "passage: X. Maneno ya kawaida ya swali: a; b; c."
    assert R.with_aliases("passage: X.", ["c", "d"]) == "passage: X. Maneno ya kawaida ya swali: c; d."
    assert R.alias_keys(["r"], {"r": {"expected": ["k", "m"]}, "s": {"expected": ["z"]}}, {"k": [], "z": []}) == ["k"]


# ---- end to end with a stub encoder over the REAL frozen index
def _hash_vec(s):
    import hashlib
    return np.random.default_rng(int(hashlib.sha256(s.encode("utf-8")).hexdigest()[:12], 16)).standard_normal(768)


@pytest.fixture(scope="module")
def world():
    """a consistent stub world: the landed vectors are the stub's own encodings, and the 'recorded' files are what that index gives."""
    args = list(R.load())
    keys, texts, passages = args[0]

    def base(s):                                                                # words shared between a question and a passage give similarity
        return sum((_hash_vec(w) for w in set(re.findall(r"\w{3,}", s.lower())) - {"query", "passage"}), np.zeros(768)) + 1e-3

    def encode(xs):
        return np.array([base(x) for x in xs])
    vectors = encode(passages[:383])
    old = R.Index(keys[:383], texts[:383], vectors)
    rec, run_rows, nb, nc = {}, {}, 0, 0
    for i, q in args[1].items():
        a = old.ask(R._unit(encode(["query: " + q])[0]))
        rec[i] = {"top4": [{"key": ("retrieval_only_row_%d" % keys.index(k)) if k.startswith("entry:") else k, "score": round(s, 4)} for k, s in zip(a["top4"], a["scores"])], "expected_keys": args[3][i]["expected_keys"]}
        ph = {}
        if nb < R.EXPECT_BEST:
            ph, nb = {"best_score": a["best"] or 0.0}, nb + 1
            if nc < R.EXPECT_COUNTS:
                ph["n_facts"], nc = len(a["shown"]), nc + 1
        run_rows[i] = {"v2": {"phrase": ph}}
    args[3], args[4], args[8] = rec, run_rows, vectors
    return encode, args


def test_the_whole_replay_runs_and_reports_every_bar_for_every_arm(world):
    encode, args = world
    res = R.run(encode, *args)
    assert res["agreement"]["top4_match"] == 400 and set(res["arms"]) == set(R.ARMS)
    for r in res["arms"].values():
        assert r["a"]["of"] == 14 and set(r["multi_limb_PC1_not_a_bar"]) == {"eval_027", "eval_235", "eval_326", "eval_332"}
        assert set(r["PC1"]) == {"eval_" + n for n in ("027", "080", "117", "120", "159", "235", "238", "326", "332", "395", "400")} and all(len(x["after"]) <= 3 for x in r["PC1"].values())
        assert len(r["c"]["ranks"]) == len(r["d"]["ranks"]) == 13 and r["b"]["population"]["gate"] == 400 - 14 - 4 - 12
        assert r["b"]["population"]["guards"] == 109 and r["b"]["population"]["probes"] >= 44
    assert res["arms"]["V"]["alias_rows"] == [] and res["arms"]["VA"]["alias_rows"]
    blob = json.dumps(res, ensure_ascii=False)
    assert not [q for q in args[1].values() if q in blob] and not [t for t in args[0][1] if t in blob], "ids, keys and ranks only"


def test_the_replay_stops_when_it_does_not_reproduce_the_recorded_run(world):
    encode, args = world
    a = list(args)
    i = sorted(a[3])[7]
    a[3] = dict(a[3])
    a[3][i] = {"top4": [dict(t, key="other") if n == 3 else t for n, t in enumerate(a[3][i]["top4"])], "expected_keys": []}
    r = R.run(encode, *a)
    assert set(r) == {"STOPPED", "agreement"} and r["agreement"]["top4_match"] == 399
    b = list(args)
    b[8] = np.array(args[8], copy=True)
    b[8][300] = _hash_vec("another passage")                                    # a landed vector that its passage does not produce
    assert R.run(encode, *b).get("STOPPED")


def test_main_writes_only_the_counts_and_exits_3_on_a_stop(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(R, "run", lambda *a, **k: {"STOPPED": True, "agreement": {"top4_match": 1}})
    monkeypatch.setattr(R, "load", lambda: ())
    assert R.main(encode=lambda xs: xs, out_dir=str(tmp_path)) == 3
    assert os.listdir(tmp_path) == ["retrieval_replay_v21_STOPPED.json"] and "NOTHING was uploaded" in capsys.readouterr().out


def test_importing_the_replay_loads_no_model():
    src = open(os.path.join(D, "replay_retrieval_v21.py"), encoding="utf-8").read()
    head = src.split("def main(")[0]
    assert "SentenceTransformer(" not in head and "reconfigure" not in head


PINNED_FILES = ["eval/controls/v21_phase1/replay_retrieval_v21.py", "eval/controls/v21_phase1/replay_inputs_v21.json", "kaggle/regenerate_rag_e5.py", "scripts/v21_index_freeze.py", "scripts/v21_index_freeze.json",
                "scripts/v21_index_rows.py", "scripts/v21_index_rows.json", "scripts/v20_retrieval_passages.json", "scripts/precompute_rag_embeddings.py", "docs/answer_statements/v21_g1_facts_draft.json", "chike/core_v2/phrase.py", "chike/served_dedupe.py"]


def test_the_run_note_pins_a_commit_whose_replay_files_are_the_current_ones():
    """The founder's cell runs ONE named commit. If a file that decides the result changes later, this fails until the cell is pinned again (and the change is approved)."""
    import re
    import subprocess
    root = os.path.normpath(os.path.join(D, "..", "..", ".."))
    cell = open(os.path.join(root, "kaggle", "RUN_V21_RETRIEVAL_REPLAY.md"), encoding="utf-8").read()
    pins = re.findall(r"^PIN = '([0-9a-f]{40})'", cell, re.M)
    assert len(pins) == 1 and "['git', 'checkout', '-q', '--detach', PIN]" in cell and "== PIN" in cell
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for f in PINNED_FILES:
        r = subprocess.run(["git", "show", pins[0] + ":" + f], cwd=root, env=env, capture_output=True)
        assert r.returncode == 0, (f, r.stderr[-200:])
        assert r.stdout.replace(b"\r\n", b"\n") == open(os.path.join(root, f), "rb").read().replace(b"\r\n", b"\n"), "%s changed since the pinned commit: pin the cell again" % f


def test_the_alias_review_carries_the_founders_verdicts_and_the_replay_uses_exactly_the_kept_wordings():
    import re
    root = os.path.normpath(os.path.join(D, "..", "..", ".."))
    doc = open(os.path.join(root, "docs", "decisions", "2026-12-28_v21_replay_alias_review.md"), encoding="utf-8").read()
    want, n = {}, 0
    for block in doc.split("## `")[1:]:
        key = block.split("`")[0]
        for num, w, _why, v in re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \| (.*?) \|$", block, re.M):
            n += 1
            assert v.split()[0] in ("KEEP", "DROP", "CHANGE", "RETARGET"), (num, v)
            if v.startswith("DROP"):
                continue
            new = re.search(r"CHANGE to \"(.+?)\"", v)
            to = re.search(r"RETARGET to `(.+?)`", v)
            want.setdefault(to.group(1) if to else key, []).append(new.group(1) if new else w)
    assert n == 36
    got = R._read(R.INPUTS)["alias_candidates"]
    assert got == want and sum(map(len, got.values())) == 35 and "gn487a_license_lending_is_facilitation" not in got
    assert "kampuni imesajiliwa lakini haina TIN" not in json.dumps(got, ensure_ascii=False)
    assert R.alias_keys(["eval_145"], R._read(R.INPUTS)["targets"], got) == ["gn487a_msaidizi_definition"]
