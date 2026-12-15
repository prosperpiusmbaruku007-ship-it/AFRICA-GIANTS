# -*- coding: utf-8 -*-
"""Sealed set v19: build the founder's review files from the PRIVATE freeze-candidate (path argument). Writes into an output directory that must NOT be inside the git work tree's tracked paths
(it refuses a directory under the repo unless it is scratch/): (1) skim_all_150.md, the naturalness skim list (question text, id, block, topic, register; no golds); (2) gold_sample_30.md, the random 30 golds
(id, question, gold, quoted line, section) drawn with random.Random(int(sha256(candidate bytes), 16)) so anyone holding the file reproduces the draw; (3) a counts-only summary on stdout.
    python -X utf8 scripts/sealed_v19/prepare_review.py <candidate.jsonl> <out_dir>"""
import hashlib, json, os, random, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def main(path, out):
    out = os.path.abspath(out)
    if out.startswith(REPO) and not out.startswith(os.path.join(REPO, "scratch")):
        print("REFUSED: output directory is inside the repo and not scratch/"); return 2
    os.makedirs(out, exist_ok=True)
    raw = open(path, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    assert len(items) == 150, len(items)
    order = list(items); random.Random(int(sha[:16], 16) ^ 7).shuffle(order)          # skim order is shuffled so topics are not clustered
    L = ["# Sealed set v19: naturalness skim, all 150 questions (PRIVATE)", "", "candidate sha256 %s" % sha, "",
         "For each line say OK or a short note (too formal, unnatural, ambiguous, two meanings). Golds are not shown here.", "", "| # | id | block | topic | register | question |", "|---|---|---|---|---|---|"]
    for i, it in enumerate(order, 1):
        L.append("| %d | %s | %s | %s | %s | %s |" % (i, it["id"], it["block"], it["topic"], it["register"], it["question_sw"].replace("|", "/")))
    open(os.path.join(out, "skim_all_150.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    pick = random.Random(int(sha, 16)).sample(sorted(items, key=lambda x: x["id"]), 30)
    G = ["# Sealed set v19: random 30 golds to approve (PRIVATE)", "", "candidate sha256 %s; draw = random.Random(int(sha256,16)).sample(items sorted by id, 30)" % sha, "",
         "Approve, edit or reject each. Each gold shows the quoted primary-source line and the section.", ""]
    for i, it in enumerate(sorted(pick, key=lambda x: x["id"]), 1):
        G += ["## %d. %s (%s, %s)" % (i, it["id"], it["block"], it["topic"]), "", "**Question:** " + it["question_sw"], "", "**Gold:** " + it["gold_sw"], "",
              "**Source line (%s):** %s" % (it.get("src", "none"), it.get("source_line", "(" + it.get("no_source_reason", "") + ")")), "", "**Section:** " + it.get("section", ""), ""]
        if it.get("src2"): G += ["**Second line (%s):** %s" % (it["src2"], it["source_line2"]), ""]
        G += ["**Verdict:** ____", ""]
    open(os.path.join(out, "gold_sample_30.md"), "w", encoding="utf-8").write("\n".join(G) + "\n")
    import collections
    print("candidate sha256", sha); print("skim rows", len(order), "| sample", len(pick), "| sample blocks", dict(collections.Counter(x["block"] for x in pick)), "| founder-authored in sample", sum(1 for x in pick if x["author"] == "founder"))
    return 0
if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
