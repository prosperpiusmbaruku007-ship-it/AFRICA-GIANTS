# -*- coding: utf-8 -*-
"""ANSWER CARDS: the batch tool (founder's decision 5, 2026-12-03; plan docs/decisions/2026-12-03_answer_cards_plan.md). A card is a standalone, question-independent Swahili answer for ONE confirmed fact, hash-pinned
to that fact. NOTHING IS SERVED FROM THIS FILE SET: batch cards are DRAFTS until the founder records an approval, and no product code reads docs/answer_cards (a test pins that).

    python scripts/answer_cards.py pin 01      adds fact-side data + hashes to docs/answer_cards/batch_01.json from batch_01_texts.json and scripts/locked_facts.json
    python scripts/answer_cards.py check 01    the mechanical checks (exit 1 on any failure); a card that fails is never shown to the founder
    python scripts/answer_cards.py render 01   writes docs/answer_cards/batch_01.md (card, fact side by side, hashes, flags, approval block)

MECHANICAL CHECKS (each is a pure function below, planted in tests/test_answer_cards.py):
  every figure/date in the card appears in the fact's own data (fact, correct_value, primary_source, effective_date); one found ONLY in `verified_by` is WEAK and is flagged for the founder;
  no 'Ndiyo.' / 'Hapana.' lead and not a question; no key-row syntax / internal note / key name; no section number of an Act (R44); no 'Thibitisha' sentence (the authority line is appended deterministically);
  length bound; register and authority present; the fact is CONFIRMED-family with a `verified_by` (R29: status is not evidence, verified_by is); hashes consistent; status DRAFT and unapproved."""
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(REPO, "docs", "answer_cards")
FACTS = os.path.join(REPO, "scripts", "locked_facts.json")
REGISTERS = ("formal", "business_market", "rural_conversational")
CHURN = ("high", "medium", "low")        # how often the figure changes: HIGH needs an R28 primary-source check against the CURRENT official version before approval (founder, 2026-12-04)
CONFIRMED_PREFIXES = ("CONFIRMED", "CORRECTED")        # batch 1 takes only these; PARTIAL / LOCKED / HEDGE / no status wait for their own read (R28/R29)
MIN_LEN, MAX_LEN = 60, 900

_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_LEAD = re.compile(r"^\W*(?:ndiyo|hapana|ndio|la)\b", re.IGNORECASE)
_KEYROW = re.compile(r"(?:^|\s)[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b|^[A-Za-z_ ]{2,40}:\s|\(si\s|\bkey:|\bfact_key\b")
_SECTION = re.compile(r"\b(?:kifungu|vifungu|section|sec\.|s\.)\s*\d", re.IGNORECASE)
_THIBITISHA = re.compile(r"thibitisha|confirm with", re.IGNORECASE)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def fact_hash(fact):
    """sha256(fact text + correct_value + primary_source): the plan's pin. A change to any of the three makes the card STALE."""
    return sha("\n".join(str(fact.get(k) or "") for k in ("fact", "correct_value", "primary_source")))


def numbers(text):
    return {n.replace(",", "").rstrip(".") for n in _NUM.findall(text or "")}


def check_numbers(card_text, fact):
    """-> (missing, weak). missing: figures in the card that appear nowhere in the fact record (a FAILURE). weak: found only in `verified_by` (flagged, not failed)."""
    strong = numbers(" ".join(str(fact.get(k) or "") for k in ("fact", "correct_value", "primary_source", "effective_date")))
    weak_pool = numbers(str(fact.get("verified_by") or ""))
    missing, weak = [], []
    for n in sorted(numbers(card_text)):
        if n in strong:
            continue
        (weak if n in weak_pool else missing).append(n)
    return missing, weak


def check_text(text):
    """-> list of failures for the text alone."""
    f = []
    t = (text or "").strip()
    if not (MIN_LEN <= len(t) <= MAX_LEN):
        f.append(f"length {len(t)} outside {MIN_LEN}-{MAX_LEN}")
    if _LEAD.search(t):
        f.append("opens with Ndiyo/Hapana (a yes/no lead is question-dependent)")
    if t.endswith("?") or "?" in t:
        f.append("contains a question mark (a card states, it does not ask)")
    if _KEYROW.search(t):
        f.append("key-row syntax or internal note")
    if _SECTION.search(t):
        f.append("a section number of an Act (R44: Act name only)")
    if _THIBITISHA.search(t):
        f.append("a 'Thibitisha' sentence (the authority line is appended deterministically)")
    return f


