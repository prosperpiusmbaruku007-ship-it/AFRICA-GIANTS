# -*- coding: utf-8 -*-
"""SCORE THE FOUNDER'S HOLD-OUT (eval/conversation/holdout_founder/holdout_v1.jsonl) against a LIVE system, ONCE per system label. NEVER used for few-shot, prompt tuning or development.
It runs the deployed ChikeModel (the real v15 model and engines), not the offline marker, so fact-path content is real and gradable by a person.
  python eval/core_v2/holdout_run.py v1 <label>   : production `run` with the handler's clarification memory in front (as answer_and_send wires it)
  python eval/core_v2/holdout_run.py v2 <label>   : `run_v2` with the per-conversation session carried between turns
The artifact eval/results/holdout_v1_<system>_<label>.json is written after EVERY turn (R16) and holds every full reply: the type / contains verdicts are INDICATIVE and every reply is read by a person
(R38: an expectation is a gold answer; the figure checks below are the founder's, confirmed against the engines). A second run for the same system+label REFUSES: scoring twice is tuning."""
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import atomic_artifact  # noqa: E402
import run_baseline as RB  # noqa: E402
import cp4_run as C4  # noqa: E402

HO_DIR = os.path.join(REPO, "eval", "conversation", "holdout_founder")
HO_SET = "v1"                                                          # main() sets "v2" when argv[3] == "set2" (the founder's second hold-out); default unchanged
COVERS = False                                                         # run_v2 passes the covers gate only when argv[4] == "covers" (the handler turns it on for v2 senders)
HO = os.path.join(HO_DIR, "holdout_v1.jsonl")
_spec = importlib.util.spec_from_file_location("hc_holdout", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)


_REFUSAL_PHRASES = [p.lower() for p in json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8")).get("refusal_phrases", [])]
assert _REFUSAL_PHRASES, "a refusal detector with no phrases would call every model refusal an answer (R20)"


def refusal_by_the_model(reply):
    """A refusal WRITTEN BY THE MODEL arrives on the fact path; the configured refusal phrases (chike_config.json, R14) identify it. Used only to TYPE a reply for the indicative score."""
    r = (reply or "").lower()
    return any(p in r for p in _REFUSAL_PHRASES)


def v1_type(out):
    got = RB.classify({"path": out.get("path")}, out.get("reply") or "")
    return "OUT_OF_SCOPE" if got == "ANSWER:fact" and refusal_by_the_model(out.get("reply")) else got


def run_v1(conv, model):
    slot, clock, turns = None, 1_000_000.0, []
    for t in conv["turns"]:
        clock += 5
        text, used = t["u"], False
        if slot is not None:
            completed = hc.complete_slot(slot, t["u"]) if hc.slot_fresh(slot, clock) else None
            if completed:
                text, used = completed, True
            slot = None
        out = model.run.remote(text)
        reply = out.get("reply") or ""
        got = v1_type(out)
        if got == "CLARIFY":
            slot = hc.make_slot(text, reply, clock, delivered=True) or None
        turns.append({"u": t["u"], "sent": text if used else None, "expect": t["expect"], "got": got, "path": out.get("path"), "model_calls": out.get("model_calls"), "reply": reply})
    return turns


def run_v2(conv, model):
    sess, turns = None, []
    for t in conv["turns"]:
        out = model.run_v2.remote(t["u"], sess, covers=COVERS)
        if out.get("fallback_v1"):
            turns.append({"u": t["u"], "expect": t["expect"], "got": "CORE_ERROR", "path": None, "reply": str(out.get("error"))})
            continue
        sess = out.get("session")
        got2 = C4.v2_type(out)
        got2 = "OUT_OF_SCOPE" if got2 == "ANSWER:fact" and refusal_by_the_model(out.get("reply")) else got2
        turns.append({"u": t["u"], "expect": t["expect"], "got": got2, "path": out.get("path"), "action": out.get("action"), "model_calls": out.get("model_calls"),
                      "policy": (out.get("v2") or {}).get("policy"), "frame": out.get("frame"), "reply": out.get("reply") or ""})
    return turns


def grade(turn, spec):
    ok_type = RB.type_ok(turn["got"], spec["expect"])
    reply = turn["reply"]
    ok_c = all(c in reply for c in spec.get("contains", []))
    ok_n = not any(c.lower() in reply.lower() for c in spec.get("not_contains", []))
    return {"type_ok": ok_type, "contains_ok": ok_c, "not_contains_ok": ok_n, "indicative_pass": ok_type and ok_c and ok_n}


def main():
    global HO, HO_SET, COVERS
    system, label = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "set2":
        HO_SET = "v2"
        HO = os.path.join(HO_DIR, "holdout_v2.jsonl")
    COVERS = len(sys.argv) > 4 and sys.argv[4] == "covers"
    out_path = os.path.join(REPO, "eval", "results", f"holdout_{HO_SET}_{system}_{label}.json")
    if os.path.exists(out_path):
        raise SystemExit(f"REFUSED: {out_path} exists. The hold-out is scored ONCE per system label; a second run is tuning. Use a new label only for a new system version.")
    import hashlib
    _pin = open(os.path.join(HO_DIR, f"holdout_{HO_SET}.SHA256")).read().split()[0]
    assert hashlib.sha256(open(HO, "rb").read()).hexdigest() == _pin, "the hold-out file differs from its sha256 pin: refusing to score a changed set"
    convs = [json.loads(l) for l in open(HO, encoding="utf-8") if l.strip()]
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    art = {"harness": "holdout_run.py", "system": system, "label": label, "holdout_set": HO_SET, "covers": COVERS, "git_head": os.popen("git rev-parse --short HEAD").read().strip(), "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "holdout_sha256_pin": open(os.path.join(REPO, "eval", "conversation", "holdout_founder", f"holdout_{HO_SET}.SHA256")).read().strip(), "results": []}
    atomic_artifact.write_json(out_path, art, ensure_ascii=False, indent=1)
    for conv in convs:
        try:
            turns = (run_v1 if system == "v1" else run_v2)(conv, model)
        except Exception as e:                                       # noqa: BLE001
            turns = [{"u": t["u"], "expect": t["expect"], "got": "ERROR", "path": None, "reply": f"{type(e).__name__}: {str(e)[:160]}"} for t in conv["turns"]]
        for tr, spec in zip(turns, conv["turns"]):
            tr.update(grade(tr, spec))
        art["results"].append({"id": conv["id"], "note": conv.get("note"), "turns": turns})
        atomic_artifact.write_json(out_path, art, ensure_ascii=False, indent=1)
        print(conv["id"], [(t["got"], t["indicative_pass"]) for t in turns], flush=True)
    n = sum(len(r["turns"]) for r in art["results"])
    p = sum(1 for r in art["results"] for t in r["turns"] if t["indicative_pass"])
    art["summary_indicative"] = {"turns": n, "indicative_pass": p, "note": "INDICATIVE only: every reply is read by a person; the type / contains checks cannot see a wrong base, an invented figure or an unrelated sentence."}
    atomic_artifact.write_json(out_path, art, ensure_ascii=False, indent=1)
    print(f"{system}/{label}: indicative {p}/{n} (every reply to be read by a person)")


if __name__ == "__main__":
    main()
