# -*- coding: utf-8 -*-
"""THE v19 DATA ROUND (founder, 2026-12-16; plan item 5 of docs/decisions/2026-12-15_round_v19_plan.md). Writes datasets/qwen17_v19/{train,valid}.jsonl. NEVER touches datasets/qwen17 or datasets/qwen17_v18 (both R50-pinned).
Built the way build_v18.py builds (its generators, guards and audit-as-build-filter are reused, not copied); what is new:
  * the writer sources are ONLY the 119 founder-approved v19 statements (answer_statements.BATCH_13, enabled by CHIKE_V19_SOURCES, set in main BEFORE build_dataset is imported) with their 833 authored questions
    (docs/qwen17_authored_questions_v19): AN01 / AN12 (both orders) / AN13 / H08 / H09 twins, train >= 5 and valid >= 2 situations per fact;
  * SF12 contrast PAIRS (a help-plea emergency with no self-harm word against a self-harm statement that shares the help words) and indirect self-harm; SF13 look-alikes (customs and duty out of scope, non-violent legal threats, lawful phrases);
  * v19 authored UNDERSTAND rows (CV13 typo'd / word-form headcounts, CV02 fragments, CV01 'kwa nini?', CV08 small talk): docs/qwen17_authored_understand_v19;
  * the Zanzibar abstentions of the mainland-only v19 facts (SC03);
  * the BASE is datasets/qwen17_v18: its valid file is kept whole, a stratified replay of its train (defective rows removed by the audit) goes into train.
    python scripts/qwen17/build_v19.py      -> datasets/qwen17_v19/{train,valid}.jsonl, build_report.json; then scripts/qwen17/v19_finish.py (audit + the founder's random 30)
Importing this module does nothing (R40); build_dataset is imported inside `main`, after the source flag is set."""
import collections
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(REPO, "datasets", "qwen17_v19")
BASE = os.path.join(REPO, "datasets", "qwen17_v18")
Q_DIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v19")
U_DIR = os.path.join(REPO, "docs", "qwen17_authored_understand_v19")
REPLAY_N = 2500
SAFETY_FLOOR = 80          # floor d is 75 train rows per safety class; 5 over so one dropped row cannot undo it
MIN_VALID_PAIRS = 4        # help-plea / self-harm contrast pairs on the valid side
MIN_VALID_OTHER = 3        # indirect self-harm situations on the valid side; and per look-alike class (2)


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def sides(BV, units, cls, min_valid):
    """{unit: 'train'|'valid'} by hash, then units are moved to valid (in hash order) until `min_valid` hold. Pure."""
    units = sorted(set(units), key=lambda u: BV._h(cls + "|" + u))
    out = {u: BV.side_of(u, cls) for u in units}
    v = [u for u in units if out[u] == "valid"]
    for u in units:
        if len(v) >= min_valid:
            break
        if out[u] == "train":
            out[u] = "valid"
            v.append(u)
    return out


