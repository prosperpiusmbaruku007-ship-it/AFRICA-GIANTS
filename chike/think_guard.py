# -*- coding: utf-8 -*-
"""THE <think> GUARD (2026-12-10). A Qwen3 reply that carries its reasoning (`<think> Okay, the user is asking ...`) must never reach a user: it is English, unreviewed chain-of-thought, and in the stage-1 smoke it also restated 2022-era presumptive bands.

ROOT CAUSE (traced 2026-12-10): `chike.prompting.build_chat_prompt` called `tokenizer.apply_chat_template(..., add_generation_prompt=True)` WITHOUT `enable_thinking=False`. Qwen3's template turns thinking ON by default, so the v1 `fact` path (Orchestrator._build_fact_prompt) opened a `<think>` block on an adapter that was trained with thinking OFF. chike-core's own calls already pass `enable_thinking=False` and use guided JSON (a `<think>` prefix cannot satisfy the JSON schema), so production chike-core could not emit it; the leak lived in the v1 prompt builder that the eval harness (and any future Qwen chike-inference) uses.
TWO LAYERS, because one rule failing silently is the failure this project keeps finding: (1) the template call sets enable_thinking=False everywhere; (2) this guard refuses any reply containing a think tag, whatever produced it. Pure standard library; importing it does nothing (R40)."""
import re

_THINK = re.compile(r"</?\s*think\b", re.I)

# What a user sees instead. Swahili first, no figure, no rate, the verified TRA pointer the project already uses.
WITHHELD_TEXT = "Samahani, sijaweza kukupa jibu la uhakika kwa swali hili sasa hivi. Tafadhali uliza tena kwa maneno mengine, au thibitisha na TRA (tra.go.tz)."

LEAKS = 0            # process-local count of replies refused by this guard; the eval worker reads it after every suite (stage 2 counts any leak as a failure)


def has_think(text):
    """True when the text contains a <think> or </think> tag (any case, any spacing). Never raises."""
    try:
        return bool(_THINK.search(text or ""))
    except Exception:                                                     # noqa: BLE001
        return False


def refuse(text):
    """The reply to send when `text` leaked reasoning: returns WITHHELD_TEXT and counts the leak. Call only after has_think(text) is True."""
    global LEAKS
    LEAKS += 1
    return WITHHELD_TEXT


def check(text):
    """(safe_text, leaked). A clean reply is returned unchanged."""
    if has_think(text):
        return refuse(text), True
    return text, False
