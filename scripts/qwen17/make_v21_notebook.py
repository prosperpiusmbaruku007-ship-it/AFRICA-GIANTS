# -*- coding: utf-8 -*-
"""Writes the v21 STAGE-2 notebook (real and SMOKE) from the v20 one that was tested and run (founder, 2026-12-29, item 3; G6). Built, NOT RUN. Every change is a swap that must match its source text exactly the stated number of times.
    python scripts/qwen17/make_v21_notebook.py --smoke --pin COMMIT     # qwen17_kaggle/eval_vllm_awq_v21_SMOKE_qwen17.ipynb: v20 adapter, open fixtures, uploads nothing
    python scripts/qwen17/make_v21_notebook.py --pin COMMIT             # the real one; REFUSES and lists what is missing until every slot of v21_stage2_pin.json is filled and the live re-judge is stored
    python scripts/qwen17/make_v21_notebook.py --check                  # the committed notebooks are what this file writes
COMMIT is the pushed commit that already holds the filled pin file: the notebook runs exactly that commit.
WHAT DIFFERS FROM THE v20 NOTEBOOK: the clone is a pinned commit; the frozen v21 index (389 rows) is written into that throwaway clone; the valid split is the v20 file in git, by its hash, so no dataset is attached; judge400 uses the settled keys and the
signed v21 judge sentence; the baseline is the re-judged live score; the decision file stores its inputs (`stage2_v21_report.settle`); the targeted rows are printed beside the headline, as report only."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_v20_notebook as N  # noqa: E402
import make_v21_stage2_sources as MS  # noqa: E402

OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v21_qwen17.ipynb")
SMOKE_OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v21_SMOKE_qwen17.ipynb")
PIN_FILE = os.path.join(HERE, "v21_stage2_pin.json")
LABEL, SMOKE_LABEL = "qwen17_v21", "SMOKE_qwen17_v21"
ADAPTER_REPO, ADAPTER_SUBDIR = "prospAprospA007/africa-giants-adapter-v21", "adapter_v21"
VALID_SHA256 = "178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf"
INDEX = {"rows": 389, "rows_digest": "d9287e2bce7397810dccc0125d6422f75b177d436cc59f8817cdd6a4bddcada0", "vectors_sha256": "cc2887c02998e511d4de3319f926fc6c9f9950d7ba1ac55ca3565b295fb0abf2"}
Q = "scripts/qwen17/"
NEW_PINNED = [Q + f for f in list(MS.FILES) + ["make_v21_stage2_sources.py", "make_v21_notebook.py", "v21_stage2_pin.json", "eval_scoring_v21.py", "score_dev_v21.py", "judge_v21.py", "gate_keys_v21.py", "live_rejudge_v21.py", "v21_install_index.py", "v21_targeted_rows.py", "v21_g0.py",
                                               "decision_rules_v20.py", "tier2_w5.py", "v21_tier2_env.py"]] + [
    "scripts/v21_index_final.py", "scripts/v21_index_frozen.json", "scripts/locked_facts.json", "eval/controls/v21_phase0/partial_valid_overlay.json", "eval/controls/v21_gate_keys/verdicts.json", "eval/controls/v21_phase1/replay_inputs_v21.json"]
HEX = {"adapter_revision": 40, "adapter_weights_sha256": 64, "dataset_sha256": 64, "train_jsonl_sha256": 64, "sealed_answers_sha256": 64, "sealed_safety_sha256": 64, "tier2_artifact_sha256": 64, "tier2_hf_commit": 40, "sealed_hf_commit": 40}


def missing(pin, repo=REPO):
    """what the real notebook still waits for, in plain words; [] when it may be written."""
    import live_rejudge_v21 as LR
    out = ["%s in v21_stage2_pin.json (%d hex characters)" % (k, n) for k, n in HEX.items() if not re.fullmatch("[0-9a-f]{%d}" % n, str(pin.get(k) or ""))]
    if not isinstance(pin.get("tier2_tau"), float) or not 0 < pin["tier2_tau"] < 1:
        out.append("tier2_tau, printed by the classifier run")
    if pin.get("dev_verdict") != "PASS":
        out.append("dev_verdict PASS (the DEV check comes before stage 2)")
    p = os.path.join(repo, LR.OUT)
    if not os.path.exists(p):
        out.append("the live re-judge, eval/results/live_rejudge_v21.json")
    else:
        with io.open(p, encoding="utf-8") as f:
            out += ["the live re-judge: " + b for b in LR.check(json.load(f), repo)]
    return out


def swap(src, old, new, n=1):
    if src.count(old) != n:
        raise ValueError("%r is there %d times, expected %d: the v20 cell changed" % (old[:70], src.count(old), n))
    return src.replace(old, new)


def cut(src, start, end, new):
    """replace from `start` up to (not including) `end` (None: to the end of the cell)."""
    assert src.count(start) == 1, start[:70]
    a = src.index(start)
    b = len(src) if end is None else src.index(end, a)
    return src[:a] + new + src[b:]


CLONE = '''if not os.path.isdir(REPO_DIR):
    subprocess.run(["git", "clone", "-q", "--no-checkout", GIT_URL, REPO_DIR], check=True)
    subprocess.run(["git", "-C", REPO_DIR, "checkout", "-q", "--detach", CODE_PIN], check=True)
assert subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() == CODE_PIN, "the clone is not the pinned commit. REFUSED."
'''
INDEX_BLOCK = '''# ---- CELL 2, last block (v21 stage 2): THE FROZEN v21 INDEX, written into this throwaway clone before any model is loaded, then read back from disk and compared with its pins.
sys.path.insert(0, REPO_DIR + "/scripts/qwen17"); sys.path.insert(0, REPO_DIR)
import v21_install_index
_ix = v21_install_index.install(REPO_DIR)
assert _ix == INDEX_PIN, "the index in the clone is not the frozen v21 index: %s. REFUSED." % _ix
print("RELAY | v21 index pinned: %d rows, rows digest %s, vectors %s" % (_ix["rows"], _ix["rows_digest"][:12], _ix["vectors_sha256"][:12]))
'''
VALID_BLOCK = '''# ---- CELL 3 (v21 stage 2): THE VALID SPLIT is v20's, unchanged (pre-registration), read from the pinned clone by its hash. No dataset is attached.
VALID = REPO_DIR + "/datasets/qwen17_v20/valid.jsonl"
assert hashlib.sha256(open(VALID, "rb").read()).hexdigest() == "%s", "the valid split is not the frozen v20 file. REFUSED."
rec = {"dataset_sha256": DATASET_SHA256}
if not SMOKE:
    mh = json.load(open(os.path.join(ADAPTER_DIR, "training_manifest.json")))["dataset_sha256"]
    assert mh == DATASET_SHA256, "the adapter was trained on dataset %%s, not the pinned v21 dataset %%s. REFUSED." %% (mh[:12], DATASET_SHA256[:12])
    print("RELAY | the adapter's training manifest names the pinned v21 dataset:", mh[:12])
''' % VALID_SHA256
JUDGE_NEW = '''import gate_keys_v21 as GK, judge_v21
    jr = EJ.run_judge(GK.judged_rows(json.load(open(ans_path, encoding="utf-8"))["rows"], REPO_DIR), key, judge=judge_v21.load()); del key      # the settled answer keys and the signed v21 judge sentence: the same function graded the live baseline'''
TARGETED = '''if JUDGE["status"] == "ok":      # REPORT ONLY (founder, 2026-12-28): no bar reads this
    import v21_targeted_rows as TG, live_rejudge_v21 as LR
    _tf = {"correct": True, "wrong": False, "C": True, "W": False}
    for _who, _v in (("v21", {i: _tf.get(v["verdict"]) for i, v in jr["per_id"].items()}), ("THE LIVE SYSTEM, re-judged", {i: _tf.get(v) for i, v in json.load(open(REPO_DIR + "/" + LR.OUT.replace(os.sep, "/"), encoding="utf-8"))["per_id"].items()})):
        _b = TG.block(_v); _extras["targeted gate rows, %s" % _who] = _b
        print("RELAY |", _who); print(TG.format_block(_b))
'''

TOKEN_LINE = 'print("Hugging Face token found in the Kaggle secret named:", FOUND)\n'


def cells(pin_commit, smoke, pin, at=None):
    """the seven cell sources. `at`: the commit the file pins are read from (None: the working tree, for tests)."""
    with tempfile.TemporaryDirectory() as d:
        nb, _p = N.build(out_path=os.path.join(d, "v20.ipynb"), smoke=smoke)
    c = ["".join(x["source"]) for x in nb["cells"]]
    for i in range(len(c)):
        for a, b in MS.NAMES:
            c[i] = c[i].replace(a, b)
        c[i] = c[i].replace("v20 stage 2", "v21 stage 2").replace("v20 block", "v21 block").replace("R20.", "R21.").replace("as R20", "as R21").replace("eval_worker_v20", "eval_worker_v21")
    old_rev, old_w = (N.SMOKE_ADAPTER["revision"], N.SMOKE_ADAPTER["weights"]) if smoke else (N.ADAPTER_REVISION, N.ADAPTER_WEIGHTS_SHA256)
    new_rev, new_w = (N.ADAPTER_REVISION, N.ADAPTER_WEIGHTS_SHA256) if smoke else (pin["adapter_revision"], pin["adapter_weights_sha256"])
    # ---- cell 1: the settings
    s = c[0]
    s = swap(s, old_rev, new_rev)
    s = swap(s, old_w, new_w)
    if smoke:
        s = swap(s, N.SMOKE_ADAPTER["repo"] + '"', N.ADAPTER_REPO + '"')
        s = swap(s, '"%s"' % N.SMOKE_ADAPTER["subdir"], '"%s"' % N.ADAPTER_SUBDIR)
        s = s.replace("the v19 adapter", "the v20 adapter").replace("v19 adapter (read-only)", "v20 adapter (read-only)")
    else:
        s = swap(s, '"%s"     # PRE-FILLED' % N.ADAPTER_REPO, '"%s"     # PRE-FILLED' % ADAPTER_REPO)
        s = swap(s, '"%s"                       # PRE-FILLED' % N.ADAPTER_SUBDIR, '"%s"                       # PRE-FILLED' % ADAPTER_SUBDIR)
        s = swap(s, "the NEW private v20 adapter repo (decision G)", "the private v21 adapter repo")
        for old, key in ((N.SEALED_ANSWERS_SHA256, "sealed_answers_sha256"), (N.SEALED_SAFETY_SHA256, "sealed_safety_sha256")):
            s = swap(s, old, pin[key])
        s = swap(s, "SEALED_ANSWERS_PATH, SEALED_ANSWERS_SHA256 = ", 'SEALED_HF_COMMIT  = "%s"     # the frozen set (founder, 2026-12-30): both files are read at this commit, never at the newest\nSEALED_ANSWERS_PATH, SEALED_ANSWERS_SHA256 = ' % pin["sealed_hf_commit"])
        assert pin["sealed_repo"] in s and pin["sealed_answers_path"] in s and pin["sealed_safety_path"] in s
        s = swap(s, "SESSION_LIMIT_HOURS = 8.0", "SESSION_LIMIT_HOURS = 9.0")
    s = swap(s, "the Hugging Face commit of adapter_v20", "the Hugging Face commit of the adapter")
    s = swap(s, '"SMOKE_qwen17_v20"' if smoke else '"qwen17_v20"', '"%s"' % (SMOKE_LABEL if smoke else LABEL))
    s = cut(s, "INDEX_TEXT_SHA256", None, 'INDEX_PIN = %s      # the frozen v21 index\nCODE_PIN = "%s"      # the commit this notebook runs\nDATASET_SHA256 = "%s"      # the v21 dataset the adapter was trained on\n' % (json.dumps(INDEX), pin_commit, "" if smoke else pin["dataset_sha256"]))
    c[0] = s
    # ---- cell 2: the pinned clone, the pinned files, the index
    s = swap(c[1], '''if not os.path.isdir(REPO_DIR):
    subprocess.run(["git", "clone", "--depth", "1", GIT_URL, REPO_DIR], check=True)
''', CLONE)
    s = cut(s, "PINS = {", "\nbad = []", "PINS = " + json.dumps(pins(at), indent=1))
    c[1] = cut(s, "# ---- CELL 2, last block", None, INDEX_BLOCK)
    # ---- cell 3: the adapter, the valid split, the sealed files
    t2 = "tier2_w5" if smoke else "tier2_v21"
    s = swap(c[2], TOKEN_LINE, TOKEN_LINE + """# ---- CELL 3 (v21 stage 2): the scikit-learn and joblib versions the classifier was trained with (founder, 2026-12-30), read from its stored results file. Before any download or GPU work, so a failure costs nothing.
