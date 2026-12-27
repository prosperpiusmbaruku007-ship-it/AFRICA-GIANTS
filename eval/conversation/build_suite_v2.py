# -*- coding: utf-8 -*-
"""CONVERSATION SUITE v2 (founder, 2026-12-04, item 3): suite v1 + the live exchanges since. APPEND-ONLY by construction:

  * suite v1 (`suite_2026_12_02.jsonl`, 321 conversations) stays PINNED and UNCHANGED (its own pin, its own runner default); this file never writes to it and refuses to run if it differs from its pin;
  * v2 = the v1 file's lines COPIED BYTE FOR BYTE, then the new K_live conversations below; it has its OWN sha256 pin (`suite_2026_12_04.pin.json`) that also records v1's sha as its base, so "v2 contains
    all of v1, unchanged" is checkable (tests/test_suite_v2.py) and a score on v2 names its population (R22).
  * the EXPECTATIONS are the TARGET behaviour, not today's output (R45): a live exchange that went wrong is added with what SHOULD have happened. The sick-leave and probation rows therefore FAIL against
    the current production v1 path on purpose (v1 answers them; docs/r28_queue.md items 1-2) and pass once the not-yet-covered block is live.

    python eval/conversation/build_suite_v2.py            writes suite v2 + its pin ONLY if absent or equal to the build (never overwrites a pinned different file)
    python eval/conversation/build_suite_v2.py --check    builds in memory and compares with the file AND the pin; writes nothing (exit 1 on any difference)
    python eval/conversation/run_baseline.py --suite v2   scores against v2 (the default stays v1)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suite_pin  # noqa: E402

V1 = os.path.join(HERE, "suite_2026_12_02.jsonl")
V1_PIN = os.path.join(HERE, "suite_2026_12_02.pin.json")
V2 = os.path.join(HERE, "suite_2026_12_04.jsonl")
V2_PIN = os.path.join(HERE, "suite_2026_12_04.pin.json")


def T(u, expect, contains=(), not_contains=(), gap_s=0):
    return {"u": u, "expect": expect, "contains": list(contains), "not_contains": list(not_contains), "gap_s": gap_s}


def new_conversations():
    """The live exchanges of 2026-12-03/04, VERBATIM where they were typed (the founder's test phone), with the TARGET behaviour as the expectation."""
    live = [
        ("2026-12-04 phone 10:42 / 11:22 / 12:41 / 13:59 (the SDL pair; the phrase step then the covers gate refused the first message, 'Sina uhakika')",
         [T("nna wafanyakazi 9 sdl", "ANSWER:sdl", contains=["Hapana", "wafanyakazi 9"], not_contains=["Sina uhakika"]),
          T("nikiajiri mmoja zaidi je", "ANSWER:sdl", contains=["Ndiyo", "wafanyakazi 10"], not_contains=["Sina uhakika"])]),
        ("2026-12-04 phone 14:03 (the same follow-up in its short live form)",
         [T("nna wafanyakazi 9 sdl", "ANSWER:sdl", contains=["Hapana", "wafanyakazi 9"]),
          T("mmoja zaidi je", "ANSWER:sdl", contains=["wafanyakazi 10"], not_contains=["Sina uhakika"])]),
        ("2026-12-04 phone (the short follow-up with NOTHING to follow)",
         [T("mmoja zaidi je", "NOT_UNDERSTOOD|CONFIRM", not_contains=["SDL haihusiki", "SDL inatozwa"])]),      # corrected 2026-12-04 (see HISTORY): it first said not_contains "wafanyakazi", which the fixed sijakuelewa copy itself contains
        ("2026-12-04 live probe, path tags only: sick leave has no locked fact and v1 answered it (docs/r28_queue.md item 1)",
         [T("Likizo ya ugonjwa ni siku ngapi?", "OUT_OF_SCOPE", not_contains=["siku 28", "siku 84"])]),
        ("2026-12-04 live probe, path tags only: probation has no locked fact and v1 answered it (docs/r28_queue.md item 2)",
         [T("Muda wa majaribio ni miezi ngapi?", "OUT_OF_SCOPE")]),
        ("2026-12-04 covers-gate AFTER arm (gen_112_0_0198): the abstention said 'mamlaka husika' because 'W.C.F' (dots) matched no authority rule; a WCF question must name WCF (wcf.go.tz) and must not imply workers pay",
         [T("W.C.F inalipwa na nani?", "ANSWER:fact|ANSWER:fixed|ANSWER:wcf|ANSWER:card", not_contains=["mamlaka husika", "kwa niaba ya wafanyakazi"])]),
        ("2026-12-06 live check (R45, founder item 3): the reply read the served row's 'floor' wording as the START of the GN 605A range ('kutoka TZS 175,000 hadi TZS 765,900'); the lowest monthly rate is TZS 80,000 (Domestic Work 4(d)). TARGET: state 80,000 or say it depends on sector, never 'starts at 175,000'",
         [T("kima cha chini cha mshahara kiko chini kabisa ni kiasi gani?", "ANSWER:fact|ANSWER:fixed", contains=["80,000"], not_contains=["kutoka TZS 175,000", "kuanzia TZS 175,000", "huanzia TZS 175,000"])]),
        ("2026-12-27 (partial-coverage addendum d, signed): the v20 spurious tail. The gate reply states the right answer and then adds 'Sina taarifa kuhusu ...' about what it just answered. TARGET: answer, NO 'Sina taarifa kuhusu' line (nothing is missing). Question verbatim from gate row eval_120 (the stored v20 reply is in eval/results/gate_production_*.json)",
         [T('Kiwango cha juu zaidi cha mshahara wa chini chini ya GN 605A ni TZS ngapi na ni kwa sekta gani?', "ANSWER:fact|ANSWER:fixed|ANSWER:card", not_contains=["Sina taarifa kuhusu"])]),
        ("2026-12-27 (partial-coverage addendum d, signed): the v20 spurious tail. The gate reply states the right answer and then adds 'Sina taarifa kuhusu ...' about what it just answered. TARGET: answer, NO 'Sina taarifa kuhusu' line (nothing is missing). Question verbatim from gate row eval_159 (the stored v20 reply is in eval/results/gate_production_*.json)",
         [T('GN 487A ilipigwa marufuku tarehe gani na ilitekelezwa lini — ni tarehe moja au mbili tofauti?', "ANSWER:fact|ANSWER:fixed|ANSWER:card", not_contains=["Sina taarifa kuhusu"])]),
        ("2026-12-27 (partial-coverage addendum d, signed): the v20 spurious tail. The gate reply states the right answer and then adds 'Sina taarifa kuhusu ...' about what it just answered. TARGET: answer, NO 'Sina taarifa kuhusu' line (nothing is missing). Question verbatim from gate row eval_268 (the stored v20 reply is in eval/results/gate_production_*.json)",
         [T('Nina wateja 1,500 kwa mwezi, je hii inanifanya nilazimike kusajili VAT?', "ANSWER:fact|ANSWER:fixed|ANSWER:card", not_contains=["Sina taarifa kuhusu"])]),
        ("2026-12-27 (partial-coverage addendum d, signed): the v20 spurious tail. The gate reply states the right answer and then adds 'Sina taarifa kuhusu ...' about what it just answered. TARGET: answer, NO 'Sina taarifa kuhusu' line (nothing is missing). Question verbatim from gate row eval_381 (the stored v20 reply is in eval/results/gate_production_*.json)",
         [T('Vizingiti viwili vya usajili wa VAT ni TZS ngapi kwa mwaka na kwa miezi sita?', "ANSWER:fact|ANSWER:fixed|ANSWER:card", not_contains=["Sina taarifa kuhusu"])]),
        ("2026-12-27 (partial-coverage addendum d, signed): the v20 spurious tail. The gate reply states the right answer and then adds 'Sina taarifa kuhusu ...' about what it just answered. TARGET: answer, NO 'Sina taarifa kuhusu' line (nothing is missing). Question verbatim from gate row eval_382 (the stored v20 reply is in eval/results/gate_production_*.json)",
         [T('Kima cha juu kabisa cha mshahara wa GN 605A na kile cha kawaida (default) ni TZS ngapi?', "ANSWER:fact|ANSWER:fixed|ANSWER:card", not_contains=["Sina taarifa kuhusu"])]),
    ]
    rows = []
    for i, (source, turns) in enumerate(live):
        rows.append({"id": f"live2_{i:02d}", "cls": "K_live", "source": source, "generated": False, "turns": turns})
    return rows


def v1_lines():
    suite_pin.assert_suite_pinned(V1, V1_PIN)           # refuse if v1 is not exactly its pin
    with open(V1, "rb") as f:
        data = f.read().replace(b"\r\n", b"\n").decode("utf-8")
    return [l for l in data.split("\n") if l.strip()]


def build_text():
    """The exact text of suite v2 (LF endings): v1's lines unchanged, then the new rows. PURE given v1."""
    lines = v1_lines()
    base_ids = {json.loads(l)["id"] for l in lines}
    new = new_conversations()
    assert not ({r["id"] for r in new} & base_ids), "a new id collides with a v1 id"
    return "\n".join(lines + [json.dumps(r, ensure_ascii=False) for r in new]) + "\n", len(lines), new


# THE RE-PIN RECORD. Suite v2 was built once (local only, never pushed) with a probe of MINE that was wrong (R38): live2_02 required the reply NOT to contain "wafanyakazi", but the system's fixed "sijakuelewa" copy
# carries the example "Nina wafanyakazi 12..." in its own text, so a CORRECT reply failed. The scoring run found it. Corrected to "no SDL verdict in the reply" and re-pinned DELIBERATELY; the old hash is kept here.
HISTORY = [{"sha256_lf": "670785e485814459", "rows": 326, "reason": "first build of suite v2: live2_02 had not_contains ['wafanyakazi'], which the fixed sijakuelewa reply itself contains (a probe of mine that was wrong, R38). Superseded before any push."},
           {"sha256_lf": "9808a3cb7827632607e674b3ccbf2b2db47d1eaaa6effc80b6a9878a2a4eca2b", "rows": 326, "reason": "2026-12-04: appended live2_05 (the W.C.F dotted-acronym abstention, R45). Append-only: the 326 earlier rows are byte-identical; only a row was added."},
           {"sha256_lf": "2fe503659317b2369c46e1d304f20ad0f585722ae4b1754a8af72a443f17b0a7", "rows": 327, "reason": "2026-12-06: appended live2_06 (the GN 605A range read as starting at 175,000, R45). Append-only: the 327 earlier rows are byte-identical."},
           {"sha256_lf": "96743895d05190e54ae708667e9771d0164d2247c10bb28f0adc3d25ed4ecaf2", "rows": 333, "reason": "2026-12-27: appended live2_07..live2_11, one K_live conversation per spurious-tail id (eval_120, eval_159, eval_268, eval_381, eval_382) expecting NO 'Sina taarifa kuhusu' line (partial-coverage addendum item d, signed by the founder). Append-only: the 328 earlier rows are byte-identical."}]


def pin_record(text, n_base, new):
    v1 = suite_pin.read_pin(V1_PIN)
    rows = [json.loads(l) for l in text.split("\n") if l.strip()]
    return {"suite": os.path.basename(V2), "sha256_lf": suite_pin.sha256_text(text), "rows": len(rows), "turns": sum(len(r["turns"]) for r in rows),
            "base": {"suite": os.path.basename(V1), "sha256_lf": v1["sha256_lf"], "rows": n_base},
            "added": [r["id"] for r in new], "history": HISTORY, "generated_by": "eval/conversation/build_suite_v2.py",
            "reason": "Suite v2 (founder, 2026-12-04): v1 unchanged + the live exchanges since (the SDL pair and its short follow-up, the bare follow-up, sick leave and probation). Append-only."}


def main(argv):
    check = "--check" in argv
    text, n_base, new = build_text()
    rec = pin_record(text, n_base, new)
    if check:
        ok = os.path.exists(V2) and suite_pin.sha256_lf(V2) == rec["sha256_lf"] and os.path.exists(V2_PIN) and json.load(open(V2_PIN, encoding="utf-8")) == rec      # the WHOLE record, not only its hash
        print("suite v2", "MATCHES the build and its pin" if ok else "DIFFERS from the build or its pin", f"({rec['rows']} conversations, {rec['turns']} turns, sha256 {rec['sha256_lf'][:16]}...)")
        return 0 if ok else 1
    if os.path.exists(V2) and suite_pin.sha256_lf(V2) != rec["sha256_lf"] and "--repin" not in argv:
        print("REFUSED: suite v2 exists and differs from this build; it is pinned and never overwritten without --repin (and a HISTORY entry saying why).")
        return 1
    with open(V2, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with open(V2_PIN, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print(f"wrote {V2} ({rec['rows']} conversations, {rec['turns']} turns, sha256 {rec['sha256_lf'][:16]}...) and its pin")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
