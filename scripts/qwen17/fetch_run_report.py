# -*- coding: utf-8 -*-
"""Fetch a Kaggle run's report from the private -smoke repo, so the founder never downloads from Kaggle (founder, 2026-12-10).
    python scripts/qwen17/fetch_run_report.py smoke1                 # latest reports/smoke1/<timestamp>/ -> eval/results/runs/smoke1_<timestamp>/
    python scripts/qwen17/fetch_run_report.py qwen17_final_vllm_awq  # same for a stage-2 label
    python scripts/qwen17/fetch_run_report.py smoke1 --list          # list the timestamps present
A label is the notebook's LABEL (stage 2 uploads under LABEL_STACK). Read-only on the Hub; writes only under eval/results/runs/. The token is read from HF_TOKEN. Never pipe it through a truncating consumer (R16): it writes files."""
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SMOKE_REPO = "prospAprospA007/africa-giants-adapter-v17-smoke"


def timestamps(files, label):
    """Sorted list of the <timestamp> folders present under reports/<label>/."""
    pat = re.compile(r"^reports/%s/(\d{8}T\d{6}Z)/" % re.escape(label))
    return sorted({m.group(1) for f in files for m in [pat.match(f)] if m})


def latest(files, label):
    ts = timestamps(files, label)
    return ts[-1] if ts else None


def summarize_check(dest):
    """The requant pipeline check (label requant_check) writes smoke_out/requant_check_report.json: print its stages and the projection. Returns the lines (empty when the file is absent)."""
    import json
    p = next((q for q in (os.path.join(dest, "smoke_out", n) for n in ("requant_check2_report.json", "requant_check_report.json")) if os.path.exists(q)), None)
    if p is None:
        return []
    r = json.load(open(p, encoding="utf-8"))
    lines = ["%-24s %-8s %s" % (k, v.get("status"), (v.get("detail") or "")[:140]) for k, v in r.get("stages", {}).items()]
    q = r.get("real_quantize") or {}
    for k, v in sorted((r.get("variants") or {}).items()):
        lines.append("variant %s: layer %s s, projected full 40-layer quantize %s h, flags %s" % (k, v.get("layer_seconds"), v.get("projected_full_40_layer_h"), v.get("flags")))
    if r.get("decision"):
        lines.append("DECISION (pre-registered rule): %s | %s" % (r["decision"].get("choice"), r["decision"].get("why")))
    lines.append("projected full quantize: %s | wall %s min | watchdog fired: %s" % (("%.2f h" % q["projected_total_h"]) if q.get("projected_total_h") is not None else "not known", r.get("wall_min"), (r.get("watchdog") or {}).get("fired")))
    return lines


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    label, listing = argv[0], "--list" in argv
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(token=os.environ.get("HF_TOKEN"))
    files = api.list_repo_files(SMOKE_REPO)
    ts = timestamps(files, label)
    if listing or not ts:
        print("timestamps for %r: %s" % (label, ts or "NONE (nothing uploaded under reports/%s/)" % label))
        return 0 if ts else 1
    stamp = ts[-1]
    dest = os.path.join(REPO, "eval", "results", "runs", "%s_%s" % (label, stamp))
    prefix = "reports/%s/%s/" % (label, stamp)
    n = 0
    for f in files:
        if f.startswith(prefix):
            p = hf_hub_download(SMOKE_REPO, f, token=os.environ.get("HF_TOKEN"))
            out = os.path.join(dest, f[len(prefix):])
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(p, "rb") as src, open(out, "wb") as dst:
                dst.write(src.read())
            n += 1
    print("fetched %d files -> %s" % (n, dest))
    for line in summarize_check(dest):
        print(line.encode("ascii", "replace").decode("ascii"))      # a Windows console cannot print every character of a log line (it crashed the first fetch)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
