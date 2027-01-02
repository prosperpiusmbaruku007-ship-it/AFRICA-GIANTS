# -*- coding: utf-8 -*-
"""The path from the read rows to the v22 training cell: the dataset builder's gates, the signed list of set-aside checks, the sealed comparison (invented items only), the gate list, the sample, the driver and the pages."""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v22_dataset as D  # noqa: E402
import make_v22_run_cells as M  # noqa: E402
import training_gate as TG  # noqa: E402
import v22_check_reads as CR  # noqa: E402
import v22_extra as X  # noqa: E402
import v22_dev_freeze as DF  # noqa: E402
import v22_gates as GT  # noqa: E402
import v22_sample as SA  # noqa: E402
import v22_sealed_overlap as SO  # noqa: E402
import v22_train_run as T  # noqa: E402


@pytest.fixture(scope="module")
def rows():
    return [D.final_row(r) for r in X.planned_rows()]


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def row(i="a", q="swali moja", facts=("F1",), covers=True, answer="Jibu.", **w):
    u = "FACTS:\n" + "\n".join(facts) + "\n" + q
    return dict({"id": i, "split": "train", "kind": "answer", "question": q, "facts": list(facts), "fact_sha256": [sha(f) for f in facts], "covers": covers, "answer": answer if covers else "",
                 "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": u}, {"role": "assistant", "content": json.dumps({"covers": covers, "answer": answer if covers else ""})}]}, **w)


# ---- the builder
def test_the_planned_rows_pass_the_gates_on_all_rows(rows):
    with open(D.V21, encoding="utf-8") as f:
        v21 = [json.loads(ln) for ln in f]
    for line, bad in (D.gate_rows(rows, v21, set()), D.gate_messages(rows), D.gate_index(rows, D.frozen_index()), D.gate_abstain_share(rows), D.gate_contradictions(rows)):
        assert not bad, (line, bad[:3])
    assert all(r.get("rule_id") and r.get("rule_ids") for r in rows) and len(rows) > D.MIN_ROWS


def test_a_final_row_keeps_prompt_reply_and_facts(rows):
    raw = {r["id"]: r for r in X.planned_rows()}
    for r in rows:
        assert all(r.get(k) == raw[r["id"]].get(k) for k in ("messages", "facts", "answer", "covers", "question"))


@pytest.mark.parametrize("gate, good, bad, why", [
    ("index", {}, {"facts": ["F9"], "fact_sha256": [sha("F9")]}, "not in the frozen"),
    ("index", {}, {"fact_sha256": ["0"]}, "hashes"),
    ("index", {"v21_answering_key": "k1"}, {"v21_answering_key": "k2"}, "not shown"),
    ("messages", {}, {"answer": "Jingine."}, "not its label"),
    ("messages", {}, {"question": "swali lingine"}, "not in the prompt"),
])
def test_each_row_gate_refuses_its_defect(gate, good, bad, why):
    f = (lambda r: D.gate_index([r], {"k1": "F1", "k2": "F2"})[1]) if gate == "index" else (lambda r: D.gate_messages([r])[1])
    assert f(row(**good)) == [] and why in f(row(**good) | bad)[0]


def test_a_changed_v21_row_a_held_out_row_and_a_repeated_id_are_refused(monkeypatch):
    monkeypatch.setattr(D, "MIN_ROWS", 1)
    a = row("v21_a")
    assert D.gate_rows([a], [a], set())[1] == []
    assert "differs" in D.gate_rows([dict(a, answer="x")], [a], set())[1][0]
    assert "held out" in D.gate_rows([a], [a], {"v21_a"})[1][0]
    assert "twice" in D.gate_rows([a, a], [a], set())[1][0]


def test_two_labels_for_one_question_are_refused():
    yes, no = row("a"), row("b", covers=False)
    assert D.gate_contradictions([yes])[1] == [] and any("two labels" in x for x in D.gate_contradictions([yes, no])[1])
    assert "refuses a fact" in D.gate_contradictions([yes, row("c", facts=("F1", "F2"), covers=False)])[1][0]
    assert D.gate_contradictions([yes, row("c", facts=("F2",), covers=False)])[1] == []


