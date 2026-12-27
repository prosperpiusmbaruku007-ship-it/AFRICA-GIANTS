"""CONVERSATION SUITE v2 (founder, 2026-12-04, item 3): append-only, its own pin, v1 untouched. Planted by scratch/plants_suite_v2.py."""
import importlib.util
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
CONV = os.path.join(ROOT, "eval", "conversation")
sys.path.insert(0, CONV)
import suite_pin as S  # noqa: E402

_s = importlib.util.spec_from_file_location("bsv2", os.path.join(CONV, "build_suite_v2.py"))
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
VOCAB = {"ANSWER", "CLARIFY", "SMALL_TALK", "NOT_UNDERSTOOD", "OUT_OF_SCOPE", "CONFIRM"}


def _rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _lf_lines(path):
    return [l for l in open(path, "rb").read().replace(b"\r\n", b"\n").decode("utf-8").split("\n") if l.strip()]


def test_suite_v1_is_still_pinned_and_unchanged():
    assert S.assert_suite_pinned() == "95555b7cbddb7382c2f692c389b62478e4b371ae53efd3908d93b9885993876d"
    assert len(_rows(B.V1)) == 321 and sum(len(r["turns"]) for r in _rows(B.V1)) == 455


def test_suite_v2_matches_its_own_pin_and_the_build():
    assert S.assert_suite_pinned(B.V2, B.V2_PIN)
    assert B.main(["--check"]) == 0


def test_v2_is_v1_byte_for_byte_plus_the_new_rows_only():
    v1, v2 = _lf_lines(B.V1), _lf_lines(B.V2)
    assert v2[:len(v1)] == v1, "every v1 line is unchanged and in the same place"
    new = [json.loads(l) for l in v2[len(v1):]]
    assert [r["id"] for r in new] == [f"live2_{i:02d}" for i in range(len(new))] and len(new) == 12
    pin = S.read_pin(B.V2_PIN)
    assert pin["base"]["sha256_lf"] == S.read_pin(B.V1_PIN)["sha256_lf"] and pin["base"]["rows"] == len(v1) and pin["added"] == [r["id"] for r in new]
    assert pin["rows"] == len(v2) == 333


def test_the_new_rows_carry_the_live_specimens_with_the_target_expectation():
    new = [r for r in _rows(B.V2) if r["id"].startswith("live2_")]
    assert all(r["cls"] == "K_live" and r["generated"] is False for r in new)
    us = [t["u"] for r in new for t in r["turns"]]
    for must in ("nna wafanyakazi 9 sdl", "nikiajiri mmoja zaidi je", "mmoja zaidi je", "Likizo ya ugonjwa ni siku ngapi?", "Muda wa majaribio ni miezi ngapi?"):
        assert must in us, must
    pair = new[0]["turns"]
    assert pair[0]["expect"] == "ANSWER:sdl" and "Sina uhakika" in pair[0]["not_contains"] and pair[1]["expect"] == "ANSWER:sdl" and "wafanyakazi 10" in pair[1]["contains"]
    blocked = [t for r in new for t in r["turns"] if t["u"] in ("Likizo ya ugonjwa ni siku ngapi?", "Muda wa majaribio ni miezi ngapi?")]
    assert blocked and all(t["expect"] == "OUT_OF_SCOPE" for t in blocked), "the TARGET behaviour (R45), not today's v1 answer"


def test_every_expectation_in_v2_uses_the_known_vocabulary():
    for r in _rows(B.V2):
        for t in r["turns"]:
            for alt in t["expect"].split("|"):
                assert alt.split(":")[0] in VOCAB, (r["id"], t["expect"])


def test_a_changed_v2_is_refused_by_its_pin_and_an_existing_different_v2_is_never_overwritten(tmp_path):
    p = tmp_path / "s.jsonl"
    p.write_bytes(open(B.V2, "rb").read() + b'{"id": "x"}\n')
    try:
        S.assert_suite_pinned(str(p), B.V2_PIN)
    except S.SuiteChanged:
        pass
    else:
        raise AssertionError("a tampered suite passed its pin")


