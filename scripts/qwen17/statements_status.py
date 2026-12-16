# -*- coding: utf-8 -*-
"""Statement status over the served index keys, COMPUTED (not subtracted). Run: python scripts/qwen17/statements_status.py [--write]
approved = statement_rows.approved_statements() (pinned approvals); drafted-awaiting = in a BATCH table but not approved;
the rest are grouped by the reason recorded in docs/statements_status_2026_12_07.md ('The 49 not drafted' section, groups A-G).
A key in no group is printed as UNCLASSIFIED so nothing is silently left out."""
import io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P
import answer_statements as AS
import statement_rows as SR

GROUP = {"A": "never a statement", "B": "hedge or engine", "C": "citation fact", "D": "blocked, source missing", "E": "blocked, fact fix / discrepancy", "F": "BRELA re-read", "G": "doable now"}


def groups():
    doc = io.open(os.path.join(REPO, "docs", "statements_status_2026_12_07.md"), encoding="utf-8").read()
    sec = doc.split("## The 49 not drafted", 1)[1].split("\n## ", 1)[0]
    out, cur = {}, None
    for line in sec.splitlines():
        m = re.match(r"\*\*([A-G])\.", line)
        if m:
            cur = m.group(1)
        if cur:
            for k in re.findall(r"`([A-Za-z0-9_]+)`", line):
                out.setdefault(k, cur)
    return out


def main():
    _, keys, _ = P.build_fact_texts()
    keys = list(dict.fromkeys(keys))
    appr = set(SR.approved_statements())
    batches = {}
    for b in ("BATCH_01", "BATCH_02", "BATCH_03", "BATCH_04", "BATCH_05", "BATCH_06", "BATCH_07", "BATCH_08", "BATCH_09", "BATCH_10", "BATCH_11", "BATCH_12", "BATCH_13"):
        for k in getattr(AS, b, {}):
            batches.setdefault(k, b)
    g = groups()
    rows = []
    for k in keys:
        if k in appr:
            continue
        if k in batches:
            rows.append((k, "drafted, awaiting review / approval voided", batches[k]))
        elif k in g:
            rows.append((k, GROUP[g[k]], g[k]))
        else:
            rows.append((k, "UNCLASSIFIED", "?"))
    n_app = sum(k in appr for k in keys)
    never = sum(1 for r in rows if r[2] == "A")
    lines = ["approved %d / %d  (%d / %d excluding never-statements)" % (n_app, len(keys), n_app, len(keys) - never),
             "not approved: %d" % len(rows)]
    from collections import Counter
    for r, n in Counter(r[1] for r in rows).most_common():
        lines.append("  %3d  %s" % (n, r))
    lines.append("approved keys not in the served index: %s" % sorted(appr - set(keys)))
    lines.append("")
    for r in rows:
        lines.append("%s | %s" % (r[0], r[1]))
    print("\n".join(lines))
    return lines


if __name__ == "__main__":
    main()
