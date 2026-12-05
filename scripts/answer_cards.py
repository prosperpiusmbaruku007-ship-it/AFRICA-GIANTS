# -*- coding: utf-8 -*-
"""ANSWER CARDS: the batch tool (founder's decision 5, 2026-12-03; plan docs/decisions/2026-12-03_answer_cards_plan.md). A card is a standalone, question-independent Swahili answer for ONE confirmed fact, hash-pinned
to that fact. NOTHING IS SERVED FROM THIS FILE SET: a batch card is a DRAFT until the founder records an approval, an approval is pinned to the card's exact text AND its fact (an edit to either voids it), and no product code
reads docs/answer_cards (a test pins that).

    python scripts/answer_cards.py pin 01                         adds fact-side data + hashes from batch_01_texts.json, scripts/locked_facts.json and the recorded approvals
    python scripts/answer_cards.py approve 01 card_001,card_003   records the founder's approval of exactly these cards at their CURRENT hashes (refuses a card that fails the checks)
    python scripts/answer_cards.py check 01                       the mechanical checks (exit 1 on any failure); a card that fails is never shown to the founder
    python scripts/answer_cards.py render 01                      writes docs/answer_cards/batch_01.md (card, fact side by side, hashes, flags, approval state)

MECHANICAL CHECKS (each is a pure function below, planted in tests/test_answer_cards.py):
  every figure/date in the card appears in the fact's own data (fact, correct_value, primary_source, effective_date); one found ONLY in `verified_by` is WEAK and is flagged for the founder;
  no 'Ndiyo.' / 'Hapana.' lead and not a question; no key-row syntax / internal note / key name; no section number of an Act (R44); no 'Thibitisha' sentence (the authority line is appended deterministically);
  NO REBUTTAL AND NO HISTORY (R2, added 2026-12-04, founder): a card states the fact only, never 'si X' or what the old rule was; length bound; register, authority and churn present;
  the fact is CONFIRMED-family with a `verified_by` (R29: status is not evidence, verified_by is); hashes consistent; an APPROVED card has a recorded approver, date and pins that still match its text and its fact."""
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
MIN_LEN, MAX_LEN = 45, 900

_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_LEAD = re.compile(r"^\W*(?:ndiyo|hapana|ndio|la)\b", re.IGNORECASE)
_KEYROW = re.compile(r"(?:^|\s)[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b|^[A-Za-z_ ]{2,40}:\s|\(si\s|\bkey:|\bfact_key\b")
_SECTION = re.compile(r"\b(?:kifungu|vifungu|section|sec\.|s\.)\s*\d", re.IGNORECASE)
_THIBITISHA = re.compile(r"thibitisha|confirm with", re.IGNORECASE)
# R2 (amended 2026-12-04): NO REBUTTAL AND NO HISTORY. A rebuttal says what a figure is NOT ("si asilimia 6", "si sahihi"); history says what the old rule was ("ilishusha kutoka asilimia 4", "hakijabadilika tangu").
_REBUTTAL = re.compile(r"\bsi\s+(?:TZS\s+|asilimia\s+)?\d|\bsi\s+sahihi\b|hakijawahi|hakitumiki\s+tena|ilishusha|ilipandisha|ilibadilishwa|kilibadilishwa|ilikuwa\b|zamani\b|badala\s+ya\s+\d|kutoka\s+asilimia|hakijabadilika", re.IGNORECASE)
# A card the founder approved AS WRITTEN before the rule existed, with the phrase the rule would strip. Each entry names who decided and why; nothing else may use it.
WAIVED_REBUTTAL = {"card_001": (("ilishusha", "kutoka asilimia"), "founder 2026-12-04: approved as written (the parenthetical cites the Finance Act 2023 that set the rate); the new rule would strip the history. Founder's call to trim it.")}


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


