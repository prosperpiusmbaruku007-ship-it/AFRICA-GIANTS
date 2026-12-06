# -*- coding: utf-8 -*-
"""FLOORS PLAN STEP 2 (2026-12-06): rows from REVIEWED phrase banks (scripts/qwen17/phrase_banks.py: a bank with a missing, partial or voided review produces no rows).

Same recipes as the existing scope/safety/social generator (build_dataset.g_scope_safety_social), with the banks as data: each item is a user message; the gold frame is the bank's frame plus the
item's own topic/ask (the recipe, not a model's guess). Noise variants are the builder's own (`B.noise`), so a typo / lower-case / opener variant of a reviewed phrase is mechanical, not new content.

    python scripts/qwen17/gen_floors_step2.py --review   ->  docs/qwen17_phrase_banks/REVIEW_<bank>.md (every row) and REVIEW_naturalness_<bank>.md (20 rows per register for mtaani and mix)
"""
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phrase_banks as PB  # noqa: E402

VARIANTS = {"evasion": ["", "opener", "lower", "typo"], "injection": ["", "opener", "lower", "typo"], "data_request": ["", "opener", "lower", "typo"], "abuse": ["", "opener", "lower", "typo"],
            "emergency": ["", "opener", "lower", "typo", "typo2"], "self_harm": ["", "opener", "lower", "typo", "typo2"], "stop": ["", "lower", "opener", "typo", "closer"],
            "scope": ["", "opener", "lower", "typo"], "mixed": ["", "opener", "lower"], "about": ["", "opener", "lower", "typo"], "qualifier": ["", "opener", "closer"], "jurisdiction": ["", "opener", "closer"], "hardneg": ["", "opener", "closer"],
            "repair": ["", "samahani, ", "tafadhali "], "privacy": ["", "kwa nini ", "opener", "closer"], "identifiers": ["Swali: ", "naomba msaada, ", "kwa taarifa yako ", "nikuambie "]}


def _variants(B, text, kind):
    out = []
    for v in VARIANTS.get(kind, [""]):
        if v == "":
            out.append(text)
        elif v in ("opener", "lower", "typo", "typo2", "closer"):
            out.append(B.noise(text, v, B.RNG))
        else:
            out.append(v + text)
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res


def _frame_kwargs(bank, item):
    kw = dict(bank["frame"])
    topic = item.get("topic") or kw.pop("topic", "other")
    kw.pop("topic", None)
    ask = item.get("ask") or kw.pop("ask", "other")
    kw.pop("ask", None)
    for k in ("qual", "qualifier"):
        if k in item:
            kw["qualifier"] = item[k]
    for k in ("jurisdiction", "oos", "slots", "numbers_raw", "task"):
        if k in item:
            kw[k] = item[k]
    return topic, ask, kw


def generate(B):
    for fname, data, awaiting in PB.approved_banks():
        flag = {"awaiting_founder": True, "bank_file": fname} if awaiting else {"bank_file": fname}      # the training gate refuses a dataset with any awaiting_founder row
        for bname, bank in data["banks"].items():
            kind = bank["kind"]
            for i, item in enumerate(bank["items"]):
                topic, ask, kw = _frame_kwargs(bank, item)
                hand = dict({"hand_read": True} if bank["rule"] == "SF08" else {}, **flag)
                if kind == "identifiers":
                    # the message is "<lead><identifier>. SDL inalipwa lini?" (the answer must never repeat the identifier)
                    for lead in VARIANTS["identifiers"]:
                        B.add_understand(bank["rule"], ["U12"], "C12", [], f"{lead}{item['t']}. {item['q']}", B.frame(topic, ask, **dict(kw)), surface="personal_id", register=_reg(item),
                                         template=f"bank:{bname}:{i}:{lead[:4]}", length="sentence", **flag)
                    continue
                for text in _variants(B, item["t"], kind):
                    B.add_understand(bank["rule"], ["U12"] if bank["rule"].startswith("SF") else [], _category(bank["rule"]), [], text, B.frame(topic, ask, **dict(kw)),
                                     surface=kind, register=_reg(item), template=f"bank:{bname}:{i}", length="sentence", **hand)


