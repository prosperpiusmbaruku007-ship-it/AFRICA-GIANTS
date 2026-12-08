# -*- coding: utf-8 -*-
"""PROPOSAL (founder 2026-12-08, Part 2 items 5-6): SHORT system prompts for training AND production. NOT wired anywhere until the founder approves: build_dataset still uses frame.build_messages_adapter / phrase.build_messages.

Why short: the measured breakdown (datasets/qwen17/token_breakdown.json) shows the UNDERSTAND system prompt is ~1,748 tokens, byte-identical in all 7,282 understand rows (88% of each such row); the ANSWER prompt is ~270. The rule lists are what the 13k rows now teach.
What is kept: identity, the output format (field names and enum values, generated FROM the production schema so the two cannot drift), and the one anti-fabrication rule per prompt. What is dropped: the long rule lists.

    python scripts/qwen17/short_prompts.py        # re-renders train.jsonl with the short prompts (no rebuild), prints before/after tokens and the projections
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)


def frame_short_system():
    from chike.core_v2 import frame as F
    p = F.SCHEMA_V2["properties"]
    en = lambda k: "|".join(p[k]["enum"])                                                    # noqa: E731
    return (
        "Wewe ni sehemu ya kuelewa ujumbe ya Chike, msaidizi wa kodi na kazi Tanzania. Soma ujumbe MPYA wa mtumiaji (ukitumia mazungumzo ya awali) na utoe JSON ya fremu tu. Usijibu swali.\n"
        "Sehemu: topic, task, ask_type, slots{employee_count,salary_one_employee,payroll_total,amount}, missing, is_followup, is_correction, is_smalltalk, is_out_of_scope, multi_topics, confidence, meta_intent, "
        "qualifier, jurisdiction, numbers_raw, dates_raw, multi_part, parts, safety_intent, card_id.\n"
        f"topic: {en('topic')}\ntask: {en('task')}\nask_type: {en('ask_type')}\nconfidence: {en('confidence')}\nmeta_intent: {en('meta_intent')}\njurisdiction: {en('jurisdiction')}\nsafety_intent: {en('safety_intent')}\n"
        "slots: nambari alizotaja mtumiaji mwenyewe TU; vinginevyo null.")


PHRASE_SHORT = (
    "Wewe ni mwandishi wa majibu ya Chike, msaidizi wa kodi na kazi Tanzania. Jibu kwa Kiswahili kwa kutumia UKWELI ULIOTHIBITISHWA tu; usiongeze nambari wala jina lisilo kwenye ukweli. "
    "Toa JSON {\"covers\": true au false, \"answer\": \"...\"}. Kama ukweli haujibu swali: covers = false na answer = \"\".")


def rewrite(src, dst, frame_sys, phrase_sys):
    n = 0
    with io.open(src, encoding="utf-8") as f, io.open(dst, "w", encoding="utf-8", newline="\n") as g:
        for l in f:
            if not l.strip():
                continue
            r = json.loads(l)
            r["messages"][0]["content"] = frame_sys if r["kind"] == "understand" else phrase_sys
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import measure_tokens as MT
    from transformers import AutoTokenizer
    import tempfile
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-14B")
    fs = frame_short_system()
    print("FRAME SHORT (%d chars):\n%s\n\nPHRASE SHORT (%d chars):\n%s\n" % (len(fs), fs, len(PHRASE_SHORT), PHRASE_SHORT))
    src = os.path.join(REPO, "datasets", "qwen17", "train.jsonl")
    tmp = os.path.join(tempfile.gettempdir(), "train_shortprompt.jsonl")
    rewrite(src, tmp, fs, PHRASE_SHORT)
    before, after = MT.measure(src, tok), MT.measure(tmp, tok)
    out = {"before": before, "after": after}
    io.open(os.path.join(REPO, "datasets", "qwen17", "token_breakdown_short_prompt.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1))
    for k in ("understand", "answer", "ALL"):
        print("%-10s system %6.0f -> %5.0f | total/row %6.0f -> %5.0f" % (k, before[k]["system"], after[k]["system"], before[k]["total"], after[k]["total"]))
    print("tokens per epoch: %d -> %d  (%.1f%% fewer)" % (before["_total_tokens"], after["_total_tokens"], 100 * (1 - after["_total_tokens"] / before["_total_tokens"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
