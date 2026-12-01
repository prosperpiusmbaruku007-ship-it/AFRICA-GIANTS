"""2026-12-01 (founder, D): the SDL below-threshold answer ends with the rate that applies once the threshold is reached, READ FROM the rate constant (locked fact sdl_rate), never typed."""
import json
import os
from decimal import Decimal

from chike.rules_engine import rates, sdl


def test_below_threshold_names_the_rate_from_the_constant():
    w = sdl.sdl_applies(6).working
    assert w.startswith("Hapana. SDL haihusiki: una wafanyakazi 6 (chini ya 10).")
    assert "Ukifikia wafanyakazi 10 au zaidi, SDL ni asilimia 3.5 ya jumla ya mishahara." in w


def test_the_text_follows_the_constant(monkeypatch):
    monkeypatch.setattr(rates, "SDL_RATE", Decimal("0.04"))
    assert "SDL ni asilimia 4 ya jumla ya mishahara." in sdl.sdl_applies(6).working
    monkeypatch.setattr(rates, "SDL_RATE", Decimal("0.0325"))
    assert "asilimia 3.25 ya" in sdl.sdl_applies(6).working


def test_the_constant_equals_the_locked_fact():
    facts = json.load(open(os.path.join(os.path.dirname(__file__), "..", "scripts", "locked_facts.json"), encoding="utf-8"))
    fact = (facts.get("facts", facts) if isinstance(facts, dict) else {f["key"]: f for f in facts})["sdl_rate"]
    assert fact["correct_value"] == f"{(rates.SDL_RATE * 100).normalize():f}%"


def test_at_or_above_threshold_is_unchanged():
    assert sdl.sdl_applies(10).applicable is True and sdl.sdl_applies(12).working.startswith("Ndiyo.")
