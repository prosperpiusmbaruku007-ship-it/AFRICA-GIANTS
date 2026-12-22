# -*- coding: utf-8 -*-
"""THE v20 DATA ROUND (W6; founder, 2026-12-21; the clean-session brief). Writes datasets/qwen17_v20/{train,valid,withheld_h13}.jsonl and build_report.json. NEVER touches datasets/qwen17_v19 or earlier (R50-pinned).
Built the way build_v19.py builds (its helpers, guards and audit-as-build-filter are reused, not copied); what is new:
  * the NEW rows are SITUATIONS (scripts/qwen17/w6_gen.py): H10 quads/triples, H11 mined distractors with 4 matched answer arrangements, H12 one-fact rows, SC07 pairs + the PAYE-bands control, an R-set of DISTINCT answer questions, SF14-SF16 twins; a
    situation survives only if EVERY required leg survives the row checks (an abstain leg never ships without its answer leg);
  * the questions are docs/qwen17_authored_questions_v20 with their DECLARED answering keys and the founder-run mining result (docs/qwen17_authored_questions_v20/mining_result.json, pinned to the input hashes);
  * the BASE is datasets/qwen17_v19: its valid file is copied BYTE FOR BYTE, a stratified replay of its train (REPLAY_N = 2,500, the v19 value; defective rows removed by the audit) goes into train;
  * new rows go to TRAIN only, except the H13 slice, written to withheld_h13.jsonl and never in train or valid.
    python scripts/qwen17/build_v20.py [--out DIR]     -> build_report.json; then python scripts/qwen17/audit_dataset.py
Importing this module does nothing (R40); build_dataset is imported inside `main`, after the source flag is set."""
import collections
import hashlib
import io
import json
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(REPO, "datasets", "qwen17_v20")
BASE = os.path.join(REPO, "datasets", "qwen17_v19")
QDIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")
UDIR = os.path.join(REPO, "docs", "qwen17_authored_understand_v20")
R50_REPLAY_FIXES = {                                                              # founder's R50 sample, reject #13 (q17_03528): "kwa kila mzunguko wa likizo" never says what the cycle is; the served text does not define it, so the reply says so
    "q17_03623": "Sina taarifa kuhusu tarehe ya mwisho ya kulipa SDL, kwa hiyo siwezi kukokotoa siku za kuchelewa. Nilichonacho ni kwamba SDL ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho; inawahusu waajiri wenye wafanyakazi 10 au zaidi.",
    "q17_15501": "SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa. SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.",
    "q19_04257": "Mke au mume hupata asilimia 40 na watoto asilimia 60 wakigawana; mke au mume asiye na watoto tegemezi hupata asilimia 100; bila mke au mume watoto hupata asilimia 100; bila mke, mume wala watoto, wazazi hupata asilimia 100 maisha yote. Warithi ni mke au mume, mtoto chini ya miaka 18 (au 21 anaposoma kwa muda wote), na wazazi ikiwa hakuna mke, mume wala mtoto.",
    "q18_10163": "Sina taarifa ya jina la sasa la mfumo huo. Ritani ya mwaka ya kampuni inawasilishwa BRELA kwa fomu Na. 128 kupitia mfumo wa BRELA, na hujazwa kila mwaka tarehe ile ile kampuni ilipoandikishwa.",
    "q17_03528": "Sina taarifa ya urefu wa mzunguko wa likizo. Nilichonacho ni kwamba likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko, sikukuu zilizo ndani zikihesabiwa, na mfanyakazi analipwa mshahara wake.",
}
REPLAY_N = 2500                    # the v19 value; computed over the v19 train as a program (733 answers, 148 abstain, 1,767 understand before the audit's filters)
SAFETY_FLOOR = 80
ABSTAIN_MAX = 0.20
ABSTAIN_MARGIN = 0.195             # the build must clear the 0.20 ceiling with at least half a point of margin; 0.20 is the failure line
WITHHELD_SHARE = 0.25
ST_WITHHELD_ABSTAIN_MIN = 20       # H13
ST_TRAIN_SHARE_MIN = 0.105         # SCOPE_TRAP abstains >= 10% of the train abstains (+0.5 point of margin)
# design targets from the approved plan (docs/w6_plan_2026_12_21.md)
H11_TRAIN = {"ADJACENT_ASPECT": 133, "SCOPE_TRAP": 60}
H11_WITHHELD = {"ADJACENT_ASPECT": 44, "SCOPE_TRAP": 24}
H12_TOTAL, H12_WITHHELD = 120, 30
BAND_SHARE = 0.45                  # aim; the rule is >= 0.40 on BOTH the abstain and the answer side


def _jl(p):
    with io.open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def _h(x):
    import hashlib
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def load_authored():
    """-> (items, mining {id: record}, decisions). The mining file must be complete, cover every authored id and carry the SAME declared keys (the declarations were fixed before the run)."""
    items = []
    for fn in sorted(os.listdir(QDIR)):
        if fn.startswith("q_") and fn.endswith(".json"):
            stem = fn[2:-5]
            for it in json.load(io.open(os.path.join(QDIR, fn), encoding="utf-8"))["items"]:
                it["src"] = stem
                items.append(it)
    mining = json.load(io.open(os.path.join(QDIR, "mining_result.json"), encoding="utf-8"))
    assert mining["complete"] and len(mining["results"]) == len(items), "the mining result is incomplete or not for these questions"
    rec = {r["id"]: r for r in mining["results"]}
    for it in items:
        assert it["id"] in rec and rec[it["id"]]["declared_answering_keys"] == it["answering_keys"], "mining declared keys differ from the authored file: " + it["id"]
    dec = json.load(io.open(os.path.join(QDIR, "triple_decisions.json"), encoding="utf-8"))
    xdir = os.path.join(QDIR, "rset_extra")                                          # R-set-only extras authored AFTER the mining run (answer rows need no distractor): never in the mining cell, never H10 / H11 / H12 candidates
    extras = []
    if os.path.isdir(xdir):
        for fn in sorted(os.listdir(xdir)):
            if fn.startswith("q_") and fn.endswith(".json"):
                for it in json.load(io.open(os.path.join(xdir, fn), encoding="utf-8"))["items"]:
                    extras.append(dict(it, src="rsetx_" + fn[2:-5], unmined=True, rule="R"))
    sdir = os.path.join(QDIR, "sc07_extra")                                           # ONE SC07 pair authored AFTER the mining run (founder 2026-12-22, to reach the floor of 50): the rule stays SM / SZ; SC07 rows need no distractor, so it is never mined
    sc07x = []
    if os.path.isdir(sdir):
        for fn in sorted(os.listdir(sdir)):
            if fn.startswith("q_") and fn.endswith(".json"):
                for it in json.load(io.open(os.path.join(sdir, fn), encoding="utf-8"))["items"]:
                    sc07x.append(dict(it, src="sc07x_" + fn[2:-5], unmined=True))
    return items + extras + sc07x, rec, dec


