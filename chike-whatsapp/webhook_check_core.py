# -*- coding: utf-8 -*-
"""PURE parts of the post-deploy end-to-end webhook check (founder, 2026-12-04; R45). No network, no modal import: tests/test_post_deploy_webhook_check.py plants each limb.

The check runs INSIDE Modal (the `webhook_check` function in modal_whatsapp.py, Secret attached), so the webhook token and the test sender never leave Modal and are never printed. It posts the permanent pair
through the REAL webhook as the test sender, marked CHECK-ONLY (a message id with CHECK_ONLY_PREFIX from a TEST sender: handler_core.is_check_only), so the handler runs the whole pipeline with the sender's real
flags but DISCARDS the draft: nothing is queued, pushed, acked or sent.
"""
# Q2 is deliberately NOT the founder's phone wording "... mmoja zaidi je": that sentence is a held-out v2 message and must not live in product code (tests/test_holdout_v2_frozen.py).
# Same behaviour, different words: a relative follow-up on the stored headcount, 9 + 2 = 11, so SDL applies.
Q1, Q2 = "nna wafanyakazi 9 sdl", "nikiajiri wawili zaidi"
APPS = ("whatsapp", "inference", "core")


# THE ONE NUMBER NORMALIZER is handler_core.normalize_reviewer_number: TEST_SENDERS, the reviewer roster AND this check all use it (founder, 2026-12-04), so a number can never be "a test sender" under one reading
# and not under another. This module deliberately has no second one.


def pick_check_sender(secret_jid, test_hashes, recent_items, hash_of):
    """WHICH SENDER THE CHECK POSTS AS (founder, 2026-12-04). First choice: the number in the Secret, if it hashes to a declared TEST sender. FALLBACK: the sender JID of the MOST RECENT stored draft whose sender IS a
    declared test sender (`recent_items` newest first, each {"sender": jid}); a hash match is then guaranteed because that JID is the very string the handler hashed. The JID never leaves Modal and is never printed:
    this returns it to the caller inside Modal and only the SOURCE label ever goes out. -> (jid, "secret" | "latest_test_draft") or (None, reason)."""
    hashes = set(test_hashes or ())
    if secret_jid and hash_of(secret_jid) in hashes:
        return secret_jid, "secret"
    for it in recent_items or ():
        s = (it or {}).get("sender")
        if isinstance(s, str) and s and hash_of(s) in hashes:
            return s, "latest_test_draft"
    return None, ("no declared test sender and no stored draft from one" if hashes else "no test sender is declared")


def number_diag(jid, known_tails):
    """WHY a check number is not a declared test sender, WITHOUT revealing it: only the digit count and whether its last four digits equal the last four of any sender already seen as a test sender (those four
    digits are already in every stored row). Pure."""
    digits = "".join(c for c in str(jid or "").split("@")[0] if c.isdigit())
    return {"digits": len(digits), "starts_255": digits.startswith("255"), "last4_matches_a_test_sender_row": bool(digits[-4:]) and digits[-4:] in set(known_tails or ())}


def payload(jid, text, msg_id):
    """The Wappfly/bridge delivery shape `handler_core.parse_webhook` reads."""
    return {"event": "messages.received", "data": {"messages": {"key": {"remoteJid": jid, "id": msg_id}, "conversation": text}}}


def verdict(row1, row2, head):
    """-> list of failures (empty = pass). `head` is the short SHA every app must report. The sender must run the FIRST-COHORT config: v2 on, covers ON, phrase OFF."""
    f = []
    for name, row, q, want_text in (("q1", row1, Q1, "wafanyakazi 9"), ("q2", row2, Q2, "wafanyakazi 11")):
        if not isinstance(row, dict):
            f.append(f"{name}: no stored row")
            continue
        if row.get("question") != q:
            f.append(f"{name}: wrong question stored")
        if row.get("answer_path") != "engine:sdl":
            f.append(f"{name}: answer_path {row.get('answer_path')!r}, wanted 'engine:sdl'")
        rep = row.get("reply") or ""
        if "Sina uhakika" in rep or want_text not in rep:
            f.append(f"{name}: reply does not carry {want_text!r} or is a refusal")
        if row.get("check_only") is not True or row.get("supervision") != "check_only_discarded" or row.get("rid"):
            f.append(f"{name}: the row is not a discarded check-only draft (it could have been queued or sent)")
        cv = row.get("core_v2") or {}
        if not cv.get("on"):
            f.append(f"{name}: the sender was not on v2 (core_v2.on false): this check cannot see the v2 path")
        if "phrase_on" not in cv or "covers_gate" not in cv:
            f.append(f"{name}: flags not recorded on the row (phrase_on / covers_gate)")
        elif cv.get("phrase_on") is not False or cv.get("covers_gate") is not True:
            f.append(f"{name}: sender flags are phrase_on={cv.get('phrase_on')!r} covers_gate={cv.get('covers_gate')!r}; the first cohort is phrase OFF, covers ON")
        sb = cv.get("served_by") or {}
        for app in APPS:
            if app == "core" and name == "q2":
                continue                          # the relative follow-up is model-free: no core call, so no core stamp
            if sb.get(app) != head:
                f.append(f"{name}: served_by.{app} = {sb.get(app)!r}, HEAD is {head!r}")
    return f


def scrub(row):
    """Only what the founder asked to see: no sender field of any kind."""
    keep = ("ts", "build", "kind", "question", "reply", "answer_path", "answer_trace", "core_v2", "supervision", "check_only")
    return {k: row.get(k) for k in keep if k in row}
