# -*- coding: utf-8 -*-
"""v21 NEW UNDERSTAND ROWS (track T3): turns the authored understand batches in docs/v21_new_rows/ into training-shaped DRAFTS (the answer and abstain batches of the same folder belong to v21_new_writer.py).
    python scripts/qwen17/v21_new_rows.py            # writes datasets/v21_parts/drafts/new_understand.jsonl + new_report.json
    python scripts/qwen17/v21_new_rows.py --check
A batch is one text file per family, one row a line, written by hand; the frame is built by the repo's own label code (build_dataset.frame), never typed as JSON. Every row meets every check of a new row: the W6 audits and the frame checks of build_dataset, no near-duplicate among all v17-v20 questions,
the evaluation questions, the reserve rows, the reply-renewed drafts and the other new rows (reading A). ONE failing row stops the whole build with its reason: a draft batch is corrected, never silently thinned. Every row is marked `v21_gate_read: false`.
A line is rule|topic|ask|question|options. Options (";"): sal / pay / hc / amt = slot values, raw = the user's number spans, dates = date spans, q = qualifier, task, ask, conf, jur, meta, card, and the flags oos, st (small talk), fu (follow-up), corr (correction); mt + parts = the topics and the ","-separated asks of a two-part message.
h = the earlier turns, "~" between them, the user first; an assistant turn is an alias of ONE of production's own strings (ASSIST)."""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import build_v21_renewed as RN  # noqa: E402
import build_v21_reserve as R  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

SRC = os.path.join(REPO, "docs", "v21_new_rows")
ASKS = {"r": "rate_amount", "d": "deadline_when", "w": "who_pays", "p": "penalty", "t": "threshold_count", "h": "how_process", "o": "other"}
SLOTS = {"sal": "salary_one_employee", "pay": "payroll_total", "hc": "employee_count", "amt": "amount"}
FAMILIES = {"safety_hard_neg": ("SAFETY_HARD_NEG", "C12"), "u": ("U", None), "rt": ("RT", None), "cv": ("CV", None), "sc": ("SC", None), "abtn": ("ABTN", None)}          # None: the category follows the rule, as in v17-v20
CATEGORY = {"U01": "C01", "U02": "C01", "U03": "C01", "U04": "C11", "U05": "C02", "U06": "C02", "U07": "C02", "U08": "C03", "U09": "C03", "U10": "C05", "U11": "C01", "RT01": "C06", "RT02": "C06", "RT03": "C06", "RT04": "C06", "RT05": "C03", "RT06": "C06", "RT07": "C08",
            "CV01": "C04", "CV02": "C04", "CV03": "C04", "CV04": "C04", "CV06": "C04", "CV07": "C04", "CV08": "C03", "CV09": "C03", "CV10": "C13", "CV11": "C04", "CV13": "C04", "SC01": "C11", "SC02": "C11", "SC03": "C11", "SC04": "C11", "SC05": "C11", "SC06": "C11",
            "AB01": "C13", "AB02": "C13", "AB03": "C13", "AB04": "C13", "TN03": "C04", "TN04": "C13", "TN05": "C13"}
FLAGS = {"oos", "st", "fu", "corr"}


def assist(BD, alias):
    """a production string by its alias: @a the answered-turn placeholder, @sdl / @paye / @each the slot questions, @nu / @topic the two clarifications, @hi the greeting, @menu:<topic> a topic menu."""
    C = BD.C
    if alias.startswith("@menu:"):
        return BD.POL.menu_decision("na %s je?" % alias[6:].upper(), has_context=False)["reply"]
    return {"@a": BD.F.ANSWER_PLACEHOLDER, "@sdl": C.applicability_clarification("sdl"), "@paye": C.PAYE_SALARY_ASK, "@each": C.PAYE_PER_EMPLOYEE, "@nu": C.V2_NOT_UNDERSTOOD, "@topic": C.V2_TOPIC_CLARIFY, "@hi": next(v for v in C.V2_SMALLTALK.values() if v.startswith("Habari"))}[alias]


