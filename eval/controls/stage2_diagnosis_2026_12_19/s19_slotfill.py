# -*- coding: utf-8 -*-
"""SLOT-FILL MEASUREMENT (founder, 2026-12-20; pre-registered here BEFORE any number existed; committed before its first run). Question: across all non-sealed suites, how often does an EXISTING parser read an amount or a headcount from the user's own text while the frame slot the engine uses is
EMPTY or DIFFERENT, and what did the engine then use (its own value, a clarify ask, or an example figure)? It decides whether a deterministic slot fill is worth building; NOTHING is wired by it.

DEFINITIONS (fixed now).
  READ (existing parsers only): AMOUNT = the money values >= 10,000 read by chike.swahili_numbers.parse_amounts or by chike.core_v2.validate._ints_in (digits, 450k, 1.5m) from the user's turn(s); HEADCOUNT = chike.swahili_numbers.parse_count(text) when not None. The new reader (chike/core_v2/amounts.py) is NOT used.
  SLOT: amount <-> the frame money slots (salary_one_employee, payroll_total, amount); headcount <-> employee_count. Slot state per unit: FILLED_SAME (a slot value equals a read value), EMPTY (the relevant slot(s) are null / absent), DIFFERENT (a slot value that is not any read value).
  SUITES AND WHAT THEY STORE:
    valid_split (understand rows): the model's predicted frame AND the gold frame. A unit is GOLD-CONFIRMED when the gold slot equals a value the parser read (so the parser's reading is independently right); the headline rates are over gold-confirmed units. No engine ran (no outcome).
    holdout_v1 / holdout_v2 turns: the predicted frame (turn `frame`) and the engine outcome (path, reply). No gold slots: units are those where the parser reads a value; reported WITHOUT gold confirmation.
    conversation_v1 / v2 (the 9 extra v2 conversations only, the files overlap on 321) and gate400: NO frame slots are stored, so slot state is UNKNOWN there; reported: units where a parser reads a value, with the engine outcome only.
  ENGINE OUTCOME (from the stored path / reply / got, the same helpers as the pattern check): ASKED (is_ask path), STATED_VALUE_USED (an engine path that is not an ask and whose reply carries a read value in digits), EXAMPLE_FIGURE (echo_hit: the reply's worked-example base the user never wrote), ENGINE_OTHER (an engine path, none of those), NOT_ENGINE (fact / other path).
REPORTED: per suite and per pattern (amount, headcount): units, gold-confirmed (valid), slot state counts, outcome counts, and the ids of the EMPTY / DIFFERENT units. Counts and ids only; no text.
BARS (a measurement, not a pass/fail): none is invented here. The reading rule stays: a small count is small, and a rate over a handful of units is reported with its denominator. The founder decides on wiring AFTER this exists."""
import collections, json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, REPO); sys.path.insert(0, D); sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z")
OUT = os.path.join(D, "s19_slotfill_out.json")
MONEY_SLOTS = ("salary_one_employee", "payroll_total", "amount")
MIN_AMOUNT = 10000


def read_amounts(text):
    from chike import swahili_numbers as swn
    from chike.core_v2 import validate as V
    vals = set()
    try:
        vals |= {int(x) for x in swn.parse_amounts(text) if x == int(x) and x >= MIN_AMOUNT}
    except Exception:
        pass
    vals |= {v for v in V._ints_in(text) if v >= MIN_AMOUNT}
    return vals


def read_headcount(text):
    from chike import swahili_numbers as swn
    try:
        return swn.parse_count(text)
    except Exception:
        return None


