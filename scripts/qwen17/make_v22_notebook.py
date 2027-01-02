# -*- coding: utf-8 -*-
"""Writes v22's STAGE-2 notebook (real and SMOKE) from v21's generator, whose smoke ran on Kaggle. Every change is a swap that must match its text exactly the stated number of times.
    python scripts/qwen17/make_v22_notebook.py --smoke --pin COMMIT     # qwen17_kaggle/eval_vllm_awq_v22_SMOKE_qwen17.ipynb: v21's adapter and classifier, the v22 index, open fixtures; reads nothing sealed, uploads nothing
    python scripts/qwen17/make_v22_notebook.py --pin COMMIT             # the real one; REFUSES and lists what is missing until v22_stage2_pin.json is filled and the DEV gate predicts GO
    python scripts/qwen17/make_v22_notebook.py --check | --missing
DIFFERS FROM v21's: the adapter, the dataset, the index (four new texts), the classifier, the label. THE SAME, unchanged files: the sealed v21 set at its frozen commit, every bar, the judge, the baseline, the decision code. So a printed "sealed_v21" names the SET."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_v21_notebook as N  # noqa: E402

OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v22_qwen17.ipynb")
SMOKE_OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v22_SMOKE_qwen17.ipynb")
PIN_FILE, V21_DEV_PIN = os.path.join(HERE, "v22_stage2_pin.json"), os.path.join(HERE, "v21_dev_pin.json")
ADAPTER_REPO, ADAPTER_SUBDIR = "prospAprospA007/africa-giants-adapter-v22", "adapter_v22"
SEALED = ("sealed_repo", "sealed_hf_commit", "sealed_answers_path", "sealed_answers_sha256", "sealed_safety_path", "sealed_safety_sha256")
GO = "PREDICTS GO"
Q = "scripts/qwen17/"
NEW_PINNED = [Q + f for f in ("make_v22_notebook.py", "v22_install_index.py", "v22_stage2_pin.json", "tier2_v22.py", "v22_gates.py")] + ["scripts/v22_index_final.json", "scripts/v22_index_final.py", "eval/controls/v22/v22_vectors_2.json"]


def _json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def pin_all(pin=None):
    """v22's own pins with the frozen sealed set's, which stay in v21_stage2_pin.json: one place, read by the scorer too"""
    return dict({k: _json(N.PIN_FILE)[k] for k in SEALED}, **(pin or _json(PIN_FILE)))


def missing(pin=None):
    """what the real notebook still waits for, in plain words"""
    p = pin_all(pin)
    out = [m.replace("v21_stage2_pin.json", "v22_stage2_pin.json") for m in N.missing(dict(p, dev_verdict="PASS"))]
    return out + ([] if p["dev_verdict"] == GO else ["dev_verdict \"%s\": the DEV gate comes before stage 2" % GO])


def index():
    import v22_install_index as IX
    return IX.frozen()[2]


def cells(commit, smoke, pin=None, at=None):
    p, v21 = pin_all(pin), _json(V21_DEV_PIN)
    c = N.cells(commit, smoke, p if not smoke else dict(p, adapter_revision="", adapter_weights_sha256=""), at)
    sw = lambda i, old, new, n=1: c.__setitem__(i, N.swap(c[i], old, new, n))                                        # noqa: E731
    # cell 1: adapter, label, index, dataset
    sw(0, '"%s"' % (N.SMOKE_LABEL if smoke else N.LABEL), '"%s"' % ("SMOKE_qwen17_v22" if smoke else "qwen17_v22"))
    if smoke:                                                       # the newest finished adapter, v21's final one
        sw(0, N.N.ADAPTER_REVISION, v21["adapter_revision"])
        sw(0, N.N.ADAPTER_WEIGHTS_SHA256, v21["adapter_weights_sha256"])
        sw(0, N.N.ADAPTER_REPO + '"', N.ADAPTER_REPO + '"')
        sw(0, '"%s"' % N.N.ADAPTER_SUBDIR, '"%s"' % N.ADAPTER_SUBDIR)
        for i in (0, 2, 6):
            c[i] = c[i].replace("the v20 adapter", "the v21 adapter").replace("v20 adapter (read-only)", "v21 adapter (read-only)")
    else:
        sw(0, '"%s"' % N.ADAPTER_REPO, '"%s"' % ADAPTER_REPO)
        sw(0, '"%s"' % N.ADAPTER_SUBDIR, '"%s"' % ADAPTER_SUBDIR)
        sw(0, "the private v21 adapter repo", "the private v22 adapter repo")
    sw(0, json.dumps(N.INDEX) + "      # the frozen v21 index", json.dumps(index()) + "      # the final v22 index")
    sw(0, "# the v21 dataset the adapter was trained on", "# the signed v22 dataset the adapter was trained on")
    # cell 2: the pinned files, the index
    have = json.loads(c[1][c[1].index("PINS = {") + 7:c[1].index("\nbad = []")])
    sw(1, json.dumps(have, indent=1), json.dumps(dict(have, **file_pins(at)), indent=1))
    sw(1, "import v21_install_index\n_ix = v21_install_index.install(REPO_DIR)", "import v22_install_index\n_ix = v22_install_index.install(REPO_DIR)")
    sw(1, "THE FROZEN v21 INDEX", "THE FINAL v22 INDEX")
    sw(1, "the frozen v21 index:", "the final v22 index:")
    sw(1, "RELAY | v21 index pinned", "RELAY | v22 index pinned")
    # cell 3: the classifier's versions, the dataset check
    t2 = "tier2_v21" if smoke else "tier2_v22"
    was = "tier2_w5" if smoke else "tier2_v21"
    sw(2, "import %s, v21_tier2_env\nv21_tier2_env.install(%s, TOKEN)" % (was, was), "import %s, v21_tier2_env\nv21_tier2_env.install(%s, TOKEN)" % (t2, t2))
    sw(2, "not the pinned v21 dataset", "not the pinned v22 dataset")
    sw(2, "names the pinned v21 dataset", "names the pinned v22 dataset")
    # cell 6: the classifier, the names in the report
    sw(5, "tier2_w5 as T2      # SMOKE: the v20 classifier, so the tier path runs before the v21 one exists" if smoke else "tier2_v21 as T2", t2 + " as T2" + ("      # SMOKE: v21's classifier with v21's adapter" if smoke else ""))
    sw(5, '(("v21", {i: _tf', '(("v22", {i: _tf')
    sw(5, "print(R21.format_report(RESULT, _limbs, _extras))", 'print(R21.format_report(RESULT, _limbs, _extras).replace("STAGE 2 v21:", "STAGE 2 v22 (on the sealed v21 set):"))')
    sw(5, "print(R21.format_decision(RESULT))", 'print(R21.format_decision(RESULT).replace("STAGE 2 v21", "STAGE 2 v22"))')
    for i, x in enumerate(c):
        compile(x, "cell %d" % (i + 1), "exec")
    assert smoke or (N.ADAPTER_REPO not in "".join(c) and "tier2_v21" not in c[2] + c[5])
    return c


def file_pins(at=None):
    import hashlib
    import subprocess
    out = {}
    for rel in NEW_PINNED:
        if at:
            b = subprocess.run(["git", "show", "%s:%s" % (at, rel)], cwd=REPO, capture_output=True, check=True).stdout
        else:
            with io.open(os.path.join(REPO, rel), "rb") as f:
                b = f.read()
        out[rel] = hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()
    return out


def render(commit, smoke, pin=None):
    if not re.fullmatch("[0-9a-f]{40}", commit or ""):
        raise SystemExit("REFUSED: --pin needs the 40-character commit")
    m = [] if smoke else missing(pin)
    if m:
        raise SystemExit("REFUSED: the real stage-2 notebook still waits for:\n  " + "\n  ".join(m))
    src = [{"cell_type": "code", "metadata": {}, "source": x.splitlines(True), "outputs": [], "execution_count": None} for x in cells(commit, smoke, pin, commit)]
    nb = {"cells": src, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    return json.dumps(nb, ensure_ascii=False, indent=1) + "\n"


def main(argv):
    import v22_gates
    v22_gates.require_all()
    if "--missing" in argv:
        print("\n".join(missing()) or "nothing: the real notebook may be written")
        return 0
    if "--check" in argv:
        bad = 0
        for p, smoke in ((OUT, False), (SMOKE_OUT, True)):
            if os.path.exists(p) and io.open(p, encoding="utf-8").read() != render(N.committed_pin(p), smoke):
                print("STALE:", os.path.relpath(p, REPO))
                bad = 1
        return bad
    smoke = "--smoke" in argv
    text = render(argv[argv.index("--pin") + 1] if "--pin" in argv else "", smoke)
    with io.open(SMOKE_OUT if smoke else OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(SMOKE_OUT if smoke else OUT, REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
