# -*- coding: utf-8 -*-
"""v21 PILOT ROWS BUILDER (founder-approved design, 2026-12-25: docs/decisions/2026-12-24_v21_pilot_and_dev_design.md, section 3). Offline, deterministic, NO model, NO sealed text, NO new wording.
    python scripts/qwen17/build_pilot_v21p.py            # writes datasets/qwen17_pilot_v21p_A/ and datasets/qwen17_pilot_v21p_B/ (train.jsonl, valid.jsonl, build_report.json, audit_report.json)
    python scripts/qwen17/build_pilot_v21p.py --check    # exit 0 only if the committed directories equal what this script would write now

ARM A (the pilot): 1,104 ADDED rows, nothing removed from v20 (P2). Every row is a committed v19 / v20 train row or a re-render of one (no authored wording, no sealed text, no DEV text):
  P1  551  healthy v19 one-fact answer rows that v20 did not carry (covers true, every fact still in the served index)
  P2  318  one-fact renders of healthy v19 AN12 rows (the answering fact shown alone; the answer is verbatim that fact or a sentence of it)
  P3  173  the SAME one-fact abstain wordings of v20 shown with 2 facts (the extra fact: a non-answering index row of a DIFFERENT topic family than the question (advisor 2026-12-26))
  P4   62  the same shown with 3 facts (other wordings than P3)
ARM B (the control, same count and the same token length): 1,104 healthy v19 AN12 TWO-FACT answer rows, matched to arm A's rows by token length. It adds answering skill without touching the shape-to-abstain association.
valid.jsonl of both arms is v20's valid file BYTE FOR BYTE (the CLEAN slice of 121 rows is the forgetting guard).
Quality gates are in scripts/qwen17/pilot_gate.py (audit over ALL rows, DEV overlap, provenance, FUTA, the founder's 30-row sample per arm). Calls futa_deletion.filter_rows on every row it writes (R49)."""
import collections
import hashlib
import io
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)

N_P1_MAX = 551
N_P2, N_P3, N_P4 = 318, 173, 62
TOTAL = 1104
# advisor 2026-12-27 (second round): an AN12 base row whose reply answers a DIFFERENT question than its topic is dropped from arm B (and from A's P2 renders: it is in none today). q19_00791: topic company_registration (the BRELA
# annual-return late fine, TZS 2,500 a month) but the reply gives the TRA tax-return penalty (TZS 300,000), a wrong answer inherited from v19 train.
AN12_DROPPED = {"q19_00791"}
ARM_DIRS = {"A": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_A"), "B": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_B")}
V19, V20 = os.path.join(REPO, "datasets", "qwen17_v19"), os.path.join(REPO, "datasets", "qwen17_v20")
MINING = os.path.join(REPO, "docs", "qwen17_authored_questions_v20", "mining_result.json")
DEV_ITEMS = os.path.join(REPO, "eval", "dev_v21", "dev_v21_items.json")
FACT_BLOCK = re.compile(r"(UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n)(.*?)(\n\nToa JSON\.)", re.S)
NEAR_DUP = 0.7


def H(s):
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest()[:12], 16)


def jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def norm(q):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (q or "").lower())).strip()


def cov(r):
    return json.loads(r["messages"][-1]["content"]).get("covers")


def shown(r):
    m = FACT_BLOCK.search(r["messages"][1]["content"])
    return [re.sub(r"^\d+\.\s", "", x) for x in m.group(2).split("\n") if x.strip()] if m else []


def render(r, facts):
    """r's messages with the facts block replaced by `facts` (numbered); every other byte unchanged."""
    body = "\n".join("%d. %s" % (i + 1, f) for i, f in enumerate(facts))
    msgs = [dict(m) for m in r["messages"]]
    msgs[1]["content"], n = FACT_BLOCK.subn(lambda m: m.group(1) + body + m.group(3), msgs[1]["content"])
    assert n == 1
    return msgs


def words(q):
    return frozenset(norm(q).split())


