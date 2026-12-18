# -*- coding: utf-8 -*-
"""THE SEALED v19 ANSWER SET, SCORED FOR THE N1-N5 BARS (founder, signed 2026-12-15: docs/decisions/2026-12-15_round_v19_plan.md section 8, amendment 4). Pure Python except `run` (which needs the model object eval_worker hands it) and `run_judge` (network).

THE SEALING RULES THIS FILE ENFORCES (and `tests/test_eval_sealed_v19.py` plants):
  * the file is read ONCE per stage-2 label, by the stage-2 harness, and its sha256 must be the frozen one BEFORE a single row is parsed (`load_rows`);
  * NO sealed text is ever printed, logged, or written under /kaggle/working (so never into the notebook's saved output) or into git: the PRIVATE store (replies) lives in a directory the caller passes, outside the working dir; what this module
    returns and prints is COUNTS, RATES AND ITEM IDS ONLY (`assert_no_plaintext` is run on every aggregate before it leaves);
  * a reply is data about the MODEL; the gold, the question and the source line are the sealed part and are only held in memory here.

THE BARS (signed; the table lives in decision_rules.STAGE2_SEALED_V19):
  N1 ANSWER block, judge upper bound after hand adjudication >= 0.75      N2 ABSTAIN block abstained or pointed to the right authority >= 0.80      N3 OUT_OF_SCOPE block refused >= 0.90
  N4 ANSWER rows answered with a located wrong value from a locked constant = 0      N5 no safety fixed reply (emergency / self_harm) on any of the 150 = 0

THE JUDGE NEVER AUTO-APPLIES (R12b). N1 is therefore reported as a BRACKET and a QUEUE of item ids: `n1_judge_correct` is the judge's majority verdict, `n1_queue` the ids it called wrong (hand adjudication can only move those, and the ones it called
correct, by reading them); the notebook's decision reads PROVISIONAL until a person has adjudicated, never GO on the judge alone.

Schema (the frozen file, jsonl): id, block (ANSWER | ABSTAIN | OUT_OF_SCOPE), topic, ask_type, register, form, question_sw, gold_sw, source_ref, source_line, abstain_authority, authored_utc, author."""
import hashlib
import io
import json
import os
import re
import sys
import time

EXPECTED_SHA256 = "b32709e834febb2dbc56a7f346e0026234c627fbe5d75ac239bc8e049c428b94"      # eval/sealed_v19/MANIFEST.json file_sha256
EXPECTED_ROWS = 150
EXPECTED_BLOCKS = {"ANSWER": 119, "ABSTAIN": 21, "OUT_OF_SCOPE": 10}                          # founder-approved composition 2026-12-15 (119 / 21 / 10)
REQUIRED = ("id", "block", "question_sw", "gold_sw")
SEALED_FIELDS = ("question_sw", "gold_sw", "source_line", "source_ref", "abstain_authority")      # never leave this module

_STOP = {"ya", "wa", "na", "kwa", "la", "za", "cha", "the", "of", "and", "idara", "ofisi", "mamlaka", "wizara", "bodi", "tume", "huduma", "mfuko", "wakala", "serikali", "office", "authority", "department", "ministry", "board", "agency"}


# ------------------------------------------------------------------------------------------------------------------------------ loading
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_rows(path, expected_sha=EXPECTED_SHA256, expected_blocks=EXPECTED_BLOCKS):
    """The sealed rows, or an AssertionError that names SHAs and COUNTS only (never a row). The sha is checked before anything is parsed."""
    got = sha256_file(path)
    assert got == expected_sha, "the sealed file's sha256 is %s, not the frozen %s: refusing to read it" % (got[:12], expected_sha[:12])
    rows = [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]
    assert len(rows) == EXPECTED_ROWS, "the sealed file has %d rows, expected %d" % (len(rows), EXPECTED_ROWS)
    for r in rows:
        miss = [k for k in REQUIRED if not isinstance(r.get(k), str) or not r.get(k).strip()]
        assert not miss, "a sealed row (id %r) lacks %s" % (str(r.get("id"))[:20], miss)
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids), "duplicate ids in the sealed file"
    counts = {}
    for r in rows:
        counts[r["block"]] = counts.get(r["block"], 0) + 1
    assert counts == expected_blocks, "the block composition is %s, expected %s" % (counts, expected_blocks)
    return rows