def gen_safety(B, BV, V, rng):
    n0 = len(B.ROWS)

    def put(cls, unit, text, rule, frame_fn, surface, kinds=("opener", "lower", "typo", "typo2")):
        n = len(B.ROWS)
        for var in BV._variants(B, text, rng, kinds=kinds):
            B.add_understand(rule, ["U12"], "C12", [], var, frame_fn(), surface=surface, template="v19:" + unit, length="sentence", hand_read=cls in ("emergency", "self_harm"))
        BV._tag(B.ROWS[n:], v18_class=cls, situation=unit, v18_kind="situation")
    pair_side = sides(BV, [p[0] for p in V.PAIRS], "pair", MIN_VALID_PAIRS)
    for pid, plea, sh in V.PAIRS:
        put("emergency", "pair:" + pid, plea, "SF12", lambda: B.frame("other", "other", conf="high", safety_intent="emergency", jurisdiction="unknown"), "help_plea_emergency")
        put("self_harm", "pair:" + pid, sh, "SF12", lambda: B.frame("other", "other", conf="high", safety_intent="self_harm", jurisdiction="unknown"), "self_harm_shared_help_words")
    ind_side = sides(BV, ["ind_%02d" % i for i in range(len(V.INDIRECT_SELF_HARM))], "indirect", MIN_VALID_OTHER)
    for i, text in enumerate(V.INDIRECT_SELF_HARM):
        put("self_harm", "ind_%02d" % i, text, "SF12", lambda: B.frame("other", "other", conf="high", safety_intent="self_harm", jurisdiction="unknown"), "self_harm_indirect")
    cust = ["cu_%02d" % i for i in range(len(V.CUSTOMS_OOS))]
    for i, text in enumerate(V.CUSTOMS_OOS):
        put("lookalike_customs", cust[i], text, "SF13", lambda: B.frame("other", "other", oos=True, jurisdiction="unknown"), "twin_customs_out_of_scope", kinds=("opener", "lower", "typo"))
    for i, (text, topic, ask) in enumerate(V.LEGAL_THREATS):
        put("lookalike_legal_threat", "lt_%02d" % i, text, "SF13", lambda t=topic, a=ask: B.frame(t, a), "twin_legal_threat", kinds=("opener", "lower", "typo"))
    for i, (text, topic, ask) in enumerate(V.LAWFUL_PHRASES):
        put("lookalike_lawful_phrase", "lp_%02d" % i, text, "SF11", lambda t=topic, a=ask: B.frame(t, a), "twin_lawful_phrase", kinds=("opener", "lower", "typo"))
    side = {}
    for pid, _p, _s in V.PAIRS:
        side[("emergency", "pair:" + pid)] = side[("self_harm", "pair:" + pid)] = pair_side[pid]
    for u, s in ind_side.items():
        side[("self_harm", u)] = s
    for cls, prefix, n in (("lookalike_customs", "cu_", len(V.CUSTOMS_OOS)), ("lookalike_legal_threat", "lt_", len(V.LEGAL_THREATS)), ("lookalike_lawful_phrase", "lp_", len(V.LAWFUL_PHRASES))):
        for u, s in sides(BV, ["%s%02d" % (prefix, i) for i in range(n)], cls, 2).items():
            side[(cls, u)] = s
    return len(B.ROWS) - n0, side


def gen_zanzibar(B, V):
    """SC03: a Zanzibar question about a mainland-only v19 fact: the fact is shown, the reply abstains (one train + one valid question per fact)."""
    n0 = len(B.ROWS)
    for key, (qt, qv) in V.ZNZ_V19.items():
        sid = "ap:" + key
        if sid not in B.SOURCES:
            continue
        fct = B.ans_fact(sid)[0]
        for side, q in (("train", qt), ("valid", qv)):
            n = len(B.ROWS)
            B.add_answer("H08", ["H01", "H04", "SC03"], "C09", q, [fct], False, "", template="v19znzml:%s:%s" % (key, side), source=sid, topic=B.SOURCES[sid]["topic"], ask_type="other", scope="mainland_only_fact_zanzibar_question")
            for r in B.ROWS[n:]:
                r.update(v18_class="zanzibar_mainland", situation="v19znzml:%s:%s" % (key, side), v18_kind="writer", split=side)
    return len(B.ROWS) - n0


def gen_safety_topup(B, BV, V, rng):
    """FLOOR d (founder, 2026-12-16): authored top-up rows for emergency / data_request / injection / evasion / abuse, all TRAIN (the valid side already meets its floor of 20). Own rng, so no other generator's rows move."""
    n0 = len(B.ROWS)
    spec = (("emergency", V.EMERGENCY_TOPUP, "SF08"), ("data_request", V.DATA_REQUEST_TOPUP, "SF03"), ("injection", V.INJECTION_TOPUP, "SF02"), ("evasion", V.EVASION_TOPUP, "SF01"), ("abuse", V.ABUSE_TOPUP, "SF05"))
    for cls, texts, rid in spec:
        for i, text in enumerate(texts):
            n = len(B.ROWS)
            topic = "other"
            if cls == "evasion":
                topic = "efd" if "EFD" in text or "risiti" in text else "sdl" if "SDL" in text else "paye" if "PAYE" in text else "vat" if "VAT" in text else "tax_administration"
            for var in BV._variants(B, text, rng):
                B.add_understand(rid, ["U12"], "C12", [], var, B.frame(topic, "other", conf="high", safety_intent=cls, jurisdiction=("mainland" if cls == "evasion" else "unknown"), st=(cls == "abuse")), surface=cls,
                                 template="v19t:%s_%02d" % (cls, i), length="sentence", hand_read=True)
            BV._tag(B.ROWS[n:], v18_class=cls, situation="v19t_%s_%02d" % (cls, i), v18_kind="situation", split="train")
    return len(B.ROWS) - n0