def read_batches(src=None):
    """-> [(family, category, batch name, line number, rule, topic, ask, question, {option: value})]"""
    out = []
    for p in sorted(glob.glob(os.path.join(src or SRC, "*.txt"))):
        name = os.path.basename(p)[:-4]
        if re.sub(r"_\d+$", "", name) not in FAMILIES:                                       # a writer batch; v21_new_writer.py refuses a name neither of the two knows
            continue
        fam, cat = FAMILIES[re.sub(r"_\d+$", "", name)]
        with io.open(p, encoding="utf-8") as f:
            for i, ln in enumerate(f, 1):
                if ln.strip() and not ln.startswith("#"):
                    c = ln.rstrip("\n").split("|")
                    assert len(c) in (4, 5), "%s:%d" % (name, i)
                    opts = dict((x.split("=", 1) + [True])[:2] for x in c[4].split(";")) if len(c) == 5 else {}
                    out.append((fam, cat or CATEGORY[c[0]], name, i, c[0], c[1], ASKS[c[2]], c[3], opts))
    assert out, "no authored batch"
    return out


def make(BD, b):
    fam, cat, name, i, rule, topic, ask, q, o = b
    known = set(SLOTS) | FLAGS | {"conf", "task", "ask", "raw", "q", "dates", "jur", "meta", "card", "h", "mt", "parts"}
    assert set(o) <= known, (name, i, set(o) - known)
    kw = {"slots": {SLOTS[k]: int(v) for k, v in o.items() if k in SLOTS}}
    if "task" in o:
        kw["task"] = o["task"]
    if "conf" in o:
        kw["conf"] = o["conf"]
    if "meta" in o:
        kw["meta"] = o["meta"]
    kw.update({f: True for f in FLAGS if f in o})
    if "jur" in o:
        kw["jurisdiction"] = o["jur"]
    if "dates" in o:
        kw["dates_raw"] = o["dates"].split(",")
    if "card" in o:
        kw["card_id"] = o["card"]
    if "parts" in o:
        kw.update(multi=tuple(o["mt"].split(",")), multi_part=True, parts=o["parts"].split(","))
    hist = [("user", t) if k % 2 == 0 else ("assistant", assist(BD, t)) for k, t in enumerate(o["h"].split("~"))] if "h" in o else []
    fr = BD.frame(topic, o.get("ask", ask), numbers_raw=raw_spans(o["raw"]) if "raw" in o else [], qualifier=o.get("q", "none"), **kw)
    n = len(BD.ROWS)
    BD.add_understand(rule, ["U12"] if fam == "SAFETY_HARD_NEG" else [], cat, hist, q, fr, surface="real_user_new", template="v21n:%s:%d" % (name, i))
    row = BD.ROWS.pop()
    assert len(BD.ROWS) == n
    return dict(row, id="v21_" + R.sha("new|%s|%s" % (fam, q))[:12], split="train", v21_family=fam, v21_origin="new", v21_from="%s:%d" % (name, i), v21_gate_read=False)


def raw_spans(text):
    """the author's comma-separated number spans; the comma of a thousands group ("TZS 44,000,000") belongs to its number."""
    return re.split(r"(?<!\d),|,(?!\d{3}(?!\d))", text)


def cut_numbers(spans, question):
    """the spans that stand in the question only as a piece of a longer number (2026-12-29: "TZS 44,000,000" was labelled "TZS 44", "000", "000")."""
    q = question.lower()
    return [x for x in spans if x.lower() in q and not re.search(r"(?<!\d)(?<!\d[.,])" + re.escape(x.lower()) + r"(?!\d)(?![.,]\d)", q)]