def test_the_abstain_ceiling():
    r = [row(str(i), "swali %d" % i, covers=i >= 20) for i in range(100)]
    assert D.gate_abstain_share(r)[1] == [] and D.gate_abstain_share(r[:99])[1]


def test_the_builder_refuses_while_something_is_owed():
    if not X.freeze_blockers() + CR.problems():
        pytest.skip("nothing is owed any more: the build itself is the test")
    p = os.path.join(D.OUTDIR, "train.jsonl")
    before = GT._sha(GT.DATASET + "/train.jsonl") if os.path.exists(p) else None
    r = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "qwen17", "build_v22_dataset.py")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 1 and "REFUSED" in r.stdout and (GT._sha(GT.DATASET + "/train.jsonl") if os.path.exists(p) else None) == before, "a refused build writes nothing"


# ---- checks set aside by a signed reading
def test_only_a_word_check_may_be_set_aside():
    r = row("v22_x", v22_card="v22_x")
    assert CR.found([r], lambda r: []) == {}
    assert list(CR.found([r], lambda r: ["A17_reply_claims_grounded_in_shown_facts"])) == ["v22_x"]
    for n in ("A1_answer_numbers_in_facts", "A3_banned_patterns", "A13_mainland_fact_never_served_to_zanzibar"):
        with pytest.raises(ValueError, match="no reading"):
            CR.found([r], lambda r, n=n: [n])


def test_an_unsigned_list_sets_nothing_aside_and_a_changed_row_leaves_it(monkeypatch):
    monkeypatch.setattr(CR, "signature", lambda path=None: "advisor, x")
    assert CR.waived() == set() and CR.problems()
    monkeypatch.setattr(CR, "signature", lambda path=None: "founder, x")
    got = CR.waived()
    assert len(got) > 100 and not CR.problems()
    plan, card = X.planned_rows(), CR._list()[0]
    for r in plan:
        if r["id"] == card["rows"][0]:
            r["messages"] = copy.deepcopy(r["messages"])
            r["messages"][1]["content"] += " tena"
    monkeypatch.setattr(X, "planned_rows", lambda: plan)
    assert CR.waived() == {x for x in got if x[0] not in card["rows"]}


def test_a_waived_check_is_waived_for_that_row_only():
    class AD:
        W6_CHECKS = [("A", lambda r, B: ["bad"]), ("B", lambda r, B: ["bad"])]
    ch = dict(D.waived_checks(AD, {("x", "A")}))
    assert ch["A"]({"id": "x"}) == [] and ch["A"]({"id": "y"}) == ["bad"] and ch["B"]({"id": "x"}) == ["bad"]


# ---- the sealed comparison, on invented items
SEALED = {"s1": "je mwajiri mwenye wafanyakazi tisa analipa ada ya mafunzo kila mwezi", "s2": "kitu kingine kabisa"}


def test_a_close_question_is_found_and_no_sealed_word_is_in_the_result():
    near = row("n", "Je, mwajiri mwenye wafanyakazi tisa analipa ada ya mafunzo kila mwezi?")
    doc = SO.compare([near, row("f", "bei ya samaki sokoni")], SEALED)
    assert [(h["row"], h["sealed_id"]) for h in doc["hits"]] == [("n", "s1")] and doc["questions_checked"] == 2
    assert not [w for w in SEALED.values() if w in json.dumps(doc)] and "mafunzo" not in json.dumps(doc)


def test_the_cell_refuses_off_kaggle_and_on_other_questions(monkeypatch):
    monkeypatch.delenv("KAGGLE_KERNEL_RUN_TYPE", raising=False)
    with pytest.raises(SystemExit, match="Kaggle only"):
        SO.main(REPO, "p")
    monkeypatch.setenv("KAGGLE_KERNEL_RUN_TYPE", "Batch")
    with pytest.raises(SystemExit, match="not the listed ones"):
        SO.main(REPO, "p", rows=[row()])


class Api:
    def __init__(self, private=True):
        self.private = private

    def repo_info(self, **k):
        return type("I", (), {"private": self.private})()