def check_text(text, card_id=None):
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
    waived = {w.lower() for w in WAIVED_REBUTTAL.get(card_id, ((), ""))[0]}
    hits = [m.group(0) for m in _REBUTTAL.finditer(t) if m.group(0).lower() not in waived]       # EVERY match must be covered by the waiver, or it fails
    if hits:
        f.append(f"a rebuttal or history ({hits[0]!r}): a card states the fact only (R2)")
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


def check_approval(card, fact):
    """An APPROVED card needs a recorded approver and date, and pins equal to its CURRENT text and fact. A DRAFT card has none of these."""
    f = []
    if card.get("status") == "APPROVED":
        if not str(card.get("approved_by") or "").strip() or not str(card.get("approved_date") or "").strip():
            f.append("APPROVED without a recorded approver and date")
        if card.get("approved_card_sha256") != sha(card.get("text_sw") or ""):
            f.append("the approval was recorded for different card text (the card changed after approval)")
        if fact is not None and card.get("approved_fact_sha256") != fact_hash(fact):
            f.append("the approval was recorded for a different fact (the fact changed after approval)")
    elif card.get("status") == "DRAFT":
        if card.get("approved_by") or card.get("approved_date") or card.get("approved_card_sha256"):
            f.append("a DRAFT card carries approval data")
    else:
        f.append(f"status {card.get('status')!r} is neither DRAFT nor APPROVED")
    return f


def check_card(card, fact):
    f = []
    f += check_fact(fact)
    f += check_text(card.get("text_sw"), card.get("id"))
    if card.get("register") not in REGISTERS:
        f.append("register missing or unknown")
    if not str(card.get("authority") or "").strip():
        f.append("authority missing")
    if card.get("churn") not in CHURN:
        f.append("churn (high/medium/low) missing")
    f += check_approval(card, fact)
    if fact is not None:
        missing, _weak = check_numbers(card.get("text_sw"), fact)
        if missing:
            f.append(f"figures not in the fact record: {missing}")
        if card.get("fact_sha256") != fact_hash(fact):
            f.append("fact_sha256 does not match the current fact (STALE or unpinned)")
    if card.get("card_sha256") != sha(card.get("text_sw") or ""):
        f.append("card_sha256 does not match the card text")
    return f


# Cards whose figure/rule is set or amended by a FINANCE ACT (founder, 2026-12-04): each expires every 1 July until re-approved (chike/core_v2/cards.py). Set by the founder's list of
# Finance-Act-driven cards (004, 005, 006, 001, 002, 021, 022, 020).
FINANCE_ACT_DRIVEN = frozenset({"card_001", "card_002", "card_004", "card_005", "card_006", "card_020", "card_021", "card_022"})
SERVED_REL = ("chike", "core_v2", "cards_served.json")

