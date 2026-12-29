# -*- coding: utf-8 -*-
"""Runs the REAL cp4_run suite and gate harnesses, as the stage-2 worker calls them, over TODAY'S code with a fake core that gives a valid frame. Clean interpreter; stored results are neither read nor written. Prints PROBE_RESULT {json}. Used by tests/test_v21_smoke_findings.py.
    python tests/_suite_shim_probe.py suite --suite v2 | suite | gate"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPICS = ("nssf", "sdl", "paye", "wcf", "vat", "efd", "brela")


def frame(prompt):
    """topic by the first levy named in the asker's message; everything else at its plainest legal value."""
    from chike.core_v2 import frame as F
    low = prompt.lower()

    def plain(s):
        if "enum" in s:
            return next((v for v in ("none", "other", "rate") if v in s["enum"]), s["enum"][0])
        t = s.get("type")
        t = ("null" if "null" in t else t[0]) if isinstance(t, list) else t
        if t == "object":
            return {k: plain(v) for k, v in s["properties"].items()}
        return {"null": None, "array": [], "boolean": False, "number": 0.9, "integer": 0, "string": ""}[t]
    out = plain(F.SCHEMA_V2)
    out["topic"] = next((t for t in TOPICS if t in low and t in F.SCHEMA_V2["properties"]["topic"]["enum"]), out["topic"])
    return json.dumps(out)


def main():
    for p in (REPO, os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "core_v2"), os.path.join(REPO, "eval", "controls"), os.path.join(REPO, "eval", "conversation")):
        sys.path.insert(0, p)
    import eval_local as EL
    core = EL.LocalCore(lambda m, s, n: {"text": frame(m[-1]["content"])}, generate_batch=lambda jobs: [{"text": frame(j["messages"][-1]["content"])} for j in jobs])
    EL.install(core)
    import atomic_artifact
    import cp4_run
    seen, real = {}, os.path.exists
    os.path.exists = lambda p: "core_cp4_" not in str(p) and real(p)                    # never resume from a stored result
    atomic_artifact.write_json = lambda path, obj, **k: seen.update(path=path, obj=obj)
    import modal
    inst, mode = modal.Cls.from_name("chike-core", "CoreQwen")(), sys.argv[1]
    {"suite": cp4_run.run_suite, "gate": cp4_run.run_gate}[mode](inst, sys.argv[2:], "local-shim-probe")
    o = seen["obj"]
    kinds = [t["got"] for r in o["v2_results"] for t in r["turns"]] if mode == "suite" else [r["v2_type"] for r in o["rows"]]
    print("PROBE_RESULT " + json.dumps({"items": len(o["v2_results"] if mode == "suite" else o["rows"]), "core_errors": kinds.count("CORE_ERROR"), "kinds": sorted(set(kinds)), "artifact": os.path.basename(seen["path"])}))


if __name__ == "__main__":
    main()
