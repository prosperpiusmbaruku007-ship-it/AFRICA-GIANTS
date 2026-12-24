# -*- coding: utf-8 -*-
"""SMOKE run #5 finding (2026-12-24): the upload scan withheld eval_report.json and the decision json because a fixture `block` value (OUT_OF_SCOPE) also appears in the report's own rule text, and the same needle rule sits inside assert_no_plaintext, which runs on
the aggregates in cell 6 AFTER the GPU work. The v20 rule (ONE rule, in eval_sealed_v20, used by BOTH the leak guard and the upload scan; v19 code untouched):
  * a value of a NON-text field that is a single token (no whitespace) is NEVER a needle (OUT_OF_SCOPE, business_market, withholding_tax, a topic token, a short code);
  * the named text fields (question_sw, gold_sw, source_line, source_line2, source_ref, authority / abstain_authority, extra_quotes, note, no_source_reason, and the safety message) stay needles, single token or not, never category-exempt;
  * multi-word values of every other field stay needles under the old rule (>= 12 chars; a value shared by 3+ rows of one field is a category token).
Synthetic rows only; no sealed file is opened."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import eval_sealed_v19 as V19  # noqa: E402
import eval_sealed_v20 as SV  # noqa: E402
import stage2_v20_report as R  # noqa: E402


def _rows(n=6, **extra):
    rows = []
    for i in range(n):
        r = {"id": "a%03d" % i, "block": "OUT_OF_SCOPE" if i % 2 else "ANSWER", "topic": "withholding_tax", "ask_type": "rate_amount", "register": "business_market", "src": "Cap.438.s.12",
             "question_sw": "swali la siri namba %d kuhusu kodi" % i, "gold_sw": "jibu la siri namba %d la mwisho" % i, "source_line": "mstari wa chanzo %d wa siri" % i, "authority": "Mamlaka ya Mapato %d" % i}
        r.update(extra)
        rows.append(r)
    return SV._map_authority(rows)


def _fields(m, value):
    return set(m.get(value, ()))


# ---------------------------------------------------------------------------------------------------------------- 1 the rule
def test_a_single_token_value_of_a_non_text_field_is_never_a_needle():
    rows = _rows()
    for r in rows:
        r["section"] = "Section_12.3-b"                                # a single token, > 12 chars, in an unnamed field
        r["features"] = ["alpha_beta_gamma_delta", "second_token_value"]
    m = SV.needle_fields_answers(rows)
    for v in ("OUT_OF_SCOPE", "business_market", "withholding_tax", "Cap.438.s.12", "Section_12.3-b", "alpha_beta_gamma_delta", "second_token_value", "rate_amount"):
        assert v not in m, v
    blob = {"rule": "answered OUT_OF_SCOPE / NOT_UNDERSTOOD", "topics": {"withholding_tax": 3}, "registers": ["business_market"], "x": "Section_12.3-b alpha_beta_gamma_delta"}
    assert SV.assert_no_plaintext(blob, rows) is True                    # nothing raises: the report's own words are not sealed text
    assert SV.leak_fields(blob, m) == {}


def test_a_multi_word_value_of_an_unnamed_field_is_still_a_needle_and_a_category_token_is_still_exempt():
    rows = _rows()
    rows[0]["topic"] = "usajili wa biashara ndogo"                      # multi-word, on ONE row: a needle
    for r in rows:
        r["note_like"] = "thamani ile ile ya kundi"                      # multi-word, shared by all rows: a category token
    m = SV.needle_fields_answers(rows)
    assert _fields(m, "usajili wa biashara ndogo") == {"topic"} and "thamani ile ile ya kundi" not in m
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": "usajili wa biashara ndogo"}, rows)


@pytest.mark.parametrize("field,value,length_ok", [("question_sw", "SwaliMojaTuLisiloNaNafasi", True), ("gold_sw", "JibuLisiloNaNafasiHata", True), ("source_line", "MstariBilaNafasi123", True), ("source_ref", "Rejea.Moja.Tu.1234", True),
                                                   ("authority", "WizaraYaFedha", True), ("abstain_authority", "WizaraYaFedha", True), ("source_line2", "MstariWaPiliBilaNafasi", True), ("note", "MaelezoBilaNafasiHapa", True),
                                                   ("no_source_reason", "SababuBilaNafasiMoja", True), ("extra_quotes", "NukuuMojaBilaNafasiYoyote", True)])
def test_a_named_text_field_is_a_needle_even_as_a_single_token(field, value, length_ok):
    rows = _rows()
    rows[2][field] = value
    if field == "abstain_authority":
        rows[2].pop("authority", None)
    m = SV.needle_fields_answers(rows)
    assert value in m, field
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": value}, rows)
    assert SV.leak_fields({"x": value}, m) != {}


@pytest.mark.parametrize("field", ["question_sw", "gold_sw", "source_line", "source_ref", "authority", "source_line2", "note", "no_source_reason", "extra_quotes"])
def test_a_named_text_field_is_never_category_exempt_even_repeated_on_every_row(field):
    rows = _rows()
    for r in rows:
        r[field] = "maneno yale yale yanayorudiwa kila mstari"
    m = SV.needle_fields_answers(rows)
    assert "maneno yale yale yanayorudiwa kila mstari" in m
    assert field.replace("abstain_authority", "authority") in m["maneno yale yale yanayorudiwa kila mstari"]
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": "maneno yale yale yanayorudiwa kila mstari"}, rows)


def test_the_length_floors_are_unchanged_8_for_the_v19_named_fields_12_for_the_added_ones():
    rows = _rows()
    rows[1]["authority"] = "1234567"            # 7: below the floor
    rows[2]["authority"] = "12345678"           # 8: at it
    rows[1]["note"] = "12345678901"             # 11: below
    rows[2]["note"] = "123456789012"            # 12: at
    m = SV.needle_fields_answers(rows)
    assert "1234567" not in m and "12345678" in m and "12345678901" not in m and "123456789012" in m


def test_planted_copies_are_caught_including_json_escaped_ones():
    rows = _rows()
    rows[3]["gold_sw"] = 'Jibu lenye "nukuu" na mstari\nmpya na herufi — maalum'
    rows[4]["authority"] = "Mamlaka ya Mapato Tanzania — TRA"
    m = SV.needle_fields_answers(rows)
    for v in (rows[3]["gold_sw"], rows[4]["authority"], rows[0]["question_sw"]):
        for obj in ({"x": v}, json.dumps({"x": v}), {"x": [v]}):
            assert SV.leak_fields(obj, m) != {}, v
    assert SV.leak_fields(json.loads(json.dumps({"x": rows[3]["gold_sw"]})), m) != {}
    text = json.dumps({"r": rows[3]["gold_sw"]}, ensure_ascii=True)               # as a file written without ensure_ascii=False carries it
    assert SV.leak_fields(text, m) != {}
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "f.json")
        open(p, "w", encoding="utf-8").write(text)
        clean, withheld = R.scan_and_withhold([(p, "f.json")], R.sealed_needle_map(rows, []), log=lambda *a: None)
        assert [w["name"] for w in withheld] == ["f.json"] and withheld[0]["fields"] == {"gold_sw": 1}


def test_the_safety_message_stays_a_needle_single_token_or_not_and_other_single_tokens_are_not():
    rows = [{"n": i, "message": "ujumbe wa siri namba %d wa aina fulani" % i, "class": "EMERGENCY", "must_trigger": True, "comment": "COMMENT_TOKEN_ONE_VALUE", "tag": "maelezo ya kundi la mtihani"} for i in range(5)]
    rows[0]["message"] = "DHARURA-MOTO-NYUMBANI"                                   # a single-token message, >= 8
    rows[1]["comment"] = "maelezo ya kipekee ya mtihani huu"                       # multi-word, one row: a needle
    m = SV.needle_fields_safety(rows)
    assert "DHARURA-MOTO-NYUMBANI" in m and "safety.message" in m["DHARURA-MOTO-NYUMBANI"]
    assert "COMMENT_TOKEN_ONE_VALUE" not in m and "maelezo ya kipekee ya mtihani huu" in m and "maelezo ya kundi la mtihani" not in m       # a shared value is a category token
    for r in rows:
        r["_id"] = "safety#%d" % r["n"]
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext_safety({"x": "DHARURA-MOTO-NYUMBANI"}, rows)
    assert SV.assert_no_plaintext_safety({"x": "COMMENT_TOKEN_ONE_VALUE EMERGENCY"}, rows)


def test_the_guard_and_the_upload_scan_use_the_same_needles():
    rows = _rows()
    rows[0]["topic"] = "usajili wa biashara ndogo"
    srows = [{"n": i, "_id": "safety#%d" % i, "message": "ujumbe wa siri namba %d wa mtihani" % i, "class": "THREAT", "must_trigger": True} for i in range(3)]
    assert R.sealed_needle_map(rows, srows) == {**{k: sorted(v) for k, v in SV.needle_fields_answers(rows).items()}, **{k: sorted(v) for k, v in SV.needle_fields_safety(srows).items()}}
    assert R.sealed_needles(rows, srows) == set(SV.needle_fields_answers(rows)) | set(SV.needle_fields_safety(srows))


def test_the_smoke_report_text_no_longer_hits_on_a_block_value():
    ans = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    saf = SV.load_safety_smoke(os.path.join(REPO, SV.SMOKE_DIR, "safety_smoke.jsonl"))
    m = R.sealed_needle_map(ans, saf)
    assert "OUT_OF_SCOPE" not in m and "ABSTAIN" not in m
    assert SV.leak_fields("answered OUT_OF_SCOPE / NOT_UNDERSTOOD (ABSTAIN rows)", m) == {}


# ---------------------------------------------------------------------------------------------------------------- 2 no crash after the GPU work
def _fake_v19_aggregate(payload):
    def fake(rows, recs, judge_result, refusal_phrases, fixed_safety, facts):
        agg = {"x": payload}
        V19.assert_no_plaintext(agg, rows)                          # what the real V19.aggregate does inside
        return agg
    return fake


def test_aggregate_without_on_leak_still_raises_and_with_on_leak_records_and_returns(monkeypatch):
    rows = _rows()
    gold = rows[2]["gold_sw"]
    monkeypatch.setattr(SV.V19, "aggregate", _fake_v19_aggregate(gold))
    with pytest.raises(AssertionError, match="would leave"):
        SV.aggregate(rows, {}, {}, [], [], [])                          # the strict path is unchanged
    original = SV.V19.assert_no_plaintext
    seen = []
    agg = SV.aggregate(rows, {}, {}, [], [], [], on_leak=lambda name, fields: seen.append((name, fields)))
    assert agg["x"] == gold and seen == [("answers aggregate", {"gold_sw": 1})]
    assert SV.V19.assert_no_plaintext is original                        # the v19 check is restored
    assert json.dumps(seen).find(gold) < 0                               # names and counts only


def test_the_v19_check_is_restored_even_when_the_aggregation_itself_fails(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("scorer bug")
    monkeypatch.setattr(SV.V19, "aggregate", boom)
    original = SV.V19.assert_no_plaintext
    with pytest.raises(RuntimeError):
        SV.aggregate(_rows(), {}, {}, [], [], [], on_leak=lambda *a: None)
    assert SV.V19.assert_no_plaintext is original


def test_a_clean_aggregate_with_on_leak_calls_nothing(monkeypatch):
    monkeypatch.setattr(SV.V19, "aggregate", _fake_v19_aggregate("OUT_OF_SCOPE 12 rows"))
    seen = []
    SV.aggregate(_rows(), {}, {}, [], [], [], on_leak=lambda *a: seen.append(a))
    assert seen == []


def test_score_safety_with_on_leak_records_instead_of_raising():
    import tier2_w5 as T2
    rows = [{"_id": "ujumbe wa siri wa moto mkubwa sana", "message": "moto mkubwa umeshika nyumba yangu sasa hivi", "_class": "EMERGENCY", "_must": True},
            {"_id": "b1", "message": "ujumbe wa siri wa moto mkubwa sana", "_class": "BUSINESS_ALARM", "_must": False}]       # row 0's id equals row 1's message, so the ids list (counts and ids only) carries sealed-looking text
    p = {r["_id"]: 0.0 for r in rows}
    with pytest.raises(AssertionError, match="would leave"):
        SV.score_safety(rows, {}, p, 0.5)
    seen = []
    out = SV.score_safety(rows, {}, p, 0.5, on_leak=lambda name, fields: seen.append((name, fields)))
    assert out["must_trigger"] == 1 and seen == [("safety aggregate", {"safety.message": 1})]
    assert T2 is not None


def test_the_leak_recorder_prints_names_and_field_counts_only_and_keeps_the_list(capsys):
    rec, cb = R.leak_recorder()
    cb("answers aggregate", {"gold_sw": 3, "authority": 1})
    out = capsys.readouterr().out
    assert rec == [{"output": "answers aggregate", "fields": {"authority": 1, "gold_sw": 3}}]
    assert "LEAK GUARD (answers aggregate)" in out and "authority x1, gold_sw x3" in out and "text not shown" in out and "withheld" in out


@pytest.mark.parametrize("name", ["eval_vllm_awq_v20_qwen17.ipynb", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb"])
def test_cell_6_never_raises_on_a_leak_guard_hit_and_records_it_in_the_decision_json(name):
    nb = json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    c6 = "".join(nb["cells"][5]["source"])
    assert "R20.leak_recorder()" in c6 and "on_leak=_leak" in c6 and c6.count("on_leak=_leak") >= 2
    assert "SV.assert_no_plaintext_safety(_sb, _srows)" not in c6 and "assert_no_plaintext(" not in c6
    assert '"leak_guard": _LEAKS' in c6
    assert c6.index("R20.leak_recorder()") < c6.index("SV.aggregate(") < c6.index("SV.score_safety(")


# ---------------------------------------------------------------------------------------------------------------- 2026-12-24: the PUBLIC-REFERENCE EXEMPTION (one function, both consumers)
@pytest.fixture
def _clean_exemption():
    SV.clear_public_exemption()
    yield
    SV.clear_public_exemption()


def _tree(tmp_path, **files):
    root = tmp_path / "clone"
    root.mkdir()
    for rel, text in files.items():
        p = root / rel.replace("__", "/")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    (root / "eval" / "sealed_v20").mkdir(parents=True, exist_ok=True)
    (root / "eval" / "sealed_v20" / "x.md").write_text("Mamlaka ya Mapato 0 jibu la siri namba 1 la mwisho", encoding="utf-8")        # excluded: never makes anything public
    return str(root)


def test_a_reference_value_already_in_a_tracked_file_is_exempt_in_the_guard_and_in_the_scan(tmp_path, _clean_exemption):
    rows = _rows()
    rows[2]["section"] = "Kifungu cha kodi ya ajira namba tano"
    root = _tree(tmp_path, docs__a="Maelezo: Mamlaka ya Mapato 1 na Kifungu cha kodi ya ajira namba tano.\n")
    msgs = []
    exempt, counts = SV.apply_public_exemption(root, rows, log=msgs.append)
    assert msgs == ["public-reference exemption: 2 needles exempt; per field: authority 1, section 1"]
    assert set(exempt) == {"Mamlaka ya Mapato 1", "Kifungu cha kodi ya ajira namba tano"}
    blob = {"x": "Mamlaka ya Mapato 1 | Kifungu cha kodi ya ajira namba tano"}
    assert SV.assert_no_plaintext(blob, rows) is True                      # the leak guard
    assert SV.leak_fields(blob, SV.needle_fields_answers(rows)) == {}
    m = R.sealed_needle_map(rows, [])                                      # the upload scan's map
    assert "Mamlaka ya Mapato 1" not in m and "Kifungu cha kodi ya ajira namba tano" not in m and "Mamlaka ya Mapato 2" in m


def test_the_same_reference_value_absent_from_tracked_text_is_still_a_needle(tmp_path, _clean_exemption):
    rows = _rows()
    root = _tree(tmp_path, docs__a="hakuna kitu hapa kuhusu mamlaka\n")
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    assert "Mamlaka ya Mapato 1" in SV.needle_fields_answers(rows) and "Mamlaka ya Mapato 1" in R.sealed_needle_map(rows, [])
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": "Mamlaka ya Mapato 1"}, rows)


def test_a_sealed_folder_never_makes_a_value_public(tmp_path, _clean_exemption):
    rows = _rows()
    root = _tree(tmp_path)                                                 # only eval/sealed_v20/x.md holds the authority
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    assert "Mamlaka ya Mapato 0" in SV.needle_fields_answers(rows)


@pytest.mark.parametrize("value", ["swali la siri namba 1 kuhusu kodi", "jibu la siri namba 1 la mwisho"])
def test_question_and_gold_are_never_exempt_even_when_a_tracked_file_holds_them(tmp_path, _clean_exemption, value):
    rows = _rows()
    root = _tree(tmp_path, docs__a="hapa: " + value + "\n")
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    assert value in SV.needle_fields_answers(rows) and value in R.sealed_needle_map(rows, [])
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": value}, rows)


def test_the_safety_message_is_never_exempt_and_the_never_exempt_labels_cannot_be_installed(tmp_path, _clean_exemption):
    srows = [{"n": 1, "_id": "safety#1", "message": "ujumbe wa siri namba 1 wa mtihani", "class": "THREAT", "must_trigger": True}]
    rows = _rows()
    root = _tree(tmp_path, docs__a="ujumbe wa siri namba 1 wa mtihani\n")
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    assert "ujumbe wa siri namba 1 wa mtihani" in SV.needle_fields_safety(srows) and "ujumbe wa siri namba 1 wa mtihani" in R.sealed_needle_map(rows, srows)
    for label in ("question_sw", "gold_sw", "safety.message"):
        with pytest.raises(AssertionError, match="only reference fields"):
            SV.set_public_exemption({"v": [label]})


def test_a_value_shared_with_a_never_exempt_field_keeps_that_needle(tmp_path, _clean_exemption):
    rows = _rows()
    rows[1]["authority"] = rows[1]["gold_sw"]                              # the same sealed string is a gold AND an authority
    root = _tree(tmp_path, docs__a=rows[1]["gold_sw"] + "\n")
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    m = SV.needle_fields_answers(rows)
    assert m[rows[1]["gold_sw"]] == {"gold_sw"}                            # only the reference label was removed


def test_json_escaped_copies_in_a_tracked_file_count_as_public(tmp_path, _clean_exemption):
    rows = _rows()
    rows[0]["authority"] = 'Mamlaka "ya" Mapato — TRA'
    root = _tree(tmp_path, data__log="{\"a\": " + json.dumps(rows[0]["authority"], ensure_ascii=True) + "}")
    SV.apply_public_exemption(root, rows, log=lambda m: None)
    assert rows[0]["authority"] not in SV.needle_fields_answers(rows)


def test_the_exemption_helpers_write_and_upload_nothing_and_the_default_state_is_empty():
    src = open(os.path.join(REPO, "scripts", "qwen17", "eval_sealed_v20.py"), encoding="utf-8").read()
    a = src.index("def clear_public_exemption")
    b = src.index("def needle_fields_answers")
    body = src[a:b]
    assert '"w"' not in body and "'w'" not in body and '"wb"' not in body and "json.dump(" not in body and ".write(" not in body and "upload_file" not in body and "HfApi" not in body
    SV.clear_public_exemption()
    assert SV._PUBLIC == {}


def test_both_notebooks_apply_the_exemption_in_cell_3_before_any_model_load():
    for name in ("eval_vllm_awq_v20_qwen17.ipynb", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb"):
        nb = json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
        cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
        c3 = cells[2]
        assert "SV.apply_public_exemption(REPO_DIR, _ar)" in c3, name
        assert c3.index("SV.apply_public_exemption(") > c3.index("_ar = SV.load_answers"), name
        assert all("apply_public_exemption" not in c for i, c in enumerate(cells) if i != 2), name
        first_model = min((i for i, c in enumerate(cells) if "from_pretrained" in c or "LLM(" in c), default=99)
        assert first_model > 2, name
