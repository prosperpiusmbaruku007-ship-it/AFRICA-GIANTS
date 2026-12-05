# -*- coding: utf-8 -*-
"""Stratified review sample of the authored questions: N per register tag (formal, everyday, business, rural, sheng, mix, typo, fragment), distinct facts within a stratum, seeded, so the advisor and the founder
read every register including Sheng, rural, English-mix and typo rows. Writes docs/qwen17_authored_questions/SAMPLE_batch_01.md.   python scripts/qwen17/authored_sample.py"""
import io
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import statement_rows as SR  # noqa: E402

PER = 8
REGS = ["formal", "everyday", "business", "rural", "mtaani", "mix", "typo", "fragment"]


def sample(per=PER, seed=17):
    appr, auth = SR.approved_statements(), SR.authored()
    rng = random.Random(seed)
    out = []
    for reg in REGS:
        pool = [(k, q) for k, qs in auth.items() if k in appr for q in qs if q.get("reg", "everyday") == reg]
        rng.shuffle(pool)
        seen, pick = set(), []
        for k, q in pool:
            if k not in seen:
                seen.add(k)
                pick.append((reg, k, q))
            if len(pick) == per:
                break
        out += pick
    return out


def render():
    appr, auth = SR.approved_statements(), SR.authored()
    cov = SR.coverage()
    L = ["# Authored questions, batch 1: stratified review sample", "",
         f"{cov['questions']} authored questions for {cov['with_questions']} of {cov['approved']} approved facts (about 8 per fact: formal, everyday, business, rural, mtaani (Tanzanian street Swahili), Swahili-English mix, typo, fragment). "
         "Written by the project; no model wrote them; none copies a figure, date or 3-word run from its answer (`sw_quality.copies_answer`).", "",
         f"This sample: {PER} per register, distinct facts within a register, seeded (17). **Read every row. A bad row means the BATCH is rewritten, not filtered.** Please judge: (1) would a Tanzanian really type this; (2) is the Swahili natural for its register; "
         "(3) does the approved statement actually answer it; (4) is the typo/fragment realistic and not nonsense.", "",
         "Reply per row: OK / REWRITE (with the better wording) / REJECT.", ""]
    n = 0
    for reg, k, q in sample():
        n += 1
        L += [f"**{n}. [{reg}] ask={q.get('ask', 'O')}{' lead=' + q['lead'] if q.get('lead') else ''}** `{k}`", f"> {q['q']}", f"Approved statement: {appr[k]}", "", "REVIEW: &nbsp;", ""]
    return "\n".join(L)


def render_two(per_mtaani=14, per_mix=14, per_lead=8, seed=17):
    """Second review file (advisor 2026-12-06): the rewritten 'mtaani' and 'mix' registers plus a sample of yes/no rows with their leads."""
    appr, auth = SR.approved_statements(), SR.authored()
    rng = random.Random(seed)
    L = ["# Authored questions, batch 1 (revised): mtaani and mix registers", "",
         "Rewritten after the advisor's review: the old 'sheng' register was Kenyan ('msee', 'eh', 'ikilala') and is gone for ALL 67 facts; it is now **mtaani** (Tanzanian street Swahili: oya, braza, mwanangu, mshkaji, bana, mzee, mkuu), "
         "with a code check that rejects Kenyan markers (`sw_quality.kenyan_markers`). **mix** is now real Swahili-English code-mixing inside the sentence for 55 of 67 facts; 12 stay pure English on purpose. "
         "Every yes/no question carries a Ndiyo./Hapana. lead (`pick` = which statement sentence follows it); the agricultural AMT question now leads Hapana. + the exemption sentence.", "",
         "Please judge each row: natural for a Tanzanian? marker used correctly? does the statement answer it, and does the lead match? Reply OK / REWRITE / REJECT.", ""]
    n = 0

    def block(title, rows):
        nonlocal n
        L.append("## " + title)
        L.append("")
        for k, q in rows:
            n += 1
            lead = ""
            ans = appr[k]
            if q.get("lead"):
                import build_dataset as B
                ans = B.target_for("ap:" + k, "other", q["lead"]) if q.get("pick") is None else q["lead"] + " " + B.sentences(appr[k])[q["pick"]]
                lead = " lead=" + q["lead"] + (" pick=%d" % q["pick"] if q.get("pick") is not None else "")
            L.extend([f"**{n}. [{q['reg']}] ask={q.get('ask', 'O')}{lead}** `{k}`", f"> {q['q']}", ("Answer given: " if q.get("lead") else "Approved statement: ") + ans, "", "REVIEW: &nbsp;", ""])
    for reg, cnt in (("mtaani", per_mtaani), ("mix", per_mix)):
        pool = [(k, q) for k, qs in auth.items() if k in appr for q in qs if q["reg"] == reg]
        rng.shuffle(pool)
        seen, pick = set(), []
        for k, q in pool:
            if k not in seen:
                seen.add(k)
                pick.append((k, q))
            if len(pick) == cnt:
                break
        block(reg + " sample", pick)
    led = [(k, q) for k, qs in auth.items() if k in appr for q in qs if q.get("lead") and q["reg"] not in ("mtaani", "mix")]
    rng.shuffle(led)
    block("yes/no rows in the other registers (lead check)", led[:per_lead])
    return "\n".join(L)


if __name__ == "__main__":
    p = os.path.join(SR.AUTHORED_DIR, "SAMPLE_batch_01.md")
    io.open(p, "w", encoding="utf-8", newline=chr(10)).write(render())
    print("wrote", p)
    p2 = os.path.join(SR.AUTHORED_DIR, "SAMPLE_batch_01_mtaani_mix.md")
    io.open(p2, "w", encoding="utf-8", newline=chr(10)).write(render_two())
    print("wrote", p2)
