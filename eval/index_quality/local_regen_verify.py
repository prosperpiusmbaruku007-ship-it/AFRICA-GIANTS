# -*- coding: utf-8 -*-
"""THE LOCAL RUN OF THE SAME VERIFICATION SUITE AS kaggle/regenerate_rag_e5.py (founder, 2026-12-17, Part B). No upload, by construction.

WHY THIS EXISTS. The 2026-12-16/17 pre-checks said 'rank check unchanged' and 'dry run SAFE TO RUN' for the 373-row package and the Kaggle CPU run on 0257915 refused it: four critical queries and the nat_23 rank gate failed.
Neither pre-check ran those checks. The v19 rank check (`v19_rank_check_2026_12_16.py`) measures its OWN query sets (each old row's lead question, leave-one-out aliases, each new row's probe); the dry run
(`dryrun_regen_2026_12_08/10.py`) re-implements payload gates, anchors and displacement over the committed guards. The regen's CRITICAL queries (top-3 of a named fact), its contrast / disambiguation checks, its RANK_GATE_CASES (nat_23
at rank 45 +5) and its self-retrieval count are executed only by the regen itself, so a package could pass both pre-checks and fail there. R38's shape: a harness that re-implements the real run's gates is not a dry run of that run.

HOW IT CANNOT DISAGREE. It does not re-implement anything: it EXECUTES the regen script's own source (the same text the Kaggle run executes), cut at the marker that opens 'SAVE + UPLOAD', so the save and the upload cannot run. The embedder is
the same (intfloat/multilingual-e5-base, CPU, from the local cache), the index is built by the same `build_fact_texts()` and `embed_passages()` from the working tree, and the verdict variables are the regen's own.

    python eval/index_quality/local_regen_verify.py [--out eval/results/local_regen_verify_2026_12_18.json]

Needs the e5 weights in the local cache (offline) and >= 10 GB free commit memory (it stops otherwise: os error 1455 on 2026-12-17). Exit 0 = the regen's own `overall_pass`; 1 = the regen would refuse; 2 = could not run."""
import ast
import ctypes
import hashlib
import io
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SCRIPT = os.path.join(REPO, "kaggle", "regenerate_rag_e5.py")
CUT = "# ── SAVE + UPLOAD TO HF DATASET REPO"
MIN_FREE_COMMIT_GB = 10.0


def free_commit_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MS()
    m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2 ** 30


class Tee:
    def __init__(self, *s):
        self.s = s

    def write(self, x):
        for f in self.s:
            f.write(x)
        return len(x)

    def flush(self):
        for f in self.s:
            f.flush()


FORBIDDEN_CALLS = {"create_commit", "upload_file", "upload_folder", "HfApi", "save", "savez", "dump", "write_text", "login"}


def assert_cannot_write(code):
    """R26: the 'cannot upload' claim is checked on the CODE (AST calls), not on the text (the regen's docstring names create_commit). Raises if the cut source can call anything that saves or uploads."""
    bad = sorted({(n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Call)} & FORBIDDEN_CALLS)
    assert not bad, "the regen's pre-SAVE text calls %s; this harness could write or upload" % bad


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = os.path.join(REPO, "eval", "results", "local_regen_verify_2026_12_18.json")
    if "--out" in argv:
        out = os.path.abspath(argv[argv.index("--out") + 1])
    free = free_commit_gb()
    if free < MIN_FREE_COMMIT_GB:
        print("STOP: %.1f GB free commit memory, under %.0f GB; not loading e5." % (free, MIN_FREE_COMMIT_GB))
        return 2
    src = io.open(SCRIPT, encoding="utf-8").read()
    assert src.count(CUT) == 1, "the regen script no longer has exactly one SAVE + UPLOAD marker; this harness must be re-derived from it"
    head = src[:src.index(CUT)]
    assert_cannot_write(head)
    os.chdir(REPO)
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ["HF_TOKEN"] = ""
    log = io.StringIO()
    real = sys.stdout
    sys.stdout = Tee(real, log)
    ns = {"__name__": "regen_local_verify", "__file__": SCRIPT}
    exit_code = None
    try:
        exec(compile(head, SCRIPT, "exec"), ns)                                            # noqa: S102  (the regen's own text, cut before it can write or upload)
    except SystemExit as e:
        exit_code = e.code if isinstance(e.code, int) else 1
    finally:
        sys.stdout = real
    keys = ["critical_pass", "contrast_pass", "disambig_pass", "rank_gate_pass", "_anchor_pass", "correction_sync_state", "overall_pass"]
    verdict = {k: ns.get(k) for k in keys}
    verdict["self_retrieval_failures"] = len(ns["failures"]) if "failures" in ns else None
    verdict["n_facts"] = len(ns["fact_texts_to_embed"]) if "fact_texts_to_embed" in ns else None
    emb = ns.get("embeddings_normalized")
    rec = {"verdict": verdict, "exit_code_of_the_regen_text": exit_code, "free_commit_gb_at_start": round(free, 1),
           "texts_sha256_json_indent2": hashlib.sha256(json.dumps(ns["fact_texts_to_embed"], ensure_ascii=False, indent=2).encode("utf-8")).hexdigest() if "fact_texts_to_embed" in ns else None,
           "embeddings_sha256_local_cpu": hashlib.sha256(emb.astype("float32").tobytes()).hexdigest() if emb is not None else None,
           "failing_lines": [l for l in log.getvalue().splitlines() if "[FAIL]" in l or l.lstrip().startswith("top")][:80],
           "log_tail": log.getvalue().splitlines()[-40:]}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("\nLOCAL VERIFY VERDICT:", json.dumps(verdict, ensure_ascii=False))
    return 0 if verdict.get("overall_pass") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
