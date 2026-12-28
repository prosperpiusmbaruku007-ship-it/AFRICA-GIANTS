# -*- coding: utf-8 -*-
"""v21 PILOT 2 ROWS BUILDER (design: docs/decisions/2026-12-28_v21_pilot2_design.md; NOT RUN, NOT APPROVED until the founder signs it). Offline, deterministic, NO model, NO sealed text, NO new wording.
    python scripts/qwen17/build_pilot_v21p2.py            # writes datasets/qwen17_pilot_v21p2_A/ and _B/ (train.jsonl, valid.jsonl, build_report.json) and docs/pilot2_replay_manifest.json
    python scripts/qwen17/build_pilot_v21p2.py --check    # exit 0 only if the committed files equal what this script would write now

WHY (docs/decisions/2026-12-28_v21_pilot2_design.md section 1): the first pilot (v21p) trained 1,104 WRITER-ONLY rows on top of v20 with no replay; both arms tripped the CLEAN-slice guard at step 23 (arm A 0.07398, control B 0.08129 > 0.0695), and the 121
CLEAN rows are 71% understand frames, a task the pilot trained on 0 rows of. PILOT 2 = the same arm rows (byte for byte, already reviewed) PLUS ONE IDENTICAL REPLAY SET drawn from v20 train.

THE REPLAY SET (1,463 rows, the same in both arms, seed 20261228):
  * a stratified 29.5% sample of v20 train: UNDERSTAND rows 758 (of 2,573; stratified by rule id, v20 proportions) and WRITER rows 705 (of 2,392).
  * excluded BEFORE sampling: every id of docs/v21_do_not_carry_rows.json, every audit-flagged abstain row of v20 train (abstain_label_audit_rows_out.json, v20_train, reasons non-empty), the base rows the advisor dropped from the pilot arms,
    every row whose question is also a question of an arm row or whose id is an arm row's source row (a third exposure of one wording), and every row with a DEV r3 overlap (exact, Jaccard >= 0.7, 8-gram).
  * THE WRITER PART IS SHAPE-NEUTRAL (the one departure from "v20 proportions", stated in the design as decision D2): it is drawn so that the abstain share of the train answer rows by number of facts shown, on the exposure view v20 train + the arm + the
    replay, stays 0.200 at one fact and at two facts (arm A's design result): 1-fact 376 answer + 94 abstain, 2-fact 188 answer + 47 abstain, NO 3-fact row (v20's 3-fact rows have no abstain twin, so any would pull the 3-fact share below 0.19).
    The replay writer part is 20.0% abstain against v20's 19.4%, so the task share holds; only the n-facts composition differs.
Every replay row is a v20 train row with three added keys (`pilot_kind` = R_replay_v20, `pilot2_replay` = true, `pilot2_group`); the 1,104 arm rows are the v21p rows byte for byte. valid.jsonl is v20's valid file byte for byte.
Calls futa_deletion.filter_rows on every row it writes (R49)."""
import collections
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import build_pilot_v21p as BP  # noqa: E402