NOTES = {
    "card_002": "Trimmed 2026-12-04 (founder): the 'threshold 4 / Finance Act 2021' sentence is gone: a card states the fact only (R2 amended).",
    "card_004": "REWRITTEN 2026-12-04 (founder) in marginal form. R28 against Finance Act 2026 DONE (founder: the Act is in operation from 1 July 2026): para 1(1) of the First Schedule is not among the paragraphs it amends (2 and 4), and TRA's LIVE individual income tax page (captured 2026-12-04) prints the same monthly table with no year label. No 2026/27 'Taxes and Duties at a Glance' was found. So the label the sources support is 'in effect since 1 July 2021' (TRA's 2025/26 guide), not a fiscal year, and the card says that. HIGH CHURN: re-read TRA's page before every batch.",
    "card_005": "Trimmed 2026-12-04 (founder): the 'TZS 26,000 / 27,000' rebuttal is gone. HIGH CHURN (it stands or falls with the bands; same R28 pass as card_004).",
    "card_007": "Founder: 'drop si asilimia 6' applies to card_008; this card never carried it.",
    "card_008": "Trimmed 2026-12-04 (founder): 'si asilimia 6' is gone.",
    "card_009": "Overlaps card_010 on purpose: two question shapes (the deadline; the penalty) for the same primary text. Cites no section number (R44).",
    "card_011": "REWRITTEN 2026-12-04 after the R28 check against the WCF contribution page: the page says 0.5% of the employee's MONTHLY gross earnings (basic salary + fixed allowances paid with the monthly salary), paid by the employer, within the month or the next. The earlier 'mapato ya kila mwaka' came from the Act's annual-return provisions. NOTE FOR THE FOUNDER: the served fixed statement (founder-approved 2026-11-25) and the index still say 'annual earnings'; see docs/r28_queue.md item 6. MEDIUM churn. 2026-12-04: the page's 'ndani ya mwezi husika au mwezi unaofuata' gave no usable deadline (founder), so the card now states the Regulation's rule: each month's contribution is due within one month after the end of that month (GN 185/2016 reg 13(3), read directly; GN 668/2021 touches only reg 13(7)). Same wording as card_009's NSSF deadline.",
    "card_012": "R28 DONE 2026-12-04: the provision is GN 185/2016 regulation 9(1), 'within thirty calendar days from the date of recruitment of the first employee ... Form WCR-1'; GN 668/2021 amends regulation 13 only. The card now says 'siku 30 za kalenda'. The fact's source string no longer says 'stated elsewhere'.",
    "card_013": "Approved as written. It keeps 'si tangu tarehe ya ajali' (a contrast that fixes the clock's start, also in the fact itself); the rebuttal check looks for figures and history words and does not catch it. RULE (R2, amended): when an Act and its Regulation disagree on a deadline the card uses the stricter / shorter one and records the discrepancy: here 'siku 7' (calendar) beats 'seven working days'.",
    "card_016": "R28 DONE 2026-12-04: Act No. 4 of 2025 s.8 adding s.33(8) read from the Act's own text: paid leave from the date of birth up to completion of the 40 weeks of pregnancy AND the s.33(6) period within the leave cycle. The card matches it.",
    "card_017": "R28 DONE 2026-12-04: Act No. 4 of 2025 s.9 inserts ONLY 'or in case of premature birth 7 days,' into ELRA s.34(1)(a). The 3 days and the 4 days are the ELRA's own s.34 text, which the 2025 Act does not restate, so the source is ELRA s.34 AS AMENDED BY the 2025 Act (the fact now says so), not the 2025 Act alone. FOUNDER: your instruction said the Amendments Act alone; the Act itself does not carry the base days.",
    "card_018": "Approved as a POINTER ONLY (founder 2026-12-04). No sector-rate cards until those facts have verified_by (R5). UPDATE 2026-12-06: `GN605A_key_sector_rates` and `GN605A_sector_count` now carry verified_by from the GN 605A PDF read and the Order as source; no card is pinned to either, so sector-rate cards may now be drafted. R28 DONE: the Order comes into force on 1 January 2026 (para 1) and revokes GN 687 of 2022 (para 7). HIGH CHURN.",
    "card_019": "R28 DONE 2026-12-04 against the official GN 605A PDF, Second Schedule item 4: (a) diplomats and major businessmen 328,000; (b) entitled officers 265,000; (c) not resident in the household 160,000; (d) others 80,000 (monthly). All four match. HIGH CHURN.",
    "card_020": "R28 against Finance Act 2026: CHANGED. FA2026 s.72 substitutes Tax Administration Act s.22(1): the 15-day TIN duty now covers a person potentially liable to tax by reason of EMPLOYMENT or carrying on a business or INVESTMENT, not only one who starts a business. The approved text said business only, so the founder's approval is VOIDED (docs/answer_cards/batch_01_voided.json) and the card is a DRAFT on the new text. The fact's `fact` field (served in the index) still says business only until the R15 regen. MEDIUM churn.",
    "card_021": "AMENDED 2026-12-05 (founder: incomplete for professional service providers): one sentence added from locked fact vat_registration_who_must (CONFIRMED, direct read of the VAT Act Cap.148 R.E.2023 s.29(1) on 2026-11-13; FA2025 s.126 amends s.29 only by adding extension subsections): a licensed professional service provider registers regardless of turnover. The card stays pinned to vat_registration_threshold (its figures); the added sentence has no figure and its source is the other fact. The approval is VOIDED (batch_01_voided.json): RE-APPROVAL NEEDED, and it does not serve until then. Earlier note: Approved (founder 2026-12-04): citing GN 448Y is correct. R2 is AMENDED to 'the instrument that sets the figure (Act or GN, with year)'. HIGH CHURN. TRA public notices checked 2026-12-04 by the founder (web search, list current to 2 December 2026): no notice activating the 16% rate (the latest is still the 2 September 2025 notice that it 'awaits further notice') and no notice changing the VAT registration threshold (TZS 200M / 12 months or TZS 100M / 6 months confirmed by 2026/27 sources). The only 2026 VAT notice (6 August 2026) concerns international transport zero-rating and affects neither card_021 nor card_022. Both cards stand.",
    "card_022": "Founder's wording, 2026-12-04: the advisor's 'in force' premise was wrong (TRA notice 2 Sep 2025: application depends on a further Commissioner General notice; none found since); approved with HIGH churn. His text ended 'Thibitisha na TRA.'; the tool forbids that sentence inside a card because the authority line is appended deterministically, so it is dropped from the stored text and still reaches the reader. Finance Act 2026 s.91 leaves s.5(6) unchanged. RE-CHECK TRA's public notices page before every card batch (a web search on 2026-12-04 found no implementing notice; the notices page itself was not browsed). TRA public notices checked 2026-12-04 by the founder (web search, list current to 2 December 2026): no notice activating the 16% rate (the latest is still the 2 September 2025 notice that it 'awaits further notice') and no notice changing the VAT registration threshold (TZS 200M / 12 months or TZS 100M / 6 months confirmed by 2026/27 sources). The only 2026 VAT notice (6 August 2026) concerns international transport zero-rating and affects neither card_021 nor card_022. Both cards stand.",
}


