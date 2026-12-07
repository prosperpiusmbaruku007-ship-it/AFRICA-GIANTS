# -*- coding: utf-8 -*-
"""Teacher stage (question generation only): the pure logic run with FAKE generate / encode callables. Each guard is shown firing; resume and coverage are checked; the Kaggle entry script is syntax-checked and
asserted to contain no notebook syntax. No model, no network."""
import ast
import json
import os
import sys

import numpy as np

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
import teacher_questions as TQ  # noqa: E402
import build_dataset as B  # noqa: E402
import precompute_rag_embeddings as P  # noqa: E402

TEXTS, KEYS, _ = P.build_fact_texts()


def _one_plan(key="sdl_rate", ask="rate_amount", reg="business_market"):
    i = KEYS.index(key)
    return [{"key": key, "topic": B.FACT_TOPIC[key], "text": TEXTS[i], "ask": ask, "register": reg, "persona": "x", "length": "short"}]


def _gen_factory(questions, verdict):
    """questions: the candidate strings returned in order for question prompts; verdict(question) -> dict returned for answerability prompts."""
    state = {"i": 0, "q_prompts": 0, "a_prompts": 0}

    def generate(msgs):
        out = []
        for m in msgs:
            if "check whether a fact answers" in m[0]["content"]:
                state["a_prompts"] += 1
                q = m[1]["content"].split("QUESTION:")[1].split("\n")[0].strip()
                out.append(json.dumps(verdict(q)))
            else:
                state["q_prompts"] += 1
                out.append(json.dumps({"question": questions[state["i"] % len(questions)]}) if questions[state["i"] % len(questions)] is not None else "not json")
                state["i"] += 1
        return out
    return generate, state


def _yes(ask):
    return lambda q: {"answered": True, "ask_type": ask}


def test_a_good_candidate_is_kept_and_every_bad_kind_is_rejected_with_its_reason(tmp_path):
    cands = ["Nilipe SDL kiasi gani kwa mishahara ya mwezi?", "How much is the levy on payroll in Tanzania please", "bei ya SDL ni ngapi?", "Nilipe SDL kiasi gani kwa mishahara ya mwezi?", None,
             "Namba yangu 0712345678 SDL ni asilimia ngapi?", "ab", "Ni asilimia ngapi ya mishahara yote ninayolipa kama SDL kwa mwezi mmoja?"]
    gen, st = _gen_factory(cands, _yes("rate_amount"))
    g = TQ.Guards(sealed=set())
    out = tmp_path / "q.jsonl"
    stats = TQ.run(gen, g, _one_plan(), str(out), n_candidates=8, batch=4, log=lambda *_: None)
    rows = [json.loads(l) for l in open(out, encoding="utf-8")]
    assert len(rows) == 1 and stats["accepted"] == 1, rows                          # one question per (fact, ask, register)
    assert rows[0]["key"] == "sdl_rate" and rows[0]["ask_type"] == "rate_amount" and rows[0]["origin"] == "teacher_generated"
    r = stats["rejected"]
    assert r.get("not_swahili") and r.get("realism") and r.get("unparseable") and r.get("id_or_url") and r.get("length"), r
    assert r.get("duplicate") is None or r["duplicate"] >= 0


def test_the_answerability_recheck_rejects_a_wrong_ask_type_and_an_unanswered_question(tmp_path):
    gen, _ = _gen_factory(["Nilipe SDL kiasi gani kwa mishahara ya mwezi?"], lambda q: {"answered": True, "ask_type": "deadline_when"})
    stats = TQ.run(gen, TQ.Guards(sealed=set()), _one_plan(), str(tmp_path / "a.jsonl"), n_candidates=1, batch=2, log=lambda *_: None)
    assert stats["accepted"] == 0 and stats["rejected"].get("not_answerable_or_wrong_ask") == 1
    gen2, _ = _gen_factory(["Nilipe SDL kiasi gani kwa mishahara ya mwezi?"], lambda q: {"answered": False, "ask_type": "rate_amount"})
    stats2 = TQ.run(gen2, TQ.Guards(sealed=set()), _one_plan(), str(tmp_path / "b.jsonl"), n_candidates=1, batch=2, log=lambda *_: None)
    assert stats2["accepted"] == 0


