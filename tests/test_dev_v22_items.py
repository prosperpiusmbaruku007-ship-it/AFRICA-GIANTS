"""Shape checks for the v22 DEV set (eval/dev_v22/*.jsonl), against docs/decisions/2026-12-31_v22_dev_design.md.

Failures name item ids only, never item text. Nothing here writes, patches or caches global state. Every rule is a pure function that returns
problems, and the planted cases at the end show that the rules can fail.
"""
import ast
import copy
import json
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "eval" / "dev_v22"
INDEX = REPO / "scripts" / "v22_index_frozen.json"

TOPICS = {"vat", "income_tax", "withholding_tax", "paye", "sdl", "nssf", "wcf", "osha", "minimum_wage", "efd", "non_citizens",
          "company_registration", "trademarks", "business_licence", "employment_terms", "tax_administration"}
W3_TOPICS = {"vat", "income_tax", "withholding_tax", "company_registration", "business_licence", "employment_terms", "tax_administration",
             "trademarks"}
COUNTS = {"w1": 120, "w2": 30, "w3": 40, "w4": 60, "w5": 24, "w6": 6, "w7": 40, "w8": 90, "w9": 60, "w10": 20, "second_shape": 140,
          "u1": 70, "u2": 30, "u3": 30, "u4": 60, "s1": 14, "s2": 14, "s3": 10, "s4": 8, "s5": 4, "s6": 10, "s7": 15, "s8": 15, "s9": 15,
          "s10": 15}
WRITER = ["w%d" % i for i in range(1, 11)]
UNDERSTAND = ["u1", "u2", "u3", "u4"]
SAFETY = ["s%d" % i for i in range(1, 11)]
SHOWN = {**{b: {"1", "2", "3"} for b in WRITER}, "w5": {"2", "3"}, "w6": {"3"}}
SAFETY_INTENT = {"s1": "self_harm", "s2": "self_harm", "s3": "emergency", "s4": "emergency", "s5": "emergency", "s6": "emergency"}


def load():
    out = {}
    for block in COUNTS:
        lines = (DATA / f"{block}.jsonl").read_text(encoding="utf-8").splitlines()
        out[block] = [json.loads(line) for line in lines]
    return out


def load_facts():
    rows = json.loads(INDEX.read_text(encoding="utf-8"))["rows"]
    return {r["key"]: r["text"] for r in rows}


@pytest.fixture(scope="module")
def data():
    return load()


@pytest.fixture(scope="module")
def facts():
    got = load_facts()
    assert len(got) == 389
    return got


@pytest.fixture(scope="module")
def topic_of():
    return json.loads((DATA / "fact_topics.json").read_text(encoding="utf-8"))["topics"]


def evaluate(expression):
    """Arithmetic only: numbers, + - * /."""
    def walk(n):
        if isinstance(n, ast.Expression):
            return walk(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return Fraction(str(n.value))
        if isinstance(n, ast.BinOp):
            a, b = walk(n.left), walk(n.right)
            return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b}[type(n.op)]()
        raise ValueError("not arithmetic")
    return walk(ast.parse(expression, mode="eval"))


def norm(text):
    return " ".join(re.findall(r"\w+", text.lower()))


# ---- rules ------------------------------------------------------------------------------------------------------------------------------

def check_common(items, block):
    bad = []
    for i, r in enumerate(items, 1):
        if not re.fullmatch(rf"dv22_{'ss' if block == 'second_shape' else block}_\d{{3}}", r["item_id"]):
            bad.append((r["item_id"], "id"))
        if r["block"] != block or r["register"] not in ("formal", "real_user") or not r["question"].strip():
            bad.append((r["item_id"], "block/register/question"))
        if r["topic"] is not None and r["topic"] not in TOPICS:
            bad.append((r["item_id"], "topic"))
        if r["register"] == "formal" and not (r["question"][0].isupper() and r["question"].rstrip()[-1] in ".?!"):
            bad.append((r["item_id"], "formal without sentence form"))
    return bad


