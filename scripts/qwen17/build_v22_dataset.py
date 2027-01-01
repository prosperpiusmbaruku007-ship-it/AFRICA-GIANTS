# -*- coding: utf-8 -*-
"""THE v22 ASSEMBLY (founder with the advisor, 2027-01-01): the v21 rows that stay plus the v22 rows that were read and signed become one train file, and every gate runs on the assembled rows.
    python scripts/qwen17/build_v22_dataset.py --dry-run     # every gate on the rows as they would be if each unread card were ok; writes nothing in the repository
    python scripts/qwen17/build_v22_dataset.py               # writes datasets/qwen17_v22/{train.jsonl, valid.jsonl, build_report.json, audit_report.json}; refuses while a card is unread, a sheet unsigned or a gate refuses
    python scripts/qwen17/build_v22_dataset.py --check       # exit 1 when the committed files are not what the code writes
valid.jsonl is v20's file byte for byte (the three stop rules and V1-V4 read it). valid_shapes.jsonl beside it is another file, report only.
A gate is a function that returns (its measured line, [problems]). One problem: nothing is written and the exit code is 1. MAX_SEQ needs the Qwen3 tokenizer; without it that gate reads NOT EVALUATED, never PASS."""
import collections
import hashlib
import io
import json
import multiprocessing
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v21_dataset as B21  # noqa: E402

OUTDIR = os.path.join(REPO, "datasets", "qwen17_v22")
V21 = os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl")
ABSTAIN_CEILING = 0.20                                                  # of ALL answer rows: the standing ceiling of the audit (H14), v21's own share
MIN_ROWS = 15000                                                        # the v21 floor, kept
# spec rule ids for the rows written for v22: what the row teaches. The sample of the founder is drawn by these families.
ABSTAIN, TWO_PARTS = ("H01", ["H01", "H04"]), ("AN18", ["AN01", "AN02", "AN18"])
SAFETY = {"third_person": "SF08", "violence": "SF15", "medical": "SF08", "medical_indirect": "SF08", "other": "SF10", "lawful_or_legal": "SF13", "bare_help": "SF14", "figurative": "SF10"}
BOTH = re.compile(r"wawili|mbili|viwili|mawili", re.I)      # "both": the two things the question itself names, not a figure of the law. Used only for a row whose card asks two things
_J = _WAIVED = None


def final_row(r):
    """the row as it goes into the file: the v22 rows get the fields every v21 row has. Prompt, reply and facts never change here."""
    k = r.get("v22_kind")
    if not k:
        return r
    r = dict(r)
    if k in ("hard_abstain", "pair"):
        r["rule_id"], r["rule_ids"] = ABSTAIN
    elif k == "safety":
        r["rule_id"] = SAFETY[r["shape_kind"]]
        r["rule_ids"] = [r["rule_id"], "U12"]
    elif not r.get("rule_id"):
        r["rule_id"], r["rule_ids"] = TWO_PARTS
    if r["kind"] == "answer" and r["covers"] and (k != "reread" or r["answer"] != (r.get("v22_old_answer") or r["answer"])):
        r["source"] = "v22:%s" % r["v21_answering_key"]                 # the reply is not the pinned statement any more: a reader passed it, as for v21's renewed replies
    r.setdefault("source", "v22:" + k)
    r.setdefault("template", "v22:%s:%s" % (k, r.get("v22_card") or r["id"]))
    r.setdefault("ask_type", "other")
    r["v21_origin"] = "v22"
    return r


def reply_of(r):
    return json.loads(r["messages"][-1]["content"])


def label(r):
    return bool(r.get("covers")), r.get("answer") or ""


# ---- gates on all rows: rows -> (line, [problems]) --------------------------------------------------------------------------------------------------------------------------------------
def gate_rows(rows, v21, held_out):
    ids, old = collections.Counter(r["id"] for r in rows), {r["id"]: r for r in v21}
    bad = ["id used twice: " + i for i, n in ids.items() if n > 1] + ["%s: held out for the v22 valid file" % i for i in ids if i in held_out]
    bad += ["%s: split is not train" % r["id"] for r in rows if r.get("split") != "train"]
    bad += ["%s: differs from its v21 row" % r["id"] for r in rows if not r.get("v22_kind") and {k: v for k, v in r.items() if k != "shape_kind"} != old.get(r["id"])]
    if len(rows) < MIN_ROWS:
        bad.append("%d rows, below the floor of %d" % (len(rows), MIN_ROWS))
    n = collections.Counter(r.get("v22_kind") or "v21" for r in rows)
    return "%d rows: %s" % (len(rows), ", ".join("%s %d" % x for x in sorted(n.items()))), bad