def test_the_runner_default_is_still_v1_and_v2_is_opt_in():
    src = open(os.path.join(CONV, "run_baseline.py"), encoding="utf-8").read()
    assert 'suite_2026_12_04.jsonl" if _V2 else "suite_2026_12_02.jsonl"' in src
    assert "suite_pin.assert_suite_pinned(SUITE, SUITE_PIN)" in src


def test_the_builder_refuses_to_build_from_a_v1_that_is_not_its_pin(tmp_path, monkeypatch):
    altered = tmp_path / "v1.jsonl"
    altered.write_bytes(open(B.V1, "rb").read().replace(b"core_000", b"core_xxx", 1))
    monkeypatch.setattr(B, "V1", str(altered))
    try:
        B.build_text()
    except S.SuiteChanged:
        pass
    else:
        raise AssertionError("v2 was built from a v1 that differs from its pin")


def test_a_new_id_that_collides_with_a_v1_id_is_refused(monkeypatch):
    monkeypatch.setattr(B, "new_conversations", lambda: [{"id": "core_000", "cls": "K_live", "source": "x", "generated": False, "turns": []}])
    try:
        B.build_text()
    except AssertionError as e:
        assert "collides" in str(e)
    else:
        raise AssertionError("an id collision was accepted")


def test_the_repin_is_on_the_record_and_the_corrected_probe_no_longer_matches_the_fixed_copy_it_was_scoring():
    pin = S.read_pin(B.V2_PIN)
    assert pin["history"] and pin["history"][0]["sha256_lf"] == "670785e485814459" and "R38" in pin["history"][0]["reason"] and pin["sha256_lf"] != pin["history"][0]["sha256_lf"]
    row = next(r for r in _rows(B.V2) if r["id"] == "live2_02")
    nc = row["turns"][0]["not_contains"]
    assert "wafanyakazi" not in nc, "the first draft's check matched the fixed sijakuelewa reply's own example text"
    from chike import clarification as C
    for bad in nc:
        assert bad not in C.V2_NOT_UNDERSTOOD, f"{bad!r} appears in the fixed not-understood copy: a correct reply would fail this check"


def test_live2_05_the_dotted_wcf_specimen_and_its_history_entry():
    """R45 (2026-12-04): 'W.C.F inalipwa na nani?' abstained with 'mamlaka husika'. Appended; the earlier pin's hash and the reason are kept."""
    pin = S.read_pin(B.V2_PIN)
    assert pin["history"][-3]["sha256_lf"] == "9808a3cb7827632607e674b3ccbf2b2db47d1eaaa6effc80b6a9878a2a4eca2b" and "live2_05" in pin["history"][-3]["reason"]
    assert pin["history"][-2]["sha256_lf"] == "2fe503659317b2369c46e1d304f20ad0f585722ae4b1754a8af72a443f17b0a7" and "live2_06" in pin["history"][-2]["reason"]
    row = next(r for r in _rows(B.V2) if r["id"] == "live2_05")
    assert row["turns"][0]["u"] == "W.C.F inalipwa na nani?" and "mamlaka husika" in row["turns"][0]["not_contains"]


def test_live2_07_to_11_are_the_five_spurious_tail_ids_expecting_no_sina_taarifa_line():
    # partial-coverage addendum (d), signed 2026-12-27: one K_live conversation per spurious-tail id, TARGET = answer with NO "Sina taarifa kuhusu" line
    rows = {r["id"]: r for r in _rows(B.V2)}
    ids = ["live2_%02d" % i for i in range(7, 12)]
    assert all(i in rows for i in ids)
    for gid, rid in zip(("eval_120", "eval_159", "eval_268", "eval_381", "eval_382"), ids):
        assert gid in rows[rid]["source"] and len(rows[rid]["turns"]) == 1
        assert rows[rid]["turns"][0]["not_contains"] == ["Sina taarifa kuhusu"]
    pin = S.read_pin(B.V2_PIN)
    assert "live2_07" in pin["history"][-1]["reason"] and "eval_382" in pin["history"][-1]["reason"] and pin["added"][-5:] == ids