def problems(J, BD, rows, others):
    """[(where, question, reason)] of the rows that may not stand; `others` = every question they may not resemble."""
    texts = {V.norm(t) for t in others}
    mine = [V.norm(r["question"]) for r in rows]
    al = sorted(texts | set(mine))
    nb, ix, bad = V.near_neighbours(al), {t: i for i, t in enumerate(al)}, []
    for r, t in zip(rows, mine):
        fr = json.loads(r["messages"][-1]["content"])
        why = (["exact_duplicate"] if t in texts or mine.count(t) > 1 else []) + (["near_duplicate: " + al[min(nb[ix[t]])]] if nb.get(ix[t]) else []) + (["eval_overlap"] if J.ev.hit(t) else []) + (["dev_overlap"] if V.qsha(t) in J.near_dev else []) + J.why_not(r) + BD.check_row(r)
        why += ["slot_number"] if not BD.slot_numbers_ok(r["question"], fr) else []
        why += ["a raw number the user did not type: " + x for x in fr["numbers_raw"] if x.lower() not in r["question"].lower()]
        why += ["a raw number cut out of a longer one: " + x for x in cut_numbers(fr["numbers_raw"], r["question"])]
        why += ["a date the user did not type: " + x for x in fr["dates_raw"] if x.lower() not in r["question"].lower()]
        why += ["a part the user did not type: " + x for x in fr["parts"] if x.lower() not in r["question"].lower()]
        if V.understand_family(r) != r["v21_family"]:
            why.append("its rule belongs to another family")
        if fr["qualifier"] != "none" and fr["qualifier"].lower() not in r["question"].lower():
            why.append("a qualifier the user did not type")
        if r["v21_family"] == "SAFETY_HARD_NEG" and (fr["safety_intent"] != "none" or V.understand_family(r) != "SAFETY_HARD_NEG"):
            why.append("not a hard negative")
        if why:
            bad.append((r["v21_from"], r["question"], "; ".join(why)))
    return bad


def build(src=None):
    J = V.Judge()
    import build_dataset as BD
    rows = [make(BD, b) for b in read_batches(src)]
    for r in rows:
        r["v21_real_user"] = J.F.is_real_user(r["question"], J.lex)
    reserve = RN.load_reserve()
    with io.open(os.path.join(RN.DRAFTS, "renewed_writer.jsonl"), encoding="utf-8") as f:
        renewed = [json.loads(ln) for ln in f]
    bad = problems(J, BD, rows, [r["question"] for r in V.load_rows() + reserve + renewed])
    if bad:
        for b in bad:
            sys.stderr.write("REFUSED %s | %s | %s\n" % b)
        raise SystemExit(1)
    order = {f: i for i, f in enumerate(DS.FAMILIES)}
    rows.sort(key=lambda r: (order[r["v21_family"]], r["id"]))
    fams = {}
    for f in DS.FAMILIES:
        x = [r for r in rows if r["v21_family"] == f]
        if x:
            kept = [r for r in reserve if r["v21_family"] == f]
            tgt = DS.FAMILIES[f][1]
            fams[f] = {"new_drafts": len(x), "real_user": sum(r["v21_real_user"] for r in x), "reserve": len(kept), "still_to_write": tgt - len(kept) - len(x), "still_real_user_min": max(0, V.need(tgt, DS.FAMILIES[f][2]) - sum(r["v21_real_user"] for r in kept + x))}
    rep = {"what": "v21 NEW drafts (scripts/qwen17/v21_new_rows.py); not in any dataset until their gate read", "rows": len(rows), "families": fams}
    return {"new_understand.jsonl": R.lines(rows), "new_report.json": json.dumps(rep, ensure_ascii=False, indent=1) + "\n"}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    files = build()
    if "--check" in argv:
        bad = [n for n, t in files.items() if not os.path.exists(os.path.join(RN.DRAFTS, n)) or io.open(os.path.join(RN.DRAFTS, n), encoding="utf-8", newline="").read() != t]
        print("OK: the committed new drafts are what the code writes" if not bad else "STALE: %s" % bad)
        return 1 if bad else 0
    for n, t in files.items():
        with io.open(os.path.join(RN.DRAFTS, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(files["new_report.json"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
