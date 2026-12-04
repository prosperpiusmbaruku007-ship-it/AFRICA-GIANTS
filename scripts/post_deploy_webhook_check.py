# -*- coding: utf-8 -*-
"""POST-DEPLOY END-TO-END WEBHOOK CHECK (founder, 2026-12-04; R45) - a permanent step after any deploy that touches the answer path.

It calls the DEPLOYED `post_deploy_check` function of the chike-whatsapp app (the code being verified), which runs INSIDE Modal with the app's Secret attached: the webhook token and the test sender are read there
and never reach this machine, this shell or any output. Inside Modal it posts "nna wafanyakazi 9 sdl" then "nikiajiri wawili zaidi" (9 + 2 = 11) through the REAL webhook as the test sender, marked CHECK-ONLY (the handler
runs the whole pipeline with the sender's real flags, then DISCARDS the draft: nothing queued, pushed, acked or sent), and reads the stored rows. Only the verdict and scrubbed stored-row fields come back.

The sender: the number in the Secret key CHECK_TEST_SENDER if it hashes to a declared TEST sender, else (FALLBACK, founder 2026-12-04) the sender JID of the most recent stored draft from a declared test sender; that JID stays inside Modal
and is never printed, only its SOURCE ('secret' / 'latest_test_draft') is. Neither available -> "NOT RUN", exit 2: cannot evaluate is not passed.
Never pipe this; it writes eval/results/post_deploy_webhook_check_<date>.json and prints the same rows.
    python scripts/post_deploy_webhook_check.py"""
import datetime
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def render(res):
    lines = []
    for s in res.get("steps") or []:
        r = s.get("row") or {}
        cv = r.get("core_v2") or {}
        lines.append(f"Q: {s['q']} | webhook {s.get('webhook_status')} | waited {s.get('waited_s')}s | answer_path {r.get('answer_path')} | phrase_on {cv.get('phrase_on')} | covers_gate {cv.get('covers_gate')}"
                     f" | served_by {cv.get('served_by')}\n  R: {(r.get('reply') or '')[:240]}")
    if res.get("sender_source"):
        lines.append(f"check sender source: {res['sender_source']}")
    v = res.get("verdict")
    lines.append(v if v != "FAIL" else "FAIL: " + "; ".join(res.get("failures") or []))
    if v == "NOT RUN":
        lines.append(res.get("reason", ""))
        if res.get("diag"):
            lines.append(f"diagnostic (no number shown): {res['diag']}")
    return "\n".join(lines)


def exit_code(res):
    return {"PASS": 0, "FAIL": 1}.get((res or {}).get("verdict"), 2)


def main():
    import modal
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    res = modal.Function.from_name("chike-whatsapp", "post_deploy_check").remote(head)
    out = os.path.join(REPO, "eval", "results", f"post_deploy_webhook_check_{datetime.date.today().isoformat()}.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(render(res))
    return exit_code(res)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
