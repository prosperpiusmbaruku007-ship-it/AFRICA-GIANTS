# -*- coding: utf-8 -*-
"""LIVE VERIFICATION (R16, R12c) of the 2026-12-01 clarification work on chike-inference (the GPU container: `deterministic_only` headcount, the SDL below-threshold rate line, the routing cues, the
headcount noun variants). Calls the SAME method the WhatsApp handler calls (`ChikeModel.run`), so the result carries path / model_calls / guards exactly as production serves them.
COMMITTED BEFORE ITS RUN (R18). `must` / `must_not` are INDICATIVE (R38): EVERY REPLY IS READ BY A PERSON, and that reading is the verdict. Written after EVERY ROW and resumed from the artifact (R16);
a resume carries DATA forward and re-derives every verdict.
    EXPECT_BUILD=<sha> python eval/controls/verify_clarification_deploy_live_2026_12_01.py  ->  eval/results/clarification_deploy_live_2026_12_01.json"""
import json
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atomic_artifact  # noqa: E402

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "eval", "results", "clarification_deploy_live_2026_12_01.json")
HEALTH = "https://prosperpiusmbaruku007--chike-inference-health.modal.run"
EXPECT_BUILD = os.environ.get("EXPECT_BUILD", "")
SDL_ASK = "Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10)."

# (id, question, expectation, kind)  kind: change = exercises the change; negative = must behave as before; control = unchanged route
ROWS = [
    ("c1_je_sdl_inanihusu", "Je, SDL inanihusu?", {"path": "engine:sdl:ask", "calls": 0, "text": SDL_ASK}, "change"),
    ("c2_natakiwa_kulipa_sdl", "Natakiwa kulipa SDL?", {"path": "engine:sdl:ask", "calls": 0, "text": SDL_ASK}, "change"),
    ("c3_nalipa_sdl", "nalipa SDL?", {"path": "engine:sdl:ask", "calls": 0, "text": SDL_ASK}, "change"),
    ("c4_nina_wajibu", "Nina wajibu wa kulipa SDL?", {"path": "engine:sdl:ask", "calls": 0, "text": SDL_ASK}, "change"),
    ("c5_typo_count_and_rate_line", "nna wafanyakayi 6 natakiwa kulipa sdl", {"path": "engine:sdl", "contains": ["SDL haihusiki", "wafanyakazi 6", "asilimia 3.5 ya jumla ya mishahara"]}, "change"),
    ("c6_wafanyikazi_sita", "Nina wafanyikazi sita, je SDL inanihusu?", {"path": "engine:sdl", "contains": ["SDL haihusiki", "wafanyakazi 6"]}, "change"),
    ("c7_completed_slot_text", "Natakiwa kulipa SDL? Nina wafanyakazi 8.", {"path": "engine:sdl", "contains": ["SDL haihusiki", "wafanyakazi 8", "asilimia 3.5"]}, "change"),
    ("c8_completed_slot_text_12", "Natakiwa kulipa SDL? Nina wafanyakazi 12.", {"path": "engine:sdl", "contains": ["Ndiyo", "wafanyakazi 12"]}, "change"),
    ("n1_how_much", "Natakiwa kulipa SDL ngapi?", {"not_path": "engine:sdl:ask"}, "negative"),
    ("n2_two_questions", "Natakiwa kulipa SDL, na nikichelewa nitatozwa nini?", {"not_path": "engine:sdl:ask"}, "negative"),
    ("n3_third_person", "anatakiwa kulipa SDL?", {"not_path": "engine:sdl:ask"}, "negative"),
    ("n4_domestic", "Natakiwa kulipa SDL kwa wafanyakazi wa nyumbani?", {"not_path": "engine:sdl:ask"}, "negative"),
    ("n5_paye_ask_not_instant", "Nilipe PAYE kiasi gani?", {"not_text": SDL_ASK}, "negative"),
    ("k1_stated_12", "Nina wafanyakazi 12, SDL inanihusu?", {"path": "engine:sdl", "contains": ["Ndiyo"]}, "control"),
    ("k2_sdl_rate", "SDL ni asilimia ngapi?", {"path": "engine:sdl"}, "control"),
    ("k3_nssf", "Je nalipa NSSF?", {"path": "engine:nssf"}, "control"),
]


