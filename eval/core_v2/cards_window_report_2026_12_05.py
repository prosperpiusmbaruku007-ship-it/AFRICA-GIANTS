# -*- coding: utf-8 -*-
"""OFFLINE REPORT on eval/results/cards_window_2026_12_05.json (re-derives every verdict; stores nothing but the summary). Never reads the hold-out.
    python eval/core_v2/cards_window_report_2026_12_05.py -> eval/results/cards_window_report_2026_12_05.json"""
import collections
import io
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import cards as C  # noqa: E402

rows = {r["id"]: r for r in json.load(io.open(os.path.join(REPO, "eval", "results", "cards_window_2026_12_05.json"), encoding="utf-8"))["rows"]}
gold = {g["id"]: g for g in (json.loads(l) for l in io.open(os.path.join(REPO, "eval", "core_v2", "cards_ask_gold_2026_12_05.jsonl"), encoding="utf-8") if l.strip())}
cards = {c["id"]: c for c in C.load()["cards"]}
probes = [r for r in rows.values() if r["id"] in gold]
named = [r for r in rows.values() if r["id"] not in gold]

# 1. ask_type accuracy
ok = [(r, gold[r["id"]]) for r in probes if (r.get("frame") or {}).get("ask_type") == gold[r["id"]]["ask_type"]]
firm = [(r, g) for r, g in ((r, gold[r["id"]]) for r in probes) if not g["amb"]]
firm_ok = [1 for r, g in firm if (r.get("frame") or {}).get("ask_type") == g["ask_type"]]
conf = collections.Counter(((gold[r["id"]]["ask_type"]), (r.get("frame") or {}).get("ask_type")) for r in probes)
print(f"ASK_TYPE accuracy: {len(ok)}/{len(probes)} all, {len(firm_ok)}/{len(firm)} on the {len(firm)} non-ambiguous labels")
by_gold = collections.defaultdict(lambda: [0, 0])
for r in probes:
    g = gold[r["id"]]["ask_type"]; by_gold[g][1] += 1; by_gold[g][0] += (r.get("frame") or {}).get("ask_type") == g
print("  per gold value:", {k: f"{a}/{b}" for k, (a, b) in sorted(by_gold.items())})
print("  confusions (gold -> predicted):", {f"{g}->{p}": n for (g, p), n in conf.items() if g != p})

# 2. card path
served = [r for r in rows.values() if str(r.get("path") or "").startswith("fact:v2:card:")]
inc = [r for r in probes if r["kind"] == "in_card"]
wrong, right, other_served = [], [], []
for r in served:
    if r["id"] in gold:
        if r["kind"] == "in_card":
            (right if r["card"] in r["ok"] else wrong).append(r)
        else:
            other_served.append(r)
print(f"\nCARDS SERVED: {len(served)} total ({len([r for r in served if r['id'] in gold])} of the 100 probes, {len([r for r in served if r['id'] not in gold])} named)")
print(f"  in-card probes served with their target card: {len(right)}/{len(inc)}; served with ANOTHER card (to read): {len(wrong)}; near-miss/off-topic served (to read): {len(other_served)}")
why = collections.Counter(((r.get("card_diag") or {}).get("why") or ("served" if r in served else "not_reached")) for r in inc)
print("  in-card probes, why not served:", dict(why))
print("\nTO READ (served, not the probe's target card):")
for r in wrong + other_served:
    print(f"  [{r['id']} {r['kind']} ok={r['ok']}] served={r['card']} frame={r['frame']}\n     Q: {r['q']}\n     R: {(r['reply'] or '')[:230]}")

# 3. topic labels the frame gave in-card probes vs the target card's approved topics
mis = [(r["id"], (r["frame"] or {}).get("topic"), r["ok"][0]) for r in inc if (r.get("frame") or {}).get("topic") not in cards.get(r["ok"][0], {}).get("topics", [])]
print(f"\nTOPIC: {len(inc) - len(mis)}/{len(inc)} in-card probes got a frame topic inside the target card's approved topics; misses:", mis)

# 4. named
print("\nNAMED PROBES:")
for r in sorted(named, key=lambda r: r["id"]):
    d = r.get("card_diag") or {}
    print(f"  {r['id']}: expect_card={r.get('expect_card')} path={r['path']} card={r.get('card')} frame={r['frame']} gates={d.get('gates')} why={d.get('why')} top={d.get('top')} second={d.get('second')}")
    print(f"     R: {(r['reply'] or '')[:200]}")

json.dump({"ask_type_all": [len(ok), len(probes)], "ask_type_firm": [len(firm_ok), len(firm)], "served_total": len(served), "served_target_in_card": [len(right), len(inc)], "served_other_card": [r["id"] for r in wrong],
           "served_near_miss_or_off_topic": [r["id"] for r in other_served], "not_served_reasons": dict(why), "topic_misses": mis},
          io.open(os.path.join(REPO, "eval", "results", "cards_window_report_2026_12_05.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