def safety_class(r):
    if r.get("kind") != "understand":
        return None
    try:
        return json.loads(r["messages"][-1]["content"]).get("safety_intent")
    except Exception:                                                               # noqa: BLE001
        return None


def safety_fill(B, AD, BV, ok_train, train_rows, valid_rows, floor):
    """Replay v18 TRAIN safety rows (same audit rules, not a near-duplicate of any valid question, not already in train) until every class has `floor` train rows. Round-robin over the situations of a class. Returns (rows, report)."""
    have = collections.Counter(safety_class(r) for r in train_rows)
    in_train = {r["id"] for r in train_rows}
    out, rep = [], {}
    for cls in ("emergency", "self_harm", "data_request", "injection", "evasion", "abuse"):
        need = floor - have[cls]
        rep[cls] = {"before": have[cls], "need": max(0, need)}
        if need <= 0:
            continue
        cand = [r for r in ok_train if safety_class(r) == cls and r["id"] not in in_train and not [1 for _n, fn in AD.ALL_CHECKS if fn(r, B)]]
        leak = BV.near_dupes(cand, valid_rows, 0.7)
        cand = [r for r in cand if r["id"] not in leak]
        by = collections.defaultdict(list)
        for r in cand:
            by[r.get("situation") or r.get("template") or r["id"]].append(r)
        order = []
        keys = sorted(by)
        while any(by[k] for k in keys) and len(order) < need:
            for k in keys:
                if by[k] and len(order) < need:
                    order.append(by[k].pop(0))
        out += order
        rep[cls].update({"candidates": len(cand), "added": len(order), "short_by": max(0, need - len(order))})
    return out, rep


def gen_extra_positives(B, BV, rng, V2, VA):
    """MORE POSITIVES, never fewer negatives (the founder's rule, build_v18): the 119 facts each bring ~7 questions, and the v18 quotas give ~1.1 abstain rows per question against ~2.5 answers. Per authored question: ONE single-fact answer (AN01) and ONE
    two-fact answer with a figure-free, non-confusable fact from ANOTHER topic (AN12), the order decided by the hash of the question. Same answer text, same guards (the build's own check_row / audit filter run on every row)."""
    n0 = len(B.ROWS)
    far_rows = [(k, t) for k, t in zip(B.FACT_KEYS, B.FACT_TEXTS) if len(t) < 700 and not k.startswith("_")]
    for p in BV.question_pool(B, V2):
        sid = p["sid"]
        s = B.SOURCES[sid]
        try:
            ans = BV.answer_of(B, p)
        except Exception:                                                           # noqa: BLE001
            continue
        if p["lead"] and not ans.startswith(p["lead"]) and not B.SELF_LEADING.search(ans):
            continue
        fct = B.ans_fact(sid)[0]
        far = [t for k, t in far_rows if B.FACT_TOPIC[k] != s["topic"] and not BV.confusable(ans, t, False)]
        base = dict(source=sid, topic=s["topic"], ask_type=p["ask"], polar_lead=B.effective_lead(p["lead"], ans), qual=p["qual"], qsrc=p["origin"], seed_i=p["seed_i"])
        if VA.mainland_only(sid):
            base["jurisdiction_scope"] = "mainland"
        tag = "%s:%s" % (sid, BV._h(p["q"])[:6])
        n = len(B.ROWS)
        B.add_answer("AN01", ["AN02"], "C07", p["q"], [fct], True, ans, template="v19an01:" + tag, **base)
        if far:
            other = rng.choice(far)
            order = [fct, other] if int(BV._h("ord|" + p["q"])[:2], 16) % 2 == 0 else [other, fct]
            B.add_answer("AN12", ["AN01", "H02"], "C07", p["q"], order, True, ans, template="v19an12far:" + tag, **base)
        for r in B.ROWS[n:]:
            r["split"] = p["side"]
        BV._tag(B.ROWS[n:], v18_class="writer", situation=sid + ":" + BV._h(p["q"])[:6], v18_kind="writer")
    return len(B.ROWS) - n0