def test_the_cell_runs_whole_on_invented_items_and_hides_text(monkeypatch, capsys):
    import eval_sealed_v21 as SV
    monkeypatch.setenv("KAGGLE_KERNEL_RUN_TYPE", "Batch")
    monkeypatch.setattr(SO, "PRIVATE_DIR", "/nonexistent/v22")
    monkeypatch.setattr(SV, "load_answers", lambda p, s: [{"id": "s1", "question_sw": SEALED["s1"]}])
    monkeypatch.setattr(SV, "load_safety", lambda p, s: [{"_id": "s2", "message": SEALED["s2"]}])
    rs = [row("n", SEALED["s1"] + " tena"), row("f", "bei ya samaki")]
    monkeypatch.setattr(SO, "_json", lambda p, real=SO._json: SO.questions_doc(rs) if p.endswith("sealed_questions.json") else real(p))
    doc = SO.main(REPO, "p", api=Api(), download=lambda *a, **k: "x", secrets=lambda n: "t", rows=rs)
    out = capsys.readouterr().out
    assert len(doc["hits"]) == 1 and "too close 1" in out and "mafunzo" not in out and "kabisa" not in out
    with pytest.raises(SystemExit, match="not private"):
        SO.main(REPO, "p", api=Api(False), download=None, secrets=lambda n: "t", rows=rs)
    with pytest.raises(SystemExit, match="attach the secret"):
        SO.main(REPO, "p", api=Api(), download=None, secrets=lambda n: "", rows=rs)
    leaky = [row(SEALED["s2"], SEALED["s1"] + " tena")]
    monkeypatch.setattr(SO, "_json", lambda p, real=SO._json: SO.questions_doc(leaky) if p.endswith("sealed_questions.json") else real(p))
    with pytest.raises(SystemExit, match="NOT PRINTED"):
        SO.main(REPO, "p", api=Api(), download=lambda *a, **k: "x", secrets=lambda n: "t", rows=leaky)
    assert "kabisa" not in capsys.readouterr().out


def test_the_committed_question_list_covers_every_planned_question(rows):
    d = SO._json(SO.QUESTIONS)
    assert set(SO.by_hash(rows)) <= set(d["hashes"]) and d["sha256"] == SO.sha_of(d["hashes"]) and d["n"] == len(d["hashes"]), "run v22_sealed_overlap.py --questions; the cell must then run again"


# ---- the gates
SIGNED_SHEET = "Reader\n\nSIGNED: founder, x\n\n### 1. `v22_a`\n\nq\n\nVERDICT: ok (advisor, x)\n"


