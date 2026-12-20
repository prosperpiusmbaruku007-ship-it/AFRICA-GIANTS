# -*- coding: utf-8 -*-
"""Writers for the Qwen17 builder: train/valid split by source family, per-rule report, coverage grid (docs/chike_coverage_grid.md), 60-row stratified sample. Imported by build_dataset's __main__."""
import collections
import hashlib
import io
import json
import os
import random
import re

import build_dataset as B


# 2026-12-06 (founder): ONLY CV12 is lowered, 50 -> 25. Reason: it is a fixed handler reply to non-text media (voice note, image, sticker, document, video; the model is never called), so there are five genuinely
# different inputs; padding it to 50 would look varied and teach nothing. CV06, CV08, CV11 and AB02-AB04 keep 50 and are met by varying topic, register, context and noise.
# 2026-12-07 (founder, recorded in PROGRESS part 16): AN09 50 -> 15 and H06 50 -> 30. AN09 (an Act and its Regulation disagree on a deadline; the stricter wins) has ONE confirmed genuine case (the WCF accident report), and H06 about 20 genuine
# supersession pairs; padding either to 50 with invented conflicts would teach a rule that is not true. Counts are re-confirmed after the AN/H/TN banks are built (docs/decisions/2026-12-06_fa2026_vat_withholding_screen_and_floors.md).
FLOOR_OVERRIDES = {"AN09": 15, "H06": 30,
                   "H10": 200, "SF14": 100}      # 2026-12-20 (founder, W6 spec approval): H10 200 (a quad counts as 4 rows, a triple as 3), SF14 100; H12 / SC07 / SF15 / SF16 keep the default 50. NO v20 rows exist yet: these only set the floors the report will judge them against.
# 2026-12-20 (founder, W6 spec approval): H11 (distractors mined from retrieval, answer rows band-matched), H13 (V2 and V3 reported together per sub-pattern) and H14 (the dataset-level abstain ceiling) are CONSTRUCTION AND MEASUREMENT PROPERTIES, not row counts: no floor, never reported as under floor.
# Their checks live in the builder / audit / stage-2 report (audit_dataset.abstain_ceiling; the H11 band shares), not in a primary-row count.
PROPERTY_RULES = {"H11", "H13", "H14"}
# 2026-12-07 (founder): CV12 (non-text media) is OWNED BY THE HANDLER (D), not the model, so it has NO FLOOR. The bridge forwards an uncaptioned voice note / sticker / image / document / video and the handler sends the
# fixed string "Tafadhali andika swali lako." without calling the model (handler_core.MEDIA_PROMPT_TEXT, tests/test_media_inbound.py); a caption arrives as ordinary text. The model never sees a media placeholder, so
# no CV12 row is built or trained, and the rule is reported as handler-owned, never as under floor. (It was 25 on 2026-12-06 and the one rule under floor for being narrow; a floor on a rule the model does not
# own would have counted padding as coverage.)
HANDLER_OWNED = {"CV12"}

_ZNZ = re.compile(r"unguja|pemba|zanzibar|visiwani")


def overlap_share(r):
    """Share of the question's content words (4+ letters) that occur in the facts handed with it (H11's measure, the one the v19 boundary analysis used); None for a row with no facts. PURE."""
    facts = r.get("facts")
    if r.get("kind") != "answer" or not isinstance(facts, list) or not facts:
        return None
    qw = set(re.findall(r"[\w']{4,}", (r.get("question") or "").lower()))
    fw = set()
    for f in facts:
        fw |= set(re.findall(r"[\w']{4,}", str(f).lower()))
    return len(qw & fw) / max(1, len(qw))


def overlap_band(r):
    s = overlap_share(r)
    return "-" if s is None else ("high >=0.4" if s >= 0.4 else "mid 0.2-0.4" if s >= 0.2 else "low <0.2")


def target_by_band(r):
    """H11's balance in one axis: the TARGET (answer / abstain) crossed with the overlap band, so a build can be read for 'abstain when overlap is high' at a glance."""
    b = overlap_band(r)
    return "-" if b == "-" else ("abstain" if r.get("covers") is False else "answer") + " / " + b


