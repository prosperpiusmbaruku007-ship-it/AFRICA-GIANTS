# -*- coding: utf-8 -*-
"""V2 DEMO REHEARSAL / CP5 LIVE CHECK (founder, 2026-12-02). Drives the DEPLOYED stack: chike-inference `ChikeModel.run_v2` (which calls the deployed chike-core Qwen for UNDERSTANDING only),
with a session carried between turns exactly as the handler carries it. Authored messages only: no participant text, nothing is sent to WhatsApp, and the founder's hold-out is never used here.

Each exchange has deterministic expectations (reply type / route / exact fixed copy / a figure the engine computes) AND the reply is printed in full: a PASS is indicative (R38); the verdict is the person reading.
NEGATIVE controls prove the change is not over-broad: a self-contained question still goes through the existing path, an opener WITH context is still a follow-up, and v1 (`run`, what real participants get) is unchanged.
The artifact is written after EVERY exchange (a dropped link costs one row, not the run). Exit 0 only if every expectation held.
    python eval/conversation/demo_rehearsal_v2.py"""
import io
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
from chike import clarification as C  # noqa: E402
sys.path.insert(0, HERE)
from live_entry import run_like_handler  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "core_cp5_rehearsal_v2.json")


def E(**kw):
    return kw


# (id, kind, [(message, expectation)...]); kind: "v2" -> run_v2 with the session carried; "v1" -> ChikeModel.run (what real participants get)
EXCHANGES = [
    ("bare_fragment_no_context", "v2", [("ndiyo", E(reply=C.V2_NOT_UNDERSTOOD, path=C.V2_ROUTE_NOT_UNDERSTOOD, model_calls=0))]),
    ("bare_amount_no_context", "v2", [("TZS 500,000", E(reply=C.V2_NOT_UNDERSTOOD, path=C.V2_ROUTE_NOT_UNDERSTOOD, model_calls=0))]),
    ("opener_menu_then_choice", "v2", [("na NSSF je?", E(reply=C.topic_menu_text("nssf"), path=C.V2_ROUTE_TOPIC_MENU, model_calls=0)),
                                       ("2", E(not_path=C.V2_ROUTE_TOPIC_MENU, not_path2=C.V2_ROUTE_NOT_UNDERSTOOD, reads=True))]),
    ("sdl_typo_headcount", "v2", [("nna wafanyakayi 6 natakiwa kulipa sdl", E(contains=["Hapana", "wafanyakazi 6"]))]),
    ("sdl_ask_then_count", "v2", [("Je, SDL inanihusu?", E(path="engine:sdl:ask")), ("6", E(contains=["Hapana", "wafanyakazi 6"], pending_used=True))]),
    ("sdl_correction", "v2", [("Nina wafanyakazi 4, SDL inanihusu?", E(contains=["Hapana"])), ("sorry nimekosea, ni 12", E(contains=["Ndiyo", "wafanyakazi 12"]))]),
    ("paye_then_followup", "v2", [("PAYE ya mshahara wa 800000 ni ngapi?", E(contains=["78,000"])), ("na NSSF yake?", E(not_path=C.V2_ROUTE_NOT_UNDERSTOOD, not_path2=C.V2_ROUTE_TOPIC_MENU, reads=True))]),
    ("paye_total_payroll", "v2", [("PAYE ya jumla ya mishahara yote ni milioni 8", E(contains=["kila mfanyakazi"], not_contains=["2,228,000"]))]),
    ("small_talk", "v2", [("asante", E(reply=C.V2_SMALLTALK["thanks"] if hasattr(C, "V2_SMALLTALK") else None, path=C.V2_ROUTE_SMALLTALK, model_calls=0))]),
    ("privacy_meta", "v2", [("ulipata wapi namba yangu ya simu?", E(reply=C.V2_PRIVACY, path=C.V2_ROUTE_PRIVACY, model_calls=0))]),
    ("repair_meta", "v2", [("sikuelewi, rudia kwa urahisi", E(reply=C.V2_REPAIR, path=C.V2_ROUTE_REPAIR, model_calls=0))]),
    # ---- NEGATIVE CONTROLS: must behave as before ----
    ("NEG_self_contained_question_still_answered", "v2", [("leseni ya biashara inaisha lini?", E(not_path=C.V2_ROUTE_NOT_UNDERSTOOD, not_path2=C.V2_ROUTE_TOPIC_MENU, contains=["miezi 12"], reads=True))]),   # POSITIVE limb: the correct reply names '30 Juni' to REJECT it ("si 30 Juni"), so a not_contains on the old value fails the better answer (R20 mention-vs-assertion; run 1 of this harness failed on exactly that)
    ("NEG_opener_with_context_is_a_followup_not_a_menu", "v2", [("PAYE ya mshahara wa 800000 ni ngapi?", E(contains=["78,000"])), ("vipi kuhusu NSSF?", E(not_path=C.V2_ROUTE_TOPIC_MENU, reads=True))]),
    ("NEG_v1_unchanged_for_real_participants", "v1", [("Natakiwa kulipa SDL?", E(contains=["niambie una wafanyakazi wangapi"], not_path=C.V2_ROUTE_TOPIC_MENU)),
                                                      ("na NSSF je?", E(not_path=C.V2_ROUTE_TOPIC_MENU, not_path2=C.V2_ROUTE_NOT_UNDERSTOOD, reads=True))]),
]