SEED_LABEL = "20261228"
ARM_SRC = {"A": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_A"), "B": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_B")}
OUT_DIRS = {"A": os.path.join(REPO, "datasets", "qwen17_pilot_v21p2_A"), "B": os.path.join(REPO, "datasets", "qwen17_pilot_v21p2_B")}
MANIFEST = os.path.join(REPO, "docs", "pilot2_replay_manifest.json")
DNC = os.path.join(REPO, "docs", "v21_do_not_carry_rows.json")
AUDIT_ROWS = os.path.join(REPO, "eval", "controls", "v21_phase0", "abstain_label_audit_rows_out.json")
# the base rows the advisor dropped from the pilot arms (build_pilot_v21p.py: BASE_DROPPED, BASE_DROPPED_LATE, AN12_DROPPED); a test pins this set to that source text
ADVISOR_DROPPED = {"q20_00127", "q20_00086", "q20_00328", "q20_00708", "q20_00438", "q20_00907", "q20_00763", "q20_00528", "q20_00728", "q20_00313", "q20_00288", "q20_00298", "q19_00791"}
# advisor 2026-12-28 (the 20-row replay sample): q17_16380 (AN10) is a two-part question (the DSE rate in 2021 AND now); the shown fact gives only the 25%-for-three-years rule and the reply presents it as complete: a partial answer labelled covers=true,
# against founder decision A. Removed from the replay; its slot is refilled in place by the next row of the same shape pool (nothing else moves).
REPLAY_REJECTED = {"q17_16380": "AN10: a two-part question (the DSE rate in 2021 AND now); the shown fact gives only the 25%-for-three-years rule and the reply presents it as complete without naming the missing part: a partial answer labelled as full, against founder decision A"}
WRITER_QUOTA = {(1, False): 376, (1, True): 94, (2, False): 188, (2, True): 47}      # (n facts shown, abstain) -> rows; no 3-fact row
N_WRITER = sum(WRITER_QUOTA.values())                                                 # 705
V20_N_WRITER, V20_N_UNDERSTAND = 2392, 2573
N_UNDERSTAND = round(N_WRITER / V20_N_WRITER * V20_N_UNDERSTAND)                      # 758: the same sampling fraction as the writer part
N_REPLAY = N_WRITER + N_UNDERSTAND                                                    # 1,463
REPLAY_KIND = "R_replay_v20"
GROUPS = {"U": "frame: topic / task / slots (U)", "CV": "frame: memory, follow-up, correction (CV)", "RT": "frame: engine routing slots (RT)", "SC": "frame: scope / out-of-scope (SC)", "SF": "frame: safety (SF)",
          "TN": "frame: tone and language (TN)", "AB": "frame: about Chike / small talk (AB)", "AN": "frame: partial-coverage qualifier (AN11)", "H": "frame: other (H)"}


def prefix(rule_id):
    return "".join(c for c in rule_id if c.isalpha())


def group_of(r):
    """The task family a row teaches (counts only; the sampling strata are the rule ids)."""
    if r["kind"] == "answer":
        return "writer: abstain (covers false)" if BP.cov(r) is False else "writer: answer (covers true)"
    return GROUPS.get(prefix(r["rule_id"]), "frame: other (" + prefix(r["rule_id"]) + ")")


def alloc(avail, weights, n):
    """Largest-remainder allocation of n over strata in proportion to `weights` (v20's per-stratum sizes), at least 1 each where the stratum has a candidate and n allows, never above `avail`;
    what a capped stratum cannot take goes to the others in proportion. PURE and deterministic (ties by stratum name)."""
    keys = sorted(k for k in weights if avail.get(k, 0) > 0)
    got = {k: 0 for k in keys}
    if n >= len(keys):
        for k in keys:
            got[k] = 1
    left = n - sum(got.values())
    while left > 0:
        room = [k for k in keys if got[k] < avail[k]]
        if not room:
            break
        tw = sum(weights[k] for k in room)
        quota = {k: weights[k] / tw * left for k in room}
        add = {k: min(int(quota[k]), avail[k] - got[k]) for k in room}
        if sum(add.values()) == 0:                      # only fractions remain: give one each by largest remainder
            order = sorted(room, key=lambda k: (-(quota[k] - int(quota[k])), k))
            for k in order[:left]:
                add[k] = 1
        for k in room:
            got[k] += add[k]
        left -= sum(add.values())
    assert sum(got.values()) == n, "cannot allocate %d rows (only %d available)" % (n, sum(got.values()))
    return got


