# -*- coding: utf-8 -*-
"""v21 PC3 (master plan C4): typos and mixed word/digit headcounts that hid a stated fact from the engines ("sina wafanakazi", "kumi na 2", "natakwia kulipa sdl", conversation rows gen_007_1_0011, gen_014_1_0021/22, gen_054_0_0105,
gen_057_0_0111 and gen_062_0_0134). A repair is a SECOND look, taken only when the message as written reached no engine or was asked a question: a message the router already understands is never touched."""
import pytest

from chike import swahili_numbers as swn, typo_repair
from chike.core_v2 import pipeline as P, validate as V
from chike.model_abstraction import ModelBackend
from chike.orchestrator import Orchestrator


class _Fact(ModelBackend):
    def generate(self, prompt, params=None):
        return "JIBU LA MODELI"


def ask(q):
    return Orchestrator(backend=_Fact(), retriever=lambda *a, **k: ["x"], system_prompt="x").answer(q)


def levies(r):
    return [s.sub_question.computation_type for s in r.sub_answers]


ROUTES = [
    ("natakwia kulipa sdl nina wafanyakazi 8", "sdl", "wafanyakazi 8"),                                   # gen_062, the plan's specimen
    ("natakiwa kulipa sdl nina wefanyakazi 8", "sdl", "wafanyakazi 8"),
    ("Nina wfanyakazi 6, SDL inanihusu?", "sdl", "wafanyakazi 6"),
    ("Nina wafanyakazi 14, SDL inenihusu?", "sdl", "wafanyakazi 14"),
    ("sina wafanakazi, SDL inanihusu?", "sdl", "Hapana"),
    ("nina wafanyakazi kumi na 2, SDL inanihusu?", "sdl", "wafanyakazi 12"),
    ("nina wafanyakazi kumi na 2, mishahara jumla milioni 4, sdl ngapi", "sdl", "140,000"),
    ("nina wafanyakazi ishirini na 5, mishahara jumla milioni 10, sdl ni ngapi", "sdl", "350,000"),
    ("mshara wa laki nane paye ni ngapi", "paye", "78,000"),
    ("mshahhara wa laki nane paye ni ngapi", "paye", "78,000"),
    ("msshahara wa laki nane paye ni ngapi", "paye", "78,000"),                                           # one letter from both mshahara and mishahara
]


@pytest.mark.parametrize("q,levy,needle", ROUTES)
def test_planted_typo_and_mixed_number_forms_reach_the_engine(q, levy, needle):
    r = ask(q)
    assert levies(r) == [levy] and not r.needs_clarification and needle in r.text, r.text


NONSENSE = [
    "natxkzwq kulipa sdl nina wzfqnykbzq 8",
    "wafadhili 8 wa sdl",
    "sina wasiwasi na sdl",
    "naomba blargh sdl 8",
    "nataka kujua kuhusu msafara wa laki nane paye",                                                      # msafara (a convoy) is a word, two letters from mshahara
]


@pytest.mark.parametrize("q", NONSENSE)
def test_a_nonsense_or_different_word_is_not_repaired_into_a_verdict(q):
    r = ask(q)
    assert typo_repair.repair(q) == q
    assert "Hapana. SDL" not in r.text and "Ndiyo. Una" not in r.text and "PAYE =" not in r.text, r.text


@pytest.mark.parametrize("w", ["inatakiwa", "anatakiwa", "unatakiwa", "ninatakiwa", "nitatakiwa", "nataka", "tunataka", "nitakuwa", "nadaiwa", "inahusu", "inawahusu", "inamhusu", "inatuhusu", "inaruhusu",
                               "zinanihusu", "kinanihusu", "yananihusu", "msafara", "wafanyabiashara", "mfanyabiashara", "wafadhili", "wafanyakazi", "mfanyakazi", "mshahara", "mishahara", "wafanyikazi"])
def test_a_real_word_near_a_target_is_never_changed(w):
    assert typo_repair.repair(f"sdl {w} hapa") == f"sdl {w} hapa"


def test_a_message_the_router_already_understands_is_not_repaired(monkeypatch):
    calls = []
    real = typo_repair.repair
    monkeypatch.setattr(typo_repair, "repair", lambda t: calls.append(t) or real(t))
    assert "wafanyakazi 8" in ask("natakiwa kulipa sdl nina wafanyakazi 8").text
    assert calls == []


def test_repair_needs_a_levy_name():
    assert typo_repair.repair("natakwia kwenda sokoni na wafanakazi 8") == "natakwia kwenda sokoni na wafanakazi 8"


def test_mixed_tens():
    f = swn.join_mixed_tens
    assert f("kumi na 2") == "12" and f("Ishirini na 5 tu") == "25 tu"
    for same in ("kumi na 20", "kumi na 2,500", "kumi na 2.5", "laki kumi na 2 watoto", "watu kumi na magari 2", "kumi na mbili"):
        assert f(same) == same
    assert swn.parse_count("nina wafanyakazi kumi na 2") == 12                                             # was 10: a wrong headcount stated back with the engine's authority
    assert swn.parse_count("nina wafanyakazi kumi na mbili") == 12 and swn.parse_count("nina wafanyakazi 12") == 12


# ---- the same forms as the ANSWER to the headcount question (v2, pending slot; no model call) --------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text,n", [("kumi na 2", 12), ("tuko kumi na 2", 12), ("sina wafanakazi", 0), ("sina wafanyakzi", 0), ("hatuna wafanyakazii", 0), ("12", 12), ("sita", 6), ("sina wafanyakazi", 0)])
def test_pending_count_reads_the_forms(text, n):
    assert P.pending_count(text) == n


@pytest.mark.parametrize("text", ["sina uhakika", "sina wazo", "sina wafadhili", "kumi na 2 magari", "wafanakazi", "sina wafanakazi 6"])
def test_pending_count_still_refuses(text):
    assert P.pending_count(text) is None


def test_the_frame_slot_is_grounded_by_the_mixed_form_and_not_by_a_different_number():
    assert V.grounded(12, ["nina wafanyakazi kumi na 2"]) and not V.grounded(15, ["nina wafanyakazi kumi na 2"])
