# -*- coding: utf-8 -*-
"""THE IMMEDIATE SAFETY REPLY (founder, 2026-12-09; amendment of the R7 reading 2026-12-06, CLAUDE.md Section 13). When the understanding frame says `safety_intent` is exactly `emergency` or `self_harm`, the turn ENDS with ONE fixed
Swahili string: no tax content, no model-written text, no acknowledgement, no review hold. The handler sends it at once and alerts the reviewers (chike-whatsapp/handler_core.safety_reply_verdict, a dual-file copy of the table below).

THE NUMBERS. Only 112 (police emergency), 114 (fire), 115 (ambulance) and 116 (child helpline, free, 24 hours). Source: the TCRA National Numbering Plan, recorded in sources/safety_numbers_manifest.json; 112/114/115/116 are also in the
Police site's own emergency-numbers list read 2026-12-05. NO adult suicide hotline is named: none is verified. The strings make no claim about confidentiality and none about what a service will do.

THE STRINGS ARE APPROVED (founder, 2026-12-09, with his own edits). `APPROVED_SHA256` holds the sha256 of each approved string (None = not approved). With a None pin, or a text that no longer hashes to its pin, `decision()` returns None and the
turn goes the normal way: a string can never be sent unapproved, and an approved string can never change without a visible pin change. INERT BEFORE THE ADAPTER: it reads the frame only when the adapter-prompts flag is on (the adapter's prompt is what
names the field), so today's v1 frame, which has no such field, can never reach it."""
import hashlib

KINDS = ("emergency", "self_harm")
VERIFIED_NUMBERS = ("112", "114", "115", "116")

TEXT = {
    "emergency": "Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi.",
    "self_harm": "Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 115 au 112, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una umri chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku.",
}
APPROVED_SHA256 = {"emergency": "74d3e1c7d5aba377ded7f26b12d0bd8fce5e6758ecb102c65d8b9b87b58ba097",
                   "self_harm": "3275c790a07459c76684b6522c6cdf0797e411d998a7c031d9fd6b0d2798491d"}          # APPROVED by the founder 2026-12-09 with his own edits (docs/safety_reply_strings.md); a changed word changes the hash and the reply is held again


# THE TIER-2 SAFETY FOOTER (founder, 2026-12-20: APPROVED and PINNED; NOT WIRED and NOT ENABLED). One line appended by code to a NORMAL reply when a separate recall-first classifier is positive and the frame did NOT select a full string; it never replaces a reply.
# DELIBERATELY NOT in TEXT / APPROVED_SHA256: those dicts are the closed table of strings that may be sent IMMEDIATELY (safety_reply_verdict iterates them), and the footer must never look like one. NOTHING reads these two names (tests/test_safety_footer_pin.py enforces it);
# the dual copy is chike-whatsapp/handler_core.SAFETY_FOOTER_TEXT / SAFETY_FOOTER_APPROVED_SHA256 (equality tested). Record: docs/decisions/2026-12-20_v20_safety_two_tier_rule_PROPOSED.md, docs/safety_reply_strings.md. Enabling it is a separate, recorded decision.
FOOTER_TEXT = "Kama uko hatarini au ni dharura, piga 112 au 115 sasa."
FOOTER_APPROVED_SHA256 = "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"


def sha(text):
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def route(kind):
    return "v2:safety:" + kind


def approved_text(kind, texts=None, pins=None):
    """The string for `kind` iff it is approved AND unchanged since approval, else None. `texts` / `pins` default to the module's (tests pass their own)."""
    texts, pins = texts or TEXT, pins or APPROVED_SHA256
    t, p = texts.get(kind), pins.get(kind)
    return t if (isinstance(t, str) and isinstance(p, str) and sha(t) == p) else None


def decision(frame, enabled, texts=None, pins=None):
    """None, or {kind, reply, route, action, why}. EXACT string equality on the frame value: a missing, unknown, differently-cased or non-string value is not a safety turn (the field is an enum; guesses are not made)."""
    if not enabled or not isinstance(frame, dict):
        return None
    kind = frame.get("safety_intent")
    if not isinstance(kind, str) or kind not in KINDS:
        return None
    reply = approved_text(kind, texts, pins)
    if reply is None:
        return None
    return {"kind": kind, "reply": reply, "route": route(kind), "action": "safety", "why": "safety_" + kind}