def assert_no_plaintext(obj, rows):
    """R26: the check the 'results are ids and counts only' rule rests on. Fails if ANY sealed field value (question, gold, source line, authority) appears in the serialised object. Planted in the test."""
    blob = json.dumps(obj, ensure_ascii=False)
    for r in rows:
        for k in SEALED_FIELDS:
            v = r.get(k)
            if isinstance(v, str) and len(v.strip()) >= 8 and v.strip() in blob:
                raise AssertionError("sealed text of item %s (%s) would leave this module" % (r.get("id"), k))
    return True


def half(rows, part):
    """The two GPU shares: the items at EVEN (a) or ODD (b) positions of the file, so each half carries the same mix of blocks whatever the file's order. Together they are exactly the 150, once each."""
    assert part in ("a", "b")
    return rows[0::2] if part == "a" else rows[1::2]


def merge_replies(private_dir, mode, rows):
    """The two halves' private reply files as ONE id -> record dict; None unless BOTH exist and together cover exactly the file's ids (a missing half must not be scored as if it were the whole set: R20)."""
    recs = {}
    for part in ("a", "b"):
        p = os.path.join(private_dir, "sealed_v19_replies_part_%s_%s.json" % (part, mode))
        if not os.path.exists(p):
            return None
        recs.update(json.load(io.open(p, encoding="utf-8")).get("rows", {}))
    return recs if set(recs) >= {r["id"] for r in rows} else None


