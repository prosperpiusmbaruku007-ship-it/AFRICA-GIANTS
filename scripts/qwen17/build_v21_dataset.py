# -*- coding: utf-8 -*-
"""THE v21 ASSEMBLY (founder, 2026-12-29; docs/decisions/2026-12-29_v21_t3_assembly_decisions.md): the parts become one CANDIDATE train file and EVERY gate runs again on the assembled rows, not on the parts' own reports.
    python scripts/qwen17/build_v21_dataset.py            # writes datasets/qwen17_v21/{train.jsonl, valid.jsonl, build_report.json, audit_report.json}
    python scripts/qwen17/build_v21_dataset.py --check    # exit 1 when the committed files are not what the code writes, or a gate refuses
THIS IS NOT A FREEZE: `status` in the report says CANDIDATE, new rows are still `v21_gate_read: false`, and training needs the G2 reading, the founder's R50 verdicts and training_gate.py.
valid.jsonl is v20's valid file BYTE FOR BYTE (the pre-registration scores V1-V4 on it); the 15,200 designed rows are all train rows.
A gate is a function returning (its measured line, [problems]). One problem anywhere: nothing is written and the exit code is 1. MAX_SEQ needs the Qwen3 tokenizer; without it that one gate reads NOT EVALUATED, never PASS, in the report and on the screen.
The builder never opens a DEV file (forbid_dev); v21_overlap_guard.py, in its own process, compares the row sources with DEV and this step reads its hashes."""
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
import design_v21 as DS  # noqa: E402
import v21_index as IX  # noqa: E402
import v21_register_floors as F  # noqa: E402
import v21_reserve_fit as V  # noqa: E402
import v21_vat_exempt_scan as X  # noqa: E402

OUTDIR = os.path.join(REPO, "datasets", "qwen17_v21")
V20_VALID = os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl")
MAX_SEQ = 2560
SAME_TOPIC_CAP = 300                                                    # B5
TOPIC_SHARE_CAP = 12                                                    # B2: percent of PARTIAL and of any abstain category that one topic may hold
NOT_EVALUATED = "NOT EVALUATED"
_J = None