@pytest.fixture()
def world(tmp_path, monkeypatch):
    """a repository in which every gate passes, with invented content."""
    r = str(tmp_path)

    def put(path, obj):
        p = os.path.join(r, *path.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(obj if isinstance(obj, str) else json.dumps(obj))
    tr = [row(str(i), "swali la %d" % i) for i in range(3)]
    put(GT.DATASET + "/train.jsonl", "".join(json.dumps(x) + "\n" for x in tr))
    put(GT.DATASET + "/valid.jsonl", "{}\n")
    ds = GT.dataset_sha(r)
    put(GT.SMOKE, {"pass": True, "checks": {str(i): True for i in range(10)}})
    put(GT.EVAL_CHECK, {"pass": True, "checks": {str(i): True for i in range(9)}})
    put(GT.DATASET + "/build_report.json", {"dataset_sha256": ds, "status": "BUILT: x", "gates": [{"gate": str(i), "result": "PASS"} for i in range(17)]})
    q = SO.questions_doc(tr)
    put("docs/v22_new_rows/sealed_questions.json", q)
    put(GT.SEALED, {"status": "ok", "questions_sha256": q["sha256"], "questions_checked": q["n"], "sealed_items": 400, "hits": []})
    block = json.dumps({"item_id": "d1", "question": "swali"}) + "\n"
    both, counts = DF.combine({"w1.jsonl": block.encode()})
    put("eval/dev_v22/w1.jsonl", block)
    put("eval/dev_v22/" + DF.COMBINED, both.decode())
    put(GT.DEV_FROZEN, {"by_file": counts, "files": {"eval/dev_v22/w1.jsonl": sha(block), "eval/dev_v22/" + DF.COMBINED: sha(both.decode())}})
    put(GT.DEV_OVERLAP, {"dataset_sha256": ds, "dev_frozen_sha256": GT._sha(GT.DEV_FROZEN, r), "hits": 0, "questions_checked": 10001})
    put("docs/pre.md", "text")
    put("docs/review/v22_reads/extra_index.json", {"rows": [{"id": "v22_a", "batch": 26, "digest": "x", "rows": ["v22_a"]}]})
    put("docs/review/v22_reads/batch_26.md", SIGNED_SHEET)
    put(GT.PREREG, {"signed_by": "founder", "date": "x", "file": "docs/pre.md", "sha256": sha("text"), "dataset_sha256": ds})
    monkeypatch.setattr(GT, "GATES", [(n, (lambda repo=None: "") if f in (GT.index, GT.r50) else f, w) for n, f, w in GT.GATES])
    return r, put


def test_all_gates_pass_when_everything_is_there(world):
    assert [s for _n, s, _w, _x in GT.status(world[0])] == ["PASS"] * 7
    GT.require_all(world[0])


@pytest.mark.parametrize("path, change, gate", [
    (GT.SMOKE, lambda d: d["checks"].update({"3": False}), 0),
    (GT.SMOKE, lambda d: d["checks"].pop("3"), 0),
    (GT.EVAL_CHECK, lambda d: d["checks"].update({"3": False}), 0),
    (GT.EVAL_CHECK, lambda d: d["checks"].pop("3"), 0),
    (GT.EVAL_CHECK, lambda d: d.update({"pass": False}), 0),
    (GT.DATASET + "/build_report.json", lambda d: d["gates"][0].update(result="NOT EVALUATED"), 2),
    (GT.DATASET + "/build_report.json", lambda d: d.update(status="DRY RUN"), 2),
    (GT.DATASET + "/build_report.json", lambda d: d.update(dataset_sha256="0"), 2),
    (GT.SEALED, lambda d: d["hits"].append({"row": "1", "question_sha": next(iter(SO.by_hash([row("1", "swali la 1")])))}), 3),
    (GT.SEALED, lambda d: d.update(sealed_items=310), 3),
    (GT.SEALED, lambda d: d.update(questions_sha256="0"), 3),
    ("docs/v22_new_rows/sealed_questions.json", lambda d: d["hashes"].pop(), 3),
    (GT.DEV_FROZEN, lambda d: d["files"].update({"eval/dev_v22/w1.jsonl": "0"}), 4),
    (GT.DEV_OVERLAP, lambda d: d.update(hits=1), 4),
    (GT.PREREG, lambda d: d.update(signed_by="advisor"), 6),
    (GT.PREREG, lambda d: d.update(sha256="0"), 6),
    (GT.PREREG, lambda d: d.update(dataset_sha256="0"), 6),
])
def test_each_gate_closes_on_its_defect(world, path, change, gate):
    r, put = world
    d = GT._json(path, r)
    change(d)
    put(path, d)
    got = GT.status(r)
    assert got[gate][1] == "OPEN" and sum(s != "PASS" for _n, s, _w, _x in got) == 1, got
    with pytest.raises(SystemExit, match="REFUSED"):
        GT.require_all(r)


def test_a_card_added_after_the_build_opens_the_dataset_gate(world):
    r, put = world
    put("docs/review/v22_reads/batch_26.md", SIGNED_SHEET.replace("founder, x", ""))
    got = GT.status(r)
    assert got[2][1] == "OPEN" and "[26]" in got[2][2] and sum(x[1] != "PASS" for x in got) == 1


def test_a_missing_or_broken_file_is_never_a_pass(world):
    r, put = world
    os.remove(os.path.join(r, *GT.PREREG.split("/")))
    put(GT.SMOKE, "{")
    got = [s for _n, s, _w, _x in GT.status(r)]
    assert got[0] == "NOT READ" and got[6] == "OPEN"


def test_a_question_too_close_to_the_sealed_set_passes_once_it_left_the_built_file(world):
    r, put = world
    d = GT._json(GT.SEALED, r)
    d["hits"].append({"row": "gone", "question_sha": "0123456789abcdef"})
    put(GT.SEALED, d)
    assert GT.sealed(r) == ""


def test_the_seven_questions_near_the_sealed_set_left_at_every_fact_count(rows):
    """founder, 2027-01-02: 7 questions, 10 rows, and the other half of a pair goes too."""
    import v22_extra as X
    gone = json.load(open(X.SEALED_OUT, encoding="utf-8"))["questions"]
    before = X.planned_rows(before_sealed=True)
    assert len(gone) == 7 and set(gone) <= set(SO.by_hash(before)) and not set(gone) & set(SO.by_hash(rows))
    assert len(before) - len(X.without_sealed(before, gone)) == 10 and not set(gone.values()) & {r["id"] for r in rows}
    h = next(iter(SO.by_hash([row("x", "swali la nje")])))
    left = X.without_sealed([row("x", "swali la nje", pair_id="p"), row("y", "nusu ya pili", pair_id="p"), row("z", "jingine", pair_id="q")], {h: "x"})
    assert [r["id"] for r in left] == ["z"]


def test_no_training_question_is_too_close_to_the_frozen_dev_set(rows):
    """founder, 2027-01-02: 21 questions, 24 rows, compared with the frozen file itself and not with the list."""
    import v21_overlap_guard as G
    import v22_extra as X
    gone = json.load(open(X.DEV_OUT, encoding="utf-8"))["questions"]
    with open(os.path.join(REPO, "eval", "dev_v22", "dev_v22_items.json"), encoding="utf-8") as f:
        dev = {x["item_id"]: x["question"] for x in json.load(f)["items"]}
    assert len(dev) == 940 and G.hits(list({r["question"] for r in rows}), dev) == []
    before = X.without_sealed(X.planned_rows(before_sealed=True), json.load(open(X.SEALED_OUT, encoding="utf-8"))["questions"])
    assert len(gone) == 21 and len(before) - len(rows) == 24 and {h["question_sha"] for h in G.hits(list({r["question"] for r in before}), dev)} == set(gone)


def test_a_question_added_after_the_sealed_check_closes_the_gate(world):
    r, _put = world
    with open(os.path.join(r, *GT.DATASET.split("/"), "train.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(row("new", "swali jipya kabisa")) + "\n")
    assert "not compared" in GT.sealed(r)


# ---- the 30 rows
def test_the_sample_is_the_draw_the_gate_recomputes(tmp_path, monkeypatch, capsys):
    import shutil
    d = tmp_path / "qwen17_v22"
    d.mkdir()
    fams = ["AN01", "H01", "SF08", "U01"]
    with open(d / "train.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(row("r%03d" % i, rule_id=fams[i % 4])) + "\n" for i in range(200))
    shutil.copy(D.B21.V20_VALID, d / "valid.jsonl")
    out = str(tmp_path / "s.json")
    monkeypatch.setattr(SA, "DATA", str(d))
    monkeypatch.setattr(SA, "ONLY", dict(SA.ONLY, sample=out))
    monkeypatch.setattr(SA, "CARRY", str(tmp_path / "none.json"))            # no carry record here: the plain rule
    audit = {"dataset_sha256": TG.AD.dataset_sha256(str(d)), "failures": 0}
    (d / "audit_report.json").write_text(json.dumps(audit))
    picks = SA.draw(str(d), out)
    assert len(picks) == 30 and SA.gate() == 1 and "30 of 30 verdicts still awaiting the founder" in capsys.readouterr().out
    SA.record({i: "approve" for i, _f in picks}, out, "x")
    assert SA.gate() == 0 and "qwen17_v22" not in TG.TRAIN_ONLY
    (d / "train.jsonl").write_text((d / "train.jsonl").read_text() + "\n")
    assert SA.gate() == 1, "a new build voids the sample"
    SA.write({}, str(d / "audit_report.json"))
    with pytest.raises(SystemExit):
        SA.record({picks[0][0]: "approve"}, out)
    (d / "audit_report.json").write_text(json.dumps(dict(audit, failures=1)))
    with pytest.raises(SystemExit, match="clean audit"):
        SA.draw(str(d), out)


# ---- the driver, the worker and the pages
@pytest.fixture(scope="module")
def full_run(tmp_path_factory):
    r = subprocess.run([sys.executable, os.path.join(REPO, "tests", "_v22_full_probe.py"), str(tmp_path_factory.mktemp("full"))], capture_output=True, text=True, encoding="utf-8", timeout=600)
    line = [x for x in r.stdout.splitlines() if x.startswith("PROBE_RESULT ")]
    assert r.returncode == 0 and line, r.stderr[-2000:]
    return json.loads(line[-1][len("PROBE_RESULT "):])


def test_the_full_run_resumes_finishes_and_then_refuses(full_run):
    assert full_run["steps"] == [{"resumed": 0, "end": 5, "rows": 64}, {"resumed": 5, "end": 8, "rows": 64}], "64 rows: the smoke's synthetic rows are not added"
    assert len(full_run["refused"]) == 1 and "FINISHED" in full_run["refused"][0]
    assert "shapes at step 8, REPORTED only" in full_run["out"] and "this session starts from step 5" in full_run["out"] and "longest row" in full_run["out"]


def test_the_full_run_writes_to_v22s_own_places_only(full_run):
    assert full_run["repos"] == [T.ADAPTER_REPO] and T.ADAPTER_REPO.endswith("-v22")
    assert {f.split("/")[0] for f in full_run["files"]} == {"adapter_v22", "checkpoints_v22"} and not [m for m in full_run["messages"] if "v21" in m]


def test_the_driver_refuses_without_a_hash_and_behind_a_closed_gate():
    with pytest.raises(SystemExit, match="no dataset hash"):
        T.check(REPO, "")
    if any(s != "PASS" for _n, s, _w, _x in GT.status()):
        with pytest.raises(SystemExit, match="gates are not passed"):
            T.check(REPO, "0" * 64)


def test_the_pages_are_current_and_show_no_training_cell_before_the_pin():
    with open(M.PIN, encoding="utf-8") as f:
        p = json.load(f)
    for path, s in M.pages().items():
        with open(path, encoding="utf-8") as f:
            assert f.read() == s
    t = M.pages(dict(p, train="", dataset_sha256=""))[M.TRAIN]
    assert "NOT READY" in t and "```python" not in t
    t = M.pages(dict(p, train="a" * 40, dataset_sha256="b" * 64))[M.TRAIN]
    assert "READY, dataset" in t and re.search(r'v22_train_run\.main\(CLONE, PIN, "b{64}"\)', t) and "What is still open" not in t


def test_the_sealed_cells_pinned_commit_holds_the_files_tested_here():
    with open(M.PIN, encoding="utf-8") as f:
        pin = json.load(f)["sealed"]
    for p in ("scripts/qwen17/v22_sealed_overlap.py", "docs/v22_new_rows/sealed_questions.json", "scripts/qwen17/v21_stage2_pin.json", "scripts/qwen17/v21_reserve_fit.py"):
        r = subprocess.run(["git", "show", pin + ":" + p], cwd=REPO, capture_output=True)
        with open(os.path.join(REPO, p), "rb") as f:
            assert r.returncode == 0 and r.stdout == f.read(), "%s changed: pin the cell again" % p


def test_the_training_pin_refuses_behind_a_closed_gate(monkeypatch, capsys):
    monkeypatch.setattr(M, "gates_at", lambda c: (1, "OPEN x", ""))
    with open(M.PIN, encoding="utf-8") as f:
        before = f.read()
    assert M.main(["--pin-train", "HEAD"]) == 1 and "REFUSED" in capsys.readouterr().out
    with open(M.PIN, encoding="utf-8") as f:
        assert f.read() == before


def test_the_signature_on_the_card_list_holds_only_while_no_card_is_new_or_changed():
    a, b = {"card": "a", "digest": "1", "rows": ["a"]}, {"card": "b", "digest": "2", "rows": ["b"]}
    assert CR.still_signed([a, b], [a]) and CR.still_signed([a, b], [a, b])
    assert not CR.still_signed([a], [a, b]) and not CR.still_signed([a, b], [dict(a, digest="9")]) and not CR.still_signed([a, b], [dict(a, rows=["a", "c"])])


# ---- a sample carried to one later build (founder with the advisor, 2027-01-02)
@pytest.fixture()
def carry(tmp_path, monkeypatch):
    """a build with 200 rows, the founder's 30 approvals, and a later build in which row r007 has another reply, as on its signed sheet."""
    import shutil
    d = tmp_path / "qwen17_v22"
    d.mkdir()
    fams, out = ["AN01", "H01", "SF08", "U01"], str(tmp_path / "s.json")
    rows = [row("r%03d" % i, rule_id=fams[i % 4]) for i in range(200)]

    def put(rs):
        with open(d / "train.jsonl", "w", encoding="utf-8", newline="") as f:
            f.writelines(json.dumps(r) + "\n" for r in rs)
        sha = TG.AD.dataset_sha256(str(d))
        (d / "audit_report.json").write_text(json.dumps({"dataset_sha256": sha, "failures": 0}))
        return sha
    shutil.copy(D.B21.V20_VALID, d / "valid.jsonl")
    for k, v in (("DATA", str(d)), ("ONLY", dict(SA.ONLY, sample=out)), ("CARRY", str(tmp_path / "carry.json"))):
        monkeypatch.setattr(SA, k, v)
    was = put(rows)
    train = TG.file_sha256(str(d / "train.jsonl"))
    SA.record({i: "approve" for i, _f in SA.draw(str(d), out)}, out, "x")
    new = json.loads(json.dumps(rows[7]))
    new["messages"][-1]["content"] = json.dumps({"covers": True, "answer": "jibu jipya"})
    signed = {"r007": new}
    monkeypatch.setattr(SA, "signed_rows", lambda: signed)
    later = rows[:7] + [new] + rows[8:]

    def later_build(rs, **over):
        rec = {"approved_by": "founder", "date": "x", "from_dataset_sha256": was, "from_train_sha256": train, "to_dataset_sha256": put(rs), "old_lines": {"r007": json.dumps(rows[7]) + "\n"}}
        SA.write(dict(rec, **over), SA.CARRY)
        return SA.gate()
    return later_build, later, rows, signed, d


def test_the_approval_carries_when_only_a_signed_row_changed(carry, capsys):
    later_build, later, _rows, _signed, _d = carry
    assert later_build(later) == 0 and "carried" in capsys.readouterr().out and "qwen17_v22" not in TG.TRAIN_ONLY


def test_the_approval_does_not_carry_past_anything_else(carry, capsys):
    later_build, later, rows, signed, d = carry
    other = json.loads(json.dumps(rows[9]))
    other["messages"][-1]["content"] = "{}"
    cases = [(later[:9] + [other] + later[10:], {}, "more changed"), (later[:-1], {}, "more changed"), (later + [row("r999")], {}, "more changed"), ([later[1], later[0]] + later[2:], {}, "more changed"),
             (later, {"to_dataset_sha256": "0"}, "another build"), (later, {"approved_by": "advisor"}, "not the founder's"), (later, {"old_lines": {}}, "more changed")]
    for rs, over, why in cases:
        assert later_build(rs, **over) == 1 and why in capsys.readouterr().out, why
    two = {"r007": json.dumps(rows[7]) + "\n", "r009": json.dumps(rows[9]) + "\n"}
    assert later_build(later[:9] + [other] + later[10:], old_lines=two) == 1 and "r009 changed and is not the row of a signed sheet" in capsys.readouterr().out, "naming the row is not signing it"
    signed["r007"]["messages"][0]["content"] += " x"
    assert later_build(rows[:7] + [signed["r007"]] + rows[8:]) == 1 and "more than its reply" in capsys.readouterr().out
    signed.clear()
    assert later_build(later) == 1 and "not the row of a signed sheet" in capsys.readouterr().out


def test_a_carried_sample_still_needs_the_audit_the_verdicts_and_a_readable_record(carry, capsys):
    later_build, later, _rows, _signed, d = carry
    assert later_build(later) == 0
    (d / "audit_report.json").write_text(json.dumps({"dataset_sha256": TG.AD.dataset_sha256(str(d)), "failures": 1}))
    assert SA.gate() == 1 and "audit: 1 failure" in capsys.readouterr().out
    s = json.load(open(SA.ONLY["sample"], encoding="utf-8"))
    s["picks"][0]["verdict"] = None
    SA.write(s, SA.ONLY["sample"])
    assert later_build(later) == 1 and "awaiting the founder" in capsys.readouterr().out
    with open(SA.CARRY, "w", encoding="utf-8") as f:
        f.write("{")
    assert SA.gate() == 2, "not readable is never a pass"