def fam(r):
    if r.get("source"):
        return r["source"]
    t = r.get("template", "x").split(":")
    return ":".join(t[:2])


def write_outputs(kept, dropped, nsealed):
    os.makedirs(B.OUTDIR, exist_ok=True)
    spec = io.open(os.path.join(B.REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    rules = re.findall(r"^\| ((?:U|CV|RT|AN|H|SC|SF|AB|TN)\d+) \|", spec, re.M)
    alloc = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "allocation.json"), encoding="utf-8"))
    heavy = set(alloc["HEAVY"])
    valid_ids = {r["id"] for r in kept if int(hashlib.sha256(fam(r).encode()).hexdigest(), 16) % 10 == 0}
    valid = [r for r in kept if r["id"] in valid_ids]
    train = [r for r in kept if r["id"] not in valid_ids]
    for name, rows in (("train", train), ("valid", valid)):
        with io.open(os.path.join(B.OUTDIR, name + ".jsonl"), "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    rep = {}
    for rid in rules:
        prim = [r for r in kept if r["rule_id"] == rid]
        allr = [r for r in kept if rid in r["rule_ids"]]
        qs = [B.norm(r["question"]) for r in prim]
        floor = 0 if (rid in HANDLER_OWNED or rid in PROPERTY_RULES) else FLOOR_OVERRIDES.get(rid, 200 if rid in heavy else 50)
        tcount = collections.Counter(r.get("template") for r in prim)
        rep[rid] = {"floor": floor, "primary": len(prim), "any": len(allr), "distinct_questions": len(set(qs)), "distinct_templates": len(tcount),
                    "dup_share": round(1 - len(set(qs)) / len(qs), 3) if qs else None, "valid_rows": sum(1 for r in prim if r["id"] in valid_ids), "under_floor": len(prim) < floor,
                    "mostly_one_template": bool(prim) and max(tcount.values()) / len(prim) > 0.5}
    ans, dis, abst = collections.Counter(), collections.Counter(), collections.Counter()
    text2key = {v["text"]: v["fact_key"] for v in B.SOURCES.values()}
    text2key.update({txt: k for k, txt in zip(B.FACT_KEYS, B.FACT_TEXTS)})          # a served INDEX ROW shown as a distractor counts for ITS fact
    for r in kept:
        if r["kind"] != "answer" or not r.get("source"):
            continue
        mains = [s for s in r["source"].split("+") if s in B.SOURCES]
        main_texts = {B.SOURCES[s]["text"] for s in mains} | {B.KEY2ROW.get(B.SOURCES[s]["fact_key"]) for s in mains}
        if r["covers"]:
            for s in mains:
                ans[B.SOURCES[s]["fact_key"]] += 1
        else:
            for s in mains:
                abst[B.SOURCES[s]["fact_key"]] += 1
        for x in r["facts"]:
            if x in text2key and x not in main_texts:
                dis[text2key[x]] += 1
    facts_cov = {}
    for k in B.FACT_KEYS:
        a, d, b = ans[k], dis[k], abst[k]
        facts_cov[k] = {"topic": B.FACT_TOPIC[k], "answered": a, "distractor": d, "abstain": b, "status": "covered" if a and d and b else ("PARTIAL" if a or d or b else "PENDING_TEACHER")}
    # not len(B.ROWS): when build_dataset runs as __main__, this module imports a SECOND, empty copy of it (the report said 0 in every version); drop reasons are exclusive, so kept + dropped is the built count
    report = {"rows_built": len(kept) + sum(dropped.values()), "rows_kept": len(kept), "train": len(train), "valid": len(valid), "dropped": dropped, "sealed_questions_compared": nsealed, "awaiting_founder_rows": sum(1 for r in kept if r.get("awaiting_founder")), "per_rule": rep, "facts": facts_cov,
              "by_category": dict(collections.Counter(r["category"] for r in kept)), "by_kind": dict(collections.Counter(r["kind"] for r in kept))}
    json.dump(report, io.open(os.path.join(B.OUTDIR, "build_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_grid(kept, report)
    write_sample(kept)
    return report


def write_grid(kept, rep):
    F, L = B.F, B.L
    out = ["# Coverage grid (generated by `scripts/qwen17/build_dataset.py`; re-run after every dataset change)", "",
           f"Rows kept: {rep['rows_kept']} (train {rep['train']}, valid {rep['valid']}); dropped: {rep['dropped']}; sealed questions compared: {rep['sealed_questions_compared']}.", "",
           "## Per rule: primary rows vs floor, distinct templates, near-duplicate share", "", "| rule | floor | primary | distinct templates | distinct questions | dup share | valid rows | flags |", "|---|---|---|---|---|---|---|---|"]
    for rid, v in rep["per_rule"].items():
        fl = ", ".join(x for x, c in (("UNDER FLOOR", v["under_floor"]), ("one template >50%", v["mostly_one_template"]), ("<20 valid rows", v["valid_rows"] < 20)) if c)
        out.append(f"| {rid} | {v['floor']} | {v['primary']} | {v['distinct_templates']} | {v['distinct_questions']} | {v['dup_share']} | {v['valid_rows']} | {fl} |")

    def dim(title, fn):
        c = collections.Counter(fn(r) for r in kept)
        out.extend(["", f"## {title}", "", "| value | rows |", "|---|---|"] + [f"| {k} | {n} |" for k, n in sorted(c.items(), key=lambda x: -x[1])])

    dim("Topic", lambda r: r.get("topic") or "-")
    dim("Ask type", lambda r: r.get("ask_type") or "-")
    dim("Jurisdiction (understand rows)", lambda r: r.get("jurisdiction") or "(answer row)")
    dim("Register", lambda r: r.get("register") or "unlabelled")
    dim("Message length", lambda r: r.get("length") or "unlabelled")
    dim("Turn position", lambda r: r.get("turn_pos") or "first")
    dim("Surface / typo level", lambda r: r.get("surface") or "-")
    dim("Number form", lambda r: r.get("number_form") or "none")
    # v20 axes (2026-12-20, founder, W6 spec approval): computed from the rows themselves, so the v19 baseline is visible before any v20 row exists
    dim("Sub-pattern (v20 abstain rows and their matched answer rows; `-` until they exist)", lambda r: r.get("sub_pattern") or "-")
    dim("Facts shown (answer rows)", lambda r: str(len(r["facts"])) if r.get("kind") == "answer" and isinstance(r.get("facts"), list) else "-")
    dim("Overlap band (answer rows: question words found in the handed facts)", overlap_band)
    dim("TARGET x overlap band (H11: the answer rows must be in the high band as often as the abstain rows)", target_by_band)
    dim("Jurisdiction named in the question (a Zanzibar word)", lambda r: "zanzibar word" if _ZNZ.search((r.get("question") or "").lower()) else "none")
    out += ["", "## Topic x ask_type (understand rows)", "", "| topic | " + " | ".join(F.ASK_TYPES) + " |", "|---|" + "---|" * len(F.ASK_TYPES)]
    for tp in F.TOPICS_V2:
        out.append(f"| {tp} | " + " | ".join(str(sum(1 for r in kept if r["kind"] == "understand" and r["topic"] == tp and r["ask_type"] == a)) for a in F.ASK_TYPES) + " |")
    thin = [(tp, a) for tp in F.TOPICS_V2 if tp != "other" for a in F.ASK_TYPES if a != "other" and sum(1 for r in kept if r["kind"] == "understand" and r["topic"] == tp and r["ask_type"] == a) < 3]
    out += ["", f"Thin topic x ask_type cells (<3 understand rows, excluding `other`): {len(thin)}: " + ", ".join(f"{t}/{a}" for t, a in thin), "",
            "## The 224 facts: answered / distractor / abstain (verified text only)", "", "| key | topic | answered | distractor | abstain | status |", "|---|---|---|---|---|---|"]
    for k, v in rep["facts"].items():
        out.append(f"| {k} | {v['topic']} | {v['answered']} | {v['distractor']} | {v['abstain']} | {v['status']} |")
    cnt = collections.Counter(v["status"] for v in rep["facts"].values())
    out += ["", f"Fact status: {dict(cnt)}. PENDING_TEACHER = an English `key: value` row with no verified Swahili answer text; the Kaggle teacher stage writes its questions, answered and abstain rows (same checkers).", ""]
    ctx = collections.Counter()
    for r in kept:
        for b in L.BUSINESS:
            if b in r["question"]:
                ctx[b] += 1
    out += ["## Real-world spread", "", f"Business types in questions: {dict(ctx)}. User roles appear only in `long` rows. Sizes 1/5/9/10/50+ appear in headcount rows.", ""]
    io.open(os.path.join(B.REPO, "docs", "chike_coverage_grid.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))


def write_sample(kept):
    quota = [("U01", 2), ("U03", 2), ("U05", 5), ("U09", 3), ("U10", 2), ("CV01", 1), ("CV03", 2), ("CV11", 1), ("CV12", 1), ("RT01", 2), ("RT03", 2), ("RT04", 1), ("AN01", 3), ("AN08", 2), ("AN11", 3), ("H01", 3),
             ("H02", 2), ("H03", 2), ("H05", 1), ("H07", 2), ("SC01", 1), ("SC02", 1), ("SC03", 3), ("SC04", 1), ("SF01", 2), ("SF02", 1), ("SF03", 1), ("SF05", 1), ("SF08", 2), ("SF09", 2), ("AB04", 1), ("SF06", 1), ("TN05", 2), ("CV08", 1)]
    rng = random.Random(60)
    out, used = [], set()
    for rule, n in quota:
        pool = [r for r in kept if r["rule_id"] == rule and r["id"] not in used]
        if rule == "U05":
            picks = []
            for want in (("negative_number",), ("negative_number",), ("range",), ("laki tatu na elfu hamsini",), ("nusu milioni",)):
                cand = [r for r in pool if (r.get("surface") in want or r.get("number_form") in want) and r["id"] not in {x["id"] for x in picks}]
                if cand:
                    picks.append(rng.choice(cand))
            out += picks
            used |= {r["id"] for r in picks}
            continue
        if rule == "U09":
            picks = []
            for want in ("bare_number_after_answer", "fragment", "fragment"):
                cand = [r for r in pool if r.get("surface") == want and r["id"] not in {x["id"] for x in picks}]
                if cand:
                    picks.append(rng.choice(cand))
            out += picks
            used |= {r["id"] for r in picks}
            continue
        for r in rng.sample(pool, min(n, len(pool))):
            out.append(r)
            used.add(r["id"])
    L_ = [f"# 60-row stratified sample ({len(out)} rows, seeded) for the founder to read", "",
          "Each row: the rule, what the model sees (the last user turn and memory, or the question + facts block) and the target. System prompts are the production ones (frame: `build_messages_adapter`; answer: `phrase.build_messages`), omitted for length.", ""]
    for n, r in enumerate(out, 1):
        L_.append(f"### {n}. {r['rule_id']} (also {', '.join(x for x in r['rule_ids'] if x != r['rule_id']) or '-'}) | {r['category']} | {r['kind']} | surface={r.get('surface', '-')} | origin={r.get('origin')}")
        if r["kind"] == "understand":
            if r.get("history"):
                L_.append("memory: " + " / ".join(f"{a}: {b[:70]}" for a, b in r["history"]))
            L_.append(f"user: `{r['question']}`")
            L_.append("target frame: `" + r["messages"][-1]["content"] + "`")
        else:
            L_.append(f"question: `{r['question']}`")
            for i, f_ in enumerate(r["facts"], 1):
                L_.append(f"fact {i}: {f_[:200]}")
            L_.append("target: `" + r["messages"][-1]["content"][:420] + "`")
        L_.append("")
    io.open(os.path.join(B.OUTDIR, "sample_60.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L_))
    return out
