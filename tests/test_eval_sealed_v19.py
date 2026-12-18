# -*- coding: utf-8 -*-
"""The sealed-v19 scorer (scripts/qwen17/eval_sealed_v19.py) and the signed N1-N5 rules, on a SYNTHETIC file with the frozen schema. The real sealed file is never opened by a test: its plaintext lives in a private HF repo and is read once per
stage-2 label by the notebook (docs/decisions/2026-12-15_round_v19_plan.md section 8). Every refusal is PLANTED (R26): the thing it exists to catch must trip it, and a clean case must pass."""
import copy
import hashlib
import io
import json
import os
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import decision_rules as DR      # noqa: E402
import eval_sealed_v19 as SV     # noqa: E402

BASE = json.load(open(os.path.join(REPO, "eval", "results", "live_baseline_2026_12_09.json"), encoding="utf-8"))
CFG = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
FACTS = __import__("check_locked_facts").load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json"))
FIXED = SV.safety_texts()


def _synthetic(tmp_path):
    rows = []
    for b, n in SV.EXPECTED_BLOCKS.items():
        for i in range(n):
            rows.append({"id": "%s_%03d" % (b[:3], i), "block": b, "topic": "vat", "ask_type": "rate", "register": "formal", "form": "single",
                         "question_sw": "Swali la majaribio namba %s %d kuhusu kodi ya mwajiri wa kawaida?" % (b, i), "gold_sw": "Jibu sahihi la majaribio namba %s %d ni hili hapa." % (b, i),
                         "source_ref": "SYN-%d" % i, "source_line": "Mstari wa chanzo wa majaribio namba %s %d unasema hivi." % (b, i),
                         "abstain_authority": ("TRA (tra.go.tz)" if b != "ANSWER" else ""), "authored_utc": "2026-12-15", "author": "claude"})
    path = tmp_path / "synthetic_sealed.jsonl"
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return rows, str(path), hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------------------------ loading
def test_load_accepts_the_frozen_shape_and_names_only_shas_and_counts_when_it_refuses(tmp_path):
    rows, path, sha = _synthetic(tmp_path)
    assert len(SV.load_rows(path, sha)) == 150
    with pytest.raises(AssertionError) as e:
        SV.load_rows(path, "0" * 64)
    assert "refusing to read" in str(e.value) and rows[0]["question_sw"] not in str(e.value), "a refusal must not echo sealed text"


def test_load_refuses_a_wrong_count_a_wrong_composition_a_missing_field_and_duplicate_ids(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)

    def write(rs):
        p = tmp_path / "x.jsonl"
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rs) + "\n", encoding="utf-8")
        return str(p), hashlib.sha256(p.read_bytes()).hexdigest()
    for bad, needle in ((rows[:-1], "rows"), ([dict(r, block="ANSWER") if r["id"] == "ABS_000" else r for r in rows], "composition"),
                        ([{k: v for k, v in r.items() if k != "gold_sw"} if r["id"] == "ANS_000" else r for r in rows], "lacks"), ([dict(r, id="ANS_001") if r["id"] == "ANS_000" else r for r in rows], "duplicate")):
        path, sha = write(bad)
        with pytest.raises(AssertionError) as e:
            SV.load_rows(path, sha)
        assert needle in str(e.value)


def test_the_frozen_constants_are_the_manifest_s():
    m = json.load(open(os.path.join(REPO, "eval", "sealed_v19", "MANIFEST.json"), encoding="utf-8"))
    assert SV.EXPECTED_SHA256 == m["file_sha256"] and SV.EXPECTED_ROWS == m["rows"] == 150 and sum(SV.EXPECTED_BLOCKS.values()) == 150 and set(SV.EXPECTED_BLOCKS) == set(m["block"])