def slot_state(frame, reads, kind):
    """-> 'FILLED_SAME' | 'EMPTY' | 'DIFFERENT'. PURE. kind: 'amount' | 'headcount'."""
    s = (frame or {}).get("slots") or {}
    vals = [s.get(k) for k in (MONEY_SLOTS if kind == "amount" else ("employee_count",))]
    vals = [int(v) for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not vals:
        return "EMPTY"
    return "FILLED_SAME" if any(v in reads for v in vals) else "DIFFERENT"


def reply_has(reply, values):
    r = reply or ""
    flat = re.sub(r"[,. ](?=\d{3}\b)", "", r)
    return any(str(v) in flat for v in values)


def outcome(path, reply, got, texts, E, values):
    import s19_patterns as P
    if P.is_ask(path, got):
        return "ASKED"
    p = str(path or "")
    if p.startswith("engine"):
        if P.echo_hit(reply or "", texts, E, p):
            return "EXAMPLE_FIGURE"
        return "STATED_VALUE_USED" if reply_has(reply, values) else "ENGINE_OTHER"
    return "NOT_ENGINE"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import s19_patterns as P
    import eval_scoring as es
    E = P.example_constants()
    res = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.Counter()))
    ids = collections.defaultdict(lambda: collections.defaultdict(list))

    def note(suite, kind, rid, state=None, out=None, gold_ok=None):
        c = res[suite][kind]
        c["units"] += 1
        if gold_ok is not None:
            c["gold_confirmed"] += bool(gold_ok)
        if state and (gold_ok is None or gold_ok):          # on the valid split the headline slot counts are over GOLD-CONFIRMED units only
            c["slot_" + state] += 1
            if state in ("EMPTY", "DIFFERENT"):
                ids[suite][kind + "_" + state].append(rid)
        if out:
            c["outcome_" + out] += 1
            if state:
                c["joint_" + state + "__" + out] += 1           # ADDED after the first run (2026-12-20): what the engine did in each slot state; the definitions and units are unchanged
    # valid split: predicted vs gold frame
    Pred = P.jl(RUN + "/eval_out_gpu0/valid_predictions_vllm_awq.json")["predictions"] if hasattr(P, "jl") else None
    V = {}
    for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        V[r["id"]] = r
    for i, txt in Pred.items():
        r = V.get(i)
        if not r or r["kind"] != "understand":
            continue
        u = r["messages"][-2]["content"] if r["messages"][-1]["role"] == "assistant" else r["messages"][-1]["content"]
        gold, pred = es._parse(r["messages"][-1]["content"]) or {}, es._parse(txt) or {}
        am, hc = read_amounts(u), read_headcount(u)
        if am:
            gs = slot_state(gold, am, "amount")
            note("valid_split", "amount", i, state=slot_state(pred, am, "amount"), gold_ok=(gs == "FILLED_SAME"))
        if hc is not None:
            gs = slot_state(gold, {hc}, "headcount")
            note("valid_split", "headcount", i, state=slot_state(pred, {hc}, "headcount"), gold_ok=(gs == "FILLED_SAME"))
    # hold-outs: frame + engine outcome
    for nm in ("v1", "v2"):
        d = P.jl(RUN + "/eval_out_gpu0/harness_artifacts/holdout_%s_v2_qwen17_v19_vllm_awq.json" % nm)
        for r in d["results"]:
            texts = []
            for k, t in enumerate(r["turns"]):
                texts.append(t["u"])
                am, hc = read_amounts(t["u"]), read_headcount(t["u"])
                rid = "%s/%d" % (r["id"], k)
                if am:
                    note("holdout_" + nm, "amount", rid, state=slot_state(t.get("frame"), am, "amount"), out=outcome(t.get("path"), t.get("reply"), t.get("got"), texts, E, am))
                if hc is not None:
                    note("holdout_" + nm, "headcount", rid, state=slot_state(t.get("frame"), {hc}, "headcount"), out=outcome(t.get("path"), t.get("reply"), t.get("got"), texts, E, {hc}))
    # conversations (extra v2 convs only) and gate400: no frame slots stored -> outcome only
    v1_ids = set()
    for nm, f in (("conversation_v1", "core_cp4_suite_qwen17_v19_vllm_awq.json"), ("conversation_v2_extra", "core_cp4_suite_v2suite_qwen17_v19_vllm_awq.json")):
        d = P.jl(RUN + "/eval_out_gpu1/harness_artifacts/" + f)
        for r in d["v2_results"]:
            if nm == "conversation_v1":
                v1_ids.add(r["id"])
            elif r["id"] in v1_ids:
                continue
            texts = []
            for k, t in enumerate(r["turns"]):
                texts.append(t["u"])
                am, hc = read_amounts(t["u"]), read_headcount(t["u"])
                if am:
                    note(nm, "amount", "%s/%d" % (r["id"], k), out=outcome(t.get("path"), t.get("reply"), t.get("got"), texts, E, am))
                if hc is not None:
                    note(nm, "headcount", "%s/%d" % (r["id"], k), out=outcome(t.get("path"), t.get("reply"), t.get("got"), texts, E, {hc}))
    live = {r["id"]: r for r in P.jl(P.LIVE_GATE)["rows"]}
    for i, r in P.jl(RUN + "/eval_out_gpu1/gate400_vllm_awq.json")["rows"].items():
        q = live[i]["question_sw"]
        am, hc = read_amounts(q), read_headcount(q)
        if am:
            note("gate400", "amount", i, out=outcome(r.get("path"), r.get("reply"), None, [q], E, am))
        if hc is not None:
            note("gate400", "headcount", i, out=outcome(r.get("path"), r.get("reply"), None, [q], E, {hc}))
    out = {"_what": "slot-fill measurement, counts and ids only (definitions: module docstring)", "counts": {s: {k: dict(c) for k, c in d.items()} for s, d in res.items()}, "ids": {s: dict(d) for s, d in ids.items()}}
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
    return out


if __name__ == "__main__":
    o = main()
    for s, d in o["counts"].items():
        for k, c in d.items():
            print("%-22s %-9s %s" % (s, k, dict(c)))