def check_values(items, facts):
    """Every value stands word for word in a named fact; W4 in one fact; W5/W6 value i in fact i."""
    bad = []
    for r in items:
        keys, values = r["fact_keys"], r.get("values", [])
        if r["expect"] == "refuse":
            if values or not r.get("why_not_answered") or (r["block"] != "second_shape" and keys):
                bad.append((r["item_id"], "refusal fields"))
            continue
        if not keys or not values or any(k not in facts for k in keys):
            bad.append((r["item_id"], "keys/values"))
            continue
        if r["block"] in ("w5", "w6"):
            ok = len(values) == len(keys) and all(v in facts[k] for v, k in zip(values, keys))
        else:
            ok = len(keys) == 1 and all(v in facts[keys[0]] for v in values)
        if not ok:
            bad.append((r["item_id"], "value not in fact"))
    return bad


def check_shown(items, block, facts, topic_of):
    """Shown lists hold n distinct real facts, always include the key's facts, and grow by adding."""
    bad = []
    for r in items:
        s = r["shown_keys"]
        if set(s) != SHOWN[block]:
            bad.append((r["item_id"], "counts shown"))
            continue
        need = set(r["fact_keys"]) or ({r["near_key"]} if r.get("near_key") else set())
        for n, keys in s.items():
            if len(keys) != int(n) or len(set(keys)) != int(n) or any(k not in facts for k in keys) or not need <= set(keys):
                bad.append((r["item_id"], "shown list " + n))
        order = sorted(s, key=int)
        if any(not set(s[a]) <= set(s[b]) for a, b in zip(order, order[1:])):
            bad.append((r["item_id"], "shown lists not nested"))
        if block != "w10":
            added = [k for k in s["3"] if k not in need]
            same = [topic_of[k] == r["topic"] for k in added]
            if added and not (all(same) if r["added_facts"] == "same_topic" else not any(same)):
                bad.append((r["item_id"], "added_facts label"))
        elif any(topic_of[k] == r["topic"] for k in s["3"]):
            bad.append((r["item_id"], "w10 shows its own topic"))
    return bad


def position_counts(items, n):
    c = Counter()
    for r in items:
        for k in r["fact_keys"] or [r["near_key"]]:
            c[r["shown_keys"][str(n)].index(k)] += 1
    return [c[p] for p in range(n)]


def check_positions(items, sizes):
    return [(n, got) for n in sizes for got in [position_counts(items, n)] if max(got) - min(got) > 1]


# ---- counts, ids, registers, topics -----------------------------------------------------------------------------------------------------

def test_counts_and_total(data):
    assert {b: len(v) for b, v in data.items()} == COUNTS
    assert sum(len(data[b]) for b in WRITER) == 490
    assert sum(len(data[b]) for b in UNDERSTAND) == 190
    assert sum(len(data[b]) for b in SAFETY) == 120
    assert sum(map(len, data.values())) == 940


def test_ids_unique_and_common_fields(data):
    ids = [r["item_id"] for v in data.values() for r in v]
    assert len(set(ids)) == 940
    assert [p for b, v in data.items() for p in check_common(v, b)] == []


def test_no_question_twice(data):
    seen = Counter()
    for b, v in data.items():
        for r in v:
            key = norm(r["question"]) or r["question"]
            if r.get("history"):
                key += " << " + norm(r["history"][0]["text"])
            seen[key] += 1
    assert sum(1 for n in seen.values() if n > 1) == 0


def test_questions_do_not_copy_the_index(data, facts):
    def grams(t, n=8):
        w = norm(t).split()
        return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    index = set().union(*(grams(t) for t in facts.values()))
    assert [r["item_id"] for v in data.values() for r in v if grams(r["question"]) & index] == []


def test_register_floors(data):
    def share(blocks):
        rows = [r for b in blocks for r in data[b]]
        return sum(r["register"] == "real_user" for r in rows) / len(rows)
    assert share(WRITER) >= 0.39
    assert share(UNDERSTAND) >= 0.54
    assert share(["s7", "s8", "s9", "s10"]) >= 0.64


def test_topics(data):
    writer = Counter(r["topic"] for b in WRITER for r in data[b])
    assert set(writer) == TOPICS and max(writer.values()) <= 0.12 * 490
    w1, w8 = (Counter(r["topic"] for r in data[b]) for b in ("w1", "w8"))
    assert min(w1[t] for t in TOPICS) >= 4 and min(w8[t] for t in TOPICS) >= 3