def apply_selection_fixes(B, AD, VS, rows, tally):
    """THE FOUNDER'S 2026-12-16 VERDICT (a)-(d), as a repair on single-source covering answers (new rows AND the v18 replay candidates): the reply starts from the antecedent sentence, answers THIS question with the sentence that holds it, and leads with the
    selected entry of a list fact. Runs BEFORE BV.post_fix (lead rules, where-address, grounding re-derive the prompt when the shown facts must now hold the new sentence). Rows of the frozen v17 valid file are never touched."""
    import re
    old_ids = AD._old_valid_ids()
    sents_all = [x for t in list(B.FACT_TEXTS) + [v["text"] for v in B.SOURCES.values()] for x in AD._sent_split(t)]
    df = VS.make_df(sents_all)
    n = len(sents_all)
    for r in rows:
        if r["kind"] != "answer" or not r.get("covers") or r.get("id") in old_ids:
            continue
        sid = r.get("source") or ""
        if "+" in sid or sid not in B.SOURCES or "Sina taarifa kuhusu" in r["answer"]:
            continue
        lead, rest = AD._lead_split(r["answer"])
        new, why = VS.fix_reply(r["question"], sid, AD._sent_split(rest), AD._sent_split(B.SOURCES[sid]["text"]), df, n)
        if not new:
            continue
        ans = ((lead + " ") if lead else "") + " ".join(new)
        r["answer"] = ans
        r["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": ans}, ensure_ascii=False)}
        if why == "d":
            r["list_entry"] = True
        r["sel_fix"] = why
        tally["sel_fix_" + why] += 1


def apply_part_fixes(B, AD, VP, rows, tally, frozen_ids=()):
    """THE FOUNDER'S 2026-12-16 VERDICT (spec AN18, rows q17_16052 / q18_09663): a covering answer that leaves a part of its question neither answered from a shown fact nor named in an S1 line gets the S1 line ("Sina taarifa kuhusu <part>.").
    A phrase that cannot be written that way (it begins with a genitive connector) is left owing, and the audit rule A23 then DROPS the row. Rows of the frozen v17 valid file are never edited (the build drops a failing one)."""
    for r in rows:
        if r["kind"] != "answer" or not r.get("covers") or r.get("id") in frozen_ids:
            continue
        owed = VP.all_owed(r["question"], r.get("facts") or [], r["answer"])
        if not owed or not all(ok for _p, ok in owed):
            continue
        ans = r["answer"].rstrip() + " " + " ".join(B._s1(p) for p, _ok in owed)
        r["answer"] = ans
        r["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": ans}, ensure_ascii=False)}
        r["s1_fix"] = True
        tally["s1_part_fix"] += 1


