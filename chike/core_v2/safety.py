# -*- coding: utf-8 -*-
"""THE IMMEDIATE SAFETY REPLY (founder, 2026-12-09; amendment of the R7 reading 2026-12-06, CLAUDE.md Section 13). When the understanding frame says `safety_intent` is exactly `emergency` or `self_harm`, the turn ENDS with ONE fixed
Swahili string: no tax content, no model-written text, no acknowledgement, no review hold. The handler sends it at once and alerts the reviewers (chike-whatsapp/handler_core.safety_reply_verdict, a dual-file copy of the table below).

THE NUMBERS. Only 112 (police emergency), 114 (fire), 115 (ambulance) and 116 (child helpline, free, 24 hours). Source: the TCRA National Numbering Plan, recorded in sources/safety_numbers_manifest.json; 112/114/115/116 are also in the
Police site's own emergency-numbers list read 2026-12-05. NO adult suicide hotline is named: none is verified. The strings make no claim about confidentiality and none about what a service will do.

THE STRINGS ARE DRAFTS UNTIL THE FOUNDER APPROVES THEM. `APPROVED_SHA256` holds the sha256 of each approved string (None = not approved yet). With a None pin, or a text that no longer hashes to its pin, `decision()` returns None and the
turn goes the normal way: a draft can never be sent, and an approved string can never change without a visible pin change. INERT BEFORE THE ADAPTER: it reads the frame only when the adapter-prompts flag is on (the adapter's prompt is what
names the field), so today's v1 frame, which has no such field, can never reach it."""
import hashlib

KINDS = ("emergency", "self_harm")
VERIFIED_NUMBERS = ("112", "114", "115", "116")

TEXT = {
    "emergency": "Hii inaonekana ni dharura. Piga sasa: Polisi 112, Gari ya wagonjwa 115, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada.",
    "self_harm": "Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 112 au 115, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku.",
}
APPROVED_SHA256 = {"emergency": None, "self_harm": None}          # filled ONLY by an edit that records the founder's approval of the exact text (docs/safety_reply_strings.md)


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