def digest(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def assemble(parts):
    """the parts in one fixed mixed order (by the hash of the id): the order does not follow the families."""
    return sorted(parts, key=lambda r: digest(r["id"]))


def answers(rows, covers=True):
    return [r for r in rows if r["kind"] == "answer" and bool(r.get("covers")) == covers]


# ---- pure gates: rows -> (line, [problems]) ----------------------------------------------------------------------------------------------------------------------------------------------------
def gate_counts(rows):
    n = collections.Counter(r["v21_family"] for r in rows)
    bad = ["%s: %d rows, designed %d" % (f, n[f], DS.FAMILIES[f][1]) for f in DS.FAMILIES if n[f] != DS.FAMILIES[f][1]] + ["unknown family " + f for f in n if f not in DS.FAMILIES]
    ids = collections.Counter(r["id"] for r in rows)
    bad += ["id used twice: " + i for i, c in ids.items() if c > 1] + ["%s: split is not train" % r["id"] for r in rows if r.get("split") != "train"]
    if len(rows) < DS.FLOOR_ROWS:
        bad.append("%d rows, below the floor of %d" % (len(rows), DS.FLOOR_ROWS))
    o = collections.Counter(r["v21_origin"] for r in rows)
    return "%d rows (floor %d, designed %d); %s; every family at its target" % (len(rows), DS.FLOOR_ROWS, DS.TOTAL, ", ".join("%s %d" % (k, o[k]) for k in ("carried", "re_rendered", "reply_renewed", "question_reworded", "new"))), bad


def gate_shapes(rows):
    a, b = (collections.Counter(len(r["facts"]) for r in answers(rows, c)) for c in (True, False))
    bad = ["%s-fact rows are %s, designed %s" % (w, dict(sorted(x.items())), d) for w, x, d in (("answered", a, DS.ANSWER_BY_SHAPE), ("abstain", b, DS.ABSTAIN_BY_SHAPE)) if dict(x) != dict(d)]
    bad += ["%d facts: abstain share %.2f%%, not 20.0%%" % (n, 100.0 * b[n] / (a[n] + b[n])) for n in (1, 2, 3) if not a[n] + b[n] or 5 * b[n] != a[n] + b[n]]
    bad += ["%s: %d facts shown, recorded %s" % (r["id"], len(r["facts"]), r.get("v21_shape")) for r in rows if r["kind"] == "answer" and r.get("v21_shape") != len(r["facts"])]
    return "answered %s, abstain %s: 20.0%% in every shape" % (dict(sorted(a.items())), dict(sorted(b.items()))), bad


def gate_near_duplicates(rows, old_questions, own=None):
    """B5 on the assembled set. (a)-(c): no two rows are near, except the two rows of one designed pair; a NEW question is near no v17-v20 question, any other row near none but its own. (d): a reply is shared over the same facts by at most 6 one-fact rows, else by none."""
    old, own = {V.norm(q) for q in old_questions}, own or {}                                  # own: {id: the normalised old question this row rewords}, the "its own" of the rule above
    at = collections.defaultdict(list)
    for r in rows:
        at[V.norm(r["question"])].append(r)
    al = sorted(old | set(at))
    nb, bad = V.near_neighbours(al), []
    pair = lambda r: r.get("pair_id") or r["id"]                                              # noqa: E731
    for i, t in enumerate(al):
        near = [al[j] for j in nb.get(i, ())]
        for r in at.get(t, ()):
            for u in [t] + near:
                bad += ["%s is too close to %s" % (r["id"], x["id"]) for x in at.get(u, ()) if x["id"] > r["id"] and pair(x) != pair(r)]
            if r["v21_origin"] == "new" and t in old:
                bad.append("%s repeats a v17-v20 question" % r["id"])
            if r["v21_origin"] != "carried" and any(u in old and u != own.get(r["id"]) for u in near):
                bad.append("%s is too close to a v17-v20 question" % r["id"])
    by = collections.defaultdict(list)
    for r in answers(rows):
        by[frozenset(r["facts"])].append((r["id"], frozenset(V.norm(r["answer"]).split())))
    most = 0
    for k, v in by.items():
        cap = V.SAME_REPLY.get(len(k), 1)
        for i, w in v:
            c = sum(V.jaccard(w, x) >= 0.8 for _i, x in v)
            most = max(most, c if len(k) == 1 else 0)
            if c > cap:
                bad.append("%s: its reply is shared by %d rows over the same %d shown fact(s), at most %d" % (i, c, len(k), cap))
    cell = collections.defaultdict(list)
    for r in answers(rows):
        if r["v21_family"] in V.WRITER_3:
            cell[r["v21_answering_key"], r["v21_shape"]].append(bool(r["v21_real_user"]))
    for (k, n), real in cell.items():                                                        # 6 / 4 / 2 wordings, plus ONE extra that is real-user (plan B2: the 220 / 82 / 42 real-user extras)
        if len(real) > V.PER_FACT[n] + 1 or (len(real) == V.PER_FACT[n] + 1 and not any(real)):
            bad.append("%s: %d wordings at %d shown facts, at most %d and one real-user extra" % (k, len(real), n, V.PER_FACT[n]))
    return "0 pairs at or above %.1f word overlap or an 8-word run, over %d questions and %d older ones; most rows on one one-fact reply %d (cap %d)" % (V.NEAR, len(at), len(old), most, V.SAME_REPLY[1]), sorted(bad)


def gate_topic_caps(rows):
    bad, worst = [], (0, "", "")
    for f in ["PARTIAL"] + [f for f, d in DS.FAMILIES.items() if d[0] == "abstain"]:
        x = [r["topic"] for r in rows if r["v21_family"] == f]
        for t, n in collections.Counter(x).items():
            worst = max(worst, (100.0 * n / len(x), f, t))
            if 100 * n > TOPIC_SHARE_CAP * len(x):
                bad.append("%s: %s holds %d of %d rows (%.1f%%), at most %d%%" % (f, t, n, len(x), 100.0 * n / len(x), TOPIC_SHARE_CAP))
    return "largest share %.1f%% (%s, %s), at most %d%%" % (worst + (TOPIC_SHARE_CAP,)), sorted(bad)


def gate_dev(rows, hit_hashes, guard_exit):
    bad = ["the DEV guard did not say its file is current (exit %s)" % guard_exit] if guard_exit else []
    bad += ["%s is too close to a DEV item" % r["id"] for r in rows if V.qsha(r["question"]) in hit_hashes]
    return "the guard's file is current against the frozen DEV files; 0 assembled rows among its %d refused questions" % len(hit_hashes), bad


def own_questions(rows, old_rows):
    """{row id: normalised old question} for the reworded rows only."""
    src = {"%s:%s" % (r["_round"], r["id"]): r["question"] for r in old_rows}
    return {r["id"]: V.norm(src[r["v21_from"]]) for r in rows if r["v21_origin"] == "question_reworded" and r["v21_from"] in src}


def gate_sources(rows, old_rows):
    """a carried row is its old row byte for byte; a re-rendered one keeps the old question and reply."""
    src, bad = {"%s:%s" % (r["_round"], r["id"]): r for r in old_rows}, []
    for r in rows:
        if r["v21_origin"] not in ("carried", "re_rendered", "question_reworded"):
            continue
        s = src.get(r["v21_from"])
        if s is None:
            bad.append("%s: its source row does not exist" % r["id"])
        elif r["v21_origin"] == "carried" and (r["messages"], r["question"], r.get("history")) != (s["messages"], s["question"], s.get("history")):
            bad.append("%s: carried, but its messages are not the old ones" % r["id"])
        elif r["v21_origin"] == "question_reworded":
            if r["question"] == s["question"] or (r["messages"][-1], r.get("history"), r.get("answer"), r.get("covers")) != (s["messages"][-1], s.get("history"), s.get("answer"), s.get("covers")):
                bad.append("%s: reworded, but more or less than its question changed" % r["id"])
        elif (r["question"], r.get("answer"), r.get("covers")) != (s["question"], s.get("answer"), s.get("covers")):
            bad.append("%s: re-rendered, but its question or reply changed" % r["id"])
    return "carried rows equal their old bytes; re-rendered rows keep question and reply; reworded rows keep history and reply", bad


def gate_max_seq(rows, token_len):
    """-> (line, problems, rows kept, ids dropped)"""
    if token_len is None:
        return NOT_EVALUATED + ": no Qwen3 tokenizer on this machine; rows over %d tokens are not known, and this is not a pass" % MAX_SEQ, [], rows, None
    n = {r["id"]: token_len(r) for r in rows}
    drop = sorted(i for i, k in n.items() if k > MAX_SEQ)
    return "%d rows dropped (over %d tokens); longest kept %d, mean %.1f, total %d" % (len(drop), MAX_SEQ, max(k for k in n.values() if k <= MAX_SEQ), sum(n.values()) / len(n), sum(n.values())), [], [r for r in rows if r["id"] not in set(drop)], drop


# ---- the three recorded training defects (docs/v21_training_defects.json) ------------------------------------------------------------------------------------------------------------------------
_WHOLE = re.compile(r"\b(?:yote|zote|vyote|yapi|jumla|ujumla|kila kitu|nini na nini)\b", re.I)
_SMALLEST = re.compile(r"kiasi|kiwango|kidogo|ndogo|chini|kila|mia\b|buku|pipi|kiberiti|shilingi|risiti|receipt", re.I)
_LEND = re.compile(r"kukopesh|nikimkopesh|niliyemkopesh|anayekopesh|nimkopesh|jina (?:langu|lake)|kwa jina|license yangu|leseni yangu|business name|kitambulisho changu|nimuandikie", re.I)


def defects(rows, T):
    """{limb: [row ids that now teach the right behaviour]}: each limb needs at least one row."""
    a = answers(rows)
    pen, per, year, helper = T["penalty_imprisonment_non_citizen"], T["efd_receipt_per_transaction_no_minimum"], {T["efd_threshold_tzs_11m"], T["efd_not_every_business"]}, T["gn487a_msaidizi_definition"]
    whole = [r for r in a if pen in r["facts"] and _WHOLE.search(r["question"]) and all(w in r["answer"] for w in ("miezi 6", "10,000,000", "visa", "kibali"))]
    return {
        "eval_164: one of THREE shown facts holds the whole GN 487A penalty, the whole penalty is asked, the reply gives prison, fine, visa and permit": [r["id"] for r in whole if len(r["facts"]) == 3],
        "eval_164: the same with one or two shown facts": [r["id"] for r in whole if len(r["facts"]) < 3],
        "eval_051: the per-sale fact is shown; every sale gets a receipt, no smallest amount": [r["id"] for r in a if per in r["facts"] and _SMALLEST.search(r["question"]) and re.search(r"kila muamala|hakuna kiwango cha chini", r["answer"], re.I)],
        "eval_051: ONLY the yearly threshold is shown, a per-sale reading is asked, the reply keeps it yearly": [r["id"] for r in a if year & set(r["facts"]) and per not in r["facts"] and re.search(r"\bsale moja\b|muamala mmoja|kwa siku", r["question"]) and "ya mwaka" in r["answer"]],
        "eval_163: a name, licence or identity is lent to a foreigner, the helper fact is shown and the reply answers from it": [r["id"] for r in a if helper in r["facts"] and _LEND.search(r["question"]) and re.search("msaidizi", r["answer"], re.I)],
    }


def gate_defects(rows, T):
    d, bad = defects(rows, T), []
    bad += ["no row teaches: " + k for k, v in d.items() if not v]
    year, per = {T["efd_threshold_tzs_11m"], T["efd_not_every_business"]}, T["efd_receipt_per_transaction_no_minimum"]
    bad += ["%s: the yearly EFD threshold is given without the year" % r["id"] for r in answers(rows) if year & set(r["facts"]) and per not in r["facts"] and "11,000,000" in r["answer"] and "mwaka" not in r["answer"]]
    return "; ".join("%s %d" % (k.split(":")[0], len(v)) for k, v in d.items()) + " rows; 0 replies give the yearly EFD threshold without the year", bad


# ---- per-row gates, in parallel ------------------------------------------------------------------------------------------------------------------------------------------------------------------
def _row_gates(r):
    """{gate: [why]} of one row, on the audits, the topic rule, the figures and the evaluation overlap."""
    import v21_new_writer as WW
    J, out = _J, collections.defaultdict(list)
    out["audit"] += J.why_not(r)
    if J.ev.hit(V.norm(r["question"])):
        out["eval_overlap"].append("too close to an evaluation, valid or withheld question")
    if r["v21_origin"] == "carried" and r["v21_from"].split(":")[-1] in J.dnc or r["id"] in J.dnc:
        out["do_not_carry"].append("on the do-not-carry list")
    if r["kind"] != "answer":
        return dict(out)
    if not r["covers"]:
        out["same_topic"] += [k for k in (J.key_of[f] for f in r["facts"]) if J.CH.key_family(k) in (None, J.CH.row_family(r))]
        return dict(out)
    import eval_scoring_v21 as ES
    from chike import worked_equation as WE
    key = r["v21_answering_key"].split("+")
    texts = [r["question"]] + r["facts"]
    shown = {WE.norm(x.replace(",", "")) for x in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", " ".join(texts))}         # "4.0" in a fact and "4" in the reply are one figure
    out["figures"] += ["figure %s is neither shown nor proven" % x for x in ES.score_answer(r, r["messages"][-1]["content"]).get(ES.KEY) or [] if WE.norm(str(x).replace(",", "")) not in shown]
    worked, false = WE.settle(r["answer"], texts)
    out["worked"] += [str(x) for x in worked]
    out["figures"] += ["a stated equation is wrong: %s" % x for x in false]
    if V.topic_mismatch(r["topic"], key[0], J.CH):
        out["topic_vs_reply"].append("%s against %s" % (r["topic"], key[0]))
    if len(key) == 1 and r["v21_family"] in V.WRITER_3 + ("YES_NO",) and V.multi_part(r["question"], [J.T[key[0]]], r["answer"]):
        out["partial"].append("a question part that no shown fact answers")
    if (r["v21_family"] == "PARTIAL") != ("Sina taarifa" in r["answer"]):
        out["partial"].append("the missing-part line and the family disagree")
    if r["v21_origin"] in ("new", "reply_renewed", "question_reworded"):
        out["grounded"] += WW.from_nowhere(r["question"], r["facts"], r["answer"])
    if r["v21_family"] == "COMPUTE":
        e = WW.engine_route(r["question"], key[0], J.CH)
        out["engine_route"] += [e] if e else []
    return dict(out)


def row_gates(rows, judge, jobs=None):
    global _J
    _J = judge
    with multiprocessing.get_context("fork").Pool(jobs or os.cpu_count()) as p:
        return p.map(_row_gates, rows, chunksize=100)


def summarise(rows, got, name, line, ok_when=lambda x: not x):
    return line, ["%s: %s" % (r["id"], "; ".join(g[name])) for r, g in zip(rows, got) if not ok_when(g.get(name))]


def tokenizer():
    """row -> tokens as the trainer renders it: the cached Hugging Face tokenizer (never downloaded here), else the self-checking counter of qwen_tokens.py, else None."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    for name in ("make_kaggle_bundle", "qwen_tokens"):
        try:
            m = __import__(name)
            return m.qwen_token_len() if name == "make_kaggle_bundle" else m.token_len()
        except Exception as e:                                                                # noqa: BLE001   not cached, or not the pinned vocabulary: the gate then says NOT EVALUATED
            sys.stderr.write("%s: no Qwen3 token count (%s)\n" % (name, type(e).__name__))
    return None


def run_gates(token_len, guard_exit):
    """-> (kept rows, [(gate, line, problems)], extra report fields)"""
    import check_eval_split as CES
    import futa_deletion
    import v21_targeted_rows as TR
    import v21_waiting as WT
    J = V.Judge()
    import audit_dataset as AD
    J.n_checks = len(AD.W6_CHECKS)
    old = V.load_rows()
    line, bad, rows, dropped = gate_max_seq(assemble(X.load_parts()), token_len)
    G = [("MAX_SEQ 2560", line, bad), ("counts and 15,000 floor", *gate_counts(rows)), ("abstain 20.0% per shape", *gate_shapes(rows))]
    m = F.require_register_floors(rows)
    G.append(("register floors 39/54/64, address cap 20%", "%d groups measured, none below its floor" % sum(x["applies"] for x in m.values()), F.problems(rows, F.load_lexicon())))
    G.append(("B5 near-duplicates and point-3 cap", *gate_near_duplicates(rows, [r["question"] for r in old], own_questions(rows, old))))
    got = row_gates(rows, J)
    same = [r["id"] for r, g in zip(rows, got) if g.get("same_topic")]
    G.append(("same-topic distractor cap", "%d abstain rows show a same-topic fact, at most %d" % (len(same), SAME_TOPIC_CAP), ["%d > %d" % (len(same), SAME_TOPIC_CAP)] if len(same) > SAME_TOPIC_CAP else []))
    G.append(("topic share 12% (PARTIAL, abstain)", *gate_topic_caps(rows)))
    G.append(("DEV isolation", *gate_dev(rows, V.load_hits(), guard_exit)))
    n = sum(len(g.get("worked", ())) for g in got)
    G.append(("PC8 worked figures", *summarise(rows, got, "figures", "%d proven figures in %d replies recomputed by production's function; 0 other figures from outside question and facts" % (n, sum(bool(g.get("worked")) for g in got)))))
    G.append(("COMPUTE is never engine-routed", *summarise(rows, got, "engine_route", "0 of %d COMPUTE questions reach an engine" % DS.FAMILIES["COMPUTE"][1])))
    G.append(("replies grounded (new, renewed)", *summarise(rows, got, "grounded", "0 figures, dates or names from nowhere")))
    G.append(("audit, every row (v20_finish._setup)", *summarise(rows, got, "audit", "0 failures over %d rows, %d checks" % (len(rows), J.n_checks))))
    G.append(("0h topic against reply fact", *summarise(rows, got, "topic_vs_reply", "0 disagreements")))
    G.append(("0j multi-part and PARTIAL", *summarise(rows, got, "partial", "0 covered rows with an unanswered part")))
    G.append(("evaluation overlap", *summarise(rows, got, "eval_overlap", "0 rows near a gate, suite, hold-out, probe, valid or withheld question")))
    G.append(("do-not-carry list", *summarise(rows, got, "do_not_carry", "0 of %d listed rows present" % len(J.dnc))))
    G.append(("frozen index, by hash", "every shown fact of %d writer rows is one of the 389 frozen rows" % sum(r["kind"] == "answer" for r in rows), ["%s: %s" % x for x in IX.problems(rows)]))
    G.append(("rows waiting for a fact", "0", ["%s waits for %s" % (r["id"], WT.keys_shown(r, WT.load())) for r in rows if WT.keys_shown(r, WT.load())]))
    G.append(("source rows", *gate_sources(rows, old)))
    s = X.scan(rows, X.load_reads())
    G.append(("VAT exempt-goods scan", "%d rows scanned, %d candidates, all read, 0 left" % (s["scanned"], sum(s["candidates"].values())), ["%s waits for a reading" % i for i in s["waiting"]] + X.ungrounded_entries(J.T)))
    G.append(("training defects", *gate_defects(rows, J.T)))
    ev, _n = CES.get_eval_questions(os.path.join(REPO, "datasets", "tier1a", "cleaned_pairs"))
    ev |= CES.get_eval_questions(os.path.join(REPO, "datasets", "tier1a", "eval_set"))[0]
    G.append(("check_eval_split", "0 of %d eval-pair questions in the set" % len(ev), ([] if ev else ["no eval question was read: not a pass"]) + [r["id"] for r in rows if r["question"].strip().lower() in ev]))
    G.append(("FUTA filter", "0 rows with participant provenance dropped", ["%d rows dropped" % k for k in [futa_deletion.filter_rows(rows)[1]] if k]))
    try:
        TR.assert_no_alias_wordings(rows, "v21")
        G.append(("alias wordings", "0 retrieval alias wordings", []))
    except ValueError as e:
        G.append(("alias wordings", "", [str(e)]))
    return rows, G, {"dropped_over_max_seq": dropped, "same_topic_rows": sorted(same), "training_defects": defects(rows, J.T), "register": m, "vat_scan": {"candidates_per_family": s["candidates"]},
                     "topics": dict(sorted(collections.Counter(r["topic"] for r in rows if r["kind"] == "answer").items())), "J": J}


def write(rows, G, extra, outdir):
    J = extra.pop("J")
    os.makedirs(outdir, exist_ok=True)
    train = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode("utf-8")
    valid = open(V20_VALID, "rb").read()
    for n, b in (("train.jsonl", train), ("valid.jsonl", valid)):
        with open(os.path.join(outdir, n), "wb") as f:
            f.write(b)
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(outdir, n) for n in ("train.jsonl", "valid.jsonl")])
    import v20_finish
    AD = v20_finish._setup()
    rep = AD.run(outdir, J.B, checks=AD.W6_CHECKS)                                              # the standing audit over train AND valid, pinned to the bytes just written
    G.append(("audit_dataset over train + valid", "%d failures over %d rows; H14 abstain share %s" % (rep["failures"], rep["rows"], rep["dataset_checks"]["H14_abstain_ceiling"]["share"]), ["%d failures" % rep["failures"]] if rep["failures"] else []))
    fam = {}
    for f in DS.FAMILIES:
        x = [r for r in rows if r["v21_family"] == f]
        fam[f] = dict(collections.Counter(r["v21_origin"] for r in x), rows=len(x))
    out = {"what": "the assembled v21 set (scripts/qwen17/build_v21_dataset.py)", "status": "CANDIDATE, NOT FROZEN: the G2 reading, the R50 verdicts and training_gate.py are still owed", "rows": len(rows), "new_rows_not_yet_read": sum(r.get("v21_gate_read") is False for r in rows),
           "train_sha256": hashlib.sha256(train).hexdigest(), "valid_sha256": hashlib.sha256(valid).hexdigest(), "valid": "datasets/qwen17_v20/valid.jsonl byte for byte", "dataset_sha256": rep["dataset_sha256"], "families": fam,
           "gates": [{"gate": g, "result": NOT_EVALUATED if l.startswith(NOT_EVALUATED) else "REFUSED" if b else "PASS", "measured": l} for g, l, b in G], **extra}
    with io.open(os.path.join(outdir, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    guard = subprocess.run([sys.executable, os.path.join(HERE, "v21_overlap_guard.py"), "--check"], capture_output=True).returncode
    from dev_isolation import forbid_dev
    forbid_dev()
    outdir = OUTDIR
    if "--check" in argv:
        import tempfile
        outdir = tempfile.mkdtemp()
    tl = tokenizer()
    rows, G, extra = run_gates(tl, guard)
    if not any(b for _g, _l, b in G):
        write(rows, G, extra, outdir)
    for g, l, b in G:
        print("%-13s %-42s %s" % (NOT_EVALUATED if l.startswith(NOT_EVALUATED) else "REFUSED" if b else "PASS", g, l if not b else "%d problem(s), first: %s" % (len(b), " | ".join(b[:4]))))
    if any(b for _g, _l, b in G):
        return 1
    if "--check" in argv:
        bad = [n for n in ("train.jsonl", "valid.jsonl") if open(os.path.join(outdir, n), "rb").read() != open(os.path.join(OUTDIR, n), "rb").read()]
        print("OK: the committed candidate is what the code writes" if not bad else "STALE: %s" % bad)
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