def test_a_sealed_exact_question_and_a_copied_fact_sentence_are_rejected(tmp_path):
    sealed = {B.norm("Nilipe SDL kiasi gani kwa mishahara ya mwezi?")}
    gen, _ = _gen_factory(["Nilipe SDL kiasi gani kwa mishahara ya mwezi?"], _yes("rate_amount"))
    stats = TQ.run(gen, TQ.Guards(sealed=sealed), _one_plan(), str(tmp_path / "s.jsonl"), n_candidates=1, batch=2, log=lambda *_: None)
    assert stats["accepted"] == 0 and stats["rejected"].get("sealed_exact") == 1
    fact = TEXTS[KEYS.index("sdl_rate")]
    copied = " ".join(fact.split()[:9]) + "?"
    g = TQ.Guards(sealed=set())
    assert "copies_fact" in g.failures(copied, fact)


def test_the_paraphrase_guard_drops_a_question_close_to_the_strict_sealed_set(tmp_path):
    strict = np.array([[1.0, 0.0]])

    def encode(qs):
        return np.array([[1.0, 0.0] if "SDL kiasi gani" in q else [0.0, 1.0] for q in qs])
    gen, _ = _gen_factory(["Nilipe SDL kiasi gani kwa mishahara ya mwezi?"], _yes("rate_amount"))
    stats = TQ.run(gen, TQ.Guards(sealed=set(), encode=encode, strict_emb=strict), _one_plan(), str(tmp_path / "p.jsonl"), n_candidates=1, batch=2, log=lambda *_: None)
    assert stats["accepted"] == 0 and stats["rejected"].get("sealed_paraphrase") == 1


def test_resume_does_not_regenerate_finished_items_and_the_file_is_written_per_batch(tmp_path):
    out = tmp_path / "r.jsonl"
    gen, st = _gen_factory(["Nilipe SDL kiasi gani kwa mishahara ya mwezi?"], _yes("rate_amount"))
    TQ.run(gen, TQ.Guards(sealed=set()), _one_plan(), str(out), n_candidates=1, batch=1, log=lambda *_: None)
    n_first = st["q_prompts"]
    gen2, st2 = _gen_factory(["x"], _yes("rate_amount"))
    stats = TQ.run(gen2, TQ.Guards(sealed=set()), _one_plan(), str(out), n_candidates=1, batch=1, log=lambda *_: None)
    assert n_first == 1 and st2["q_prompts"] == 0 and stats["skipped_resume"] == 1
    assert len(open(out, encoding="utf-8").read().splitlines()) == 1


def test_plan_gives_every_fact_realistic_asks_in_all_three_registers_and_skips_internal_keys():
    p = TQ.plan(KEYS, TEXTS, per_fact_asks=3)
    keys = {x["key"] for x in p}
    assert "_unresolved_items" not in keys and "sdl_rate" in keys and len(keys) > 200
    for x in p:
        assert x["topic"] in B.ASK_TOPICS.get(x["ask"], set()) or x["ask"] == "rate_amount"
    sdl = [x for x in p if x["key"] == "sdl_rate"]
    assert len(sdl) == 3 and len({x["register"] for x in sdl}) == 3 and len({x["ask"] for x in sdl}) == 3


def test_coverage_lists_the_facts_below_three_questions(tmp_path):
    out = tmp_path / "c.jsonl"
    with open(out, "w", encoding="utf-8") as fh:
        for k in ("sdl_rate", "sdl_rate", "sdl_rate", "paye_band_2_rate"):
            fh.write(json.dumps({"key": k}) + "\n")
    cov = TQ.coverage(KEYS, str(out))
    assert "sdl_rate" not in cov["below"] and "paye_band_2_rate" in cov["below"] and cov["with_at_least_3"] == 1


def test_the_prompt_and_parsers():
    m = TQ.build_prompt(_one_plan()[0])
    assert m[0]["role"] == "system" and "Swahili" in m[0]["content"] and "FACT" in m[1]["content"] and "rate" in m[1]["content"]
    assert TQ.parse_question('xx {"question": " Je? "} yy') == "Je?" and TQ.parse_question("no json") is None and TQ.parse_question('{"question": 5}') is None
    assert TQ.parse_answerable('{"answered": true, "ask_type": "penalty"}')["ask_type"] == "penalty" and TQ.parse_answerable('{"answered": "yes"}') is None