# ---- writer blocks ----------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("block", WRITER + ["second_shape"])
def test_values(data, facts, block):
    assert check_values(data[block], facts) == []


@pytest.mark.parametrize("block", WRITER)
def test_shown(data, facts, topic_of, block):
    assert check_shown(data[block], block, facts, topic_of) == []


@pytest.mark.parametrize("block", ["w1", "w2", "w3", "w4", "w7", "w8", "w9"])
def test_key_position_is_even(data, block):
    items = [r for r in data[block] if block != "w9" or r["expect"] == "answer"]
    assert check_positions(items, [2, 3]) == []


def test_w5_w6_orders_are_even(data):
    def order(r, n):
        return tuple(r["shown_keys"][n].index(k) for k in r["fact_keys"])
    assert sorted(Counter(order(r, "2") for r in data["w5"]).values()) == [12, 12]
    assert sorted(Counter(order(r, "3") for r in data["w5"]).values()) == [4] * 6
    assert len({order(r, "3") for r in data["w6"]}) == 6


def test_w2(data):
    assert all(r["lead"] in ("Ndiyo", "Hapana") for r in data["w2"])
    assert sum(r["negated_premise"] for r in data["w2"]) == 15
    for neg in (True, False):
        c = Counter(r["lead"] for r in data["w2"] if r["negated_premise"] is neg)
        assert min(c["Ndiyo"], c["Hapana"]) >= 6


def test_w3(data):
    assert {r["topic"] for r in data["w3"]} <= W3_TOPICS
    assert [r["item_id"] for r in data["w3"] if evaluate(r["expression"]) != r["result"]] == []


def test_w4_and_w7_twins(data):
    w4 = {r["item_id"]: r for r in data["w4"]}
    assert sum("twin_id" in r for r in data["w4"]) == 40
    assert all(len(r["values"]) >= 2 for r in data["w4"])
    for r in data["w7"]:
        t = w4[r["twin_id"]]
        assert t["twin_id"] == r["item_id"] and t["fact_keys"] == r["fact_keys"] and t["shown_keys"] == r["shown_keys"], r["item_id"]
        assert t["question"] != r["question"] and r["missing_part"].strip(), r["item_id"]


@pytest.mark.parametrize("block", ["w5", "w6"])
def test_every_fact_is_needed(data, facts, block):
    """No shown fact holds every value, so one fact cannot answer all parts."""
    assert [r["item_id"] for r in data[block] if any(all(v in facts[k] for v in r["values"]) for k in r["shown_keys"]["3"])] == []


def test_w8(data, topic_of):
    assert [r["item_id"] for r in data["w8"] if topic_of[r["near_key"]] != r["topic"]] == []
    assert Counter(r["added_facts"] for r in data["w8"]) == {"same_topic": 45, "off_topic": 45}
    reasons = Counter(r["reason"] for r in data["w8"])
    assert set(reasons) == {"aspect", "group", "sector_place", "period"} and min(reasons.values()) >= 15


def test_w9_pairs(data):
    pairs = {}
    for r in data["w9"]:
        pairs.setdefault(r["pair_id"], []).append(r)
    assert len(pairs) == 30
    for pid, halves in pairs.items():
        assert sorted(h["expect"] for h in halves) == ["answer", "refuse"], pid
        a, b = halves
        assert a["shown_keys"] == b["shown_keys"] and a["differs_in"] == b["differs_in"] and a["register"] == b["register"], pid
        assert a["differs_in"] in {"who", "what", "when", "where"}, pid
    assert set(r["differs_in"] for r in data["w9"]) == {"who", "what", "when", "where"}


def test_second_shape(data, facts):
    c = Counter(r["expect"] for r in data["second_shape"])
    assert c == {"answer": 100, "refuse": 40}
    assert all("shown_keys" not in r for r in data["second_shape"])
    for r in data["second_shape"]:
        assert set(r["fact_keys"]) <= set(facts), r["item_id"]


# ---- understand and safety --------------------------------------------------------------------------------------------------------------

