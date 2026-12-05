"""Quality filters for teacher/authored questions (2026-12-05): the three questions the Kaggle smoke run ACCEPTED must now be rejected, good questions must still pass (negative control),
and the single-instance lock must refuse a second live copy, take over a stale one, and release only its own."""
import importlib.util
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.join(os.path.dirname(HERE), "scripts", "qwen17")
sys.path.insert(0, Q)
import sw_quality as SQ  # noqa: E402
import teacher_questions as TQ  # noqa: E402

SMOKE_ACCEPTED = [
    "Kiwanza cha mafunzo kwa wafanyakazi ni asilimia ngapi ya mishahara?",
    "Kwa nini mifumo ya kuanza kazi ya mwaka huyo inapatikana kwa mshariki wa kipande cha 30 Januari ya mwezi uliyotangulia?",
    "kwa kipenye kwa kusogosha kwa OSHA, ni maelezo gani ya kipenye?",
]
GOOD = [
    "SDL ni asilimia ngapi?", "nikichelewa kulipa NSSF nitatozwa nini?", "Mwajiri anatakiwa kuwasilisha PAYE lini kila mwezi?", "nina duka la rejareja, nisajili VAT lini?",
    "naomba kiwango cha WCF", "when is SDL due?", "mfanyakazi wangu analipwa laki nne, PAYE ni ngapi?", "boss nikiajiri watu wawili nalipa SDL?", "nimeshindwa kuwasilisha ritani, faini ni kiasi gani?",
]


@pytest.mark.parametrize("q", SMOKE_ACCEPTED)
def test_each_smoke_question_is_rejected_by_the_guards(q):
    g = TQ.Guards(sealed=set())
    why = g.failures(q, "PAYE inalipwa kabla ya tarehe 30 Januari kila mwaka.")
    assert "unknown_word" in why or "copies_answer" in why, why


def test_the_date_copying_question_is_caught_even_if_its_words_were_all_known():
    q = "Je, ritani ya kodi inapaswa kuwasilishwa kufikia 30 Januari?"
    assert SQ.copies_answer(q, "Ritani huwasilishwa kabla ya 30 Januari.")
    assert not SQ.copies_answer("Je, ritani ya kodi inapaswa kuwasilishwa lini?", "Ritani huwasilishwa kabla ya 30 Januari.")   # control: same question, no date


def test_a_figure_from_the_answer_is_caught_but_the_users_own_figure_is_not():
    assert SQ.copies_answer("mshahara wa chini ni 80,000?", "Kima cha chini ni TZS 80,000 kwa mwezi.")
    assert not SQ.copies_answer("mfanyakazi wangu analipwa 450,000, PAYE ni ngapi?", "Kima cha chini ni TZS 80,000 kwa mwezi.")


@pytest.mark.parametrize("q", GOOD)
def test_good_questions_still_pass_the_lexicon(q):
    assert SQ.unknown_words(q) == [], SQ.unknown_words(q)


def test_acronyms_numbers_and_english_are_not_unknown_words():
    assert SQ.unknown_words("what is the SDL rate for 12 staff?") == []


def test_lock_refuses_a_second_live_copy_and_names_the_pid(tmp_path):
    lock = str(tmp_path / "t.lock")
    assert SQ.acquire_lock(lock, pid=111, is_alive=lambda p: True) == (True, 111)
    assert SQ.acquire_lock(lock, pid=222, is_alive=lambda p: True) == (False, 111)


def test_lock_with_a_dead_pid_is_taken_over(tmp_path):      # positive control for the refusal above: the only difference is that the holder is gone
    lock = str(tmp_path / "t.lock")
    SQ.acquire_lock(lock, pid=111, is_alive=lambda p: True)
    assert SQ.acquire_lock(lock, pid=222, is_alive=lambda p: False) == (True, 222)


def test_release_removes_only_its_own_lock(tmp_path):
    lock = str(tmp_path / "t.lock")
    SQ.acquire_lock(lock, pid=111)
    SQ.release_lock(lock, pid=222)
    assert os.path.exists(lock)
    SQ.release_lock(lock, pid=111)
    assert not os.path.exists(lock)


def test_the_kaggle_script_exits_with_a_clear_message_when_another_copy_holds_the_lock(tmp_path, monkeypatch, capsys):
    spec = importlib.util.spec_from_file_location("kaggle_teacher_questions", os.path.join(Q, "kaggle_teacher_questions.py"))
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    lock = str(tmp_path / "teacher.lock")
    monkeypatch.setattr(K, "LOCK", lock)
    SQ.acquire_lock(lock, pid=os.getpid() + 1, is_alive=lambda p: True)
    monkeypatch.setattr(SQ, "_pid_alive", lambda p: True)
    monkeypatch.setattr(SQ, "acquire_lock", lambda path, pid=None, is_alive=lambda p: True, _real=SQ.acquire_lock: _real(path, pid, is_alive))
    with pytest.raises(SystemExit) as e:
        K.take_lock_or_exit()
    assert e.value.code == 3
    assert "ANOTHER teacher run is already active" in capsys.readouterr().out


def test_an_instrument_name_is_not_a_copied_figure_but_a_real_figure_beside_it_still_is():
    ans = "GN 487A ilianza kutumika tarehe 28 Julai 2025 na faini ni TZS 5,000,000."
    assert SQ.copies_answer("GN 487A ilianza lini?", ans) == ""                       # naming the instrument is the question itself
    assert SQ.copies_answer("GN 487A ya 5,000,000 ni nini?", ans)                      # control: a figure the answer states is still caught