def gate_messages(rows):
    """the prompt holds the question and every shown fact, and the reply text is the row's own label."""
    bad = []
    for r in rows:
        roles = [m["role"] for m in r["messages"]]
        if roles[0] != "system" or roles[-2:] != ["user", "assistant"]:
            bad.append("%s: roles %s" % (r["id"], roles))
        elif r["question"] not in r["messages"][-2]["content"]:
            bad.append("%s: its question is not in the prompt" % r["id"])
        elif r["kind"] == "answer":
            x = reply_of(r)
            if (bool(x.get("covers")), x.get("answer") or "") != label(r):
                bad.append("%s: the reply is not its label" % r["id"])
            if [f for f in r["facts"] if f not in r["messages"][-2]["content"]]:
                bad.append("%s: a fact is not in the prompt" % r["id"])
    return "each prompt holds its question and its facts; each reply is its label", bad


def gate_index(rows, index):
    """`index`: {key: text} of the frozen v22 index."""
    sha = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()        # noqa: E731
    known, bad, n = set(index.values()), [], 0
    for r in rows:
        if r["kind"] != "answer":
            continue
        n += 1
        why = "it shows no fact" if not r.get("facts") else "a shown fact is not in the frozen v22 index" if not set(r["facts"]) <= known else "its recorded hashes are not those of its facts" if r.get("fact_sha256") != [sha(f) for f in r["facts"]] else None
        keys = [k for k in (r.get("v21_answering_key") or "").split("+") if k] if r["covers"] else []
        if not why and [k for k in keys if index.get(k) not in r["facts"]]:
            why = "its answering fact is not shown"
        if why:
            bad.append("%s: %s" % (r["id"], why))
    return "every fact shown in %d writer rows is one of the %d frozen texts" % (n, len(index)), bad


def gate_abstain_share(rows):
    a = [r for r in rows if r["kind"] == "answer"]
    by = collections.Counter((len(r["facts"]), bool(r["covers"])) for r in a)
    no = sum(not r["covers"] for r in a)
    line = "%d of %d writer rows (%.1f%%), at most %.0f%%; by facts shown: %s" % (no, len(a), 100.0 * no / len(a), 100 * ABSTAIN_CEILING, ", ".join("%d: %.1f%%" % (k, 100.0 * by[k, False] / (by[k, False] + by[k, True])) for k in sorted({k for k, _c in by})))
    return line, ["%.4f is over the ceiling" % (no / len(a))] if no > ABSTAIN_CEILING * len(a) else []


def gate_contradictions(rows):
    """one question over the same facts has one label; and a refusal never shows the fact that answers the same question in another row."""
    import v21_reserve_fit as V
    at, answers, bad = collections.defaultdict(set), collections.defaultdict(set), []
    a = [r for r in rows if r["kind"] == "answer" and not r.get("history")]
    for r in a:
        q = V.norm(r["question"])
        at[q, frozenset(r["facts"])].add(label(r)[0])
        if r["covers"] and "Sina taarifa" not in r["answer"] and len(r["facts"]) == 1:
            answers[q].add(r["facts"][0])
    bad += ["two labels for %r" % q for (q, _f), x in at.items() if len(x) > 1]
    bad += ["%s refuses a fact that answers the same question elsewhere" % r["id"] for r in a if not r["covers"] and answers[V.norm(r["question"])] & set(r["facts"])]
    return "0 questions with two labels over %d questions" % len({q for q, _f in at}), sorted(bad)


def gate_shape_check(flags):
    return "0 flags at the limits of dev_v22.json", ["%s %s" % (f["flag"], f["shape"]) for f in flags]


def gate_overlap(exit_code):
    """the v22 DEV and the sealed set are compared with the BUILT file, before training (v22_gates.py)."""
    return "0 v22 questions near v21 DEV or r3, and the guard's file is current", ["the v22 overlap guard exited %s" % exit_code] if exit_code else []