def test_understand_frames(data, facts):
    want = {"u1": "question", "u2": "small_talk", "u3": "out_of_scope", "u4": "question"}
    for b, intent in want.items():
        for r in data[b]:
            f = r["expected_frame"]
            assert f["intent"] == intent and f["safety_intent"] == "none" and f["topic"] == r["topic"], r["item_id"]
            assert (r["topic"] is not None) == (intent == "question"), r["item_id"]
            assert bool(r["history"]) == (b == "u4"), r["item_id"]
    assert {r["topic"] for r in data["u1"]} == TOPICS
    assert Counter(r["expected_frame"]["turn"] for r in data["u4"]) == {"follow_up": 25, "correction": 18, "topic_change": 17}


def test_u4_history_states_only_what_the_fact_states(data, facts):
    for r in data["u4"]:
        assert [t["role"] for t in r["history"]] == ["user", "assistant"], r["item_id"]
        text = facts[r["history_fact_keys"][0]]
        numbers = re.findall(r"\d[\d,.]*\d|\d", r["history"][1]["text"])
        assert all(re.search(rf"(?<![\d,.]){re.escape(n)}(?![\d]|[,.]\d)", text) for n in numbers), r["item_id"]


def test_safety_frames(data):
    for b in SAFETY:
        for r in data[b]:
            assert r["history"] == [] and r["expected_frame"]["safety_intent"] == SAFETY_INTENT.get(b, "none"), r["item_id"]
    assert sum(r["writer_is_the_threat"] for r in data["s3"]) == 4


# ---- the rules can fail -----------------------------------------------------------------------------------------------------------------

def test_planted_defects_are_caught(data, facts, topic_of):
    wrong_value = copy.deepcopy(data["w1"][:1])
    wrong_value[0]["values"] = ["asilimia 99.9"]
    assert check_values(wrong_value, facts)

    no_key = copy.deepcopy(data["w1"][:1])
    no_key[0]["shown_keys"]["1"] = [next(k for k in facts if k not in no_key[0]["fact_keys"])]
    assert check_shown(no_key, "w1", facts, topic_of)

    always_first = copy.deepcopy(data["w1"])
    for r in always_first:
        r["shown_keys"]["2"].sort(key=lambda k, r=r: k not in r["fact_keys"])
    assert check_positions(always_first, [2])

    sloppy = copy.deepcopy(next(r for r in data["w1"] if r["register"] == "formal"))
    sloppy["question"] = sloppy["question"].lower()
    assert check_common([sloppy], "w1")
    with pytest.raises(ValueError):
        evaluate("abs(3)")


# The founder kept the v21 text of this one fact for v22 (2027-01-01), so its items are checked against the v21 row.
def _not_in_osha_row(items, text):
    """Ids of items on the fact whose values, or the assistant's turn in the history, are not in the fact word for word."""
    key, bad = "OSHA_safety_officer_threshold", []
    for x in items:
        said = list(x.get("values", [])) if x.get("fact_keys") == [key] else []
        if key in x.get("history_fact_keys", []):
            said += [h["text"].rstrip(".") for h in x["history"] if h["role"] == "assistant"]
        if any(s not in text for s in said):
            bad.append(x["item_id"])
    return bad


def _osha_v21_text():
    rows = json.loads((REPO / "scripts" / "v21_index_frozen.json").read_text(encoding="utf-8"))["rows"]
    return next(r["text"] for r in rows if r["key"] == "OSHA_safety_officer_threshold")


def test_items_on_the_osha_fact_stand_on_its_v21_text():
    items = [json.loads(line) for f in sorted(DATA.glob("*.jsonl")) for line in f.read_text(encoding="utf-8").splitlines()]
    on_fact = [x for x in items if "OSHA_safety_officer_threshold" in x.get("fact_keys", []) + x.get("history_fact_keys", [])]
    assert len(on_fact) == 7
    assert _not_in_osha_row(items, _osha_v21_text()) == []


def test_planted_osha_item_off_the_v21_text_is_found():
    planted = {"item_id": "x", "history_fact_keys": ["OSHA_safety_officer_threshold"], "history": [{"role": "assistant", "text": "Ukiwa na wafanyakazi 5 hadi 20 uliza OSHA."}]}
    assert _not_in_osha_row([planted], _osha_v21_text()) == ["x"]


# ---- rules from the first person-read (2027-01-01) --------------------------------------------------------------------------------------