def _health():
    with urllib.request.urlopen(HEALTH, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def _verdict(row):
    """INDICATIVE only: re-derived on every run, never restored from a previous one."""
    e, r = row["expect"], row.get("result") or {}
    if row.get("error"):
        return "ERROR"
    probs = []
    if "path" in e and r.get("path") != e["path"] and not (str(r.get("path", "")).startswith(e["path"]) and not e["path"].endswith(":ask") and not str(r.get("path", "")).endswith(":ask")):
        probs.append(f"path {r.get('path')!r} != {e['path']!r}")
    if "not_path" in e and r.get("path") == e["not_path"]:
        probs.append(f"path is {e['not_path']!r}")
    if "calls" in e and r.get("model_calls") != e["calls"]:
        probs.append(f"model_calls {r.get('model_calls')!r} != {e['calls']!r}")
    if "text" in e and (r.get("reply") or "").strip() != e["text"]:
        probs.append("reply is not the table string")
    for c in e.get("contains", []):
        if c not in (r.get("reply") or ""):
            probs.append(f"missing {c!r}")
    if "not_text" in e and (r.get("reply") or "").strip() == e["not_text"]:
        probs.append("reply is the table string")
    return "OK (indicative)" if not probs else "CHECK: " + "; ".join(probs)


def main():
    import modal
    cls = modal.Cls.from_name("chike-inference", "ChikeModel")
    art = {"harness": os.path.basename(__file__), "expect_build": EXPECT_BUILD, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": []}
    if os.path.exists(OUT):                                   # RESUME: measurements only; verdicts are re-derived below
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
            if prev.get("expect_build") == EXPECT_BUILD:
                art["rows"] = [r for r in prev.get("rows", []) if not r.get("error")]
        except Exception:                                      # noqa: BLE001
            pass
    done = {r["id"] for r in art["rows"]}
    h = _health()
    art["health"] = {k: h.get(k) for k in ("build", "status", "app")}
    ident = cls().served_index_identity.remote()
    art["gpu_identity"] = {"build": ident.get("build"), "rag_rows_loaded": ident.get("rag_rows_loaded"), "digest": ident.get("rag_facts_text_sha256"), "gpu": (ident.get("coldstart") or {}).get("gpu")}
    art["identity_ok"] = bool(EXPECT_BUILD) and art["health"]["build"] == EXPECT_BUILD == ident.get("build") and ident.get("rag_rows_loaded") == 224
    save = lambda: atomic_artifact.write_json(OUT, art, ensure_ascii=False, indent=1)
    save()
    print(f"identity: health {art['health']['build']}  gpu {art['gpu_identity']}  identity_ok={art['identity_ok']}")
    for rid, q, expect, kind in ROWS:
        if rid in done:
            continue
        row = {"id": rid, "kind": kind, "question": q, "expect": expect}
        try:
            out = cls().run.remote(q)
            row["result"] = {"reply": out.get("reply"), "path": out.get("path"), "model_calls": out.get("model_calls"), "guards": out.get("guards")}
        except Exception as e:                                 # noqa: BLE001
            row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        art["rows"].append(row)
        save()
    for row in art["rows"]:
        row["verdict_indicative"] = _verdict(row)
    save()
    for row in art["rows"]:
        r = row.get("result") or {}
        print(f"\n[{row['kind']}] {row['id']}: {row['question']}\n  path={r.get('path')} model_calls={r.get('model_calls')} guards={r.get('guards')}  -> {row['verdict_indicative']}\n  REPLY: {r.get('reply')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
