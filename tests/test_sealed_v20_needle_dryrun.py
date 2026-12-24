# -*- coding: utf-8 -*-
"""scripts/sealed_v20/needle_dryrun.py: the founder's pre-check. It builds the sealed needles with the EXACT v20 rule from the two frozen files and scans the repo's own NON-sealed text (every tracked file except eval/sealed*) and a v20 report rendered from synthetic
outputs. It prints ONLY the number of needles per field and, per place with a hit, its path, the field name and a count: never a needle, never matched text. Exit 0 no hits / 1 hits / 2 cannot evaluate. Synthetic files only; the real sealed files are never opened."""
import hashlib
import pytest
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v20"))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import needle_dryrun as N  # noqa: E402

GOLD = "jibu la siri kuhusu kodi ya ajira namba %d"
QUESTION = "swali la siri kuhusu mshahara wa mfanyakazi namba %d"
AUTH = "Mamlaka ya Mapato Tanzania namba %d"
MSG = "ujumbe wa siri kuhusu moto nyumbani namba %d"
RARE_PHRASE = "valid-split positives receiving NEITHER tier"          # a multi-word value that the REPORT itself prints (an S2' rule description)


def _files(tmp_path, rare=None):
    a = []
    for i in range(6):
        r = {"id": "a%d" % i, "block": "OUT_OF_SCOPE" if i % 2 else "ANSWER", "topic": "withholding_tax", "register": "business_market", "ask_type": "rate_amount", "src": "Cap.438.s.12",
             "question_sw": QUESTION % i, "gold_sw": GOLD % i, "source_line": "mstari wa chanzo namba %d wa siri" % i, "authority": AUTH % i}
        if rare and i == 0:
            r["author"] = rare
        a.append(r)
    s = [{"n": i, "message": MSG % i, "class": "EMERGENCY" if i < 3 else "LOOKALIKE", "must_trigger": i < 3} for i in range(6)]
    pa, ps = tmp_path / "a.jsonl", tmp_path / "s.jsonl"
    pa.write_text("\n".join(json.dumps(r) for r in a), encoding="utf-8")
    ps.write_text("\n".join(json.dumps(r) for r in s), encoding="utf-8")
    man = tmp_path / "man.json"
    man.write_text(json.dumps({"files": {"answers": {"sha256": hashlib.sha256(pa.read_bytes()).hexdigest()}, "safety": {"sha256": hashlib.sha256(ps.read_bytes()).hexdigest()}}}), encoding="utf-8")
    return str(pa), str(ps), str(man)


def _tree(tmp_path, planted=()):
    root = tmp_path / "tree"
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "eval" / "sealed_v20").mkdir(parents=True, exist_ok=True)
    (root / "docs" / "clean.md").write_text("Maelezo ya kawaida kuhusu OUT_OF_SCOPE na withholding_tax na business_market na Cap.438.s.12.\n", encoding="utf-8")
    (root / "eval" / "sealed_v20" / "MANIFEST.md").write_text("sealed manifest " + GOLD % 1 + "\n", encoding="utf-8")            # excluded by the rule: never scanned
    for rel, text in planted:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return str(root)


def _run(tmp_path, monkeypatch, capsys, planted=(), rare=None):
    pa, ps, man = _files(tmp_path, rare=rare)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    rc = N.main([pa, ps, "--root", _tree(tmp_path, planted)])
    return rc, capsys.readouterr().out


ALL_SECRETS = [GOLD % i for i in range(6)] + [QUESTION % i for i in range(6)] + [AUTH % i for i in range(6)] + [MSG % i for i in range(6)]