def check_fact(fact):
    f = []
    if fact is None:
        return ["the fact key does not exist"]
    st = str(fact.get("status") or "").upper()
    if not st.startswith(CONFIRMED_PREFIXES):
        f.append(f"fact status {fact.get('status')!r} is not CONFIRMED/CORRECTED")
    if not str(fact.get("verified_by") or "").strip():
        f.append("the fact has no verified_by (R29: status is not evidence)")
    return f


def check_card(card, fact):
    f = []
    f += check_fact(fact)
    f += check_text(card.get("text_sw"))
    if card.get("register") not in REGISTERS:
        f.append("register missing or unknown")
    if not str(card.get("authority") or "").strip():
        f.append("authority missing")
    if card.get("churn") not in CHURN:
        f.append("churn (high/medium/low) missing")
    if card.get("status") != "DRAFT" or card.get("approved_by") or card.get("approved_date"):
        f.append("a batch card must be DRAFT and unapproved until the founder records an approval")
    if fact is not None:
        missing, _weak = check_numbers(card.get("text_sw"), fact)
        if missing:
            f.append(f"figures not in the fact record: {missing}")
        if card.get("fact_sha256") != fact_hash(fact):
            f.append("fact_sha256 does not match the current fact (STALE or unpinned)")
    if card.get("card_sha256") != sha(card.get("text_sw") or ""):
        f.append("card_sha256 does not match the card text")
    return f


NOTES = {
    "card_002": "The year 2021 matches the fact's effective_date (2021-07-01). That it was the FINANCE ACT 2021 that changed the threshold from 4 to 10 is stated in the fact's verified_by field, not in the fact text itself.",
    "card_004": "Only the five bands are stated: this fact lists bands, not the base amounts or the 'excess over' wording (those live in other facts). No personal-relief claim here: see card_005. HIGH CHURN: R28 current-version check required.",
    "card_005": "HIGH CHURN (it stands or falls with the bands): R28 current-version check required.",
    "card_009": "Overlaps card_010 on purpose: two question shapes (the deadline; the penalty) for the same primary text. Cites no section number (R44).",
    "card_011": "Founder (2026-12-04): approve. The rate-only fact `wcf_rate_0_5_percent_confirmed` is status PARTIAL and was NOT used; this base fact carries 0.5% itself and is CONFIRMED. Effective date not recorded in the fact: none is invented. MEDIUM churn (the tariff is set by the Director-General).",
    "card_013": "Founder (2026-12-04): approve 'siku 7'. The Act says 'seven days' and GN 185/2016 says 'seven working days' for the employer's report; RULE (R2, amended): when an Act and its Regulation disagree, the card uses the stricter / shorter deadline, and the discrepancy is recorded. Here 'siku 7' (calendar) is the shorter one; 'za kazi' is not added to it.",
    "card_018": "Founder (2026-12-04): approve as a POINTER ONLY. No sector-rate cards until those facts have verified_by (`GN605A_key_sector_rates` is LOCKED with none) (R5). HIGH CHURN: R28 current-version check required.",
    "card_019": "HIGH CHURN (a wage): R28 current-version check required against the current GN 605A text.",
    "card_021": "Founder (2026-12-04): citing GN 448Y is correct. R2 is AMENDED to 'the instrument that sets the figure (Act or GN, with year)'. HIGH CHURN: R28 current-version check required.",
    "card_022": "Founder (2026-12-04): approve 18%, worded as the STANDARD rate (kiwango cha kawaida). The 16% B2C e-payment carve-out is DELIBERATELY OMITTED (CONFIRMED-SECONDARY, R4/R28) and its primary-source question is in docs/r28_queue.md. MEDIUM churn.",
}


def load_facts():
    d = json.load(open(FACTS, encoding="utf-8"))
    return d.get("facts", d)


def paths(batch):
    return os.path.join(DIR, f"batch_{batch}_texts.json"), os.path.join(DIR, f"batch_{batch}.json"), os.path.join(DIR, f"batch_{batch}.md")