def load_facts():
    d = json.load(open(FACTS, encoding="utf-8"))
    return d.get("facts", d)


def paths(batch):
    return (os.path.join(DIR, f"batch_{batch}_texts.json"), os.path.join(DIR, f"batch_{batch}.json"), os.path.join(DIR, f"batch_{batch}.md"), os.path.join(DIR, f"batch_{batch}_approvals.json"))


def load_approvals(batch):
    p = paths(batch)[3]
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def pin(batch):
    texts, out, _, _ = paths(batch)
    facts = load_facts()
    approvals = load_approvals(batch)
    cards = []
    for c in json.load(open(texts, encoding="utf-8"))["cards"]:
        fact = facts.get(c["fact_key"])
        card = dict(c)
        card.update(status="DRAFT", approved_by=None, approved_date=None,
                    effective_date=(fact or {}).get("effective_date"), primary_source=(fact or {}).get("primary_source"), verified_by=(fact or {}).get("verified_by"),
                    fact_status=(fact or {}).get("status"), fact_sha256=fact_hash(fact) if fact else None, card_sha256=sha(c["text_sw"]))
        a = approvals.get(c["id"])
        if a:
            # the approval is KEPT on the card either way; check_card then fails it loudly if the text or the fact moved since, so a stale approval is never silently dropped
            card.update(status="APPROVED", approved_by=a["by"], approved_date=a["date"], approved_card_sha256=a["card_sha256"], approved_fact_sha256=a["fact_sha256"], approval_note=a.get("note"))
        cards.append(card)
    json.dump({"batch": batch, "status": "NOTHING IS SERVED FROM THIS FILE: DRAFT cards await approval; APPROVED cards are approved but not wired", "cards": cards}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"pinned {len(cards)} cards ({sum(1 for c in cards if c['status'] == 'APPROVED')} approved) -> {out}")


