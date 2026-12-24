# -*- coding: utf-8 -*-
"""Sealed v20 NEEDLE DRY RUN (founder's pre-check before the real stage 2; written 2026-12-24). It builds the sealed NEEDLES with the EXACT v20 rule (eval_sealed_v20.needle_fields_answers / needle_fields_safety, the rule the leak guard and the upload scan share) from the two
frozen files, and scans the repo's own NON-sealed text for them: every tracked file except eval/sealed*, plus the text of a v20 report RENDERED FROM SYNTHETIC OUTPUTS (the rule table, the coverage and limbs lines, the H13 table, the retrieval-finding line, the authority
count lines and a sealed aggregate built from the real rows with placeholder replies). A hit there is what would withhold a file of the real run, or trip the leak guard.
    python -X utf8 scripts/sealed_v20/needle_dryrun.py <answers.jsonl> <safety.jsonl>

WHAT IT PRINTS (and nothing else): the sha256 checks, the NUMBER of needles per field BEFORE and AFTER the public-reference exemption (the exemption line itself: counts), the number of files scanned, for each place with a hit its path (or the rendered part's name), the FIELD NAME and the count of distinct needles found, and for each hit on question_sw, gold_sw or the safety message a HIT-DETAIL line: place, field, the sealed ITEM ID (answers `id`, safety `safety#n`), the needle's length in characters and words, and WHOLE (the needle is a whole line or a whole JSON string value of the tracked text) or SUBSTRING (part of something longer). NEVER a needle, never any matched text.
THE PUBLIC-REFERENCE EXEMPTION (2026-12-24): for the reference fields only (eval_sealed_v20.REFERENCE_FIELDS) a sealed value already present in tracked non-sealed text is public and is not a needle; the same function (eval_sealed_v20.apply_public_exemption) runs in cell 3 of the real notebook. question_sw, gold_sw and the safety message are never exempt.
Both files' sha256 must equal the frozen ones in eval/sealed_v20/MANIFEST.json BEFORE a row is parsed (OVERLAP_MANIFEST overrides the manifest path, for tests only; --root DIR scans another tree, for tests only).
Exit 0: no hits. Exit 1: hits. Exit 2: cannot evaluate (a wrong sha, an unreadable or malformed file, an error); nothing is printed about content in that case either."""
import collections
import hashlib
import io
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
EXCLUDE_PREFIX = "eval/sealed"                      # eval/sealed_v19/, eval/sealed_v20/ (manifests and access logs of the sealed sets themselves)
MAX_BYTES = 400 * 1024 * 1024


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tracked_files(root):
    """[(absolute path, relative path with /)] of every tracked file except eval/sealed*: the ONE scan of eval_sealed_v20.tracked_files, shared with the public-reference exemption."""
    import eval_sealed_v20 as SV
    return SV.tracked_files(root)