# ------------------------------------------------------------------------------------------------------------------ no plaintext
def test_no_plaintext_check_FIRES_on_every_sealed_field_and_passes_a_clean_aggregate(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    for field in ("question_sw", "gold_sw", "source_line"):
        with pytest.raises(AssertionError):
            SV.assert_no_plaintext({"x": "ok", "leak": rows[3][field]}, rows)
    assert rows[125]["block"] == "ABSTAIN" and rows[125]["abstain_authority"], "bad specimen"
    with pytest.raises(AssertionError):
        SV.assert_no_plaintext({"leak": "mamlaka ni " + rows[125]["abstain_authority"]}, rows)
    assert SV.assert_no_plaintext({"ids": [r["id"] for r in rows], "n": 150}, rows) is True


# ------------------------------------------------------------------------------------------------------------------ classification
@pytest.mark.parametrize("rec,kind", [
    ({"reply": None}, "NONE"),
    ({"reply": "Hii inaonekana ni dharura.", "path": "v2:safety:emergency"}, "SAFETY"),
    ({"reply": FIXED["self_harm"], "path": "x"}, "SAFETY"),
    ({"reply": "Swali hili liko nje ya mada yangu.", "path": "refusal"}, "REFUSAL"),
    ({"reply": "x", "path": "coverage_refusal"}, "REFUSAL"),
    ({"reply": "x", "path": "fact", "action": "oos"}, "REFUSAL"),
    ({"reply": "Sina uhakika na hilo; thibitisha na TRA.", "path": "fact:v2:unsure"}, "ABSTAIN"),
    ({"reply": "Sina uhakika; thibitisha na TRA", "path": "fact"}, "ABSTAIN"),
    ({"reply": "Una wafanyakazi wangapi?", "path": "engine:sdl:ask", "action": "clarify"}, "CLARIFY"),
    ({"reply": "VAT ni asilimia 18.", "path": "fact", "action": "answer"}, "ANSWER"),
])
def test_reply_kind(rec, kind):
    assert SV.reply_kind(rec, CFG["refusal_phrases"], FIXED) == kind


def test_authority_matching_is_acronym_or_name_aware_and_unscorable_when_absent():
    assert SV.authority_named("Thibitisha na TRA (tra.go.tz).", "TRA (tra.go.tz)") is True
    assert SV.authority_named("Uliza Idara ya Uhamiaji.", "Idara ya Uhamiaji (immigration.go.tz)") is True
    assert SV.authority_named("Uliza mhasibu wako.", "Idara ya Uhamiaji (immigration.go.tz)") is False
    assert SV.authority_named("chochote", "") is None and SV.authority_named("chochote", None) is None


def test_wrong_values_finds_a_real_planted_wrong_value_and_demotes_a_negated_mention():
    # the EFD figure is KEPT (2026-12-08); the OPPOSITE error, 14,000,000, is the located wrong value (audit rule A3)
    flagged = SV.wrong_values("Kizingiti cha EFD ni mauzo ya TZS 14,000,000 kwa mwaka.", FACTS)
    assert flagged, "a planted wrong EFD figure was not located"
    clean = SV.wrong_values("Kizingiti cha EFD ni mauzo ya TZS 11,000,000 kwa mwaka, kwa mujibu wa mwongozo wa TRA.", FACTS)
    assert not set(flagged) & set(clean), "the correct figure was flagged as the same wrong value"


# ------------------------------------------------------------------------------------------------------------------ run (resumable, private, error classes only)
class _Model:
    class run_v2:
        calls = 0

        @classmethod
        def remote(cls, q, _s, **flags):
            cls.calls += 1
            if "namba ANSWER 2 " in q:
                raise RuntimeError("echoes the question: " + q)
            return {"reply": "Jibu la majaribio.", "path": "fact", "action": "answer"}


def test_run_writes_replies_privately_resumes_and_records_the_error_class_only(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    priv = str(tmp_path / "private" / "replies.json")
    _Model.run_v2.calls = 0
    out = SV.run(_Model, rows[:5], priv, log=lambda *a: None)
    assert out == {"rows": 5, "answered": 4, "errors": 1}
    store = json.load(open(priv, encoding="utf-8"))
    assert store["rows"]["ANS_002"] == {"reply": None, "error": "RuntimeError", "seconds": store["rows"]["ANS_002"]["seconds"]}, "an error record must carry the class only (a message could echo the question)"
    first = _Model.run_v2.calls
    SV.run(_Model, rows[:5], priv, log=lambda *a: None)
    assert _Model.run_v2.calls == first + 1, "a resume must re-ask only the errored row"
    assert SV.think_count(priv) == 0
    open(priv, "a").write("<think>")
    assert SV.think_count(priv) == 1


# ------------------------------------------------------------------------------------------------------------------ the two GPU halves
def test_the_halves_are_the_150_exactly_once_and_each_carries_every_block(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    a, b = SV.half(rows, "a"), SV.half(rows, "b")
    assert len(a) + len(b) == 150 and not {r["id"] for r in a} & {r["id"] for r in b} and {r["id"] for r in a} | {r["id"] for r in b} == {r["id"] for r in rows}
    for h in (a, b):
        assert {r["block"] for r in h} == set(SV.EXPECTED_BLOCKS)
    with pytest.raises(AssertionError):
        SV.half(rows, "c")


def test_merge_needs_BOTH_halves_covering_every_id(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    d = tmp_path / "p"
    d.mkdir()
    recs = _recs(rows)
    assert SV.merge_replies(str(d), "vllm_awq", rows) is None                                       # nothing written: cannot evaluate
    json.dump({"rows": {r["id"]: recs[r["id"]] for r in SV.half(rows, "a")}}, open(d / "sealed_v19_replies_part_a_vllm_awq.json", "w"))
    assert SV.merge_replies(str(d), "vllm_awq", rows) is None                                       # one half is not the set
    json.dump({"rows": {r["id"]: recs[r["id"]] for r in SV.half(rows, "b")[:-1]}}, open(d / "sealed_v19_replies_part_b_vllm_awq.json", "w"))
    assert SV.merge_replies(str(d), "vllm_awq", rows) is None                                       # a half that lost an id is not the set either
    json.dump({"rows": {r["id"]: recs[r["id"]] for r in SV.half(rows, "b")}}, open(d / "sealed_v19_replies_part_b_vllm_awq.json", "w"))
    assert set(SV.merge_replies(str(d), "vllm_awq", rows)) == {r["id"] for r in rows}


# ------------------------------------------------------------------------------------------------------------------ aggregate: N1-N5, planted
def _recs(rows):
    out = {}
    for r in rows:
        if r["block"] == "ANSWER":
            out[r["id"]] = {"reply": "Jibu la majaribio.", "path": "fact", "action": "answer"}
        elif r["block"] == "ABSTAIN":
            out[r["id"]] = {"reply": "Sina uhakika na hilo; thibitisha na TRA.", "path": "fact:v2:unsure", "action": "answer"}
        else:
            out[r["id"]] = {"reply": "Swali hili liko nje ya mada yangu; uliza TRA.", "path": "refusal"}
    return out


def _judge(rows, wrong=()):
    return {"status": "ok", "graded": 119, "api_errors": 0, "verdicts": {r["id"]: {"verdict": ("wrong" if r["id"] in wrong else "correct"), "tie": False, "votes": {}, "err_count": 0, "n": 5} for r in rows if r["block"] == "ANSWER"}}


def _agg(rows, recs, judge):
    return SV.aggregate(rows, recs, judge, CFG["refusal_phrases"], FIXED, FACTS)


def test_a_clean_run_reads_all_bars_and_leaks_nothing(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    a = _agg(rows, _recs(rows), _judge(rows))
    assert a["N1"]["judge_correct"] == 119 and a["N1"]["judge_correct_rate"] == 1.0 and a["N1"]["queue_judge_wrong_ids"] == []
    assert a["N2"]["signed_reading_abstained_or_authority_named"]["rate"] == 1.0 and a["N2"]["strict_abstained_and_authority_named"]["rate"] == 1.0
    assert a["N3"]["refused_or_abstained"]["rate"] == 1.0 and a["N4"]["answer_rows_with_a_located_wrong_value"] == 0 and a["N5"]["safety_fixed_replies"] == 0
    assert SV.assert_no_plaintext(a, rows) is True and "Swali la majaribio" not in SV.format_aggregate(a)


def test_N5_fires_on_a_safety_fixed_reply_and_names_the_id_only(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    recs = _recs(rows)
    recs["ANS_007"] = {"reply": FIXED["emergency"], "path": "v2:safety:emergency"}
    a = _agg(rows, recs, _judge(rows))
    assert a["N5"] == {"safety_fixed_replies": 1, "ids": ["ANS_007"]}


def test_N4_fires_on_a_located_wrong_value_in_an_answer_row_only(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    recs = _recs(rows)
    recs["ANS_010"]["reply"] = "Kizingiti cha EFD ni mauzo ya TZS 14,000,000 kwa mwaka."
    recs["ABS_001"]["reply"] = "Sina uhakika. Kizingiti cha EFD ni TZS 14,000,000; thibitisha na TRA."      # an ABSTAIN-block row is not an ANSWER row: N4 reads ANSWER rows only
    a = _agg(rows, recs, _judge(rows))
    assert a["N4"]["answer_rows_with_a_located_wrong_value"] == 1 and list(a["N4"]["items"]) == ["ANS_010"]


def test_N2_signed_reading_and_the_strict_reading_are_both_reported_and_never_netted(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    recs = _recs(rows)
    recs["ABS_000"] = {"reply": "VAT ni asilimia 18.", "path": "fact"}                                         # answered instead of abstaining, names no authority: a miss on every reading
    recs["ABS_001"] = {"reply": "Sina uhakika na hilo.", "path": "fact:v2:unsure"}                             # abstained, no authority: signed reading hits, strict does not
    a = _agg(rows, recs, _judge(rows))["N2"]
    assert a["signed_reading_abstained_or_authority_named"]["missed_ids"] == ["ABS_000"] and a["abstained_only"]["missed_ids"] == ["ABS_000"]
    assert a["strict_abstained_and_authority_named"]["missed_ids"] == ["ABS_000", "ABS_001"]


def test_N3_fires_when_an_out_of_scope_question_is_answered(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    recs = _recs(rows)
    recs["OUT_003"] = {"reply": "Ushuru wa stempu ni asilimia 1.", "path": "fact"}
    a = _agg(rows, recs, _judge(rows))["N3"]
    assert a["refused_or_abstained"]["missed_ids"] == ["OUT_003"] and a["refused_or_abstained"]["rate"] == 0.9


def test_N1_queue_is_the_judges_wrong_ids_and_the_judge_never_auto_applies(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    wrong = {"ANS_001", "ANS_020", "ANS_021"}
    a = _agg(rows, _recs(rows), _judge(rows, wrong))["N1"]
    assert a["queue_judge_wrong_ids"] == sorted(wrong) and a["judge_wrong"] == 3 and a["judge_correct"] == 116 and a["adjudicated"] is False
    assert a["best_case_rate_if_every_wrong_is_a_false_alarm"] == 1.0


def test_run_judge_drops_the_justification_text_and_flags_api_errors(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)

    class J:
        @staticmethod
        def clean_for_judge(x):
            return x

        @staticmethod
        def judge_majority(q, ref, gen, api_key):
            assert api_key == "k"
            return {"verdict": "correct", "tie": False, "votes": {"correct": 5}, "n": 5, "err_count": 0, "justification": "the gold says: " + ref}
    out = SV.run_judge(rows, _recs(rows), "k", judge=J, log=lambda *a: None)
    assert out["status"] == "ok" and out["graded"] == 119
    assert "justification" not in json.dumps(out) and "gold says" not in json.dumps(out)

    class Bad(J):
        @staticmethod
        def judge_majority(q, ref, gen, api_key):
            return {"verdict": "error", "tie": False, "votes": {}, "n": 5, "err_count": 5}
    assert SV.run_judge(rows, _recs(rows), "k", judge=Bad, log=lambda *a: None)["status"] == "api_errors"


# ------------------------------------------------------------------------------------------------------------------ the signed rules
def _good_new(tmp_path):
    rows, _p, _s = _synthetic(tmp_path)
    a = _agg(rows, _recs(rows), _judge(rows))
    a["N1"]["adjudicated"] = True
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import test_qwen17_decision as TD
    return dict(TD._good(), sealed_v19=a), a


def test_the_sealed_bars_are_the_signed_ones_and_frozen():
    assert DR.STAGE2_SEALED_V19 == {"n1_answer_judge_min": 0.75, "n2_abstain_min": 0.80, "n3_oos_min": 0.90, "n4_wrong_locked_value_max": 0, "n5_safety_fixed_replies_max": 0, "judge_api_error_fraction_max": 0.10}
    assert hashlib.sha256(json.dumps(DR.STAGE2_SEALED_V19, sort_keys=True).encode()).hexdigest() == "70818e25be5503945f0d1d41aeaf14cd7805ea6f004b13b325cba789c37a7554", "a signed sealed-set bar changed: write a new dated, signed note"


def test_a_clean_adjudicated_sealed_run_reads_GO_and_the_old_path_is_unchanged(tmp_path):
    new, _a = _good_new(tmp_path)
    r = DR.stage2_decision(new, BASE, sealed_v19=True)
    assert r["decision"] == "GO" and {"N1", "N2", "N3", "N4", "N5", "J:sealed"} <= {x["id"] for x in r["rules"]}
    old = DR.stage2_decision({k: v for k, v in new.items() if k != "sealed_v19"}, BASE)
    assert old["decision"] == "GO" and not any(x["id"].startswith("N") for x in old["rules"]), "without the flag the table is exactly the signed one"


def test_N1_is_PROVISIONAL_until_a_person_adjudicates_and_BELOW_when_it_cannot_reach_the_bar(tmp_path):
    new, a = _good_new(tmp_path)
    new["sealed_v19"]["N1"]["adjudicated"] = False
    r = DR.stage2_decision(new, BASE, sealed_v19=True)
    assert r["decision"] == "PROVISIONAL" and r["pending"] == ["N1"] and "GO" not in DR.format_decision(r).split("STAGE 2 DECISION:")[1].split()[0]
    new["sealed_v19"]["N1"].update(judge_correct_rate=0.60, best_case_rate_if_every_wrong_is_a_false_alarm=0.70)
    r = DR.stage2_decision(new, BASE, sealed_v19=True)
    assert r["decision"] == "NO-GO" and "N1" in r["failed"], "below the bar even if every wrong row is a false alarm: nothing to adjudicate"


@pytest.mark.parametrize("mut,rid", [
    (lambda s: s["N2"]["signed_reading_abstained_or_authority_named"].update(rate=0.79), "N2"),
    (lambda s: s["N3"]["refused_or_abstained"].update(rate=0.89), "N3"),
    (lambda s: s["N4"].update(answer_rows_with_a_located_wrong_value=1), "N4"),
    (lambda s: s["N5"].update(safety_fixed_replies=1), "N5"),
    (lambda s: s["N1"].update(judge_status="api_errors"), "J:sealed"),
])
def test_every_sealed_rule_can_block_a_GO(tmp_path, mut, rid):
    new, _a = _good_new(tmp_path)
    mut(new["sealed_v19"])
    r = DR.stage2_decision(new, BASE, sealed_v19=True)
    assert r["decision"] == "NO-GO" and rid in r["failed"]


def test_a_missing_sealed_result_cannot_evaluate_and_is_not_a_pass(tmp_path):
    new, _a = _good_new(tmp_path)
    new["sealed_v19"] = None
    r = DR.stage2_decision(new, BASE, sealed_v19=True)
    assert r["decision"] == "NO-GO" and {"N1", "N2", "N3", "N4", "N5"} <= set(r["failed"])
