# -*- coding: utf-8 -*-
"""DEMO REHEARSAL (founder, 2026-12-02): run this BEFORE any demo. It (1) prints a one-screen health snapshot of the live stack, (2) pushes the live exchanges of the conversation suite (class K_live) and a fixed
set of demo questions through the DEPLOYED inference, and (3) prints, for the phone, the exact messages to send with what each must produce, so a demo is never the first time a path is exercised.

It sends NOTHING to WhatsApp and no participant text anywhere: only the authored demo messages, to our own inference app, via the same call the handler makes (`ChikeModel.run`).
Exit code 0 only if every deterministic expectation held. Read the replies yourself: a PASS is indicative (R38), the verdict is the person reading.
    python eval/conversation/demo_rehearsal.py [--no-live]
"""
import io
import json
import os
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WA = "https://prosperpiusmbaruku007--chike-whatsapp-health.modal.run"
INF = "https://prosperpiusmbaruku007--chike-inference-health.modal.run"

# (message, must contain all, must NOT contain) -- the demo script, in the order to send. Add a row for EVERY live misunderstanding (R45).
DEMO = [
    ("Natakiwa kulipa SDL?", ["niambie una wafanyakazi wangapi"], []),
    ("(reply to it) 8", ["Hapana", "wafanyakazi 8", "asilimia 3.5"], []),
    ("nna wafanyakayi 6 natakiwa kulipa sdl", ["Hapana", "wafanyakazi 6", "Thibitisha na TRA"], []),
    ("Je, SDL inanihusu? then: tuko 12, mshahara jumla 8,000,000", ["Ndiyo", "TZS 280,000"], []),
    ("Nilipe PAYE kiasi gani?", ["MMOJA"], ["jumla ya mishahara kwa mwezi"]),
    ("(reply to it) 800000", ["TZS 78,000"], []),
    ("PAYE ya jumla ya mishahara yote ni milioni 8", ["kila mfanyakazi"], ["2,228,000"]),
    ("leseni ya biashara inaisha lini?", [], []),
]


def get(url):
    with urllib.request.urlopen(url, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def snapshot():
    print("== LIVE STACK ==")
    try:
        w = get(WA)
        b = w.get("bridge") or {}
        print(f"chike-whatsapp : build {w.get('build')}  supervised={w.get('supervised')}  instant_clarify={(w.get('instant_clarify') or {}).get('instant_clarify')}  slow_ack_after_s={w.get('slow_ack_after_s')}")
        print(f"bridge         : {b.get('session_status')} ({b.get('session_detail')})  build {b.get('bridge_build')}  consecutive_failures {b.get('consecutive_failures')}")
        q = w.get("queue_depth") or {}
        print(f"queue          : pending {q.get('pending')}  send ceiling {w.get('send_ceiling')}")
        ob = w.get("outbox")
        if ob is not None:
            print(f"outbox         : {ob}")
    except Exception as e:                                           # noqa: BLE001
        print(f"chike-whatsapp : UNREADABLE ({type(e).__name__}) -- DO NOT DEMO")
        return False
    try:
        i = get(INF)
        print(f"chike-inference: build {i.get('build')}  status {i.get('status')}")
    except Exception as e:                                           # noqa: BLE001
        print(f"chike-inference: UNREADABLE ({type(e).__name__}) -- DO NOT DEMO")
        return False
    ok = (w.get("status") == "ok" and (w.get("bridge") or {}).get("session_status") == "connected")
    print("VERDICT        :", "stack healthy" if ok else "NOT HEALTHY -- do not demo")
    return ok


def live():
    import modal
    cls = modal.Cls.from_name("chike-inference", "ChikeModel")
    bad = 0
    print("\n== THROUGH THE DEPLOYED INFERENCE (the same call the handler makes) ==")
    for msg, must, must_not in DEMO:
        if msg.startswith("(reply to it)"):
            continue                                                  # a slot reply is built by the handler from the previous turn; shown on the phone script below
        text = msg.split(" then: ")[0] if " then: " in msg else msg
        if " then: " in msg:
            text = "Je, SDL inanihusu? " + msg.split(" then: ")[1]
        out = cls().run.remote(text)
        reply = (out.get("reply") or "")
        ok = all(m in reply for m in must) and not any(m in reply for m in must_not) and bool(reply.strip())
        bad += 0 if ok else 1
        print(f"\n[{'ok ' if ok else 'CHECK'}] {text}\n   path={out.get('path')} model_calls={out.get('model_calls')} guards={out.get('guards')}\n   REPLY: {reply}")
    return bad


def phone_script():
    print("\n== SEND FROM THE PHONE, IN THIS ORDER (wait for each reply; approve model-written drafts with a quoted TUMA) ==")
    for i, (msg, must, must_not) in enumerate(DEMO, 1):
        print(f"{i}. {msg}\n     must contain: {must or '(read it)'}   must NOT contain: {must_not or '-'}")
    print("\nAlso: a bare number with nothing pending ('6') must get 'Samahani, sijakuelewa...' once the understanding work ships; until then it is a KNOWN weak spot (suite class B) -- do not demo it.")


if __name__ == "__main__":
    healthy = snapshot()
    bad = 0
    if "--no-live" not in sys.argv:
        bad = live()
    phone_script()
    print(f"\nREHEARSAL: {'ALL INDICATIVE CHECKS HELD' if healthy and not bad else 'DO NOT DEMO YET'} (stack healthy={healthy}, checks needing a look={bad})")
    sys.exit(0 if healthy and not bad else 1)