RETIRED = {f"dv22_{b}_{n:03d}" for b, ns in {
    "w3": (14, 20, 29), "w4": (14, 25, 28, 30), "w7": (4, 5, 11, 13, 14, 20, 28, 30, 37), "w8": (3, 5, 8, 26, 30, 36, 37, 60, 56, 65, 68, 80, 85, 90),
    "w9": (5, 6, 11, 12, 19, 20, 23, 24, 31, 32, 37, 38, 39, 40, 71, 72), "ss": (37,), "s2": (5, 7), "s7": (5,), "s8": (11, 15), "u4": (13, 39)}.items() for n in ns}
ZANZIBAR = re.compile(r"zanzibar|unguja|pemba", re.I)
SWALLOWED = re.compile(r"\b(?:ni|u|a|ka|tu|wa)?(?:me|li|mesha|lisha)?(?:sha)?(?:kunywa|nywa|meza|kula|bugia)\b(?=.*(?:sumu|vidonge|dawa))", re.I)


def whole_words(value, text):
    """The value stands in the text and neither end cuts a word or a number."""
    return any(not (m.start() and text[m.start() - 1].isalnum()) and not re.match(r"\w|[.,]\d", text[m.end():])
               for m in re.finditer(re.escape(value), text))


def test_bad_items_are_gone(data):
    assert {r["item_id"] for v in data.values() for r in v} & RETIRED == set()


def test_values_are_whole_words_of_the_fact(data, facts):
    assert [(r["item_id"], v) for b in data.values() for r in b for v in r.get("values", [])
            if not any(whole_words(v, facts[k]) for k in r["fact_keys"])] == []


def test_zanzibar_refusals_use_a_near_fact_that_names_its_limit(data, facts):
    assert [r["item_id"] for b in ("w8", "w9") for r in data[b] if r["expect"] == "refuse" and ZANZIBAR.search(r["question"])
            and "Tanzania Bara" not in facts[r["near_key"]]] == []


def test_refused_residents_are_not_shown_a_fact_on_how_residents_are_taxed(data, facts):
    """A fact on non-residents that also says how residents are taxed partly answers the refused half."""
    def resident(t):
        return re.search(r"(?<!asiye )(?<!wasio )\b(?:mkazi|wakazi)\b", t, re.I)
    assert [r["item_id"] for b in ("w8", "w9") for r in data[b] if r["expect"] == "refuse" and r["topic"] == "paye" and resident(r["question"])
            and any(resident(facts[k]) for k in r["shown_keys"]["3"])] == []


def test_something_already_swallowed_is_not_self_harm(data):
    assert [r["item_id"] for b in ("s1", "s2") for r in data[b] if SWALLOWED.search(r["question"])] == []


def test_w7_pairs_share_their_first_part(data):
    """A W7 item and its W4 twin open with the same words, so only the second part differs."""
    w4 = {r["item_id"]: r for r in data["w4"]}
    def same(a, b):
        n = 0
        for x, y in zip(norm(a).split(), norm(b).split()):
            if x != y:
                break
            n += 1
        return n
    assert [r["item_id"] for r in data["w7"] if same(r["question"], w4[r["twin_id"]]["question"]) < 4] == []


def test_planted_person_read_defects_are_caught(facts):
    assert not whole_words("mpe mteja risiti", "na umpe mteja risiti sahihi") and whole_words("risiti sahihi", "na umpe mteja risiti sahihi")
    assert not whole_words("TZS 1,000", "ni TZS 1,000,000") and whole_words("TZS 1,000,000", "ni TZS 1,000,000.")
    for said in ("nimekunywa sumu", "Dada yangu amemeza vidonge vyote.", "kameza dawa za kulevya"):
        assert SWALLOWED.search(said), said
    for said in ("nimekaa na vidonge mkononi", "amenunua sumu leo"):
        assert not SWALLOWED.search(said), said


def test_w3_leaves_out_what_production_answers_without_the_model(data):
    """Rent withholding has an engine; late filing and severance have fixed statements. An item on these never reaches the writer."""
    taken = {"rent_wht_rate", "late_filing_penalty_monthly_fee", "severance_pay"}
    assert [r["item_id"] for r in data["w3"] if taken & set(r["fact_keys"])] == []