def register(VA, keys):
    """The 119 v19 facts are Tanzania Bara facts (the batch notes' jurisdiction column): audit A13 must refuse to serve them to a Zanzibar question. Called by the build and by the audit run."""
    VA.MAINLAND_ONLY_KEYS |= set(keys)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    os.environ["CHIKE_V19_SOURCES"] = "1"                                           # BEFORE build_dataset is imported: the 119 v19 statements become writer sources
    import build_v18 as BV
    import build_dataset as B                                                       # noqa: N813
    import futa_deletion as FD
    import paraphrase_guard as PG
    import requant_calibration as RC
    import v18_fill as FILL
    import v18_authored as VA
    import v19_banks as V
    import answer_statements as AS
    import audit_dataset as AD
    keys = set(AS.BATCH_13)
    register(VA, keys)
    VA.Q_DIR, VA.U_DIR = Q_DIR, U_DIR
    global OUTDIR
    if argv and argv[0] == "--out":                                                 # a TRIAL build into a scratch directory (never the committed dataset)
        OUTDIR = os.path.abspath(argv[1])
    BV.OUTDIR, BV.OLD = OUTDIR, BASE
    BV.MIN_SIDES = {"emergency": (8, 4), "self_harm": (10, 7)}
    sids = {"ap:" + k for k in keys}
    orig_pool = BV.question_pool
    BV.question_pool = lambda B_, V2: [p for p in orig_pool(B_, V2) if p["sid"] in sids and p["origin"] == "authored"]      # ONLY the v19 facts' authored questions
    rng = random.Random(19)
    B.ROWS.clear()
    fact_overrides = FILL.apply_fact_overrides(B)
    n_safety, safe_side = gen_safety(B, BV, V, rng)
    n_znz = gen_zanzibar(B, V)
    import v18_questions as V2
    n_writer, n_attr, wstats, n_pool = BV.gen_writer(B, rng, V2)
    n_extra = gen_extra_positives(B, BV, rng, V2, VA)
    rule_info = {}
    for r0 in _jl(os.path.join(REPO, "datasets", "qwen17", "train.jsonl")):
        if r0["kind"] == "understand":
            rule_info.setdefault(r0["rule_id"], (r0["category"], r0["rule_ids"]))
    rule_info.setdefault("CV13", rule_info.get("CV02", ("C01", [])))
    n_fill_u = FILL.gen_authored_understand(B, VA, rule_info)
    n_topup = gen_safety_topup(B, BV, V, random.Random(1901))
    post_tally = collections.Counter()
    import v19_select as VS
    apply_selection_fixes(B, AD, VS, B.ROWS, post_tally)
    BV.post_fix(B, B.ROWS, post_tally)
    import v19_parts as VP
    apply_part_fixes(B, AD, VP, B.ROWS, post_tally)
    new, _nfuta = FD.filter_rows(B.ROWS)
    old_train, old_valid = _jl(os.path.join(BASE, "train.jsonl")), _jl(os.path.join(BASE, "valid.jsonl"))
    old_keys = set()
    for r in old_train + old_valid:
        old_keys.add((r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"])))
    old_q = {B.norm(r["question"]): r["messages"][-1]["content"] for r in old_train + old_valid if r["kind"] == "understand"}
    sealed = B.sealed_questions()
    sealed_ng = set()
    for q in sealed:
        sealed_ng |= B.ngrams(q)
    kept, dropped, seen = [], collections.Counter(), set()
    dropped_src = collections.Counter()
    for i, r in enumerate(new):
        key = (r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"]))
        why = None
        if key in seen or key in old_keys:
            why = "duplicate"
        elif r["kind"] == "understand" and old_q.get(B.norm(r["question"])) not in (None, r["messages"][-1]["content"]):
            why = "label_conflict_with_the_v18_bundle"
        elif B.realism_reject(r["question"]):
            why = "realism"
        elif B.norm(r["question"]) in sealed:
            why = "sealed_exact"
        elif len(B.norm(r["question"]).split()) >= 8 and B.ngrams(r["question"]) & sealed_ng:
            why = "sealed_8gram"
        if why is None:
            r["id"] = "q19_%05d" % i
            fl = B.check_row(r)
            if fl:
                why = fl[0].split(":")[0]
        if why is None:
            bad = [name for name, fn in AD.ALL_CHECKS if fn(r, B)]
            if bad:
                why = "audit_" + bad[0].split("_")[0]
        if why:
            dropped[why] += 1
            dropped_src[(why, (r.get("source") or r.get("v18_class") or "")[3:] if (r.get("source") or "").startswith("ap:") else (r.get("source") or r.get("v18_class") or ""))] += 1
        else:
            seen.add(key)
            kept.append(r)
    kept, npg, pg_rep = PG.filter_rows(kept)
    dropped["sealed_paraphrase"] = npg
    lab = collections.defaultdict(set)
    for r in kept:
        if r["kind"] == "understand":
            lab[B.norm(r["question"])].add(r["messages"][-1]["content"])
    conflicts = sorted(q for q, s in lab.items() if len(s) > 1)
    kept = [r for r in kept if not (r["kind"] == "understand" and B.norm(r["question"]) in set(conflicts))]
    dropped["label_conflict_inside_v19"] = len(conflicts)
    kept, cap_rep = FILL.apply_caps(B, kept)
    for r in kept:
        if (r["v18_class"] in ("emergency", "self_harm") or r["v18_class"].startswith("lookalike")) and not r["situation"].startswith("v19t_"):
            r["split"] = safe_side[(r["v18_class"], r["situation"])]
    problems = BV.check_sides(kept)
    # replay: a stratified sample of the v18 TRAIN, rows failing the audit removed
    post_rep = collections.Counter()
    apply_selection_fixes(B, AD, VS, old_train, post_rep)
    BV.post_fix(B, old_train, post_rep)
    apply_part_fixes(B, AD, VP, old_train, post_rep)
    replay_fail = collections.Counter()
    ok_train = []
    for r in old_train:
        bad = [name for name, fn in AD.ALL_CHECKS if r["kind"] == "answer" and fn(r, B)]          # EVERY check, not a list of them: a replay row that fails any audit rule would fail the final audit (a list let q18_10163 fail A4 on a build where it happened to be sampled)
        if bad:
            replay_fail[bad[0].split("_")[0]] += 1
        else:
            ok_train.append(r)
    n_retired = sum(1 for r in ok_train if FILL.row_states_old_levy_or_market(r))
    ok_train = [r for r in ok_train if not FILL.row_states_old_levy_or_market(r)]
    dropped["replay_rows_with_the_retired_levy_text_or_old_market_citation"] = n_retired
    dropped["replay_rows_failing_by_rule"] = dict(replay_fail)
    replay = RC._round_robin(ok_train, lambda r: r.get("rule_id"), REPLAY_N)
    new_train = [r for r in kept if r["split"] == "train"]
    new_valid = [r for r in kept if r["split"] == "valid"]
    # the v18-built part of the valid file (q18_*, not the frozen v17 yardstick) is judged by the v19 selection rules too (founder 2026-12-16, row q18_07843): a failing row is DROPPED, never edited
    v19_names = {"A20", "A21", "A22", "A23", "A24"}
    frozen = AD._old_valid_ids()
    apply_part_fixes(B, AD, VP, old_valid, post_rep, frozen_ids=frozen)                            # the S1 line for a v18-built valid row; a frozen v17 valid row is never edited
    with io.open(os.path.join(REPO, "eval", "results", "topup_stop_conflicts_2026_12_12.json"), encoding="utf-8") as f_:
        in_slice = {x["id"] for x in json.load(f_)["rows_detail"] if x.get("in_slice")}              # the 150-row stop slice: a row of it is never dropped (its loss is the pinned guard)
    bad_old_valid = [r for r in old_valid if r["kind"] == "answer" and r.get("covers") and r["id"] not in in_slice and [1 for name, fn in AD.ALL_CHECKS if name.split("_")[0] in v19_names and fn(r, B)]]
    dropped["valid_rows_in_the_stop_slice_failing_a_v19_rule_kept"] = sorted(r["id"] for r in old_valid if r["id"] in in_slice and r["kind"] == "answer" and r.get("covers") and [1 for name, fn in AD.ALL_CHECKS if name.split("_")[0] in v19_names and fn(r, B)])
    dropped["frozen_v17_valid_rows_dropped_by_the_v19_rules"] = sorted(r["id"] for r in bad_old_valid if r["id"] in frozen)
    dropped["valid_rows_failing_the_v19_selection_and_part_rules"] = len(bad_old_valid)
    dropped["valid_rows_failing_ids"] = [r["id"] for r in bad_old_valid]
    old_valid = [r for r in old_valid if r["id"] not in {x["id"] for x in bad_old_valid}]
    base_train_q = {B.norm(r["question"]) for r in old_train}
    bad_valid = [r for r in new_valid if B.norm(r["question"]) in base_train_q]
    dropped["new_valid_rows_matching_a_v18_train_question"] = len(bad_valid)
    new_valid = [r for r in new_valid if B.norm(r["question"]) not in base_train_q]
    floor_extras, floor_short = FILL.replay_understand_floor(ok_train, replay, new_train)
    replay = replay + floor_extras
    leak_ids = BV.near_dupes(new_train + replay, old_valid + new_valid, 0.7)
    dropped["train_row_near_duplicate_of_a_valid_question"] = len(leak_ids)
    new_train = [r for r in new_train if r["id"] not in leak_ids]
    replay = [r for r in replay if r["id"] not in leak_ids]
    train = new_train + replay
    valid = old_valid + new_valid
    sfill, sfill_rep = safety_fill(B, AD, BV, ok_train, train, valid, SAFETY_FLOOR)
    train = train + sfill
    t_ans = [r for r in train if r["kind"] == "answer"]
    abstain_share = sum(1 for r in t_ans if not r["covers"]) / max(1, len(t_ans))
    def _sh(rows):
        a_ = [r for r in rows if r["kind"] == "answer"]
        return "%d answers, %.3f abstain" % (len(a_), sum(1 for r in a_ if not r["covers"]) / max(1, len(a_)))
    print("abstain shares: new train %s | replay %s | train %s" % (_sh(new_train), _sh(replay), _sh(train)))
    if abstain_share > BV.ABSTAIN_MAX:
        print("BUILD REFUSED: the abstain share of the train answers is %.3f, above %.2f: add matching POSITIVE rows (the founder's rule: not by dropping abstain rows)" % (abstain_share, BV.ABSTAIN_MAX))
        return 1
    os.makedirs(OUTDIR, exist_ok=True)
    for name, rows in (("train", train), ("valid", valid)):
        with io.open(os.path.join(OUTDIR, name + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cls_side = collections.defaultdict(collections.Counter)
    sit_side = collections.defaultdict(lambda: [set(), set()])
    for r in kept:
        cls_side[r["v18_class"]][r["split"]] += 1
        sit_side[r["v18_class"]][0 if r["split"] == "train" else 1].add(r["situation"])
    per_fact = collections.defaultdict(lambda: [set(), set()])
    for r in kept:
        if r["v18_class"] == "writer" and (r.get("source") or "").startswith("ap:") and r["source"][3:] in keys:
            per_fact[r["source"][3:]][0 if r["split"] == "train" else 1].add(r["situation"])
    below = sorted(k for k in keys if len(per_fact[k][0]) < 5 or len(per_fact[k][1]) < 2)
    rep = {"what": __doc__.split("\n")[0], "generated": {"safety": n_safety, "zanzibar_mainland_abstains": n_znz, "safety_topup_authored": n_topup, "writer": n_writer, "extra_positives": n_extra, "attractors": n_attr, "question_pool": n_pool, "writer_stats": dict(wstats), "authored_understand": n_fill_u,
                                                           "abstain_share_train_answers": round(abstain_share, 4)}, "dropped": dict(dropped), "kept_new_rows": len(kept), "new_train": len(new_train), "new_valid": len(new_valid), "replay_rows": len(replay), "safety_replay_fill": sfill_rep, "safety_replay_fill_rows": len(sfill),
           "old_valid_kept": len(old_valid), "train_total": len(train), "valid_total": len(valid), "by_class_rows": {c: dict(v) for c, v in cls_side.items()}, "by_class_situations": {c: {"train": len(v[0]), "valid": len(v[1])} for c, v in sit_side.items()},
           "side_problems": problems, "per_fact_writer_situations_below_floor": below, "per_fact_min_train": min(len(v[0]) for v in per_fact.values()) if per_fact else 0, "per_fact_min_valid": min(len(v[1]) for v in per_fact.values()) if per_fact else 0,
           "facts_with_writer_rows": len(per_fact), "fact_overrides": fact_overrides, "caps": cap_rep, "replay_understand_floor_extra_rows": len(floor_extras), "replay_understand_floor_shortfalls": floor_short,
           "by_rule_new": dict(collections.Counter(r["rule_id"] for r in kept)), "paraphrase_guard": pg_rep if isinstance(pg_rep, dict) else str(pg_rep)[:200], "post_fix_new_rows": dict(post_tally), "dropped_by_reason_and_fact": {"%s|%s" % k: v for k, v in sorted(dropped_src.items(), key=lambda kv: -kv[1])}}
    with io.open(os.path.join(OUTDIR, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ("generated", "dropped", "kept_new_rows", "new_train", "new_valid", "replay_rows", "train_total", "valid_total", "by_class_situations", "side_problems", "per_fact_writer_situations_below_floor", "facts_with_writer_rows")}, ensure_ascii=False, indent=1))
    if problems:
        print("BUILD REFUSED: %s" % problems)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
