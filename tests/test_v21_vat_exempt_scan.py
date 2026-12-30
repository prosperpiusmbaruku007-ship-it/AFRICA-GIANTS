# -*- coding: utf-8 -*-
"""The VAT exempt-goods scan (founder, 2026-12-29, assembly decision 2): planted rows it must catch, clean rows it must leave, a stale reading, and the word list against the frozen index."""
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_index as IX  # noqa: E402
import v21_vat_exempt_scan as X  # noqa: E402


def _row(q, a, i="x", **k):
    return dict({"id": i, "kind": "answer", "covers": True, "question": q, "answer": a, "facts": [], "v21_family": "COMPUTE"}, **k)


def test_vat_on_exempt_goods_is_caught():
    for q in ("nimeuza unga wa milioni 2, VAT ni ngapi", "nauza mchele, VAT ya elfu 50 inakuwa sh ngapi", "dawa za laki 1 zina VAT ya kiasi gani", "bima ya maisha inatozwa VAT ngapi"):
        r = _row(q, "VAT ni asilimia 18: 2,000,000 x 18% = TZS 360,000.")
        assert X.candidate(r), q
        assert X.scan([r], {})["waiting"] == ["x"], q


def test_goods_named_only_in_an_earlier_message_are_caught():
    assert X.candidate(_row("na VAT yake?", "VAT ni asilimia 18.", history=[["user", "nauza maziwa"]]))


def test_flour_called_zero_rated_is_still_caught():
    """zero-rated is right for an export and wrong for flour; the first draft of the scan let it through."""
    assert X.candidate(_row("unga una VAT gani", "Unga ni zero-rated, VAT ni asilimia 0."))
    assert not X.candidate(_row("nauza viatu nje ya nchi, VAT ni ngapi", "Bidhaa zinazouzwa nje ni zero-rated: VAT ni asilimia 0."))


def test_clean_rows_are_left_alone():
    assert not X.candidate(_row("nauza viatu, VAT ni ngapi", "VAT ni asilimia 18."))
    assert not X.candidate(_row("mchele una VAT", "Nafaka ambazo hazijasindikwa zimesamehewa VAT."))
    assert not X.candidate(_row("nauza dawa za panya, VAT ni ngapi", "VAT ni asilimia 18."))
    assert not X.candidate({"id": "u", "kind": "understand", "question": "mchele VAT", "v21_family": "U"})


def test_a_reading_holds_only_for_the_text_it_was_made_on():
    r = _row("shule imenunua viti, VAT ni ngapi", "VAT ni asilimia 18.")
    read = {"x": {"sha256": X.text_sha(r), "verdict": "ok_standard_rated"}}
    assert X.scan([r], read)["waiting"] == []
    assert X.scan([dict(r, answer="VAT ni asilimia 18 ya bei.")], read)["waiting"] == ["x"]
    assert X.scan([r], {"x": dict(read["x"], verdict="fine")})["waiting"] == ["x"]


def test_the_word_list_covers_the_frozen_index():
    T = IX.checker().T
    assert X.ungrounded_entries(T) == []
    assert X.ungrounded_entries(dict(T, new_fact="Asali imesamehewa VAT."))                       # an index fact with no entry
    assert X.ungrounded_entries(dict(T, medicines_vat_exempt="VAT ni asilimia 18."))              # an entry whose fact changed


def test_every_row_of_the_parts_is_scanned_and_read():
    rows = X.load_parts()
    s = X.scan(rows, X.load_reads())
    assert s["scanned"] == len(rows) >= 15000
    assert sum(s["candidates"].values()) > 0 and s["waiting"] == []


def test_goods_the_act_lists_and_the_index_does_not_are_caught():
    """founder's CHECK row, 2026-12-30: the index has no fact for these, the Schedule of the VAT Act does (outboard engine: Part I item 4)."""
    for q in ("boat engine naiuza milioni 12 bila VAT, VAT ngapi", "nauza nyavu za kuvulia, VAT ni ngapi", "mzinga wa nyuki una VAT ngapi", "tunashona sare 60, VAT ni ngapi", "solar panel zangu zina VAT gani", "jeneza VAT ni ngapi", "nauza mbolea, VAT je"):
        assert X.scan([_row(q, "VAT ni asilimia 18.")], {})["waiting"] == ["x"], q
    for q in ("nauza jiko la gesi, VAT ni ngapi", "photocopy machine VAT ni ngapi", "vikombe 120 VAT ni ngapi", "engine ya gari VAT ngapi"):
        assert not X.candidate(_row(q, "VAT ni asilimia 18.")), q


def test_every_act_entry_says_where_the_act_lists_it():
    assert X.ACT_GOODS and all("item" in where for where, _w in X.ACT_GOODS.values()) and not set(X.ACT_GOODS) & set(X.GOODS)