def pools():
    """-> (candidate pool of v20 train rows after every exclusion, the exclusion counts). PURE given the committed files."""
    v20 = BP.jl(os.path.join(BP.V20, "train.jsonl"))
    arms = BP.jl(os.path.join(ARM_SRC["A"], "train.jsonl")) + BP.jl(os.path.join(ARM_SRC["B"], "train.jsonl"))
    dnc = set(json.load(io.open(DNC, encoding="utf-8"))["do_not_carry_all_ids"])
    flagged = {x["id"] for x in json.load(io.open(AUDIT_ROWS, encoding="utf-8"))["v20_train"] if x["reasons"]}
    arm_q = {BP.norm(r["question"]) for r in arms}
    arm_src = {(r.get("pilot_src_id") or "").split("_k")[0] for r in arms}
    dev = json.load(io.open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    ex = collections.Counter()
    keep = []
    for r in v20:
        base = r["id"].split("_k")[0]
        if r["id"] in dnc or base in dnc:
            ex["do_not_carry"] += 1
        elif r["id"] in REPLAY_REJECTED:
            ex["advisor_rejected_replay_row"] += 1
        elif r["id"] in flagged:
            ex["audit_flagged_abstain"] += 1
        elif base in ADVISOR_DROPPED:
            ex["advisor_dropped_base"] += 1
        elif BP.norm(r["question"]) in arm_q or base in arm_src or r["id"] in arm_src:
            ex["question_or_source_is_an_arm_row"] += 1
        else:
            keep.append(r)
    ov_bad = set()
    for r in keep:
        o = BP.overlap([r], dev)
        if o["exact"] or o["near_duplicate_jaccard_ge_0_7"] or o["shared_8gram"]:
            ov_bad.add(r["id"])
    ex["dev_r3_overlap"] = len(ov_bad)
    keep = [r for r in keep if r["id"] not in ov_bad]
    return v20, keep, dict(ex)


def select():
    v20, pool, ex = pools()
    chosen = []
    v20_by = collections.defaultdict(list)
    for r in v20:
        v20_by[r["rule_id"]].append(r)
    # writer part: per (n facts, abstain) pool, spread over the rule ids in v20's proportions
    pool_w = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in pool:
        if r["kind"] == "answer":
            pool_w[(len(BP.shown(r)), BP.cov(r) is False)][r["rule_id"]].append(r)
    for shape, quota in sorted(WRITER_QUOTA.items()):
        by = pool_w[shape]
        w = {k: sum(1 for x in v20_by[k] if x["kind"] == "answer" and (len(BP.shown(x)), BP.cov(x) is False) == shape) for k in by}
        got = alloc({k: len(v) for k, v in by.items()}, w, quota)
        for k, n in got.items():
            chosen += sorted(by[k], key=lambda r: BP.H("p2|" + r["id"]))[:n]
    # understand part: per rule id in v20's proportions
    by_u = collections.defaultdict(list)
    for r in pool:
        if r["kind"] == "understand":
            by_u[r["rule_id"]].append(r)
    w = {k: sum(1 for x in v20_by[k] if x["kind"] == "understand") for k in by_u}
    got = alloc({k: len(v) for k, v in by_u.items()}, w, N_UNDERSTAND)
    for k, n in got.items():
        chosen += sorted(by_u[k], key=lambda r: BP.H("p2|" + r["id"]))[:n]
    assert len(chosen) == N_REPLAY and len({r["id"] for r in chosen}) == N_REPLAY
    rows = []
    for r in chosen:
        x = dict(r)
        x["pilot_kind"] = REPLAY_KIND
        x["pilot2_replay"] = True
        x["pilot2_group"] = group_of(r)
        rows.append(x)
    rows.sort(key=lambda r: BP.H("p2|" + r["id"]))
    return rows, ex


def composition(rows):
    c = collections.Counter(group_of(r) for r in rows)
    return {k: c[k] for k in sorted(c)}


def exposure_balance(arm_rows, replay_rows):
    """The abstain share of the train ANSWER rows by number of facts, over v20 train + the arm rows + the replay rows (the replay counts again: it is a second look at those v20 rows)."""
    v20 = BP.jl(os.path.join(BP.V20, "train.jsonl"))
    by = collections.defaultdict(lambda: [0, 0])
    for r in v20 + arm_rows + replay_rows:
        if r["kind"] != "answer":
            continue
        n = len(BP.shown(r))
        by[n][0] += 1
        by[n][1] += 1 if BP.cov(r) is False else 0
    return {str(k): {"answer_rows": a, "abstain_rows": b, "share": round(b / a, 4)} for k, (a, b) in sorted(by.items())}


def tokens(rows):
    tl, name = BP.token_len()
    return sum(tl(r) for r in rows), name


def build():
    replay, ex = select()
    arm_rows = {a: BP.jl(os.path.join(ARM_SRC[a], "train.jsonl")) for a in "AB"}
    outs = {}
    for a in "AB":
        rows = arm_rows[a] + replay
        rows.sort(key=lambda r: BP.H("p2|" + r["id"]))
        outs[a] = rows
    return outs, replay, arm_rows, ex


def file_bytes(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")


def write_all(check=False):
    import futa_deletion as FD
    outs, replay, arm_rows, ex = build()
    dev = json.load(io.open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    v20_rows = BP.jl(os.path.join(BP.V20, "train.jsonl"))
    tok_replay, tok_name = tokens(replay)
    files, reports = {}, {}
    for a in "AB":
        kept, dropped = FD.filter_rows(outs[a])
        assert dropped == 0 and len(kept) == len(outs[a])
        body = file_bytes(kept)
        ov = BP.overlap(kept, dev)
        assert ov["exact"] == 0 and ov["near_duplicate_jaccard_ge_0_7"] == 0 and ov["shared_8gram"] == 0, ov
        tok_arm, _ = tokens(arm_rows[a])
        rep = {"arm": a, "rows": len(kept), "arm_rows": len(arm_rows[a]), "replay_rows": len(replay), "dev_overlap": ov, "valid_is_v20_valid_byte_for_byte": True,
               "train_sha256": hashlib.sha256(body).hexdigest(), "valid_sha256": BP.sha_file(os.path.join(BP.V20, "valid.jsonl")),
               "arm_rows_source_train_sha256": BP.sha_file(os.path.join(ARM_SRC[a], "train.jsonl")), "v20_train_sha256": BP.sha_file(os.path.join(BP.V20, "train.jsonl")),
               "replay_manifest_sha256": None, "exposure_balance_v20_plus_arm_plus_replay": exposure_balance(arm_rows[a], replay),
               "tokens_arm_rows": tok_arm, "tokens_replay": tok_replay, "tokens_total": tok_arm + tok_replay, "token_len_source": tok_name,
               "optimizer_steps_at_16_rows": -(-len(kept) // 16), "composition_train_file": composition(kept)}
        files[a] = {"train.jsonl": body, "valid.jsonl": open(os.path.join(BP.V20, "valid.jsonl"), "rb").read()}
        reports[a] = rep
    man = {"what": "the pilot-2 replay set: ONE identical set for both arms, a stratified sample of v20 train (design 2026-12-28 section 3)", "seed": SEED_LABEL, "n": len(replay), "ids": [r["id"] for r in sorted(replay, key=lambda r: r["id"])],
           "replay_rows_sha256": hashlib.sha256(file_bytes(sorted(replay, key=lambda r: BP.H("p2|" + r["id"])))).hexdigest(), "v20_train_sha256": BP.sha_file(os.path.join(BP.V20, "train.jsonl")),
           "writer_quota_by_facts_and_abstain": {"%d/%s" % (k[0], "abstain" if k[1] else "answer"): v for k, v in sorted(WRITER_QUOTA.items())}, "understand_rows": N_UNDERSTAND, "writer_rows": N_WRITER,
           "sampling_fraction": round(N_WRITER / V20_N_WRITER, 4), "exclusions_from_the_pool": ex, "composition_replay": composition(replay),
           "composition_v20_train": composition(v20_rows), "tokens_replay": tok_replay, "token_len_source": tok_name,
           "rules_in_v20_train_with_no_replay_row": sorted({r["rule_id"] for r in v20_rows} - {r["rule_id"] for r in replay})}
    man_bytes = (json.dumps(man, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    for a in "AB":
        reports[a]["replay_manifest_sha256"] = hashlib.sha256(man_bytes).hexdigest()
        files[a]["build_report.json"] = (json.dumps(reports[a], ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if check:
        ok = all(os.path.exists(os.path.join(OUT_DIRS[a], fn)) and open(os.path.join(OUT_DIRS[a], fn), "rb").read().replace(b"\r\n", b"\n") == b for a in "AB" for fn, b in files[a].items())
        return ok and os.path.exists(MANIFEST) and open(MANIFEST, "rb").read().replace(b"\r\n", b"\n") == man_bytes
    for a in "AB":
        os.makedirs(OUT_DIRS[a], exist_ok=True)
        for fn, b in files[a].items():
            with open(os.path.join(OUT_DIRS[a], fn), "wb") as f:
                f.write(b)
    with open(MANIFEST, "wb") as f:
        f.write(man_bytes)
    return reports, man


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--check" in argv:
        ok = write_all(check=True)
        print("the committed pilot-2 datasets match the builder:", ok)
        return 0 if ok else 1
    reports, man = write_all()
    for a in "AB":
        r = reports[a]
        print(a, json.dumps({k: r[k] for k in ("rows", "arm_rows", "replay_rows", "tokens_total", "optimizer_steps_at_16_rows", "exposure_balance_v20_plus_arm_plus_replay")}, ensure_ascii=False))
    print(json.dumps({k: man[k] for k in ("n", "exclusions_from_the_pool", "composition_replay", "tokens_replay", "rules_in_v20_train_with_no_replay_row")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