def ngrams(q, n=8):
    w = norm(q).split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def token_len():
    """Qwen3 chat-template token length per row (as make_kaggle_bundle.qwen_token_len); falls back to a character proxy if the tokenizer is not cached (recorded in the report)."""
    try:
        import make_kaggle_bundle as MK
        f = MK.qwen_token_len()
        f({"messages": [{"role": "system", "content": "a"}, {"role": "user", "content": "b"}, {"role": "assistant", "content": "c"}]})
        return f, "qwen3_chat_template_tokens"
    except Exception:                                                # noqa: BLE001
        return (lambda r: sum(len(m["content"]) for m in r["messages"]) // 3), "chars_div_3_proxy"


def audit_setup():
    """The environment the v20 audit ran in (scripts/qwen17/v20_finish._setup: CHIKE_V19_SOURCES before build_dataset is imported, cwd = repo, the v19 statements registered as sources). Without it the SAME checks over v20 itself
    report 75 failures instead of 0 (measured 2026-12-25), so a pilot audit must run in it. Returns (audit_dataset module, build_dataset module). Call from main flows only (R40: it changes the cwd)."""
    import v20_finish
    AD = v20_finish._setup()
    import build_dataset as BD
    return AD, BD


def make_audit_filter():
    """MEASURED 2026-12-25: the design's "healthy" v19 counts (551 / 1,280) were taken WITHOUT the audit, and some of those rows fail the current row checks (A3 contact-with-TRA wording, A10, A12): v20's own build dropped
    exactly such rows. A pilot row must pass every check of audit_dataset.W6_CHECKS as it will be TRAINED (for a re-render, after the render), so the selection applies the audit; the count of rows it removed is reported."""
    AD, BD = audit_setup()
    return lambda r: not [1 for _n, fn in AD.W6_CHECKS if fn(r, BD)]


def build():
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    T = dict(zip(keys, texts))
    SERVED = set(texts)
    v19, v20 = jl(os.path.join(V19, "train.jsonl")), jl(os.path.join(V20, "train.jsonl"))
    ids20 = {r["id"] for r in v20}
    q20 = {norm(r["question"]) for r in v20 if r.get("question")}
    mining = json.load(io.open(MINING, encoding="utf-8"))
    byid = {r["id"]: r for r in mining["results"]}
    dev = json.load(io.open(DEV_ITEMS, encoding="utf-8"))["items"]
    used_q = set(q20)
    ok_audit = make_audit_filter()
    import non_answering as NAm                              # the non-answering distractor rule (founder's advisor, 2026-12-26)
    NA = NAm.Checker()
    dropped = collections.Counter()
    nacheck = collections.Counter()
    base_flagged_ids, replaced_ids, replaced_from, nacheck_seen = set(), [], {}, set()
    # ---- P1
    healthy1 = sorted([r for r in v19 if r["kind"] == "answer" and r["id"] not in ids20 and cov(r) and len(shown(r)) == 1 and all(f in SERVED for f in shown(r))], key=lambda r: H("p1|" + r["id"]))
    dropped["P1_candidates"] = len(healthy1)
    healthy1 = [r for r in healthy1 if ok_audit(r)]
    dropped["P1_removed_by_audit"] = dropped["P1_candidates"] - len(healthy1)
    P1 = healthy1[:N_P1_MAX]
    N_P2_EFF = (N_P1_MAX + N_P2) - len(P1)                       # the design's one-fact ANSWER total (551 + 318 = 869) is kept: renders top up what the audit removed from P1
    for r in P1:
        used_q.add(norm(r["question"]))
    # ---- P2 (one-fact renders of healthy AN12)
    an12 = sorted([r for r in v19 if r["kind"] == "answer" and r.get("rule_id") == "AN12" and r["id"] not in ids20 and r["id"] not in AN12_DROPPED and cov(r) and len(shown(r)) == 2 and all(f in SERVED for f in shown(r))], key=lambda r: H("p2|" + r["id"]))
    # MEASURED 2026-12-25: every healthy AN12 row has a one-fact TWIN (same question, same fact, same answer) already in v20's train or in P1, so each P2 render is an EXACT duplicate of an existing row (the approved design
    # did not check this). Built as the founder approved it and FLAGGED per row (`pilot_duplicates_an_existing_row`) and counted in the report; the founder decides whether to swap them.
    pairs_seen = {(norm(r["question"]), tuple(shown(r))) for r in v20 if r["kind"] == "answer"} | {(norm(r["question"]), tuple(shown(r))) for r in P1}
    P2, skipped = [], collections.Counter()
    for r in an12:
        if len(P2) == N_P2_EFF:
            break
        ans = json.loads(r["messages"][-1]["content"])["answer"].strip()
        fs = shown(r)
        cand = [f for f in fs if ans == f.strip() or ans in f]
        if len(cand) != 1:
            skipped["answering_fact_not_unique_or_not_verbatim"] += 1
            continue
        dup = (norm(r["question"]), (cand[0],)) in pairs_seen
        nr = dict(r, id=r["id"] + "_k1", messages=render(r, cand), facts=cand, template=str(r.get("template")) + ":pilot_k1", pilot_kind="P2_one_fact_render", pilot_src_id=r["id"], pilot_duplicates_an_existing_row=dup)
        if not ok_audit(nr):
            dropped["P2_removed_by_audit"] += 1
            continue
        P2.append(nr)
    assert len(P2) == N_P2_EFF, (len(P2), dict(skipped))
    # ---- P3 / P4 (v20 one-fact abstain wordings re-shown with 2 / 3 facts)
    ab1 = sorted([r for r in v20 if r["kind"] == "answer" and cov(r) is False and len(shown(r)) == 1 and r.get("qid") in byid], key=lambda r: H("p3|" + r["id"]))

    def extras(r, need):
        top = byid[r["qid"]]["top4"]
        have = {r.get("distractor_key")}
        out = [x["key"] for x in top if x["key"] in T and not x.get("answers") and x["key"] not in have]
        return out[:need] if len(out) >= need else None

    # ADVISOR 2026-12-26 (review of 102 renders: 4 BAD and 6 AMBIGUOUS bases, and 3 of 20 random un-replaced renders bad: automatic same-topic distractor selection is only about 85-90% reliable):
    # every ADDED fact comes from a DIFFERENT topic family than the question (the original row's fact stays), and the base rows whose OWN fact the advisor read as BAD or AMBIGUOUS are dropped.
    BASE_DROPPED = {"q20_00127", "q20_00086", "q20_00328", "q20_00708", "q20_00438", "q20_00907", "q20_00763", "q20_00528", "q20_00728", "q20_00313",
                    "q20_00288"}      # + advisor 2026-12-27: q20_00288_k3 AMBIGUOUS (the 28 + 56 days fact gives 12 weeks by arithmetic): the base row is dropped from every render
    # advisor 2026-12-27 (second round, AFTER the founder samples were read): q20_00298_k2 AMBIGUOUS (a shown fact says personal / family expenses are not deductible, which answers part of the question: under decision A it is not a
    # clean abstain). Dropped from every render, but applied AFTER the P3 / P4 selection so that every OTHER row, above all the 29 rows the advisor approved, stays byte for byte what the advisor read (dropping it inside the
    # selection loops shifted the fact-position rotation of 175 later rows, 5 of them approved picks, and changed which rows fill P3 and P4). Its slot is refilled in place by the next unused candidate at the same position.
    BASE_DROPPED_LATE = {"q20_00298"}

    def fix_extras(r, e, need):
        """The added facts of a render: `need` index rows of a DIFFERENT topic family than the question that pass the non-answering rule. (None, False) when the row cannot be rendered cleanly: the advisor dropped it, its own shown fact is
        flagged by the audit, or its topic family is unknown / no such fact exists."""
        if r["id"] in BASE_DROPPED:
            base_flagged_ids.add(r["id"])
            nacheck["row_skipped_base_read_BAD_or_AMBIGUOUS_by_the_advisor"] += 1 if r["id"] not in nacheck_seen else 0
            nacheck_seen.add(r["id"])
            return None, False
        q, qid, src, fs = r["question"], r.get("qid"), r.get("source"), shown(r)
        nacheck["renders_checked_%d" % (need + 1)] += 1
        if NA.set_flags(q, fs, qid, src)["reasons"]:
            base_flagged_ids.add(r["id"])
            return None, False
        new = NA.different_family_keys(r, need, "p3p4")
        if not new or NA.set_flags(q, fs + [T[k] for k in new], qid, src)["reasons"]:
            nacheck["render_dropped_no_different_family_non_answering_fact"] += 1
            return None, False
        nacheck["added_facts_from_a_different_topic_family_%d" % (need + 1)] += 1
        return new, True
    P3, P4, used_ids = [], [], set()
    for r in ab1:
        if len(P3) < N_P3:
            e = [None]
            e, st = fix_extras(r, e, 1)
            if e:
                pos = len(P3) % 2
                fs = shown(r)
                new = ([T[e[0]]] + fs) if pos == 0 else (fs + [T[e[0]]])
                nr = dict(r, id=r["id"] + "_k2", messages=render(r, new), facts=new, template=str(r.get("template")) + ":pilot_k2", pilot_kind="P3_abstain_k2", pilot_src_id=r["id"], pilot_extra_keys=e, pilot_added_from="different_topic_family")
                if ok_audit(nr):
                    P3.append(nr)
                else:
                    dropped["P3_removed_by_audit"] += 1
                used_ids.add(r["id"])
    for r in ab1:
        if len(P4) < N_P4 and r["id"] not in used_ids:
            e = [None]
            e, st = fix_extras(r, e, 2)
            if e:
                fs = shown(r)
                pos = len(P4) % 3
                new = [T[e[0]], T[e[1]]]
                new.insert(pos, fs[0])               # the original one-fact abstain row's fact rotates over positions 1..3
                nr = dict(r, id=r["id"] + "_k3", messages=render(r, new), facts=new, template=str(r.get("template")) + ":pilot_k3", pilot_kind="P4_abstain_k3", pilot_src_id=r["id"], pilot_extra_keys=e, pilot_added_from="different_topic_family")
                if ok_audit(nr):
                    P4.append(nr)
                else:
                    dropped["P4_removed_by_audit"] += 1
    assert len(P3) == N_P3 and len(P4) == N_P4, (len(P3), len(P4))
    # ---- late drops (advisor 2026-12-27, second round): remove the dropped base's render and refill the SAME slot, so no other row changes
    taken = {r["pilot_src_id"] for r in P3} | {r["pilot_src_id"] for r in P4}
    nacheck["late_dropped_renders_refilled_in_place"] = 0
    for P, need, mod, kind, suffix in ((P3, 1, 2, "P3_abstain_k2", "_k2"), (P4, 2, 3, "P4_abstain_k3", "_k3")):
        for idx, r0 in enumerate(list(P)):
            if r0["pilot_src_id"] not in BASE_DROPPED_LATE:
                continue
            for r in ab1:
                if r["id"] in taken or r["id"] in BASE_DROPPED or r["id"] in BASE_DROPPED_LATE:
                    continue
                e, st = fix_extras(r, [None], need)
                if not e:
                    continue
                fs = shown(r)
                if need == 1:
                    new = ([T[e[0]]] + fs) if idx % mod == 0 else (fs + [T[e[0]]])
                else:
                    new = [T[e[0]], T[e[1]]]
                    new.insert(idx % mod, fs[0])
                nr = dict(r, id=r["id"] + suffix, messages=render(r, new), facts=new, template=str(r.get("template")) + ":pilot" + suffix, pilot_kind=kind, pilot_src_id=r["id"], pilot_extra_keys=e, pilot_added_from="different_topic_family")
                if not ok_audit(nr):
                    dropped[kind[:2] + "_removed_by_audit"] += 1
                    continue
                P[idx] = nr
                taken.add(r["id"])
                nacheck["late_dropped_renders_refilled_in_place"] += 1
                break
            else:
                raise AssertionError("no replacement candidate for the late-dropped slot %d of %s" % (idx, kind))
    assert not [r for r in P3 + P4 if r["pilot_src_id"] in BASE_DROPPED_LATE]
    assert len(P3) == N_P3 and len(P4) == N_P4
    for r in P1:
        r["pilot_kind"] = "P1_v19_one_fact"
    A = P1 + P2 + P3 + P4
    assert len(A) == TOTAL
    # ---- arm B: healthy AN12 two-fact rows matched to A by token length
    tl, tl_name = token_len()
    la = {r["id"]: tl(r) for r in A}
    pool = [r for r in an12 if ok_audit(r)]
    dropped["B_pool_removed_by_audit"] = len(an12) - len(pool)
    lb = {r["id"]: tl(r) for r in pool}
    avail = sorted(pool, key=lambda r: (lb[r["id"]], H("b|" + r["id"])))
    B, free = [], list(avail)
    for ra in sorted(A, key=lambda r: (-la[r["id"]], H("m|" + r["id"]))):
        j = min(range(len(free)), key=lambda i: (abs(lb[free[i]["id"]] - la[ra["id"]]), free[i]["id"]))
        B.append(dict(free.pop(j), pilot_kind="B_v19_an12_two_fact"))
    B.sort(key=lambda r: H("border|" + r["id"]))
    A.sort(key=lambda r: H("aorder|" + r["id"]))
    assert len(B) == TOTAL
    tokA, tokB = sum(la.values()), sum(lb[r["id"]] for r in B)
    nacheck["base_rows_skipped_total_(advisor_dropped_or_own_fact_flagged)"] = len(base_flagged_ids)
    nacheck.pop("row_skipped_its_own_shown_fact_is_flagged", None)
    return {"A": A, "B": B}, {"abstain_render_non_answering_check": dict(nacheck), "p2_renders_that_exactly_duplicate_an_existing_row": sum(1 for r in P2 if r["pilot_duplicates_an_existing_row"]), "token_len_source": tl_name, "tokens_A": tokA, "tokens_B": tokB, "token_ratio_B_over_A": round(tokB / tokA, 4), "token_ratio_B_over_A_minimum_achievable_with_1104_rows": round(sum(sorted(lb.values())[:TOTAL]) / tokA, 4), "token_match_note": "same ROW COUNT (same optimizer steps); B's extra tokens are the second fact each two-fact row carries: even the 1,104 shortest healthy AN12 rows total more than A",
                              "skipped_P2": dict(skipped), "audit_selection": dict(dropped), "P1_rows": len(P1), "P2_rows": len(P2), "abstain_share": {"pilot_rows_only": {"A": round((len(P3) + len(P4)) / TOTAL, 4), "B": 0.0}}}, dev


def overlap(rows, dev):
    dq = {norm(i["question"]): i["item_id"] for i in dev}
    dw = [(i["item_id"], words(i["question"]), ngrams(i["question"])) for i in dev]
    exact = [r["id"] for r in rows if norm(r["question"]) in dq]
    near, g8 = [], []
    hi = 0.0
    for r in rows:
        w, g = words(r["question"]), ngrams(r["question"])
        for iid, w2, g2 in dw:
            u = len(w | w2)
            j = len(w & w2) / u if u else 0
            hi = max(hi, j)
            if j >= NEAR_DUP:
                near.append((r["id"], iid))
            if g & g2:
                g8.append((r["id"], iid))
    return {"dev_items": len(dev), "rows_checked": len(rows), "exact": len(exact), "near_duplicate_jaccard_ge_0_7": len(near), "shared_8gram": len(g8), "highest_jaccard": round(hi, 3)}


def write_arm(arm, rows, info, dev, check=False):
    import futa_deletion as FD
    import audit_dataset as AD
    kept, dropped = FD.filter_rows(rows)                                  # R49: a participant row on the deletion list is dropped (none are present: every row is authored / verified-text)
    assert dropped == 0 and len(kept) == len(rows)
    d = ARM_DIRS[arm]
    out = {}
    body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept)
    out["train.jsonl"] = body.encode("utf-8")
    out["valid.jsonl"] = open(os.path.join(V20, "valid.jsonl"), "rb").read()                  # BYTE FOR BYTE v20's valid file
    ov = overlap(kept, dev)
    assert ov["exact"] == 0 and ov["near_duplicate_jaccard_ge_0_7"] == 0 and ov["shared_8gram"] == 0, ov
    shapes = collections.Counter()
    for r in kept:
        shapes[(len(shown(r)), "abstain" if cov(r) is False else "answer")] += 1
    rep = {"arm": arm, "rows": len(kept), "by_kind": dict(collections.Counter(r["pilot_kind"] for r in kept)), "rows_by_n_facts_and_target": {"%d/%s" % k: v for k, v in sorted(shapes.items())},
           "dev_overlap": ov, "valid_is_v20_valid_byte_for_byte": True, "train_sha256": hashlib.sha256(out["train.jsonl"]).hexdigest(), "valid_sha256": hashlib.sha256(out["valid.jsonl"]).hexdigest(),
           "sources": {"v19_train_sha256": sha_file(os.path.join(V19, "train.jsonl")), "v20_train_sha256": sha_file(os.path.join(V20, "train.jsonl")), "mining_result_sha256": sha_file(MINING), "dev_items_sha256": sha_file(DEV_ITEMS)},
           "authored_wording_in_these_rows": 0, "sealed_text_in_these_rows": 0}
    rep.update(info)
    if arm == "B":
        rep["abstain_rows"] = 0
    out["build_report.json"] = (json.dumps(rep, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if check:
        return all(os.path.exists(os.path.join(d, fn)) and open(os.path.join(d, fn), "rb").read().replace(b"\r\n", b"\n") == b for fn, b in out.items())
    os.makedirs(d, exist_ok=True)
    for fn, b in out.items():
        with open(os.path.join(d, fn), "wb") as f:
            f.write(b)
    return rep


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arms, info, dev = build()
    if "--check" in argv:
        ok = all(write_arm(a, arms[a], info, dev, check=True) for a in "AB")
        print("the committed pilot datasets match the builder:", ok)
        return 0 if ok else 1
    for a in "AB":
        rep = write_arm(a, arms[a], info, dev)
        print(a, json.dumps({k: rep[k] for k in ("rows", "by_kind", "rows_by_n_facts_and_target", "dev_overlap")}, ensure_ascii=False))
    print(json.dumps(info, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
