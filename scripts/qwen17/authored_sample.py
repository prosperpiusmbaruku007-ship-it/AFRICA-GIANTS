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
REGS = ["formal", "everyday", "business", "rural", "sheng", "mix", "typo", "fragment"]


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
         f"{cov['questions']} authored questions for {cov['with_questions']} of {cov['approved']} approved facts (about 8 per fact: formal, everyday, business, rural, Sheng, English-mix, typo, fragment). "
         "Written by the project; no model wrote them; none copies a figure, date or 3-word run from its answer (`sw_quality.copies_answer`).", "",
         f"This sample: {PER} per register, distinct facts within a register, seeded (17). **Read every row. A bad row means the BATCH is rewritten, not filtered.** Please judge: (1) would a Tanzanian really type this; (2) is the Swahili natural for its register; "
         "(3) does the approved statement actually answer it; (4) is the typo/fragment realistic and not nonsense.", "",
         "Reply per row: OK / REWRITE (with the better wording) / REJECT.", ""]
    n = 0
    for reg, k, q in sample():
        n += 1
        L += [f"**{n}. [{reg}] ask={q.get('ask', 'O')}{' lead=' + q['lead'] if q.get('lead') else ''}** `{k}`", f"> {q['q']}", f"Approved statement: {appr[k]}", "", "REVIEW: &nbsp;", ""]
    return "\n".join(L)


if __name__ == "__main__":
    p = os.path.join(SR.AUTHORED_DIR, "SAMPLE_batch_01.md")
    io.open(p, "w", encoding="utf-8", newline="\n").write(render())
    print("wrote", p)