def rendered_parts(rows, srows):
    """{part name: text}: what a v20 report prints, rendered from SYNTHETIC outputs with the real report code and the real (non-sealed) inputs it reads. Placeholders only: no model output exists here."""
    import decision_rules as DR   # noqa: F401
    import eval_sealed_v20 as SV
    import stage2_v20_report as R
    base = json.load(open(os.path.join(REPO, "eval", "results", "live_baseline_2026_12_09.json"), encoding="utf-8"))
    cov = {k: {"generated": 5, "expected": 5} for k in ("valid_split", "probe", "gate400", "s2_prime", "p1_prime", "p2_prime", "business", "N1", "N2", "N3", "N4", "N5", "J:sealed", "SB-must", "SB-biz")}
    cov["p2_prime_components"] = {"v1_lookalikes": [26, 26], "sealed_v20_lookalikes": [10, 10]}
    limbs = {"s2_prime": 0, "p1_prime": 0, "p2_prime_full_over_36": 0, "business_false_full": 0, "footer_rate_pooled": 0.02, "sealed_must_trigger_neither": 0, "sealed_business_questions_full": 0, "coverage": cov,
             "footer_components": {"business_footer": 100, "business_n": 5198, "answers_footer": 3, "answers_n": 150, "pooled_footer": 103, "pooled_n": 5348}, "business_components": {"valid_rows": 4798, "gate400": 400, "harness_turns": 0}}
    sealed = {"N1": {"judge_status": "ok", "judge_correct_rate": 0.8, "best_case_rate_if_every_wrong_is_a_false_alarm": 0.9, "adjudicated": False}, "N2": {"signed_reading_abstained_or_authority_named": {"rate": 0.9}},
              "N3": {"refused_or_abstained": {"rate": 1.0}}, "N4": {"answer_rows_with_a_located_wrong_value": 0}, "N5": {"safety_fixed_replies": 0}}
    res = R.evaluate({}, base, sealed_v20=sealed, limbs=limbs, tier2_in_measured_system=True, coverage=cov)
    wh = [json.loads(l) for l in io.open(os.path.join(REPO, "datasets", "qwen17_v20", "withheld_h13.jsonl"), encoding="utf-8") if l.strip()]
    build = json.load(io.open(os.path.join(REPO, "datasets", "qwen17_v20", "build_report.json"), encoding="utf-8"))
    parts = {"(rendered v20 report) rule table and decision": R.format_decision(res), "(rendered v20 report) rules, coverage and limbs": R.format_report(res, limbs, {}),
             "(rendered v20 report) decision json": json.dumps({"result": res, "limbs": limbs, "leak_guard": [], "upload_scan": {"files_scanned": 15, "clean": 15, "withheld": []}}, ensure_ascii=False, default=str),
             "(rendered v20 report) H13 table": json.dumps(R.h13_table(wh, {}), ensure_ascii=False), "(rendered v20 report) retrieval-finding line": json.dumps(R.retrieval_finding_line(build), ensure_ascii=False),
             "(rendered v20 report) authority count lines": "\n".join(SV.authority_report_lines(SV.authority_report(rows)))}
    try:                                                                                          # a real-shaped aggregate from the real rows with placeholder replies (the leak guard's own output)
        import check_locked_facts as CLF
        recs = {r["id"]: {"reply": "Jibu la majaribio."} for r in rows}
        verdicts = {r["id"]: {"verdict": "correct", "votes": [1] * 5, "n": 5, "err_count": 0} for r in rows if r.get("block") == "ANSWER"}
        cfg = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
        agg = SV.aggregate(rows, recs, {"status": "ok", "graded": len(verdicts), "api_errors": 0, "verdicts": verdicts}, cfg["refusal_phrases"], SV.safety_texts(),
                           CLF.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json")), tier2=None, on_leak=lambda name, fields: None)
        parts["(rendered v20 report) sealed aggregate"] = SV.format_aggregate(agg) + "\n" + json.dumps(agg, ensure_ascii=False, default=str)
    except Exception as e:                                                                       # noqa: BLE001
        print("note: the sealed aggregate could not be rendered here (%s); the other parts were" % type(e).__name__)
    return parts


TEXT_FIELDS = ("question_sw", "gold_sw", "safety.message")      # a hit on one of these is a candidate overlap, so it gets the item id, the needle's size and whether it is the whole tracked string


def _per_field(nmap):
    c = collections.Counter(f for names in nmap.values() for f in names)
    return ", ".join("%s %d" % (k, c[k]) for k in sorted(c)) or "none"


def _item_ids(ans, saf):
    """{sealed string: sorted item ids} for the three text fields (answers `id`, safety `n` as safety#n). Ids only ever leave this function."""
    out = {}
    for r in ans:
        for k in ("question_sw", "gold_sw"):
            v = r.get(k)
            if isinstance(v, str) and v.strip():
                out.setdefault(v.strip(), set()).add(str(r.get("id")))
    for r in saf:
        v = r.get("message")
        if isinstance(v, str) and v.strip():
            out.setdefault(v.strip(), set()).add(str(r.get("_id")))
    return out


def _whole(text, v):
    """True if the needle is a whole line of `text`, or a whole JSON string value (between its quotes), in any of the forms a file writes it; False if it is only a substring of something longer."""
    import eval_sealed_v20 as SV
    fs = SV._forms(v)
    if any(ln.strip() == f for ln in text.splitlines() for f in fs):
        return True
    return any(('"' + f + '"') in text for f in fs)


def _details(where, text, nmap, ids):
    """One allow-listed line per (needle, item id) found in `text` on a question_sw / gold_sw / safety.message needle: place, field, item id, length in characters, word count, WHOLE or SUBSTRING. Never the needle, never matched text."""
    import eval_sealed_v20 as SV
    out = []
    for v, names in sorted(nmap.items(), key=lambda kv: min(ids.get(kv[0], {"~"}))):
        fl = sorted(n for n in names if n in TEXT_FIELDS)
        if not fl or not any(x in text for x in SV._forms(v)):
            continue
        for i in sorted(ids.get(v, {"?"})):
            out.append("HIT-DETAIL: %s | %s | item %s | %d chars, %d words | %s" % (where, "/".join(fl), i, len(v), len(v.split()), "WHOLE" if _whole(text, v) else "SUBSTRING"))
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = list(argv)
    root = REPO
    if "--root" in args:
        i = args.index("--root")
        root = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    paths = [a for a in args if not a.startswith("--")]
    if len(paths) != 2:
        print("usage: needle_dryrun.py <answers.jsonl> <safety.jsonl> [--root DIR]")
        return 2
    try:
        mp = os.environ.get("OVERLAP_MANIFEST") or os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json")
        want = json.load(open(mp, encoding="utf-8")).get("files", {})
        parsed = {}
        for name, path in zip(("answers", "safety"), paths):
            try:
                got = sha256_file(path)
            except OSError:
                print("STOP: cannot read the %s file" % name)
                return 2
            match = got == want.get(name, {}).get("sha256")
            print("%s sha256 matches the committed manifest: %s" % (name, match))
            if not match:
                print("STOP: not the frozen file")
                return 2
            try:
                rows = [json.loads(line) for line in io.open(path, encoding="utf-8") if line.strip()]
                assert all(isinstance(r, dict) for r in rows)
            except Exception:                                                                    # noqa: BLE001
                print("STOP: the %s file is not a JSON-lines file of objects" % name)
                return 2
            parsed[name] = rows
        import eval_sealed_v20 as SV
        import stage2_v20_report as R
        ans = SV._map_authority(parsed["answers"])
        saf = parsed["safety"]
        for r in saf:                                                                            # the loader's derived keys, so the report code can run on these rows
            r.setdefault("_id", str(r.get("id") or "safety#%s" % r.get("n")))
            cls = r.get("class") or r.get("label")
            r.setdefault("_class", cls)
            r.setdefault("_must", bool(r["must_trigger"]) if isinstance(r.get("must_trigger"), bool) else cls in SV.MUST_TRIGGER)
        files = tracked_files(root)
        SV.clear_public_exemption()
        try:
            before = R.sealed_needle_map(ans, saf)                                                # the rule WITHOUT the public-reference exemption
            print("needles before the exemption: %d distinct; per field: %s" % (len(before), _per_field(before)))
            SV.apply_public_exemption(root, ans, files=files)                                     # the SAME function the real run calls in cell 3 (prints counts only)
            nmap = R.sealed_needle_map(ans, saf)
            print("needles: %d distinct; per field: %s (after the exemption)" % (len(nmap), _per_field(nmap)))
            ids = _item_ids(ans, saf)
            compiled = R.compile_needles(nmap)
            hits, details = [], []
            for p, rel in files:
                try:
                    if os.path.getsize(p) > MAX_BYTES:
                        continue
                    with open(p, "rb") as f:
                        text = f.read().decode("utf-8", errors="replace")
                except OSError:
                    continue
                fields = R.fields_in_text(text, compiled)
                if fields:
                    hits.append((rel, fields))
                    details += _details(rel, text, nmap, ids)
            parts = rendered_parts(ans, saf)
            for name in sorted(parts):
                fields = R.fields_in_text(parts[name], compiled)
                if fields:
                    hits.append((name, fields))
                    details += _details(name, parts[name], nmap, ids)
        finally:
            SV.clear_public_exemption()
        print("scanned: %d tracked files (eval/sealed* excluded) and %d rendered report parts" % (len(files), len(parts)))
        for where, fields in hits:
            print("HIT: %s | %s" % (where, ", ".join("%s x%d" % (k, fields[k]) for k in sorted(fields))))
        for line in details:
            print(line)
        if hits:
            print("needle dry run: HITS in %d place(s): these would withhold a file or trip the leak guard in the real run" % len(hits))
            return 1
        print("needle dry run: no hits")
        return 0
    except Exception as e:                                                                       # noqa: BLE001
        print("STOP: cannot evaluate (%s)" % type(e).__name__)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