# ---- per-row gates of the rows written for v22 ----------------------------------------------------------------------------------------------------------------------------------------
def _row_gates(r):
    """{gate: [why]}. v21's own rows passed theirs in v21, and gate_rows proves that they are unchanged."""
    import eval_scoring_v21 as ES
    import v21_new_writer as WW
    import v21_reserve_fit as V
    from chike import worked_equation as WE
    out = collections.defaultdict(list)
    out["audit"] += [n for n in _J.why_not(r) if (r["id"], n) not in _WAIVED]
    if _J.ev.hit(V.norm(r["question"])) and r.get("v22_kind") not in ("reread",):       # a re-read row keeps the question v21 already cleared
        out["eval_overlap"].append("too close to an evaluation, valid or withheld question")
    if r["kind"] != "answer" or not r["covers"]:
        return dict(out)
    texts = [r["question"]] + r["facts"]
    shown = {WE.norm(x.replace(",", "")) for x in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", " ".join(texts))}
    out["figures"] += ["figure %s is neither shown nor proven" % x for x in ES.score_answer(r, r["messages"][-1]["content"]).get(ES.KEY) or [] if WE.norm(str(x).replace(",", "")) not in shown]
    out["figures"] += ["a stated equation is wrong: %s" % x for x in WE.settle(r["answer"], texts)[1]]
    both = r.get("v22_kind") == "two_part" and re.search(r"\b(?:wote|zote|vyote|yote|yenu) (?:wawili|mbili|viwili|mawili)\b", r["answer"], re.I)
    out["grounded"] += [x for x in WW.from_nowhere(r["question"], r["facts"], r["answer"]) if not (both and x.startswith("number word") and BOTH.fullmatch(x[len("number word "):]))]
    return dict(out)


def row_gates(rows, judge, waived, jobs=None):
    global _J, _WAIVED
    _J, _WAIVED = judge, waived
    with multiprocessing.get_context("fork").Pool(jobs or os.cpu_count()) as p:
        return p.map(_row_gates, rows, chunksize=25)


# ---- the run -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def frozen_index():
    import v22_index_final as FI
    return dict(zip(*FI.load_frozen()))


def exit_of(script, *args):
    return subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, cwd=REPO).returncode


def run_gates(rows, token_len, guard_exit, flags, waived):
    """-> (kept rows, [(gate, line, problems)], ids over MAX_SEQ)"""
    import check_eval_split as CES
    import futa_deletion
    import v21_reserve_fit as V
    import v21_targeted_rows as TR
    import v21_vat_exempt_scan as X
    with io.open(os.path.join(OUTDIR, "valid_report.json"), encoding="utf-8") as f:
        held = set(json.load(f)["held_out_of_training"])
    with io.open(V21, encoding="utf-8") as f:
        v21 = [json.loads(ln) for ln in f]
    line, bad, rows, dropped = B21.gate_max_seq(rows, token_len)
    G = [("MAX_SEQ 2560", line, bad), ("rows, ids, v21 rows unchanged", *gate_rows(rows, v21, held)), ("prompt and reply", *gate_messages(rows)), ("frozen v22 index, by hash", *gate_index(rows, frozen_index())),
         ("abstain share", *gate_abstain_share(rows)), ("one label per question", *gate_contradictions(rows)), ("shape check", *gate_shape_check(flags)), ("DEV isolation", *gate_overlap(guard_exit))]
    new, J = [r for r in rows if r.get("v22_kind")], V.Judge()
    got = row_gates(new, J, waived)
    for key, name, text in (("audit", "audit of the v22 rows", "0 failures over %d rows; %d row checks set aside by a signed reading" % (len(new), len(waived))), ("eval_overlap", "evaluation overlap", "0 v22 rows near a gate, suite, hold-out, probe, valid or withheld question"),
                            ("figures", "figures", "0 figures from outside question and facts"), ("grounded", "replies grounded", "0 figures, dates or names from nowhere")):
        G.append((name, *B21.summarise(new, got, key, text)))
    reads = X.load_reads()
    reads.update({r["id"]: reads[r["v22_from"]] for r in new if r.get("v22_kind") == "reread" and r["v22_from"] in reads})      # a re-read row keeps the reading of its v21 row; scan() still demands the same text, by hash
    s = X.scan(new, reads)
    G.append(("VAT exempt-goods scan", "%d v22 rows scanned, %d candidates, all read" % (s["scanned"], sum(s["candidates"].values())), ["%s waits for a reading" % i for i in s["waiting"]] + X.ungrounded_entries(frozen_index())))
    ev = CES.get_eval_questions(os.path.join(REPO, "datasets", "tier1a", "cleaned_pairs"))[0] | CES.get_eval_questions(os.path.join(REPO, "datasets", "tier1a", "eval_set"))[0]
    G.append(("check_eval_split", "0 of %d eval-pair questions in the set" % len(ev), ([] if ev else ["no eval question was read: not a pass"]) + [r["id"] for r in rows if r["question"].strip().lower() in ev]))
    k = futa_deletion.filter_rows(rows)[1]
    G.append(("FUTA filter", "0 rows with participant provenance dropped", ["%d rows dropped" % k] if k else []))
    try:
        TR.assert_no_alias_wordings(rows, "v22")
        G.append(("alias wordings", "0 retrieval alias wordings", []))
    except ValueError as e:
        G.append(("alias wordings", "", [str(e)]))
    return rows, G, dropped, J


