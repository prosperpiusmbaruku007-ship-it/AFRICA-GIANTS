# -*- coding: utf-8 -*-
"""Live determinism check of the chike-core Qwen (founder, 2026-12-04): the SAME input N times through the SAME entry the pipeline uses (ModalCore -> CoreQwen.generate), for the UNDERSTAND call
(frame.build_messages + frame.SCHEMA) and the COVERS call (selection.build_messages + SELECT_SCHEMA). Authored messages only. The artifact is written after EVERY call (resumable).
    python eval/controls/qwen_determinism_live_2026_12_04.py [N]"""
import json, os, sys, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from chike.core_v2 import frame as F, selection as SEL
from chike.core_v2.client import ModalCore

N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
OUT = os.path.join(REPO, "eval", "results", "qwen_determinism_live_2026_12_04.json")
FACTS = [("Wafanyakazi 10 au zaidi: SDL ni asilimia 3.5 ya jumla ya mishahara (Sheria ya Kodi ya Mapato).", 0.93),
         ("Cheti cha usajili wa TIN hutolewa na TRA baada ya kusajili mlipakodi.", 0.88),
         ("Ada ya kila mwaka ya BRELA ni TZS 22,000.", 0.84), ("NSSF: asilimia 10 mwajiri na asilimia 10 mfanyakazi.", 0.82)]
UNDERSTAND = ["nna wafanyakazi 9 sdl", "nikiajiri mmoja zaidi je", "cheti cha tin kimepotea nfanyeje", "Natakiwa kulipa SDL? nina wafanyakazi 12"]
COVERS = ["nna wafanyakazi 9 sdl", "cheti cha tin kimepotea nfanyeje", "ada ya brela ni ngapi kila mwaka?"]

core = ModalCore()
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}

def save():
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def many(key, fn):
    rows = res.setdefault(key, [])
    while len(rows) < N:
        try:
            rows.append(fn())
        except Exception as e:  # noqa: BLE001
            rows.append("ERROR:" + type(e).__name__)
        save()
    return rows

for q in UNDERSTAND:
    msgs = F.build_messages([], q)
    many("understand|" + q, lambda: core.understand(msgs, F.SCHEMA))
for q in COVERS:
    cands, best = SEL.candidates(FACTS, 0.8)
    msgs = SEL.build_messages(q, cands)
    many("covers|" + q, lambda: core.phrase_json(msgs, SEL.SELECT_SCHEMA, 40))
bad = 0
for k, rows in res.items():
    d = len(set(rows))
    bad += d > 1
    print(f"{'DIFFERS' if d > 1 else 'same   '} {d} distinct / {len(rows)}  {k}")
print("inputs with more than one distinct output:", bad)
sys.exit(1 if bad else 0)