def check(exp, out):
    """-> list of failures (empty = every deterministic expectation held)."""
    fails = []
    reply, path = out.get("reply") or "", out.get("path") or ""
    if "reply" in exp and exp["reply"] is not None and reply != exp["reply"]:
        fails.append("reply is not the exact fixed copy")
    if "path" in exp and path != exp["path"]:
        fails.append(f"path {path!r} != {exp['path']!r}")
    for k in ("not_path", "not_path2"):
        if k in exp and path == exp[k]:
            fails.append(f"path is {path!r}, which this exchange must NOT take")
    if "model_calls" in exp and out.get("model_calls") != exp["model_calls"]:
        fails.append(f"model_calls {out.get('model_calls')!r} != {exp['model_calls']!r}")
    for s in exp.get("contains", []):
        if s not in reply:
            fails.append(f"reply lacks {s!r}")
    for s in exp.get("not_contains", []):
        if s in reply:
            fails.append(f"reply contains {s!r}")
    if exp.get("pending_used") and not (out.get("v2") or {}).get("pending_used"):
        fails.append("the pending question was not used")
    if out.get("fallback_v1"):
        fails.append("v2 FELL BACK to v1 (core error): " + str(out.get("error"))[:100])
    if out.get("error") and not out.get("reply"):
        fails.append("error: " + str(out.get("error"))[:100])
    return fails


def main():
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    rows, all_ok = [], True
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for xid, kind, turns in EXCHANGES:
        session, tr = None, []
        for msg, exp in turns:
            t0 = time.time()
            try:
                out = run_like_handler(model, msg, session) if kind == "v2" else model.run.remote(msg)
            except Exception as e:                                   # noqa: BLE001
                out = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
            dt = time.time() - t0
            if kind == "v2" and isinstance(out, dict) and out.get("session") is not None:
                session = out["session"]
            fails = check(exp, out if isinstance(out, dict) else {"error": str(out)})
            ok = not fails
            all_ok &= ok
            tr.append({"message": msg, "ok": ok, "failures": fails, "seconds": round(dt, 1), "path": out.get("path"), "action": out.get("action"), "model_calls": out.get("model_calls"),
                       "policy": (out.get("v2") or {}).get("policy"), "reply": out.get("reply"), "read_by_a_person": bool(exp.get("reads"))})
            print(f"\n[{xid}] {'PASS' if ok else 'FAIL'}  ({dt:.1f}s)  path={out.get('path')} action={out.get('action')} model_calls={out.get('model_calls')} policy={(out.get('v2') or {}).get('policy')}")
            print(f"  > {msg}")
            print("  < " + (out.get("reply") or "").replace("\n", "\n    "))
            for f in fails:
                print("  !! " + f)
        rows.append({"id": xid, "kind": kind, "turns": tr})
        with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:                  # written after EVERY exchange
            json.dump({"harness": "demo_rehearsal_v2.py", "started": started, "complete": False, "all_expectations_held": None, "exchanges": rows}, f, ensure_ascii=False, indent=1)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"harness": "demo_rehearsal_v2.py", "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "complete": True, "all_expectations_held": all_ok,
                   "exchanges": rows}, f, ensure_ascii=False, indent=1)
    print("\nALL DETERMINISTIC EXPECTATIONS HELD" if all_ok else "\nSOME EXPECTATIONS FAILED (see !! lines)")
    print("Rows marked read_by_a_person need YOUR reading: the verdict on content is the person reading the reply.")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