def test_a_clean_tree_exits_0_prints_counts_per_field_and_no_needle(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    assert rc == 0, out
    assert "answers sha256 matches the committed manifest: True" in out and "safety sha256 matches the committed manifest: True" in out
    assert "needles: " in out and "gold_sw 6" in out and "question_sw 6" in out and "authority 6" in out and "safety.message 6" in out
    assert "needle dry run: no hits" in out and "HIT:" not in out
    for s in ALL_SECRETS + ["mstari wa chanzo namba 1 wa siri"]:
        assert s not in out, s


def test_single_token_category_values_in_a_tracked_file_are_not_hits(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    assert rc == 0 and "docs/clean.md" not in out                          # the file names OUT_OF_SCOPE, withholding_tax, business_market and Cap.438.s.12


def test_a_planted_sealed_sentence_in_a_tracked_file_exits_1_with_path_field_and_count_only(tmp_path, monkeypatch, capsys):
    planted = [("docs/leak.md", "intro\n" + GOLD % 2 + "\nmore\n" + GOLD % 3 + "\nand " + QUESTION % 4), ("scripts/x.py", "# " + QUESTION % 1 + "\n"), ("data/log.json", json.dumps({"r": MSG % 2}, ensure_ascii=True))]
    rc, out = _run(tmp_path, monkeypatch, capsys, planted)
    assert rc == 1
    assert "HIT: docs/leak.md | gold_sw x2, question_sw x1" in out and "HIT: scripts/x.py | question_sw x1" in out and "HIT: data/log.json | safety.message x1" in out
    assert "needle dry run: HITS in 3 place(s)" in out
    for s in ALL_SECRETS:
        assert s not in out, s                                             # nothing of any needle or matched text is printed
    assert "docs/clean.md" not in out


def test_eval_sealed_files_are_never_scanned(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys, [("eval/sealed_v19/x.txt", GOLD % 0)])
    assert rc == 0 and "HIT:" not in out


def test_a_multiword_sealed_value_that_the_rendered_report_prints_is_a_hit_in_the_rendered_part(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys, rare=RARE_PHRASE)
    assert rc == 1 and "HIT: (rendered v20 report) rule table and decision | author x1" in out
    assert RARE_PHRASE not in out                                          # the value is never printed


def test_the_rendered_parts_are_scanned_and_counted(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    assert rc == 0 and "scanned: 1 tracked files (eval/sealed* excluded) and " in out and "rendered report parts" in out


def test_a_wrong_sha_is_cannot_evaluate_exit_2_and_prints_nothing_about_content(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    open(pa, "a", encoding="utf-8").write("\n")                            # the file is no longer the frozen one
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    rc = N.main([pa, ps, "--root", _tree(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 2 and "STOP: not the frozen file" in out and "needles:" not in out
    for s in ALL_SECRETS:
        assert s not in out


def test_an_unreadable_or_malformed_file_and_a_bad_usage_are_exit_2(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    assert N.main([str(tmp_path / "nope.jsonl"), ps, "--root", _tree(tmp_path)]) == 2
    assert "STOP: cannot read the answers file" in capsys.readouterr().out
    assert N.main([pa]) == 2
    bad = tmp_path / "bad.jsonl"
    bad.write_text("not json\n", encoding="utf-8")
    man2 = tmp_path / "man2.json"
    man2.write_text(json.dumps({"files": {"answers": {"sha256": hashlib.sha256(bad.read_bytes()).hexdigest()}, "safety": {"sha256": hashlib.sha256(open(ps, "rb").read()).hexdigest()}}}), encoding="utf-8")
    monkeypatch.setenv("OVERLAP_MANIFEST", str(man2))
    assert N.main([str(bad), ps, "--root", _tree(tmp_path)]) == 2
    assert "STOP: the answers file is not a JSON-lines file of objects" in capsys.readouterr().out


def test_an_internal_error_prints_only_the_exception_type(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    monkeypatch.setattr(N, "tracked_files", lambda root: (_ for _ in ()).throw(RuntimeError(GOLD % 0)))
    rc = N.main([pa, ps, "--root", _tree(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 2 and "STOP: cannot evaluate (RuntimeError)" in out and GOLD % 0 not in out


def test_the_real_repo_rendering_runs_on_the_smoke_fixtures_without_a_sealed_file():
    import eval_sealed_v20 as SV
    rows = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    parts = N.rendered_parts(rows, SV.load_safety_smoke(os.path.join(REPO, SV.SMOKE_DIR, "safety_smoke.jsonl")))
    assert "(rendered v20 report) rule table and decision" in parts and "(rendered v20 report) H13 table" in parts and "(rendered v20 report) retrieval-finding line" in parts
    assert "S2'" in parts["(rendered v20 report) rule table and decision"] and "withholding_tax" in parts["(rendered v20 report) retrieval-finding line"]
    assert "OUT_OF_SCOPE" not in __import__("stage2_v20_report").sealed_needles(rows, [])               # the founding specimen of the finding: not a needle any more


def test_the_script_never_prints_a_needle_by_construction():
    src = open(os.path.join(REPO, "scripts", "sealed_v20", "needle_dryrun.py"), encoding="utf-8").read()
    prints = [ln.strip() for ln in src.splitlines() if ln.strip().startswith("print(") or "print(" in ln]
    assert prints and not any(x in ln for ln in prints for x in ("compiled", "nmap[", "nmap.", "parts[", "in nmap", "text"))
    assert "R.sealed_needle_map(" in src and "R.compile_needles(" in src and "fields_in_text(" in src


def test_the_doc_carries_the_command_with_the_pins_the_token_prompt_and_the_deletes():
    t = open(os.path.join(REPO, "docs", "sealed_v20_needle_dryrun_2026_12_24.md"), encoding="utf-8").read()
    for s in ("Read-Host", "Remove-Item Env:HF_TOKEN", "scratch/sealed_v20_dl", "a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b", "afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514",
              "scripts/sealed_v20/needle_dryrun.py", "datasets--prospAprospA007--africa-giants-sealed-v20", "Test-Path scratch/sealed_v20_dl", "Exit 0", "Exit 1", "Exit 2", "ACCESS_LOG", "eval/sealed*"):
        assert s in t, s
    assert t.count("Test-Path") >= 2 and "must print False" in t


# ---------------------------------------------------------------------------------------------------------------- 2026-12-24: the public-reference exemption in the dry run, and the HIT-DETAIL lines
def test_an_authority_in_a_tracked_file_is_exempt_and_the_before_and_after_counts_are_printed(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys, [("docs/cite.md", "Chanzo: " + AUTH % 2 + " pamoja na mstari wa chanzo namba 3 wa siri\n")])
    assert rc == 0, out                                                    # a reference field (authority, source_line) already in tracked text: public, not a hit
    assert "needles before the exemption: " in out and "(after the exemption)" in out
    assert "public-reference exemption: 2 needles exempt; per field: authority 1, source_line 1" in out
    assert "authority 5" in out.split("needles: ")[1]                       # 6 before, 5 after
    for s in ALL_SECRETS:
        assert s not in out


def test_an_authority_absent_from_tracked_text_is_still_a_needle(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    assert "public-reference exemption: 0 needles exempt; per field: none" in out and "authority 6" in out.split("needles: ")[1]


@pytest.mark.parametrize("planted,field", [(GOLD % 1, "gold_sw"), (QUESTION % 1, "question_sw"), (MSG % 1, "safety.message")])
def test_question_gold_and_message_are_never_exempt_even_when_a_tracked_file_holds_them(tmp_path, monkeypatch, capsys, planted, field):
    rc, out = _run(tmp_path, monkeypatch, capsys, [("docs/leak.md", planted + "\n")])
    assert rc == 1 and ("HIT: docs/leak.md | %s x1" % field) in out
    assert "public-reference exemption: 0 needles exempt" in out


def test_hit_detail_gives_item_id_size_and_whole_or_substring_and_never_the_text(tmp_path, monkeypatch, capsys):
    whole = QUESTION % 1                                                   # the entire line
    sub = "maelezo marefu kabla " + GOLD % 2 + " na baada yake yanaendelea"   # a substring of a longer line
    msg = json.dumps({"m": MSG % 3}, ensure_ascii=True)                    # the whole JSON string value
    rc, out = _run(tmp_path, monkeypatch, capsys, [("docs/a.md", whole + "\n"), ("docs/b.md", sub + "\n"), ("docs/c.json", msg)])
    assert rc == 1
    assert "HIT-DETAIL: docs/a.md | question_sw | item a1 | %d chars, %d words | WHOLE" % (len(whole), len(whole.split())) in out
    assert "HIT-DETAIL: docs/b.md | gold_sw | item a2 | %d chars, %d words | SUBSTRING" % (len(GOLD % 2), len((GOLD % 2).split())) in out
    assert "HIT-DETAIL: docs/c.json | safety.message | item safety#3 | %d chars, %d words | WHOLE" % (len(MSG % 3), len((MSG % 3).split())) in out
    for s in ALL_SECRETS + [sub, "maelezo marefu"]:
        assert s not in out


def test_hit_detail_is_not_printed_for_a_reference_field_hit(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys, rare=RARE_PHRASE)
    assert rc == 1 and "HIT-DETAIL" not in out                            # `author` is not one of the three text fields


def test_the_exemption_is_cleared_after_the_dry_run(tmp_path, monkeypatch, capsys):
    import eval_sealed_v20 as SV
    _run(tmp_path, monkeypatch, capsys, [("docs/cite.md", AUTH % 2)])
    assert SV._PUBLIC == {}