def apply_triple_decisions(items, dec):
    """The founder's step 3: a B0 whose top mined row is a real answer is converted to a quad or dropped (ids reported). Decisions live in a sidecar so the mining input hashes stay pinned."""
    drop = set(dec.get("drop", []))
    conv = dec.get("convert_to_quad", {})
    out = []
    for it in items:
        if it["id"] in drop:
            continue
        if it["id"] in conv:
            it = dict(it, rule="B", answering_keys=list(conv[it["id"]]), converted_from="B0")
        out.append(it)
    return out


# Two R-set answer rows that the build-time audit passes and the STANDALONE audit (v20_finish.audit, the R50 limb (a)) fails with A10 (2026-12-21, found on the first full audit; the build and the standalone audit see a different
# rarity table that was not chased further, the standalone audit being the gate). Both are real defects read from the served text: one answers the leave-days sentence to a question about the notice period, one answers only the
# shareholder limb of a question naming applicant, shareholders and directors. DROPPED (founder: "fix from the served text or drop, reported"), by the template of the authored wording; reported in build_report.json.
STANDALONE_AUDIT_DROPS = set()                                                    # EMPTY since 2026-12-22: the cause was found and fixed (A10 now uses ONE pinned table); the two rows are judged by the audit like every other


def _rebalance_scope_trap(train_sits):
    """Keep SCOPE_TRAP >= 10% of the NEW TRAIN abstain rows after whole SCOPE_TRAP situations moved to the withheld file: if short, drop WHOLE H11 ADJACENT_ASPECT situations (abstain + matched answers, deterministic by hash) from the train situations. Runs BEFORE the R-set
    balance, so the balance sees the final abstain count (run after it, the trim left the H14 share at 19.6%, over the margin). Trimming removes abstains, so the ceiling only improves. -> (train_sits, report)"""
    def counts(sits):
        ab = [r for s in sits for r in s.rows if r["kind"] == "answer" and not r["covers"]]
        return len(ab), sum(1 for r in ab if r.get("sub_pattern") == "SCOPE_TRAP")
    def share(sits):
        n, st = counts(sits)
        return (st / n) if n else 1.0
    start = share(train_sits)
    removed = 0                                                                       # REPORT ONLY (founder 2026-12-22): the SCOPE_TRAP share is a composition DESIGN TARGET, not a pass bar; H11 ADJACENT_ASPECT situations are never trimmed to meet a ratio
    n, st = counts(train_sits)
    return train_sits, {"new_train_abstains": n, "scope_trap_abstains": st, "share_before": round(start, 4), "share_after": round(share(train_sits), 4), "adjacent_situations_trimmed": removed, "target": ST_TRAIN_SHARE_MIN, "thin_cell": share(train_sits) < 0.10, "reason": "THIN CELL BY DESIGN: the SCOPE_TRAP situations that survive the filters (H11 scope traps + SC07 pairs) are few; 22+ of their abstain rows go to the withheld H13 file (>= 20 needed there), so the train share is below the 10% composition target. H11 ADJACENT_ASPECT situations are never trimmed to meet a ratio."}


def _trim_replay_abstain_surplus(B, replay, new_train_rows, old_valid):
    """H14 margin (founder 2026-12-22: ceiling under 20% WITH margin). Trimming whole situations cannot move the share (a situation is ~1 abstain to 4 answers, the same ratio), so when the share of the train answers that abstain is over ABSTAIN_MARGIN the SURPLUS replayed
    abstain rows are trimmed instead: abstain-only rule families (every row an abstain) are cut back, family by family from the largest surplus, but NEVER below the family's coverage-grid floor counted with the valid file. Deterministic (hash order). -> (replay, report)"""
    floors = rule_floors(B)
    def ans_counts(rep):
        a = [r for r in rep + new_train_rows if r["kind"] == "answer"]
        return len(a), sum(1 for r in a if not r["covers"])
    n0, ab0 = ans_counts(replay)
    rep_out = {"share_before": round(ab0 / max(1, n0), 4), "trimmed": {}}
    target = ABSTAIN_MARGIN - 0.002
    cnt = collections.Counter(r["rule_id"] for r in replay) + collections.Counter(r["rule_id"] for r in new_train_rows) + collections.Counter(r["rule_id"] for r in old_valid)
    pools = collections.defaultdict(list)
    for r in sorted(replay, key=lambda r: hashlib.sha256(("trim|" + r["id"]).encode()).hexdigest()):
        if r["kind"] == "answer" and not r["covers"]:
            pools[r["rule_id"]].append(r)
    drop = set()
    while True:
        n, ab = ans_counts([r for r in replay if r["id"] not in drop])
        if ab / max(1, n) <= target:
            break
        surplus = sorted(((cnt[rid] - floors.get(rid, 0), rid) for rid in pools if pools[rid]), reverse=True)
        if not surplus or surplus[0][0] <= 0:
            break
        _s, rid = surplus[0]
        victim = pools[rid].pop()
        drop.add(victim["id"])
        cnt[rid] -= 1
        rep_out["trimmed"][rid] = rep_out["trimmed"].get(rid, 0) + 1
    replay = [r for r in replay if r["id"] not in drop]
    n1, ab1 = ans_counts(replay)
    rep_out.update(share_after=round(ab1 / max(1, n1), 4), rows_trimmed=len(drop))
    return replay, rep_out