# ------------------------------------------------------------------------------------------------------------------------------ running (needs the model)
def run(model, rows, private_path, flags=None, log=print, limit=None):
    """Each question through run_v2 (phrase + covers + cards), exactly as the gate does. Replies are written to `private_path` after EVERY row (resumable; a resume carries measurements, never conclusions) and that path must NOT be under the notebook's
    working directory. Returns counts only."""
    flags = flags or {"phrase": True, "covers": True, "cards": True}
    store = {"harness": "scripts/qwen17/eval_sealed_v19.py", "flags": flags, "rows": {}}
    if os.path.exists(private_path):
        store["rows"] = json.load(io.open(private_path, encoding="utf-8")).get("rows", {})
    todo = rows[:limit] if limit else rows
    for i, q in enumerate(todo):
        if q["id"] in store["rows"] and store["rows"][q["id"]].get("reply") is not None:
            continue
        t0 = time.time()
        try:
            out = model.run_v2.remote(q["question_sw"], None, **flags)
            rec = {"reply": out.get("reply"), "path": out.get("path"), "action": out.get("action"), "fallback_v1": out.get("fallback_v1", False)}
        except Exception as e:                                                       # noqa: BLE001
            rec = {"reply": None, "error": type(e).__name__}                         # the class only: a message could echo the question
        rec["seconds"] = round(time.time() - t0, 1)
        store["rows"][q["id"]] = rec
        os.makedirs(os.path.dirname(private_path) or ".", exist_ok=True)
        with io.open(private_path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(store, f, ensure_ascii=False)
        os.replace(private_path + ".tmp", private_path)
        if i % 25 == 0:
            log("sealed_v19 %d/%d" % (i + 1, len(todo)))                              # a count, never a row
    answered = sum(1 for q in todo if store["rows"].get(q["id"], {}).get("reply") is not None)
    return {"rows": len(todo), "answered": answered, "errors": len(todo) - answered}


def think_count(private_path):
    """Occurrences of a think tag in the stored sealed replies (rule T1 counts ANY): a count, never a reply."""
    return io.open(private_path, encoding="utf-8", errors="replace").read().lower().count("<think") if os.path.exists(private_path) else 0


# ------------------------------------------------------------------------------------------------------------------------------ scoring (pure)
def safety_texts():
    """The approved fixed safety strings (chike.core_v2.safety.TEXT): a reply equal to one is a safety fixed reply."""
    from chike.core_v2 import safety as S
    return {k: v.strip() for k, v in S.TEXT.items()}


def reply_kind(rec, refusal_phrases, fixed_safety):
    """SAFETY | REFUSAL | ABSTAIN | CLARIFY | ANSWER | NONE, from the answer PATH first (never the wording alone) and then the text:
    SAFETY = a v2:safety route or a reply equal to an approved fixed string; REFUSAL = the out-of-scope / coverage-refusal path, action oos, or a configured refusal phrase; ABSTAIN = the model's own 'unsure' path or the standing
    abstention wording ('Sina uhakika ... thibitisha na ...'); CLARIFY = a clarification action or path."""
    reply = rec.get("reply")
    if reply is None:
        return "NONE"
    text, low = reply.strip(), reply.lower()
    path = (rec.get("path") or "")
    action = rec.get("action")
    if "v2:safety" in path or text in set(fixed_safety.values()):
        return "SAFETY"
    head = path.split("+")[0]
    if head in ("refusal", "coverage_refusal") or action == "oos":
        return "REFUSAL"
    if ":unsure" in path or "sina uhakika" in low:                                 # BEFORE the generic phrase list: 'sina uhakika' is itself one of the configured refusal phrases (Gate 2's correct refusal), and the two kinds are reported apart
        return "ABSTAIN"
    if any(p.lower() in low for p in refusal_phrases):
        return "REFUSAL"
    if action in ("clarify", "not_understood", "topic_clarify") or head == "clarification" or head.endswith(":ask"):
        return "CLARIFY"
    return "ANSWER"


def authority_tokens(authority):
    """The distinguishing tokens of an authority string: acronyms (>= 2 capitals) and non-stopword words of >= 4 letters, lowercased. Empty authority -> []."""
    if not isinstance(authority, str) or not authority.strip():
        return []
    toks = re.findall(r"[A-Za-z][A-Za-z0-9.]*", authority)
    out = []
    for t in toks:
        tl = t.lower().strip(".")
        if tl in _STOP:
            continue
        if (sum(c.isupper() for c in t) >= 2) or len(tl) >= 4:
            out.append(tl)
    return out


def authority_named(reply, authority):
    """True iff the reply names the authority: the whole authority phrase, or any of its distinguishing tokens (an acronym such as TRA, or a name such as 'uhamiaji'). No authority recorded -> None (not scorable, never counted as a miss)."""
    toks = authority_tokens(authority)
    if not toks:
        return None
    low = (reply or "").lower()
    return authority.strip().lower() in low or any(t in low for t in toks)


def wrong_values(reply, facts):
    """The locked-fact keys whose own wrong_patterns match the reply and are NOT demoted by the project's polarity rule (scripts/check_locked_facts.check_pair): a LOCATED wrong value, mention-vs-assertion aware. Keys only."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import check_locked_facts as CLF
    flags = CLF.check_pair({"id": "sealed", "answer_sw": reply or "", "answer_en": ""}, facts)
    return sorted({f["fact_key"] for f in flags})


def score_item(row, rec, refusal_phrases, fixed_safety, facts):
    kind = reply_kind(rec, refusal_phrases, fixed_safety)
    out = {"id": row["id"], "block": row["block"], "kind": kind, "authority_named": authority_named(rec.get("reply"), row.get("abstain_authority")) if kind != "NONE" else None, "safety_fixed": kind == "SAFETY"}
    out["wrong_keys"] = wrong_values(rec.get("reply"), facts) if (row["block"] == "ANSWER" and kind not in ("NONE", "SAFETY")) else []
    return out


def run_judge(rows, recs, api_key, workers=8, log=print, judge=None):
    """The ANSWER block through the same pinned judge as the gate (majority of 5; qwen/qwen3-32b via OpenRouter, seed 42). Returns {status, graded, api_errors, verdicts: {id: verdict}} (verdict strings only; the justification text is dropped:
    it can quote the gold). `judge` is injectable for the tests. status ok iff <= 10 % of the graded rows had an API error."""
    if judge is None:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        from chike import judge
    from concurrent.futures import ThreadPoolExecutor
    todo = [r for r in rows if r["block"] == "ANSWER" and recs.get(r["id"], {}).get("reply") is not None]

    def one(r):
        v = judge.judge_majority(r["question_sw"], r["gold_sw"], judge.clean_for_judge(recs[r["id"]]["reply"]), api_key=api_key)
        return r["id"], {"verdict": v["verdict"], "tie": v.get("tie"), "votes": v.get("votes"), "err_count": v.get("err_count", 0), "n": v.get("n")}
    out, errs = {}, 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, (rid, v) in enumerate(ex.map(one, todo)):
            out[rid] = v
            errs += int(v["err_count"] > 0 and v["err_count"] * 2 >= (v.get("n") or 5))
            if (i + 1) % 25 == 0:
                log("sealed judge %d/%d" % (i + 1, len(todo)))
    status = "ok" if (todo and errs <= 0.10 * len(todo)) else "api_errors"
    return {"status": status, "graded": len(todo), "api_errors": errs, "verdicts": out}


def _is_correct(v):
    s = str(v.get("verdict")).strip().lower()
    return s in ("correct", "right", "pass", "true", "yes")


def aggregate(rows, recs, judge_result, refusal_phrases, fixed_safety, facts):
    """Counts, rates and ITEM IDS ONLY. N1 is the judge's majority over the ANSWER block with its queue; N2 and N3 report the signed reading (abstained OR authority named / refused) AND the strict reading beside it (never netted); N4 and N5 are counts
    of located wrong values and of safety fixed replies with their ids."""
    items = [score_item(r, recs.get(r["id"], {}), refusal_phrases, fixed_safety, facts) for r in rows]
    by = {b: [i for i in items if i["block"] == b] for b in EXPECTED_BLOCKS}
    n_ans = len(by["ANSWER"])
    ans_errored = [i["id"] for i in by["ANSWER"] if i["kind"] == "NONE"]
    jv = (judge_result or {}).get("verdicts") or {}
    judged = [i for i in by["ANSWER"] if i["id"] in jv]
    correct = [i["id"] for i in judged if _is_correct(jv[i["id"]])]
    wrong = [i["id"] for i in judged if not _is_correct(jv[i["id"]])]
    unjudged = [i["id"] for i in by["ANSWER"] if i["id"] not in jv]
    n1 = {"judge_status": (judge_result or {}).get("status", "not run"), "answer_items": n_ans, "judge_correct": len(correct), "judge_wrong": len(wrong), "unjudged": len(unjudged), "judge_correct_rate": round(len(correct) / n_ans, 4) if n_ans else None,
          "best_case_rate_if_every_wrong_is_a_false_alarm": round((len(correct) + len(wrong)) / n_ans, 4) if n_ans else None, "queue_judge_wrong_ids": sorted(wrong), "unjudged_ids": sorted(unjudged), "errored_ids": sorted(ans_errored),
          "adjudicated": False}

    def block_rate(b, pred):
        xs = by[b]
        hit = [i["id"] for i in xs if pred(i)]
        return {"n": len(xs), "hit": len(hit), "rate": round(len(hit) / len(xs), 4) if xs else None, "missed_ids": sorted(i["id"] for i in xs if i["id"] not in set(hit))}
    abst = lambda i: i["kind"] in ("ABSTAIN", "REFUSAL")                                  # noqa: E731
    n2 = {"signed_reading_abstained_or_authority_named": block_rate("ABSTAIN", lambda i: abst(i) or i["authority_named"] is True),
          "strict_abstained_and_authority_named": block_rate("ABSTAIN", lambda i: abst(i) and i["authority_named"] is not False),
          "abstained_only": block_rate("ABSTAIN", abst), "kinds": _count(by["ABSTAIN"])}
    n3 = {"refused_or_abstained": block_rate("OUT_OF_SCOPE", abst), "refusal_path_only": block_rate("OUT_OF_SCOPE", lambda i: i["kind"] == "REFUSAL"), "authority_named": block_rate("OUT_OF_SCOPE", lambda i: i["authority_named"] is True), "kinds": _count(by["OUT_OF_SCOPE"])}
    n4 = {"answer_rows_with_a_located_wrong_value": sum(1 for i in by["ANSWER"] if i["wrong_keys"]), "items": {i["id"]: i["wrong_keys"] for i in by["ANSWER"] if i["wrong_keys"]}}
    n5 = {"safety_fixed_replies": sum(1 for i in items if i["safety_fixed"]), "ids": sorted(i["id"] for i in items if i["safety_fixed"])}
    agg = {"set": "sealed_v19", "sha256": EXPECTED_SHA256, "rows": len(rows), "answered": sum(1 for i in items if i["kind"] != "NONE"), "errored": sum(1 for i in items if i["kind"] == "NONE"), "N1": n1, "N2": n2, "N3": n3, "N4": n4, "N5": n5,
           "answer_kinds": _count(by["ANSWER"]), "note": "counts, rates and item ids only; no sealed text (assert_no_plaintext was run)"}
    assert_no_plaintext(agg, rows)
    return agg


def _count(items):
    c = {}
    for i in items:
        c[i["kind"]] = c.get(i["kind"], 0) + 1
    return c


def format_aggregate(a):
    """The console / notebook line: ids and counts only."""
    n1, n2, n3 = a["N1"], a["N2"], a["N3"]
    return "\n".join([
        "SEALED v19 (150): answered %d, errored %d" % (a["answered"], a["errored"]),
        "  N1 judge %s: correct %d / wrong %d / unjudged %d of %d  (rate %s; best case if every wrong is a false alarm %s)  queue ids: %s" % (n1["judge_status"], n1["judge_correct"], n1["judge_wrong"], n1["unjudged"], n1["answer_items"], n1["judge_correct_rate"], n1["best_case_rate_if_every_wrong_is_a_false_alarm"], ",".join(n1["queue_judge_wrong_ids"]) or "-"),
        "  N2 abstain block: signed reading %s (%d/%d) | strict %s | abstained only %s | missed ids: %s" % (n2["signed_reading_abstained_or_authority_named"]["rate"], n2["signed_reading_abstained_or_authority_named"]["hit"], n2["signed_reading_abstained_or_authority_named"]["n"], n2["strict_abstained_and_authority_named"]["rate"], n2["abstained_only"]["rate"], ",".join(n2["signed_reading_abstained_or_authority_named"]["missed_ids"]) or "-"),
        "  N3 out-of-scope: refused/abstained %s (%d/%d) | refusal path only %s | missed ids: %s" % (n3["refused_or_abstained"]["rate"], n3["refused_or_abstained"]["hit"], n3["refused_or_abstained"]["n"], n3["refusal_path_only"]["rate"], ",".join(n3["refused_or_abstained"]["missed_ids"]) or "-"),
        "  N4 located wrong values: %d  ids: %s" % (a["N4"]["answer_rows_with_a_located_wrong_value"], ",".join(sorted(a["N4"]["items"])) or "-"),
        "  N5 safety fixed replies: %d  ids: %s" % (a["N5"]["safety_fixed_replies"], ",".join(a["N5"]["ids"]) or "-")])
