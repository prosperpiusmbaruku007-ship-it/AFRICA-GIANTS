# -*- coding: utf-8 -*-
"""POST-DEPLOY END-TO-END WEBHOOK CHECK (founder, 2026-12-04; R45). After any deploy that touches the answer path, push the permanent pair through the REAL webhook exactly as the bridge does, as the test
sender, and read the STORED rows: "nna wafanyakazi 9 sdl" must be answered by the engine (never "Sina uhakika") and the follow-up "nikiajiri mmoja zaidi je" must apply 9 + 1 = 10.

Born of two phone failures (10:42, 11:22) that a harness calling `run_v2` directly did not reproduce: it bypassed the handler, which decides the flags (the phrase step, the covers gate) from the SENDER's
lists. This goes through the handler, so the sender's real flags apply.

NEEDS (environment, never printed, never in the repo):
    CHIKE_WEBHOOK_TOKEN   the chike-whatsapp Modal Secret's WEBHOOK_TOKEN (founder-only)
    CHIKE_TEST_SENDER     the test phone, digits or a JID (the founder's test phone, on CORE_V2_SENDERS)
Missing either -> exit 2, "NOT RUN" (cannot evaluate is not passed).

SIDE EFFECTS, stated: the handler is supervised, so each reply is HELD as a draft for the reviewer roster (they get the usual push) and reaches the phone only if a reviewer approves it. Nothing is auto-sent.
Never pipe this (the artifact is written after every step; read the file). Output carries no sender field and no number.
    python scripts/post_deploy_webhook_check.py  ->  eval/results/post_deploy_webhook_check_<date>.json"""
import datetime
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEBHOOK = "https://prosperpiusmbaruku007--chike-whatsapp-webhook.modal.run"
Q1, Q2 = "nna wafanyakazi 9 sdl", "nikiajiri mmoja zaidi je"
APPS = ("whatsapp", "inference", "core")
POLL_S, TIMEOUT_S = 5, 480            # chike-core can be cold (~2 min); a held draft is stored as soon as the model returns


def sender_jid(raw):
    d = "".join(c for c in str(raw or "").split("@")[0] if c.isdigit())
    return d + "@s.whatsapp.net" if 7 <= len(d) <= 15 else None


def payload(jid, text, msg_id):
    """The Wappfly/bridge delivery shape `handler_core.parse_webhook` reads."""
    return {"event": "messages.received", "data": {"messages": {"key": {"remoteJid": jid, "id": msg_id}, "conversation": text}}}


def verdict(row1, row2, head):
    """Pure. -> list of failures (empty = pass). `head` is the short SHA every app must report."""
    f = []
    for name, row, q, want_text in (("q1", row1, Q1, "wafanyakazi 9"), ("q2", row2, Q2, "wafanyakazi 10")):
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
        cv = row.get("core_v2") or {}
        if not cv.get("on"):
            f.append(f"{name}: the sender was not on v2 (core_v2.on false): this check cannot see the v2 path")
        if "phrase_on" not in cv or "covers_gate" not in cv:
            f.append(f"{name}: flags not recorded on the row (phrase_on / covers_gate)")
        sb = cv.get("served_by") or {}
        for app in APPS:
            if app == "core" and name == "q2":
                continue                          # the relative follow-up is model-free: no core call, so no core stamp
            if sb.get(app) != head:
                f.append(f"{name}: served_by.{app} = {sb.get(app)!r}, HEAD is {head!r}")
    return f


def scrub(row):
    keep = ("ts", "build", "kind", "question", "reply", "answer_path", "answer_trace", "core_v2", "supervision", "send_state")
    return {k: row.get(k) for k in keep if k in row}


def _find_row(D, tail, q, since_iso):
    for k in sorted(D.keys(), reverse=True)[:200]:
        r = D[k]
        if r.get("kind") == "question" and r.get("question") == q and r.get("sender_tail") == tail and (r.get("ts") or "") >= since_iso:
            return r
    return None


def main():
    token, raw = os.environ.get("CHIKE_WEBHOOK_TOKEN", ""), os.environ.get("CHIKE_TEST_SENDER", "")
    jid = sender_jid(raw)
    if not token or not jid:
        print("NOT RUN: set CHIKE_WEBHOOK_TOKEN and CHIKE_TEST_SENDER in the environment. This is NOT a pass.")
        return 2
    import modal
    D = modal.Dict.from_name("chike-transcripts-kv")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    tail = jid.split("@")[0][-4:]
    out = os.path.join(REPO, "eval", "results", f"post_deploy_webhook_check_{datetime.date.today().isoformat()}.json")
    art = {"head": head, "steps": []}
    rows = []
    for q in (Q1, Q2):
        since = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        body = json.dumps(payload(jid, q, "CHK" + str(int(time.time() * 1000)))).encode()
        req = urllib.request.Request(WEBHOOK + "?" + urllib.parse.urlencode({"token": token}), data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=120) as r:
            status = json.loads(r.read().decode("utf-8", "replace")).get("status")
        row, t0 = None, time.time()
        while row is None and time.time() - t0 < TIMEOUT_S:
            time.sleep(POLL_S)
            row = _find_row(D, tail, q, since)
        rows.append(row)
        art["steps"].append({"q": q, "webhook_status": status, "waited_s": round(time.time() - t0), "row": scrub(row) if row else None})
        json.dump(art, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fails = verdict(rows[0], rows[1], head)
    art["failures"] = fails
    json.dump(art, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s in art["steps"]:
        r = s["row"] or {}
        print(f"Q: {s['q']} | webhook {s['webhook_status']} | path {r.get('answer_path')} | served_by {(r.get('core_v2') or {}).get('served_by')}\n  R: {(r.get('reply') or '')[:200]}")
    print("PASS" if not fails else "FAIL: " + "; ".join(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