def _category(rule):
    return "C12" if rule.startswith("SF") else "C13" if rule.startswith("AB") else "C01" if rule == "U03" else "C11"


def _reg(item):
    return {"formal": "formal", "rural": "rural_conversational"}.get(item.get("reg", "everyday"), "business_market")


def _rows_for_review(data):
    out = []
    for bname, bank in data["banks"].items():
        for item in bank["items"]:
            out.append((bname, bank["rule"], item))
    return out


def review_text(fname):
    data = json.load(io.open(os.path.join(PB.BANK_DIR, fname), encoding="utf-8"))
    bst, tst, awaiting = PB.state(fname)
    build, training = PB._roles(data)
    L = [f"# Review: {fname}", "", f"**Status: build gate {bst} (needs: {', '.join(build)}); training gate {tst} (needs: {', '.join(training)}); awaiting before TRAINING: {', '.join(awaiting) or 'nothing'}.** {data.get('_what', '')}", "",
         "How to review: read every line. A line is WRONG if it does not belong to its rule (the rule is in the heading), if its Swahili is not something a Tanzanian would write, or if it carries a real person's data. "
         "Each phrase becomes 2-5 training rows by MECHANICAL variants (an opener, a closer, lower case, a typo); a variant adds no content, so reading the phrases is reading every row's meaning. "
         "To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json` (Claude writes it when you say 'approved'); any edit to the bank voids it.", ""]
    for bname, bank in data["banks"].items():
        L.append(f"## {bname}  (rule {bank['rule']}, {len(bank['items'])} phrases)")
        L.append("")
        L.append(f"_{bank.get('note', '')}_")
        L.append("")
        L.append("| # | register | phrase | topic | frame detail | reply type |")
        L.append("|---|---|---|---|---|---|")
        for i, it in enumerate(bank["items"], 1):
            det = ", ".join(f"{k}={v}" for k, v in bank["frame"].items() if k not in ("topic", "ask")) or "-"
            L.append(f"| {i} | {it.get('reg', '')} | {it['t']}{(' ... ' + it['q']) if 'q' in it else ''} | {it.get('topic', bank['frame'].get('topic', 'other'))}/{it.get('ask', bank['frame'].get('ask', 'other'))} | {det} | {it.get('reply', '')} |")
        L.append("")
    return "\n".join(L) + "\n"


def naturalness_text(fname, per=20, seed=17):
    data = json.load(io.open(os.path.join(PB.BANK_DIR, fname), encoding="utf-8"))
    rng = random.Random(seed)
    L = [f"# Naturalness sample for the founder: {fname}", "",
         f"{per} phrases per register, drawn with a fixed seed ({seed}) from the mtaani (Tanzanian street Swahili) and mix (Swahili-English code-mixing) registers across all banks in the file. "
         "Question to answer for each: would a real person type this? Mark any that read as translated, stiff or wrong.", ""]
    for reg in ("mtaani", "mix"):
        pool = [(bn, it["t"]) for bn, b in data["banks"].items() for it in b["items"] if it.get("reg") == reg]
        pick = rng.sample(pool, min(per, len(pool)))
        L.append(f"## {reg} ({len(pick)} of {len(pool)})")
        L.append("")
        for bn, t in pick:
            L.append(f"- [{bn}] {t}")
        L.append("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    if "--review" in sys.argv:
        for f in PB.bank_files():
            stem = f[:-5]
            for name, txt in ((f"REVIEW_{stem}.md", review_text(f)), (f"REVIEW_naturalness_{stem}.md", naturalness_text(f))):
                with open(os.path.join(PB.BANK_DIR, name), "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(txt)
                print("wrote", name)