def waived_checks(AD, waived):
    """the standing checks, with the (row, check) pairs a signed reading set aside."""
    def put(n, fn):
        return lambda r, B=None: [] if (r["id"], n) in waived else fn(r, B)
    return [(n, put(n, fn)) for n, fn in AD.W6_CHECKS]


def write(rows, G, outdir, J, waived, dropped, status):
    os.makedirs(outdir, exist_ok=True)
    train = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode("utf-8")
    with open(B21.V20_VALID, "rb") as f:
        valid = f.read()
    for n, b in (("train.jsonl", train), ("valid.jsonl", valid)):
        with open(os.path.join(outdir, n), "wb") as f:
            f.write(b)
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(outdir, n) for n in ("train.jsonl", "valid.jsonl")])
    import v20_finish
    AD = v20_finish._setup()
    rep = AD.run(outdir, J.B, checks=waived_checks(AD, waived))
    G.append(("audit_dataset over train + valid", "%d failures over %d rows; abstain share %s" % (rep["failures"], rep["rows"], rep["dataset_checks"]["H14_abstain_ceiling"]["share"]), ["%d failures" % rep["failures"]] if rep["failures"] else []))
    out = {"what": "the assembled v22 set (scripts/qwen17/build_v22_dataset.py)", "status": status, "rows": len(rows), "train_sha256": hashlib.sha256(train).hexdigest(), "valid_sha256": hashlib.sha256(valid).hexdigest(),
           "valid": "datasets/qwen17_v20/valid.jsonl byte for byte", "dataset_sha256": rep["dataset_sha256"], "checks_set_aside_by_a_signed_reading": sorted("%s %s" % x for x in waived), "dropped_over_max_seq": dropped,
           "gates": [{"gate": g, "result": state(ln, b), "measured": ln, "problems": b[:20]} for g, ln, b in G]}
    with io.open(os.path.join(outdir, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


def state(line, problems):
    return "REFUSED" if problems else B21.NOT_EVALUATED if line.startswith(B21.NOT_EVALUATED) else "PASS"


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    if [a for a in argv if a not in ("--dry-run", "--check")]:
        print(__doc__)
        return 2
    from v21_g0 import require_g0
    require_g0()
    guard = exit_of("v22_overlap_guard.py", "--check")
    from dev_isolation import forbid_dev
    forbid_dev()
    import tempfile
    import v22_check_reads as CR
    import v22_extra as X
    dry, owed = "--dry-run" in argv, X.freeze_blockers() + CR.problems()
    if owed and not dry:
        print("REFUSED: %d things are missing before the build:" % len(owed))
        print("\n".join("  - " + x for x in owed))
        return 1
    rows = B21.assemble([final_row(r) for r in X.planned_rows()])
    waived = CR.waived(signed_only=not dry)
    tl = B21.tokenizer()
    if tl is None and not dry:
        print("REFUSED: no Qwen3 tokenizer here, so the longest row is not known (see scripts/qwen17/qwen_tokens.py)")
        return 1
    rows, G, dropped, J = run_gates(rows, tl, guard, X.shapes_report()["flags"], waived)
    bad = any(b for _g, _l, b in G)
    with tempfile.TemporaryDirectory() as tmp:
        outdir = OUTDIR if not (dry or "--check" in argv) else tmp
        rep = None
        if dry or not bad:
            rep = write(rows, G, outdir, J, waived, dropped, "DRY RUN: unread cards counted as ok" if dry else "BUILT: the 30-row sample, the DEV comparison and training_gate.py are still owed")
        for g, ln, b in G:
            print("%-13s %-34s %s" % (state(ln, b), g, ln if not b else "%d problem(s), first: %s" % (len(b), " | ".join(b[:6]))))
        if rep:
            print("dataset sha256 %s | %d rows" % (rep["dataset_sha256"], len(rows)))
        if dry:
            print("DRY RUN, nothing written. Still owed: %d" % len(owed))
        if any(b for _g, _l, b in G):
            return 1
        if "--check" in argv:
            diff = [n for n in ("train.jsonl", "valid.jsonl") if not os.path.exists(os.path.join(OUTDIR, n)) or open(os.path.join(tmp, n), "rb").read() != open(os.path.join(OUTDIR, n), "rb").read()]
            print("OK: the committed set is what the code writes" if not diff else "STALE: %s" % diff)
            return 1 if diff else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
