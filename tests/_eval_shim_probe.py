# -*- coding: utf-8 -*-
"""Run the REAL cp4_run `oos` harness through the fake modal with a fake core, in a clean interpreter. The harness's artifact write is captured (never written into eval/results). Prints PROBE_RESULT {json}. Used by tests/test_qwen17_eval.py."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (REPO, os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "core_v2"), os.path.join(REPO, "eval", "controls"), os.path.join(REPO, "eval", "conversation")):
    sys.path.insert(0, p)
import eval_local as EL  # noqa: E402

core = EL.LocalCore(lambda m, s, n: {"text": "{}"}, generate_batch=lambda jobs: [{"text": "{}"} for _ in jobs])
EL.install(core)
import atomic_artifact  # noqa: E402
import cp4_run  # noqa: E402
captured = {}
atomic_artifact.write_json = lambda path, obj, **k: captured.update(path=path, rows=len(obj.get("rows", [])))
import modal  # noqa: E402
status = "ok"
try:
    cp4_run.run_oos(modal.Cls.from_name("chike-core", "CoreQwen")(), [], "local-shim-probe")
except SystemExit as e:
    status = "exit %s" % (e.code,)
print("PROBE_RESULT " + json.dumps({"core_calls": core.calls, "harness_exit": status, "artifact": os.path.basename(captured.get("path", "")), "rows": captured.get("rows")}))