def pin(batch):
    texts, out, _ = paths(batch)
    facts = load_facts()
    cards = []
    for c in json.load(open(texts, encoding="utf-8"))["cards"]:
        fact = facts.get(c["fact_key"])
        card = dict(c)
        card.update(status="DRAFT", approved_by=None, approved_date=None,
                    effective_date=(fact or {}).get("effective_date"), primary_source=(fact or {}).get("primary_source"), verified_by=(fact or {}).get("verified_by"),
                    fact_status=(fact or {}).get("status"), fact_sha256=fact_hash(fact) if fact else None, card_sha256=sha(c["text_sw"]))
        cards.append(card)
    json.dump({"batch": batch, "status": "DRAFT -- nothing is served from this file", "cards": cards}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"pinned {len(cards)} cards -> {out}")


def check(batch):
    _, out, _ = paths(batch)
    facts = load_facts()
    cards = json.load(open(out, encoding="utf-8"))["cards"]
    bad = 0
    seen = set()
    for c in cards:
        fails = check_card(c, facts.get(c["fact_key"]))
        if c["id"] in seen:
            fails.append("duplicate card id")
        seen.add(c["id"])
        if fails:
            bad += 1
            print(f"FAIL {c['id']} ({c['fact_key']}): " + "; ".join(fails))
    print(f"{len(cards)} cards checked, {bad} failing")
    return 1 if bad else 0


def render(batch):
    _, out, md = paths(batch)
    facts = load_facts()
    cards = json.load(open(out, encoding="utf-8"))["cards"]
    L = [f"# ANSWER CARDS: BATCH {batch} (DRAFT, for the founder's approval)", "",
         "**Nothing here is served.** A card is served only after the founder records an approval below, and then only model-free. Each card was drafted from its fact's text alone, and passed the mechanical checks before being shown (`python scripts/answer_cards.py check " + batch + "`).",
         "Each card is shown with the fact it is pinned to (`fact_sha256` = sha256 of the fact text + correct_value + primary_source): if the fact changes, the card is STALE and is never served until re-approved.", "",
         "**How to approve:** edit this file, set `APPROVED: <your name>, <date>` under a card (or `CHANGES:` / `REJECT:` with the reason); the approval is then pinned into `batch_" + batch + ".json` by a separate step. Nothing is approved by silence.", ""]
    for c in cards:
        fact = facts.get(c["fact_key"]) or {}
        missing, weak = check_numbers(c["text_sw"], fact)
        L += [f"## {c['id']} — `{c['fact_key']}` — register: {c['register']} — churn: **{c.get('churn')}**" + (" — **R28 CURRENT-VERSION CHECK REQUIRED**" if c.get("churn") == "high" else ""), "",
              "**CARD (what a participant would read, before the authority line):**", "", "> " + c["text_sw"], "",
              f"Authority line appended deterministically: *Thibitisha na {c['authority']}.*", "",
              "| | |", "|---|---|",
              f"| fact status | {c.get('fact_status')} |", f"| effective date | {c.get('effective_date') or 'not recorded in the fact (none invented)'} |",
              f"| primary source | {str(c.get('primary_source'))[:400]} |", f"| verified_by | {str(c.get('verified_by'))[:300]} |",
              f"| fact_sha256 | `{c.get('fact_sha256')}` |", f"| card_sha256 | `{c.get('card_sha256')}` |", "",
              "**The fact it is drawn from (side by side):**", "", "> " + str(fact.get("fact")).replace("\n", " "), "",
              f"correct_value: `{fact.get('correct_value')}`", ""]
        if weak:
            L += [f"⚠️ **WEAK support:** the figure(s) {weak} appear only in `verified_by`, not in the fact's own data.", ""]
        if c["id"] in NOTES:
            L += ["**Note for the reviewer:** " + NOTES[c["id"]], ""]
        L += ["APPROVED: ", "CHANGES: ", "REJECT: ", "", "---", ""]
    open(md, "w", encoding="utf-8").write("\n".join(L))
    print(f"rendered -> {md}")


if __name__ == "__main__":
    cmd, batch = sys.argv[1], sys.argv[2]
    rc = {"pin": pin, "check": check, "render": render}[cmd](batch)
    sys.exit(rc or 0)