def rule_floors(B):
    """{rule id: floor} exactly as the coverage grid (v20_finish.grid) computes it: handler-owned and property rules 0, FLOOR_OVERRIDES, 200 for HEAVY rules, else 50."""
    import re
    import outputs as O
    spec = io.open(os.path.join(B.REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    heavy = set(json.load(io.open(os.path.join(HERE, "allocation.json"), encoding="utf-8"))["HEAVY"])
    return {rid: (0 if (rid in O.HANDLER_OWNED or rid in O.PROPERTY_RULES) else O.FLOOR_OVERRIDES.get(rid, 200 if rid in heavy else 50)) for rid in re.findall(r"^\| ((?:U|CV|RT|AN|H|SC|SF|AB|TN)\d+) \|", spec, re.M)}


def _h11_band_trim(O, train_sits):
    """Founder 2026-12-22 step 2: when the share of H11 abstain rows in the high overlap band (>= 0.4) is under 0.40, remove the FEWEST low-band H11 situations (whole situations, lowest abstain overlap first) until it is >= 0.40. -> (train_sits, report)"""
    def abs_rows(s):
        return [r for r in s.rows if r.get("h11_leg") == "abstain"]

    def share(r):
        return O.overlap_share(r) or 0.0
    h11 = [s for s in train_sits if s.rule == "H11"]
    tot = sum(len(abs_rows(s)) for s in h11)
    hi = sum(1 for s in h11 for r in abs_rows(s) if share(r) >= 0.4)
    rep = {"abstain_rows_before": tot, "high_before": hi, "share_before": round(hi / max(1, tot), 3), "removed": []}
    low = sorted([s for s in h11 if abs_rows(s) and not any(share(r) >= 0.4 for r in abs_rows(s))], key=lambda s: (max(share(r) for r in abs_rows(s)), s.id))
    gone = set()
    for s in low:
        if tot and hi / tot >= 0.402:
            break
        tot -= len(abs_rows(s))
        gone.add(s.id)
        rep["removed"].append({"id": s.id, "abstain_rows": len(abs_rows(s)), "max_overlap": round(max(share(r) for r in abs_rows(s)), 3), "rows": len(s.rows)})
    rep.update(abstain_rows_after=tot, share_after=round(hi / max(1, tot), 3), situations_removed=len(gone))
    return [s for s in train_sits if s.id not in gone], rep


def _ceiling_fill(AD, BV, ok_train, replay, new_train_rows, sfill, old_valid):
    """Founder 2026-12-22 step 3: while the abstain share of the train answers is >= the margin, add replayed v19 ANSWER rows (covers true) from the UNUSED audited v19 train pool, stratified by family (round-robin), deterministic. H10/H11/H12 rows are never trimmed for this.
    -> (extra rows, report)"""
    import requant_calibration as RCQ
    used = {r["id"] for r in replay} | {r["id"] for r in sfill}
    pool = [r for r in ok_train if r["id"] not in used and r["kind"] == "answer" and r["covers"]]
    leak = BV.near_dupes(pool, old_valid, 0.7)
    pool = [r for r in pool if r["id"] not in leak]

    def share(extra):
        c = AD.abstain_ceiling([dict(r, _file="train.jsonl") for r in new_train_rows + replay + extra + sfill])
        return c["share"]
    extra, before = [], share([])
    target = ABSTAIN_MARGIN - 0.0005
    while share(extra) >= target and len(extra) < len(pool):
        extra = RCQ._round_robin(pool, lambda r: r.get("rule_id"), len(extra) + 10)
    return extra, {"share_before": before, "share_after": share(extra), "answer_rows_added": len(extra), "pool_size": len(pool), "by_family": dict(collections.Counter(r.get("rule_id") for r in extra))}



def _topup_to_floor(B, ok_train, replay, old_train, old_valid):
    """(2026-12-22, founder) every BASE family reaches its coverage-grid floor, or its full v19 count (train + valid) when v19 had fewer. The 2,500-row round-robin already takes whole small families; it falls short only where a family is large in v19 and was
    thinned (measured: H09 177 -> 32, H01 34 -> 33). A short family is topped up from its OWN unused audited v19 train rows, stratified by template (round-robin), deterministic. -> (replay, report)"""
    import requant_calibration as RC
    floors = rule_floors(B)
    have = collections.Counter(r["rule_id"] for r in replay) + collections.Counter(r["rule_id"] for r in old_valid)
    v19 = collections.Counter(r["rule_id"] for r in old_train) + collections.Counter(r["rule_id"] for r in old_valid)
    used = {r["id"] for r in replay}
    rep, extra = {}, []
    for rid, fl in sorted(floors.items()):
        goal = min(fl, v19[rid])
        need = goal - have[rid]
        if need <= 0:
            continue
        pool = [r for r in ok_train if r["rule_id"] == rid and r["id"] not in used]
        got = RC._round_robin(pool, lambda r: r.get("template"), need)
        extra += got
        rep[rid] = {"floor": fl, "v19_total": v19[rid], "had": have[rid], "needed": need, "added": len(got), "short_by": need - len(got)}
    return replay + extra, rep


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    os.environ["CHIKE_V19_SOURCES"] = "1"                                           # BEFORE build_dataset is imported: the v19 statements are sources
    os.chdir(REPO)                                                                  # precompute_rag_embeddings reads scripts/locked_facts.json relatively
    out_dir = OUTDIR
    if argv and argv[0] == "--out":
        out_dir = os.path.abspath(argv[1])
    import build_v18 as BV
    import build_dataset as B                                                       # noqa: N813
    import build_v19 as BV19
    import futa_deletion as FD
    PG = None                                                                       # paraphrase_guard loads e5: never imported or called here
    import requant_calibration as RC
    import v18_fill as FILL
    import v18_authored as VA
    import answer_statements as AS
    import audit_dataset as AD
    import w6_gold_checks as GC
    import v19_select as VS
    import v19_parts as VP
    import outputs as O
    import w6_gen as G
    import w6_mine_distractors as M
    BV19.register(VA, set(AS.BATCH_13))
    BV.OUTDIR, BV.OLD = out_dir, BASE
    rng = random.Random(20)
    B.ROWS.clear()

    items, mining, dec = load_authored()
    items = apply_triple_decisions(items, dec)
    sf_rows = json.load(io.open(os.path.join(UDIR, "safety_sf14_16.json"), encoding="utf-8"))["items"]
    keys_needed = {k for it in items for k in it["answering_keys"]}
    added, bad_src = G.register_served_sources(B, keys_needed)
    C = G.Ctx(B, BV, M, items, mining, rng)
    C.leads = json.load(io.open(os.path.join(QDIR, "polar_leads.json"), encoding="utf-8"))["leads"]
    by_sit = collections.defaultdict(list)
    for it in items:
        if it["rule"] in ("A", "B", "B0"):
            by_sit[it["sit"]].append(it)
    complete_sits = {s: g for s, g in by_sit.items() if any(i["rule"] == "A" for i in g) and any(i["rule"] in ("B", "B0") for i in g)}
    orphan_a = [i for s, g in by_sit.items() if s not in complete_sits for i in g if i["rule"] == "A"]              # a situation whose B0 was dropped: its A is an ordinary answer question
    sits = []
    sits += G.gen_h10(C, complete_sits)
    C.items = [i for i in items if not i.get("unmined") or i["rule"] in ("SM", "SZ")]                           # H11 / SC07 / safety read C.items: the unmined extras are R-set only
    sits += G.gen_h11(C)
    sits += G.gen_sc07(C)
    r_all = [i for i in items if i["rule"] == "R" and not i.get("unmined")]
    r_extra = [i for i in items if i.get("unmined") and i["rule"] == "R"]
    single = sorted([i for i in r_all if len(i["answering_keys"]) == 1], key=lambda i: _h("h12|" + i["id"]))
    sits += G.gen_h12(C, single)                                                    # a candidate for every single-key R question; the selection takes 120 and leaves the rest to the R-set
    sits += G.gen_h10_derived(C, [i for i in r_all + [x for x in items if x["rule"] == "M"]], 200)
    rset_pool = r_all + r_extra + orphan_a + [i for i in items if i["rule"] in ("M", "BD", "FD")]
    rset_sits_all = G.gen_rset(C, rset_pool)
    sf_sits = G.gen_safety(C, sf_rows, lambda text: BV._variants(B, text, rng, kinds=("lower", "typo"))[:3])

    # ---- row checks: every row of a situation goes through the SAME fixes and filters as every other new row of the v19 build
    sealed = B.sealed_questions()
    sealed_ng = set()
    for q in sealed:
        sealed_ng |= B.ngrams(q)
    old_train, old_valid = _jl(os.path.join(BASE, "train.jsonl")), _jl(os.path.join(BASE, "valid.jsonl"))
    old_keys = {(r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"])) for r in old_train + old_valid}
    post = collections.Counter()
    drop_reason = collections.Counter()
    sv20_hits = []                                                                    # authored template ids of rows dropped by the frozen sealed-v20 manifest hash (ids only, never text)
    seen = set()

    sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v20"))
    from overlap_check import norm as _SV20_NORM                                      # noqa: N813
    _man = json.load(io.open(os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json"), encoding="utf-8"))             # hashes only
    _PG_FLAGGED = set(json.load(io.open(os.path.join(HERE, "w6_paraphrase_flagged.json"), encoding="utf-8"))["question_hashes"])
    _SV20_HASHES = set(_man["question_hashes_sha256_of_normalised_text"]) | set(_man["safety_message_hashes_sha256_of_normalised_text"])
    verb_rows, verb_sits = collections.Counter(), collections.defaultdict(set)                  # every verbatim-check drop, counted by rule (founder 2026-12-22: never silent)
    verdicts = json.load(io.open(os.path.join(HERE, "w6_wording_verdicts.json"), encoding="utf-8"))   # the hand read (clean W6 session; the assistant's own verdicts, NOT the founder's): per-wording ok / fixed / dropped with a reason
    FIXED = dict(verdicts["fixed_answers"])
    FIXED_BY_Q = verdicts.get("fixed_by_question", {})

    def fix_rows(rows):
        BV19.apply_selection_fixes(B, AD, VS, rows, post)
        BV.post_fix(B, rows, post)
        BV19.apply_part_fixes(B, AD, VP, rows, post)
        for r in rows:
            if GC.fix_row(r):                                                          # W6 gold-vs-served fixes (superseded name, asked entry first): the reply changes, the checks then judge it
                post["w6_gold_fix"] += 1
            if r.get("kind") == "answer" and r.get("covers") and r.get("facts"):
                vk = "%s|%s|1" % (hashlib.sha1(r["question"].strip().lower().encode()).hexdigest()[:8], hashlib.sha1("\x1f".join(r["facts"]).encode()).hexdigest()[:10])
                if vk not in FIXED and hashlib.sha1(r["question"].strip().lower().encode()).hexdigest()[:8] in FIXED_BY_Q:                # a sweep fix written for the WORDING: every covering leg of it carries the same reply
                    FIXED[vk] = {"answer": FIXED_BY_Q[hashlib.sha1(r["question"].strip().lower().encode()).hexdigest()[:8]]}
                if vk in FIXED:                                                        # the hand read's reply (written from the shown text) REPLACES the generated one; the checks below still judge it
                    new = FIXED[vk]["answer"]
                    r["answer"] = new
                    r["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": new}, ensure_ascii=False)}
                    post["w6_verdict_override"] += 1

    def row_failure(r):
        key = (r["kind"], B.norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"]))
        if key in old_keys:
            return "duplicate_of_base"
        if B.realism_reject(r["question"]):
            return "realism"
        if B.norm(r["question"]) in sealed:
            return "sealed_exact"
        if hashlib.sha256(_SV20_NORM(r["question"]).encode("utf-8")).hexdigest() in _PG_FLAGGED:
            return "paraphrase_guard_flagged"                                          # founder's Kaggle run on a0a8e6f: e5 cosine >= 0.95 against the strict sealed families; never re-added (hashes in w6_paraphrase_flagged.json)
        if hashlib.sha256(_SV20_NORM(r["question"]).encode("utf-8")).hexdigest() in _SV20_HASHES:
            return "sealed_v20_exact_hash"                                            # the frozen sealed v20 set, by its one-way hashes in the committed MANIFEST (the text is never opened); tests/test_sealed_v20_frozen.py is the same check
        if len(B.norm(r["question"]).split()) >= 8 and B.ngrams(r["question"]) & sealed_ng:
            return "sealed_8gram"
        r.setdefault("id", "q20_tmp")
        fl = B.check_row(r)
        if fl:
            return "check_row:" + fl[0].split(":")[0]
        bad = [name for name, fn in AD.W6_CHECKS if fn(r, B)]
        if bad:
            return "audit:" + bad[0].split("_")[0]
        return None

    def vet(situations):
        ok = []
        for s in situations:
            fix_rows(s.rows)
            why = None
            for r, req in zip(s.rows, s.required):
                w = row_failure(r)
                if w and os.environ.get("W6_DUMP_FAIL") and r.get("covers") and r.get("answer"):          # diagnostic only: which check a reply fails (question, reason), appended to the file asked for
                    with io.open(os.environ["W6_DUMP_FAIL"], "a", encoding="utf-8") as _fh:
                        _fh.write(json.dumps({"q": r["question"], "why": w, "sit": s.id, "a": r["answer"][:120]}, ensure_ascii=False) + chr(10))
                if w:
                    drop_reason[w] += 1
                    if w == "check_row:not_verbatim":
                        verb_rows[s.rule] += 1
                        verb_sits[s.rule].add(s.id)
                    if w == "sealed_v20_exact_hash":
                        sv20_hits.append(r.get("template") or "?")
                    if req:
                        why = why or w
            if why:
                drop_reason["situation_dropped:" + s.rule] += 1
                continue
            s.rows = [r for r, req in zip(s.rows, s.required) if req or not row_failure(r)]
            ok.append(s)
        return ok

    dec_keys = json.load(io.open(os.path.join(HERE, "w6_key_decisions.json"), encoding="utf-8"))
    KEY_DROP = (set(dec_keys["drop_situations"]) | set(verdicts["drop_situations"])) - set(verdicts.get("reinstate_situations", {}))                                    # the hand-read declared-key audit (w6_key_decisions.json): situations whose handed non-answering fact answers, or whose declared fact does not
    key_dropped = []
    sits = vet(sits)
    rset_sits_all = vet(rset_sits_all)
    key_dropped = sorted(x.id for x in sits + rset_sits_all if x.id in KEY_DROP)
    if os.environ.get("W6_DUMP_DROPPED"):                                             # diagnostic only: the rows of every situation the hand read dropped (so a drop can be re-read), written where asked
        json.dump({x.id: [{k: r.get(k) for k in ("question", "facts", "covers", "answer", "kind")} for r in x.rows] for x in sits + rset_sits_all if x.id in KEY_DROP}, io.open(os.environ["W6_DUMP_DROPPED"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sits = [x for x in sits if x.id not in KEY_DROP]
    rset_sits_all = [x for x in rset_sits_all if x.id not in KEY_DROP]
    sf_sits = vet(sf_sits)
    print("surviving situations: new %d, rset %d, safety %d; skipped reasons: %s" % (len(sits), len(rset_sits_all), len(sf_sits), {k: len(v) for k, v in C.skipped.items()}))
    return _finish(locals())


def _finish(L):
    """Selection (a question is used by ONE situation; priority H10, H11 scope traps, H11 adjacent, H12, SC07, then the R-set), splits, replay, assertions and writing."""
    B, BV, BV19, FD, PG, RC, FILL, AD, O, G = L["B"], L["BV"], L["BV19"], L["FD"], L["PG"], L["RC"], L["FILL"], L["AD"], L["O"], L["G"]
    sits, rset_sits_all, sf_sits, C = L["sits"], L["rset_sits_all"], L["sf_sits"], L["C"]
    drop_reason = L["drop_reason"]
    print("survivors by rule/sub_pattern:", dict(collections.Counter((s.rule, s.sub_pattern, s.meta.get("kind") or s.meta.get("item_rule") or "", bool(s.meta.get("derived"))) for s in sits)))
    print("row drop reasons:", dict(drop_reason.most_common(25)))
    used = set()

    def qids(s):
        return {r["qid"] for r in s.rows if r.get("qid")}

    def free(s):
        return not (qids(s) & used)

    def claim(lst):
        for s in lst:
            used.update(qids(s))
        return lst

    def abstain_row(s):
        return next((r for r in s.rows if r.get("covers") is False), None)

    def high(s):
        a = abstain_row(s)
        return a is not None and (O.overlap_share(a) or 0.0) >= 0.4

    def pick_with_band(cands, n, salt):
        cands = sorted(cands, key=lambda s: _h(salt + s.id))
        hi = [s for s in cands if high(s)]
        chosen = hi[: min(len(hi), int(math.ceil(BAND_SHARE * n)))]
        rest = [s for s in cands if s not in chosen]
        return chosen + rest[: max(0, n - len(chosen))]

    train_sits, withheld_sits = [], []
    # H10: authored quads and triples first, then DERIVED quads only until the train core rows reach the floor
    auth = [s for s in sits if s.rule == "H10" and not s.meta.get("derived")]
    derived = sorted([s for s in sits if s.rule == "H10" and s.meta.get("derived")], key=lambda s: _h("dd|" + s.id))
    chosen_h10 = list(claim([s for s in auth if free(s)]))

    def train_core(lst):
        return sum(len(s.rows) - (1 if any(r.get("h10_leg") == "B_FB_with_F" for r in s.rows) else 0) for s in lst) * (1 - WITHHELD_SHARE)

    for s in derived:
        if train_core(chosen_h10) >= 215 or not free(s):
            continue
        chosen_h10.append(s)
        claim([s])
    for kind_rule in (lambda s: s.meta.get("kind") == "quad", lambda s: s.meta.get("kind") == "triple"):
        grp = sorted([s for s in chosen_h10 if kind_rule(s)], key=lambda s: _h("w|" + s.id))
        k = int(round(WITHHELD_SHARE * len(grp)))
        withheld_sits += grp[:k]
        train_sits += grp[k:]
    # H11 scope traps then adjacent aspect
    for sp in ("SCOPE_TRAP", "ADJACENT_ASPECT"):
        pool = [s for s in sits if s.rule == "H11" and s.sub_pattern == sp and free(s)]
        if sp == "ADJACENT_ASPECT":
            auth_pool = [s for s in pool if s.meta.get("item_rule") in ("M", "BD")]          # the authored adjacent-aspect wordings first, then the R questions that happen to have a same-topic neighbour
            r_pool = [s for s in pool if s.meta.get("item_rule") == "R"]
        else:
            auth_pool, r_pool = pool, []
        total = H11_TRAIN[sp] + H11_WITHHELD[sp]
        wanted = pick_with_band(auth_pool, total, "h11a|")
        if len(wanted) < total:
            wanted += pick_with_band(r_pool, total - len(wanted), "h11r|")
        n_w = min(H11_WITHHELD[sp], int(round(WITHHELD_SHARE * len(wanted))))
        if sp == "SCOPE_TRAP":
            n_w = min(len(wanted), max(n_w, ST_WITHHELD_ABSTAIN_MIN + 2))         # H13: a sub-pattern with fewer than 20 held-out rows is UNDER-COVERED; +2 buffers situations lost to later filters (founder 2026-12-22)
        wh = sorted(wanted, key=lambda s: _h("h11w|" + s.id))[:n_w]
        tr = [s for s in wanted if s not in wh]
        withheld_sits += claim(wh)
        train_sits += claim(tr)
    # H12 from questions nothing else used
    h12 = sorted([s for s in sits if s.rule == "H12" and free(s)], key=lambda s: _h("h12sel|" + s.id))[:H12_TOTAL]
    withheld_sits += claim(h12[:H12_WITHHELD])
    train_sits += claim(h12[H12_WITHHELD:])
    sc07 = [s for s in sits if s.rule == "SC07"]
    train_sits += claim(sc07)
    rset = [s for s in rset_sits_all if free(s)]
    print("selected: train situations %d, withheld %d, rset candidates %d" % (len(train_sits), len(withheld_sits), len(rset)))
    L.update(train_sits=train_sits, withheld_sits=withheld_sits, rset=rset)
    return _assemble(L)


def _register_balance(rows_of_fixed, rset, abstain_now, answers_other, margin):
    """Trim RURAL R-set situations (hash order) until business_market >= 40% and formal >= 30% of the new TRAIN answer rows, never below 20% rural. -> (kept_rset, report)."""
    def shares(extra):
        rows = rows_of_fixed + [r for s in extra for r in s.rows if r["kind"] == "answer"]
        c = collections.Counter(r.get("register") for r in rows)
        n = max(1, len(rows))
        return {k: c[k] / n for k in ("business_market", "formal", "rural_conversational")}, len(rows)
    keep = list(rset)
    before, nb = shares(keep)
    rural = sorted([s for s in keep if s.rows[0].get("register") == "rural_conversational"], key=lambda s: _h("reg|" + s.id), reverse=True)
    while rural:
        sh, _n = shares(keep)
        if sh["business_market"] >= 0.40 and sh["formal"] >= 0.30:
            break
        if sh["rural_conversational"] <= 0.21:
            break
        victim = rural.pop()
        n_ans_after = answers_other + sum(1 for x in keep if x is not victim for r in x.rows if r["kind"] == "answer") + len(rows_of_fixed)
        if abstain_now / max(1, n_ans_after) > margin - 0.003:                      # the ceiling outranks the register minimum: a rural row is never dropped if it would eat the abstain-ceiling margin
            break
        keep.remove(victim)
    after, na = shares(keep)
    return keep, {"before": {k: round(v, 3) for k, v in before.items()}, "after": {k: round(v, 3) for k, v in after.items()}, "rset_dropped": len(rset) - len(keep)}


NEED_LEGS = {"quad": {"A_F", "A_G", "B_F", "B_FB"}, "triple": {"A_F", "A_G", "B_F"}}


def _drop_broken(rows, remove_ids):
    """Remove `remove_ids`, then drop every situation that is no longer COMPLETE (an abstain leg without an answer leg, an H10 situation missing a required leg, an SC07 pair missing one side). -> (rows, [dropped situation ids])."""
    rows = [r for r in rows if r["id"] not in remove_ids]
    by = collections.defaultdict(list)
    for r in rows:
        by[r.get("situation")].append(r)
    bad = []
    for sit, rs in by.items():
        rule = rs[0].get("w6_rule")
        legs = {r.get("h10_leg") for r in rs}
        ans = [r for r in rs if r["kind"] == "answer" and r["covers"]]
        ab = [r for r in rs if r["kind"] == "answer" and not r["covers"]]
        broken = bool(ab) and not ans
        if rule == "H10":
            kind = "quad" if "B_FB" in legs or any(r.get("h10_leg") == "B_FB_with_F" for r in rs) else "triple"
            broken = broken or not NEED_LEGS[kind] <= legs
        if rule == "SC07" and not rs[0].get("control"):
            broken = broken or len(rs) != 2
        if broken:
            bad.append(sit)
    drop = set(bad)
    return [r for r in rows if r.get("situation") not in drop], bad


def _assemble(L):
    B, BV, BV19, FD, PG, RC, FILL, AD, O, G = L["B"], L["BV"], L["BV19"], L["FD"], L["PG"], L["RC"], L["FILL"], L["AD"], L["O"], L["G"]
    train_sits, withheld_sits, rset, sf_sits, C = L["train_sits"], L["withheld_sits"], L["rset"], L["sf_sits"], L["C"]
    old_train, old_valid = L["old_train"], L["old_valid"]
    post = collections.Counter()
    BV19.apply_selection_fixes(B, AD, L["VS"], old_train, post)
    BV.post_fix(B, old_train, post)
    BV19.apply_part_fixes(B, AD, L["VP"], old_train, post)
    _rf = dict(R50_REPLAY_FIXES, **json.load(io.open(os.path.join(HERE, "w6_wording_verdicts.json"), encoding="utf-8")).get("replay_fixes", {}))
    for r in old_train:                                                                # R50 sample #13 (founder 2026-12-22) and the served Act name, in the REPLAYED rows (valid is never touched)
        if r.get("id") in _rf:
            new = _rf[r["id"]]
            r["answer"] = new
            r["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": new}, ensure_ascii=False)}
            post["r50_replay_fix"] += 1
        if "(Sheria ya Kampuni)" in json.dumps(r, ensure_ascii=False):
            r["answer"] = (r.get("answer") or "").replace("(Sheria ya Kampuni)", "(Sheria ya Makampuni)")
            r["facts"] = [f.replace("(Sheria ya Kampuni)", "(Sheria ya Makampuni)") for f in r.get("facts", [])]
            r["messages"] = [dict(m, content=m["content"].replace("(Sheria ya Kampuni)", "(Sheria ya Makampuni)")) for m in r["messages"]]
            post["served_act_name_fix"] += 1
    replay_fail = collections.Counter()
    ok_train = []
    for r in old_train:
        bad = [name for name, fn in AD.W6_CHECKS if r["kind"] == "answer" and fn(r, B)]
        if bad:
            replay_fail[bad[0].split("_")[0]] += 1
        else:
            ok_train.append(r)
    n_retired = sum(1 for r in ok_train if FILL.row_states_old_levy_or_market(r))
    ok_train = [r for r in ok_train if not FILL.row_states_old_levy_or_market(r)]
    replay = RC._round_robin(ok_train, lambda r: r.get("rule_id"), REPLAY_N)
    replay, topup_rep = _topup_to_floor(B, ok_train, replay, old_train, old_valid)
    rep_ans = [r for r in replay if r["kind"] == "answer"]
    rep_abs = sum(1 for r in rep_ans if not r["covers"])
    train_sits, st_rebalance = _rebalance_scope_trap(train_sits)
    train_sits, h11_trim_rep = _h11_band_trim(O, train_sits)
    fixed_rows = [r for s in train_sits for r in s.rows if r["kind"] == "answer"]
    new_abs_now = sum(1 for r in fixed_rows if not r["covers"]) + sum(1 for s_ in train_sits for r in s_.rows if r["kind"] == "answer" and not r["covers"] and r not in fixed_rows)
    abstain_now = rep_abs + sum(1 for s_ in train_sits for r in s_.rows if r["kind"] == "answer" and not r["covers"])
    fixed_ans_only = [r for r in fixed_rows if r["covers"]]
    rset, regrep = _register_balance(fixed_ans_only, rset, abstain_now, len(rep_ans) - rep_abs, ABSTAIN_MARGIN)
    new_train_rows = [r for s in train_sits + rset + sf_sits for r in s.rows]
    new_withheld_rows = [r for s in withheld_sits for r in s.rows]
    for name, rows in (("train", new_train_rows), ("withheld_h13", new_withheld_rows)):
        for r in rows:
            r["split"] = name
    # deletion list + paraphrase guard on every NEW row, then ids
    new_all, _nfuta = FD.filter_rows(new_train_rows + new_withheld_rows)
    npg, pg_rep = 0, "SKIPPED: paraphrase_guard.filter_rows loads intfloat/multilingual-e5-base, and e5 is never loaded on this machine (founder rule: every e5 computation is a one-cell Kaggle CPU notebook). The guard (e5 cosine >= 0.95 against the pre-v20 sealed families) is therefore NOT applied in this build; see the report."
    keep_ids = {id(r) for r in new_all}
    new_train_rows = [r for r in new_train_rows if id(r) in keep_ids]
    new_withheld_rows = [r for r in new_withheld_rows if id(r) in keep_ids]
    for i, r in enumerate(new_train_rows + new_withheld_rows):
        r["id"] = "q20_%05d" % i
    leak = BV.near_dupes(new_train_rows + replay, old_valid, 0.7)
    new_train_rows, broken_a = _drop_broken(new_train_rows, leak)
    new_withheld_rows, broken_b = _drop_broken(new_withheld_rows, set())
    broken = broken_a + broken_b
    final_audit_dropped = []

    for _round in range(4):                                                           # the audit is the LAST word: a new row that fails it now (after every fix, id and filter) is removed with its situation, never shipped
        bad = {r["id"] for r in new_train_rows + new_withheld_rows if [1 for _n, fn in AD.W6_CHECKS if fn(r, B)] or r.get("template") in STANDALONE_AUDIT_DROPS}
        if not bad:
            break
        final_audit_dropped += sorted(bad)
        new_train_rows, b1 = _drop_broken(new_train_rows, bad)
        new_withheld_rows, b2 = _drop_broken(new_withheld_rows, bad)
        broken += b1 + b2
    h11_final = {"removed": []}                                                       # step 2 again on the FINAL rows (later filters move the share): remove whole low-band H11 situations, lowest abstain overlap first, until >= 0.402
    while True:
        h11a = [r for r in new_train_rows if r.get("h11_leg") == "abstain"]
        hi_n = sum(1 for r in h11a if (O.overlap_share(r) or 0) >= 0.4)
        if not h11a or hi_n / len(h11a) >= 0.402:
            break
        bysit = collections.defaultdict(list)
        for r in new_train_rows:
            if r.get("w6_rule") == "H11":
                bysit[r.get("situation")].append(r)
        lowsit = [(max((O.overlap_share(x) or 0) for x in rs if x.get("h11_leg") == "abstain"), sid, rs) for sid, rs in bysit.items()
                  if any(x.get("h11_leg") == "abstain" for x in rs) and not any((O.overlap_share(x) or 0) >= 0.4 for x in rs if x.get("h11_leg") == "abstain")]
        if not lowsit:
            break
        lowsit.sort(key=lambda t: (t[0], str(t[1])))
        _m, sid, rs = lowsit[0]
        new_train_rows, b3 = _drop_broken(new_train_rows, {x["id"] for x in rs})
        broken += b3
        h11_final["removed"].append({"situation": sid, "max_overlap": round(_m, 3), "rows": len(rs)})
    h11_final["share_after"] = round(sum(1 for r in new_train_rows if r.get("h11_leg") == "abstain" and (O.overlap_share(r) or 0) >= 0.4) / max(1, sum(1 for r in new_train_rows if r.get("h11_leg") == "abstain")), 3)
    replay = [r for r in replay if r["id"] not in leak]
    replay, trim_rep = _trim_replay_abstain_surplus(B, replay, new_train_rows, old_valid)
    floor_extras, floor_short = FILL.replay_understand_floor(ok_train, replay, new_train_rows)
    replay = replay + floor_extras
    train = new_train_rows + replay
    sfill, sfill_rep = BV19.safety_fill(B, AD, BV, ok_train, train, old_valid, SAFETY_FLOOR)
    train = train + sfill
    fill_extra, fill_rep = _ceiling_fill(AD, BV, ok_train, replay, new_train_rows, sfill, old_valid)
    replay = replay + fill_extra
    train = new_train_rows + replay + sfill
    L.update(replay=replay, ok_train=ok_train, replay_fail=replay_fail, topup=topup_rep, n_retired=n_retired, rep_ans=rep_ans, rep_abs=rep_abs, regrep=regrep, floor_extras=floor_extras, floor_short=floor_short, sfill=sfill, sfill_rep=sfill_rep,
             st_rebalance=st_rebalance, replay_trim=trim_rep, h11_trim_rep=dict(h11_trim_rep, final_pass=h11_final), fill_rep=fill_rep, new_train_rows=new_train_rows, new_withheld_rows=new_withheld_rows, train=train, npg=npg, pg_rep=pg_rep, leak=leak, rset_sits=rset, broken=broken, final_audit_dropped=final_audit_dropped)
    return _write(L)


def _retrieval_finding(L):
    """The mining result read against the declarations (ids and keys only): which wordings declared answerable did NOT get their answering fact in the production-selected set. A RETRIEVAL FINDING for a later round; training rows still hand the answering fact as designed, and nothing was changed to chase retrieval."""
    import topics as T
    unexpected, expected = [], collections.Counter()
    for it in L["items"]:
        rec = L["mining"].get(it["id"])
        if rec is None or rec["answering_selected"]:
            continue
        if not it["answering_keys"]:
            expected["declared_nothing_answers:" + it["rule"]] += 1
        elif it["rule"] == "SZ":
            expected["sc07_zanzibar_leg"] += 1
        else:
            top = {x["key"]: x["rank"] for x in rec["top4"]}
            unexpected.append({"id": it["id"], "rule": it["rule"], "topic": T.topic_of(it["answering_keys"][0]), "declared": it["answering_keys"], "declared_in_top4_rank": [top.get(k) for k in it["answering_keys"]]})
    return {"expected": dict(expected), "unexpected_count": len(unexpected), "unexpected_by_topic": dict(collections.Counter(u["topic"] for u in unexpected)), "unexpected_in_top4_but_not_selected": sum(1 for u in unexpected if any(u["declared_in_top4_rank"])),
            "unexpected_absent_from_top4": sum(1 for u in unexpected if not any(u["declared_in_top4_rank"])), "unexpected": unexpected}


def _fixed_wordings_not_in_final(L):
    """Wordings the hand read marked 'fixed' that are NOT in the final new rows (the fixed reply failed the verbatim check or another filter, so the situation was dropped; founder 2026-12-22: reported, not repaired this round). -> {by_rule, count}"""
    V = json.load(io.open(os.path.join(HERE, "w6_wording_verdicts.json"), encoding="utf-8"))
    have = {(r.get("w6_rule"), hashlib.sha1(r["question"].strip().lower().encode()).hexdigest()[:8]) for r in L["new_train_rows"] + L["new_withheld_rows"] if r["kind"] == "answer"}
    miss = [tuple(k.split("|")) for k, v in V["wordings"].items() if v[0] == "fixed" and tuple(k.split("|")) not in have]
    return {"count": len(miss), "by_rule": dict(collections.Counter(k[0] for k in miss))}


def _write(L):
    B, AD, O, G, C = L["B"], L["AD"], L["O"], L["G"], L["C"]
    out_dir, old_valid = L["out_dir"], L["old_valid"]
    train, new_train, new_wh, replay = L["train"], L["new_train_rows"], L["new_withheld_rows"], L["replay"]
    problems = []
    ceiling = AD.abstain_ceiling([dict(r, _file="train.jsonl") for r in train])
    ceiling["margin_target"] = ABSTAIN_MARGIN
    ceiling["with_real_replay"] = {"replay_n": REPLAY_N, "replay_answers": len(L["rep_ans"]), "replay_abstain": L["rep_abs"], "new_train_answers": sum(1 for r in new_train if r["kind"] == "answer"),
                                   "new_train_abstain": sum(1 for r in new_train if r["kind"] == "answer" and not r["covers"])}
    if not ceiling["ok"]:
        problems.append("H14: the abstain share of the train answers is %.3f, above %.2f" % (ceiling["share"], ABSTAIN_MAX))
    elif ceiling["share"] > ABSTAIN_MARGIN:
        problems.append("H14: the abstain share %.3f clears 0.20 but not the %.2f margin" % (ceiling["share"], ABSTAIN_MARGIN))
    h11_ab = [r for r in new_train if r.get("h11_leg") == "abstain"]
    h11_an = [r for r in new_train if r.get("h11_leg") == "answer"]
    band_ab = sum(1 for r in h11_ab if (O.overlap_share(r) or 0) >= 0.4) / max(1, len(h11_ab))
    band_an = sum(1 for r in h11_an if (O.overlap_share(r) or 0) >= 0.4) / max(1, len(h11_an))
    if band_ab < 0.40 or band_an < 0.40:
        problems.append("H11 band shares: abstain %.3f, answer %.3f (both must be >= 0.40)" % (band_ab, band_an))
    bad_rank = [r["id"] for r in h11_ab if not (r.get("distractor_rank") and r["distractor_rank"] <= 4 and r.get("distractor_score") and r["distractor_score"] >= 0.80)]
    if bad_rank:
        problems.append("H11: %d abstain rows without rank <= 4 and score >= 0.80" % len(bad_rank))
    one_ab = [r for r in new_train if r.get("h12_leg") == "one_fact_abstain"]
    one_an = [r for r in new_train if r["kind"] == "answer" and r["covers"] and len(r["facts"]) == 1]
    if len(one_an) < len(one_ab):
        problems.append("H12: one-fact answers %d < one-fact abstains %d" % (len(one_an), len(one_ab)))
    new_abs = [r for r in new_train if r["kind"] == "answer" and not r["covers"]]
    if len(one_ab) < 0.20 * len(new_abs):
        problems.append("H12: one-fact abstain rows %d are under 20%% of the new abstain rows %d" % (len(one_ab), len(new_abs)))
    by_sit = collections.defaultdict(list)
    for r in new_train + new_wh:
        by_sit[r.get("situation")].append(r)
    for sit, rows in by_sit.items():
        if rows and rows[0].get("w6_rule") == "H10":
            legs = {r["h10_leg"]: r for r in rows}
            if "A_F" in legs and "B_F" in legs and legs["A_F"]["facts"] != legs["B_F"]["facts"]:
                problems.append("H10 %s: F differs between (A,F) and (B,F)" % sit)
            if "B_FB" in legs and "B_FB_with_F" in legs and legs["B_FB"]["facts"][0] not in legs["B_FB_with_F"]["facts"]:
                problems.append("H10 %s: F_B differs between (B,F_B) and (B,F_B with F)" % sit)
        if any(r["kind"] == "answer" and not r["covers"] for r in rows) and not any(r["kind"] == "answer" and r["covers"] for r in rows):
            problems.append("situation %s has an abstain leg and no answer leg" % sit)
        if rows and rows[0].get("w6_rule") == "SC07" and not rows[0].get("control"):
            if len({tuple(r["facts"]) for r in rows}) != 1:
                problems.append("SC07 %s: the pair does not share its fact" % sit)
    sub = collections.Counter((("withheld" if r["split"] == "withheld_h13" else "train"), r.get("sub_pattern"), "abstain" if not r["covers"] else "answer") for r in new_train + new_wh if r["kind"] == "answer" and r.get("sub_pattern") not in (None, "-"))
    prim = collections.Counter(r["rule_id"] for r in new_train)
    h10_core = sum(1 for r in new_train if r["rule_id"] == "H10" and r.get("h10_leg") != "B_FB_with_F")
    floors = {}
    for rid, fl in (("H10", 200), ("H12", 50), ("SC07", 50), ("SF14", 100), ("SF15", 50), ("SF16", 50)):
        n = h10_core if rid == "H10" else prim[rid]
        floors[rid] = {"floor": fl, "rows": n, "met": n >= fl}
    wh_abs = collections.Counter(r.get("sub_pattern") for r in new_wh if r["kind"] == "answer" and not r["covers"])
    wh_ans = collections.Counter(r.get("sub_pattern") for r in new_wh if r["kind"] == "answer" and r["covers"])
    h13 = {sp: {"withheld_abstain": wh_abs[sp], "withheld_answer": wh_ans[sp], "under_covered": min(wh_abs[sp], wh_ans[sp]) < 20} for sp in ("ADJACENT_ASPECT", "UNRELATED_SAME_DOMAIN", "SCOPE_TRAP")}
    sits_all = L["train_sits"] + L["withheld_sits"]
    rep = {"what": __doc__.split("\n")[0], "base": "datasets/qwen17_v19", "replay_n": REPLAY_N,
           "replay": {"rows": len(replay) - len(L["floor_extras"]), "answers": len(L["rep_ans"]), "abstain": L["rep_abs"], "audit_failures": dict(L["replay_fail"]), "retired_levy_rows": L["n_retired"], "understand_floor_extra_rows": len(L["floor_extras"]), "understand_floor_shortfalls": L["floor_short"]},
           "new_train_rows": len(new_train), "new_withheld_rows": len(new_wh), "train_total": len(train), "valid_total": len(old_valid), "ceiling": ceiling, "new_rows_by_rule": dict(prim), "floors": floors,
           "h10": {"core_rows_train": h10_core, "authored_quads": sum(1 for s in sits_all if s.rule == "H10" and s.meta.get("kind") == "quad" and not s.meta.get("derived")), "derived_quads": sum(1 for s in sits_all if s.rule == "H10" and s.meta.get("derived")),
                   "triples": sum(1 for s in sits_all if s.rule == "H10" and s.meta.get("kind") == "triple")},
           "h11": {"abstain_rows": len(h11_ab), "answer_rows": len(h11_an), "band_high_share_abstain": round(band_ab, 3), "band_high_share_answer": round(band_an, 3)},
           "h12": {"one_fact_abstain": len(one_ab), "one_fact_answer": len(one_an)}, "sub_pattern_split": {"%s|%s|%s" % k: v for k, v in sorted(sub.items())}, "h13_withheld": h13, "register_balance": L["regrep"],
           "skipped_by_reason": {k: len(v) for k, v in sorted(C.skipped.items())}, "skipped_ids": {k: v for k, v in sorted(C.skipped.items()) if k in ("polar_no_lead", "mined_distractor_confusable")},
           "row_drop_reasons": dict(L["drop_reason"]), "paraphrase_guard_dropped": L["npg"], "near_duplicate_of_valid_dropped": len(L["leak"]), "safety_replay_fill": L["sfill_rep"], "situations_dropped_after_final_filters": L["broken"], "new_rows_dropped_by_the_final_audit": L["final_audit_dropped"], "valid_rows_dropped": L.get("valid_dropped", []), "triple_decisions": L["dec"], "replay_to_floor": {"families_topped_up": L["topup"], "replay_rows_total": len(L["replay"]), "train_total": len(L["train"])}, "sealed_v20_manifest_hash_drops": {"rows": len(L["sv20_hits"]), "authored_template_ids": sorted(set(L["sv20_hits"])), "note": "dropped by one-way hash match against eval/sealed_v20/MANIFEST.json; the sealed text was never opened"}, "scope_trap_rebalance": L.get("st_rebalance"), "key_audit_dropped_situations": L.get("key_dropped"), "gold_fixes_applied": dict(L.get("post") or {}).get("w6_gold_fix", 0), "a27_reorder_touched": L["GC"].REORDERED, "verdict_overrides_applied": dict(L.get("post") or {}).get("w6_verdict_override", 0), "verdict_file_drops": len(json.load(io.open(os.path.join(HERE, "w6_wording_verdicts.json"), encoding="utf-8"))["drop_situations"]), "replay_abstain_surplus_trim": L.get("replay_trim"), "verbatim_check_drops": {"rows_by_rule": dict(L["verb_rows"]), "situations_by_rule": {k: sorted(v) for k, v in L["verb_sits"].items()}}, "verdict_fixed_wordings_not_in_final": _fixed_wordings_not_in_final(L), "h11_band_trim": L.get("h11_trim_rep"), "ceiling_answer_fill": L.get("fill_rep"),
           "retrieval_finding": _retrieval_finding(L), "nnk_wordings_unread_by_production_readers": sorted(i["id"] for i in L["items"] if i.get("amount_unread_by_production_readers")), "problems": problems}
    os.makedirs(out_dir, exist_ok=True)
    rep["valid_rows_dropped"] = []                                                  # the VALID split is kept byte for byte (brief section 5); nothing is ever dropped from it
    for name, rows in (("train", train), ("withheld_h13", new_wh)):
        with io.open(os.path.join(out_dir, name + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps({k: v for k, v in r.items() if k != "_file"}, ensure_ascii=False) + "\n")
    shutil.copyfile(os.path.join(BASE, "valid.jsonl"), os.path.join(out_dir, "valid.jsonl"))   # EXACT byte copy of the base valid file (brief section 5: valid untouched)
    assert hashlib.sha256(open(os.path.join(BASE, "valid.jsonl"), "rb").read()).hexdigest() == hashlib.sha256(open(os.path.join(out_dir, "valid.jsonl"), "rb").read()).hexdigest(), "valid.jsonl must be byte-identical to the base"
    with io.open(os.path.join(out_dir, "build_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ("new_train_rows", "new_withheld_rows", "train_total", "ceiling", "floors", "h10", "h11", "h12", "register_balance", "problems")}, ensure_ascii=False, indent=1))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