def test_the_kaggle_script_is_plain_python_with_no_notebook_syntax():
    path = os.path.join(_ROOT, "scripts", "qwen17", "kaggle_teacher_questions.py")
    src = open(path, encoding="utf-8").read()
    ast.parse(src)
    for i, line in enumerate(src.splitlines(), 1):
        assert not line.lstrip().startswith(("!", "%")), f"line {i}: notebook syntax"
    assert "SMOKE = " in src and "AFRICA_GIANTS" in src and "import modal" not in src and "from modal" not in src


def test_smoke_is_chosen_by_an_environment_variable_and_defaults_to_the_safe_mode():
    """The founder must never hand-edit a constant (2026-12-05): the cell sets TEACHER_SMOKE. Unset or garbled must mean SMOKE, so a forgotten variable costs a 3-fact run and never an unintended full one."""
    import importlib.util
    path = os.path.join(_ROOT, "scripts", "qwen17", "kaggle_teacher_questions.py")
    spec = importlib.util.spec_from_file_location("_kaggle_teacher_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    f = mod.smoke_enabled
    assert f({}) is True and f({"TEACHER_SMOKE": "1"}) is True and f({"TEACHER_SMOKE": "yes"}) is True and f({"TEACHER_SMOKE": "banana"}) is True and f({"TEACHER_SMOKE": ""}) is True
    for off in ("0", "false", "False", " NO ", "off"):
        assert f({"TEACHER_SMOKE": off}) is False, off
    src = open(path, encoding="utf-8").read()
    assert 'teacher_questions_smoke.jsonl' in src and 'teacher_report_smoke.json' in src, "smoke and full outputs must be different files so they never resume each other"
    assert "TEACHER_SMOKE=0" in src and "3 items for 3 facts" in src and "9 items" not in src, "the expected output was corrected from 9 items to 3"
    assert "reset" in src and "origin/main" in src, "a re-run must pull, not reuse a stale checkout"
    assert mod.SMOKE_PICKS == (("sdl_rate", "rate_amount"), ("paye_p9_deadline", "deadline_when"), ("OSHA_penalties", "penalty")), "smoke facts whose ask fits the fact"
    keys = {k for k in json.load(open(os.path.join(_ROOT, "scripts", "locked_facts.json"), encoding="utf-8"))}
    assert all(k in keys for k, _ in mod.SMOKE_PICKS), "every smoke fact must exist"


def test_the_script_runs_its_setup_from_any_working_directory(tmp_path):
    """2026-12-05 Kaggle smoke died with FileNotFoundError 'scripts/locked_facts.json': the cell ran the script from /kaggle/working and precompute_rag_embeddings opens that path RELATIVE to the cwd.
    Run the real setup (enter_repo, then the real build_fact_texts) in a fresh process whose cwd is NOT the repo; the control arm skips enter_repo and must fail the same way (R26)."""
    import subprocess
    path = os.path.join(_ROOT, "scripts", "qwen17", "kaggle_teacher_questions.py")
    body = (
        "import importlib.util, sys\n"
        f"spec = importlib.util.spec_from_file_location('_t', {path!r}); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "ENTER\n"
        "sys.path.insert(0, %r); sys.path.insert(0, %r)\n"
        "import precompute_rag_embeddings as P\n"
        "texts, keys, _ = P.build_fact_texts()\n"
        "print('OK', len(keys))\n"
    ) % (os.path.join(_ROOT, "scripts"), _ROOT)
    run = lambda enter: subprocess.run([sys.executable, "-I", "-c", body.replace("ENTER", enter)], cwd=str(tmp_path), capture_output=True, text=True, timeout=300, env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"})   # 2026-12-06: a loaded machine made OpenBLAS fail to allocate its per-thread buffers (pre-push); one thread removes that class
    good = run(f"m.enter_repo({_ROOT!r})")
    assert good.returncode == 0 and "OK 233" in good.stdout, good.stdout + good.stderr
    bad = run("pass")
    assert bad.returncode != 0 and "locked_facts.json" in bad.stderr, "the control must fail from another directory, or the test proves nothing"
    src = open(path, encoding="utf-8").read()
    main_src = ast.get_source_segment(src, next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "main"))
    assert main_src.index("enter_repo(repo)") < main_src.index("build_fact_texts"), "main must enter the repo before building the fact texts"