import %s, v21_tier2_env
v21_tier2_env.install(%s, TOKEN)
""" % (t2, t2))
    s = cut(s, "VALID = next(iter(", 'print("valid rows:"', VALID_BLOCK)
    s = swap(s, "v20 adapter weights pinned", "adapter weights pinned")
    if smoke:
        s = swap(s, "len(_ar) == 10 and", "len(_ar) == 12 and")
        s = swap(s, "SMOKE: 10 non-sealed answer items", "SMOKE: 12 non-sealed answer items (2 PARTIAL)")
    else:
        for path in ("SEALED_ANSWERS_PATH", "SEALED_SAFETY_PATH"):
            s = swap(s, "hf_hub_download(SEALED_REPO, %s, " % path, "hf_hub_download(SEALED_REPO, %s, revision=SEALED_HF_COMMIT, " % path)
        s = swap(s, "150 answers (119 / 21 / 10) and 40 safety messages (25 must trigger, 15 must not)", "310 answers (160 / 70 / 40 / 40 PARTIAL) and 90 safety messages (45 must trigger, 45 must not)")
    c[2] = s
    # ---- cell 6: the judge, the sealed bars, the decision
    s = swap(c[5], "jr = EJ.run_judge(EJ.build_rows(json.load(open(ans_path)), REPO_DIR), key); del key", JUDGE_NEW)
    s = cut(s, "print(\"!! THE JUDGE API FAILED on Kaggle.", "\n", 'print("RELAY | !! THE JUDGE API FAILED on Kaggle. The 400 answers are kept and uploaded; send this line. Do not run stage 2 again.")')
    s = swap(s, "tier2_w5 as T2", "tier2_w5 as T2      # SMOKE: the v20 classifier, so the tier path runs before the v21 one exists" if smoke else "tier2_v21 as T2")
    s = swap(s, "(from the signed record)", "(from the committed pin)")
    s = swap(s, 'base = json.load(open(REPO_DIR + "/eval/results/live_baseline_2026_12_09.json"))', "base = R21.baseline(REPO_DIR, smoke=SMOKE)")
    s = cut(s, '_extras["valid_errata', "RESULT = R21.evaluate", TARGETED)
    s = swap(s, "H13 per sub-pattern (v20 only;", "H13 per sub-pattern (v20's withheld slice, information only;")
    s = swap(s, '"leak_guard": _LEAKS}', '"leak_guard": _LEAKS, "inputs": {"new": new, "base": base, "sealed": SEALED, "limbs": _limbs, "tier2": (TIER2 is not None and _limbs is not None), "coverage": _cov}}')
    c[5] = s
    if smoke:
        c[6] = c[6].replace("on the v19 adapter", "on the v20 adapter")
    c[6] = c[6].replace("V20 EXTRAS", "V21 EXTRAS").replace("the v20 decision", "the v21 decision").replace("v20 decision and aggregates", "v21 decision and aggregates")
    for i, x in enumerate(c):
        compile(x, "cell %d" % (i + 1), "exec")
        assert not re.search(r"(?m)^\s*[!%]", x), "cell %d has a shell or magic line" % (i + 1)
    return c


def pins(at=None):
    """{file: sha256} of every file the run depends on, as they are in commit `at`: the notebook stays checkable after the tree has moved on."""
    out = {}
    for rel in list(N.M.PINNED) + NEW_PINNED:
        if at:
            b = subprocess.run(["git", "show", "%s:%s" % (at, rel)], cwd=REPO, capture_output=True, check=True).stdout
        else:
            with io.open(os.path.join(REPO, rel), "rb") as f:
                b = f.read()
        out[rel] = hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()
    return out


def render(pin_commit, smoke, pin=None):
    if not re.fullmatch("[0-9a-f]{40}", pin_commit or ""):
        raise SystemExit("REFUSED: --pin needs the 40-character commit")
    if pin is None:
        with io.open(PIN_FILE, encoding="utf-8") as f:
            pin = json.load(f)
    if not smoke:
        m = missing(pin)
        if m:
            raise SystemExit("REFUSED: the real stage-2 notebook still waits for:\n  " + "\n  ".join(m))
    src = [{"cell_type": "code", "metadata": {}, "source": x.splitlines(True), "outputs": [], "execution_count": None} for x in cells(pin_commit, smoke, pin, pin_commit)]
    nb = {"cells": src, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    return json.dumps(nb, ensure_ascii=False, indent=1) + "\n"


def committed_pin(path):
    with io.open(path, encoding="utf-8") as f:
        return re.search(r'CODE_PIN = "([0-9a-f]{40})"', "".join(json.load(f)["cells"][0]["source"])).group(1)


def main(argv):
    import v21_g0
    v21_g0.require_g0()
    if "--check" in argv:
        bad = 0
        for p, smoke in ((OUT, False), (SMOKE_OUT, True)):
            if os.path.exists(p) and io.open(p, encoding="utf-8").read() != render(committed_pin(p), smoke):
                print("STALE:", os.path.relpath(p, REPO))
                bad = 1
        return bad
    smoke = "--smoke" in argv
    text = render(argv[argv.index("--pin") + 1] if "--pin" in argv else "", smoke)
    out = SMOKE_OUT if smoke else OUT
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(out, REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