def approve(batch, ids, by="founder", date="2026-12-04", note=""):
    """Records the approval of exactly `ids` at their CURRENT card and fact hashes. Refuses a card that fails the checks. The reviewer is recorded as given (the founder, per his instruction)."""
    texts, out, _, ap = paths(batch)
    facts = load_facts()
    approvals = load_approvals(batch)
    by_id = {c["id"]: c for c in json.load(open(texts, encoding="utf-8"))["cards"]}
    for cid in ids:
        c = by_id[cid]
        fact = facts[c["fact_key"]]
        probe = dict(c, status="DRAFT", approved_by=None, approved_date=None, fact_sha256=fact_hash(fact), card_sha256=sha(c["text_sw"]))
        fails = check_card(probe, fact)
        if fails:
            raise SystemExit(f"REFUSED to approve {cid}: " + "; ".join(fails))
        approvals[cid] = {"by": by, "date": date, "card_sha256": sha(c["text_sw"]), "fact_sha256": fact_hash(fact), "note": note}
    json.dump(approvals, open(ap, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"recorded {len(ids)} approvals by {by} ({date}) -> {ap}")


def check(batch):
    _, out, _, _ = paths(batch)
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
    _, out, md, _ = paths(batch)
    facts = load_facts()
    cards = json.load(open(out, encoding="utf-8"))["cards"]
    n_app = sum(1 for c in cards if c["status"] == "APPROVED")
    L = [f"# ANSWER CARDS: BATCH {batch} ({n_app} approved by the founder, {len(cards) - n_app} draft)", "",
         "**Nothing here is served.** A card is served only after the founder's approval is recorded, and then only model-free, and nothing reads this folder yet. Each card was drafted from its fact's text alone and passed the mechanical checks (`python scripts/answer_cards.py check " + batch + "`).",
         "Each card is shown with the fact it is pinned to (`fact_sha256` = sha256 of the fact text + correct_value + primary_source): if the fact changes, the card is STALE and is never served until re-approved. An approval is pinned to the card text AND the fact.", ""]
    for c in cards:
        fact = facts.get(c["fact_key"]) or {}
        missing, weak = check_numbers(c["text_sw"], fact)
        state = f"**APPROVED by {c['approved_by']}, {c['approved_date']}**" if c["status"] == "APPROVED" else "DRAFT: awaiting approval"
        L += [f"## {c['id']} — `{c['fact_key']}` — register: {c['register']} — churn: **{c.get('churn')}**" + (" — **R28 CURRENT-VERSION CHECK REQUIRED**" if c.get("churn") == "high" else "") + f" — {state}", "",
              "**CARD (what a participant would read, before the authority line):**", "", "> " + c["text_sw"], "",
              f"Authority line appended deterministically: *Thibitisha na {c['authority']}.*", "",
              "| | |", "|---|---|",
              f"| fact status | {c.get('fact_status')} |", f"| effective date | {c.get('effective_date') or 'not recorded in the fact (none invented)'} |",
              f"| primary source | {str(c.get('primary_source'))[:600]} |", f"| verified_by | {str(c.get('verified_by'))[:420]} |",
              f"| fact_sha256 | `{c.get('fact_sha256')}` |", f"| card_sha256 | `{c.get('card_sha256')}` |", "",
              "**The fact it is drawn from (side by side):**", "", "> " + str(fact.get("fact")).replace("\n", " "), "",
              f"correct_value: `{fact.get('correct_value')}`", ""]
        if weak:
            L += [f"⚠️ **WEAK support:** the figure(s) {weak} appear only in `verified_by`, not in the fact's own data.", ""]
        if c["id"] in NOTES:
            L += ["**Note for the reviewer:** " + NOTES[c["id"]], ""]
        if c["status"] != "APPROVED":
            L += ["APPROVED: ", "CHANGES: ", "REJECT: ", ""]
        L += ["---", ""]
    open(md, "w", encoding="utf-8").write("\n".join(L))
    print(f"rendered -> {md}")


TAGS_NAME = "batch_{}_ask_tags.json"


def load_tags(batch):
    """The founder-approved ask tags for a batch: {card_id: {topics, ask_types, requires_scope}}. A card with no entry is NOT exported (fails closed)."""
    p = os.path.join(DIR, TAGS_NAME.format(batch))
    return json.load(open(p, encoding="utf-8"))["tags"] if os.path.exists(p) else {}


def check_tags(tags, ask_types, topics):
    """-> failures for one card's tag entry. PURE."""
    f = []
    if not isinstance(tags, dict):
        return ["no tag entry"]
    if not tags.get("topics") or not set(tags["topics"]) <= set(topics):
        f.append(f"topics missing or not frame topics: {tags.get('topics')}")
    if not tags.get("ask_types") or not set(tags["ask_types"]) <= set(ask_types):
        f.append(f"ask_types missing or not in the closed enum: {tags.get('ask_types')}")
    rs = tags.get("requires_scope")
    if not isinstance(rs, list) or not all(isinstance(x, str) and x.strip() for x in rs):
        f.append("requires_scope must be a list of non-empty strings (empty = no scope needed)")
    return f


def build_served(batch):
    """The document the inference container loads: ONLY cards that are APPROVED and pass every check (text AND fact pins). Deterministic, so a test can regenerate and compare it."""
    _texts, out, _, _ = paths(batch)
    facts = load_facts()
    tags = load_tags(batch)
    sys.path.insert(0, REPO)
    from chike.core_v2 import frame as _F
    served = []
    for c in json.load(open(out, encoding="utf-8"))["cards"]:
        if c.get("status") != "APPROVED":
            continue
        tag_problems = check_tags(tags.get(c["id"]), _F.ASK_TYPES, _F.TOPICS)
        if tag_problems:
            raise SystemExit(f"{c['id']} is APPROVED but has no valid ask tags, so it cannot be exported: {tag_problems}")
        fact = facts.get(c["fact_key"])
        problems = check_card(c, fact) + check_approval(c, fact)
        if problems:
            raise SystemExit(f"{c['id']} is APPROVED but fails its checks, so it cannot be exported: {problems}")
        served.append({"id": c["id"], "fact_key": c["fact_key"], "text_sw": c["text_sw"], "authority": c["authority"], "churn": c["churn"], "status": "APPROVED",
                       "approved_by": c["approved_by"], "approved_date": c["approved_date"], "card_sha256": c["card_sha256"], "approved_card_sha256": c["approved_card_sha256"],
                       "fact_sha256": c["fact_sha256"], "finance_act_driven": c["id"] in FINANCE_ACT_DRIVEN,
                       "topics": tags[c["id"]]["topics"], "ask_types": tags[c["id"]]["ask_types"], "requires_scope": tags[c["id"]]["requires_scope"]})
    return {"_what": "GENERATED by `python scripts/answer_cards.py export %s`; do not edit. Approved, hash-pinned answer cards served by chike/core_v2/cards.py (off unless CORE_V2_CARD_SENDERS lists a sender)." % batch,
            "batch": batch, "cards": served}


def export(batch, check_only=False):
    path = os.path.join(REPO, *SERVED_REL)
    text = json.dumps(build_served(batch), ensure_ascii=False, indent=1) + "\n"
    if check_only:
        cur = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        print("served file CURRENT" if cur == text else "served file STALE or missing: run `python scripts/answer_cards.py export %s`" % batch)
        return 0 if cur == text else 1
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    print(f"exported {len(json.loads(text)['cards'])} approved cards -> {path}")


if __name__ == "__main__":
    cmd, batch = sys.argv[1], sys.argv[2]
    if cmd == "approve":
        rc = approve(batch, sys.argv[3].split(","), note=sys.argv[4] if len(sys.argv) > 4 else "")
    else:
        rc = {"pin": pin, "check": check, "render": render, "export": export, "export-check": lambda b: export(b, check_only=True)}[cmd](batch)
    sys.exit(rc or 0)
