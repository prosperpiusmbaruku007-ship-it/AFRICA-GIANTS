# -*- coding: utf-8 -*-
"""Freeze the v21 DEV set (master plan D, G3). It REFUSES, and says why, until every condition holds:
    python eval/dev_v21_full/freeze_dev_v21_full.py --prepare   write freeze_manifest_draft.json (the hashes as they are today)
    python eval/dev_v21_full/freeze_dev_v21_full.py --check     list what still blocks the freeze; exit 1 when anything does
    python eval/dev_v21_full/freeze_dev_v21_full.py --freeze    check, then write FROZEN.json and mark STATUS.json frozen
    python eval/dev_v21_full/freeze_dev_v21_full.py --verify    after the freeze: exit 0 only when every frozen file is still the one FROZEN.json names
The conditions: every founder verdict field on the review sheet is filled, and every item in verdicts.json `required` has an OK for its current wording; T1's index is frozen and is the index this checkout builds (index_freeze.json); no item is WAITING; the committed prompts are what the builder makes; the draft
manifest is current. A frozen set is never rebuilt: build_dev_v21_full.py stops when FROZEN.json exists."""
import argparse
import glob
import hashlib
import importlib.util
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
REVIEW = os.path.join(REPO, "docs", "review", "v21_dev_full_review.md")
DRAFT = "freeze_manifest_draft.json"
FROZEN = "FROZEN.json"
NOT_HASHED = ("STATUS.json", DRAFT, FROZEN)
SCORING = {"approved": "founder with the advisor, 2026-12-29",
           "required": "expected_lead, then expected_answer, then every value in expected_values",
           "optional": "optional_values: a correct reply may leave them out; their absence is never an error",
           "by_meaning": "phrase answers are judged by meaning, never by exact text. dv21f_w008r1: 'ni kazi yao' is as right as 'moja kwa moja TRA'. dv21f_c005 and dv21f_c020: 'hulipi chochote' is as right as 0. expected_answer (dv21f_t026r1, dv21f_w018r1, dv21f_w020) is always judged by meaning.",
           "for_the_scorer": "a judge's reference answer must carry expected_answer as well as expected_lead and expected_values, and the judge must be told what is optional"}


def _json(name, here=HERE):
    with io.open(os.path.join(here, name), encoding="utf-8") as f:
        return json.load(f)


def _write(name, obj, here=HERE):
    with io.open(os.path.join(here, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def file_sha(path):
    """sha256 of the text with LF line ends, so a Windows checkout gives the same hash."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def texts_sha(texts):
    """sha256 of the served facts as {key: text}, in key order."""
    return hashlib.sha256(json.dumps(texts, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def manifest(texts):
    files = sorted(glob.glob(os.path.join(HERE, "*.json")) + glob.glob(os.path.join(HERE, "*.jsonl")) + glob.glob(os.path.join(HERE, "*.py")) + glob.glob(os.path.join(HERE, "bank", "*.txt")) + [REVIEW])
    comp = _json("composition.json")
    return {"files": {os.path.relpath(p, REPO).replace(os.sep, "/"): file_sha(p) for p in files if os.path.basename(p) not in NOT_HASHED}, "facts": len(texts), "index_facts_sha256": texts_sha(texts),
            "items": comp["items"], "prompts": comp["prompts"], "by_block": comp["by_block"]}


def blockers(sheet, waiting, index, texts, draft, now, same_prompts, unread=(), older=()):
    """every reason not to freeze, in words; [] only when all conditions hold. Pure: the caller reads the files."""
    out, fields = [], re.findall(r"\*\*Founder verdict:\*\* *(.*)", sheet)
    empty = sum(not v.strip() for v in fields)
    if not fields:
        out.append("the review sheet has no verdict field at all")
    if empty:
        out.append("%d empty verdict fields on the review sheet" % empty)
    if unread:
        out.append("no recorded OK for the current wording of %d items: %s" % (len(unread), ", ".join(unread)))
    if older:
        out.append("%d verdicts were given on an older fact text: %s" % (len(older), ", ".join(older)))
    if index.get("frozen") is not True:
        out.append("T1's index is not frozen (index_freeze.json)")
    elif index.get("index_facts_sha256") != texts_sha(texts):
        out.append("this checkout does not build the frozen index (index_facts_sha256 differs)")
    if waiting["drafted"]:
        out.append("%d drafted items are WAITING for T1's new facts" % len(waiting["drafted"]))
    if waiting["may_change"]:
        out.append("%d items show a fact on T1's may-change list" % len(waiting["may_change"]))
    if not same_prompts:
        out.append("the committed prompts are not what the builder makes now")
    if draft != now:
        out.append("the draft manifest is not current: run --prepare")
    return out


def frozen_problems(rec, now):
    """what differs between the freeze record and the files as they are; [] when nothing does."""
    out = ["changed since the freeze: " + f for f in sorted(rec["files"]) if now["files"].get(f, rec["files"][f]) != rec["files"][f]]
    out += ["frozen and gone: " + f for f in sorted(set(rec["files"]) - set(now["files"]))] + ["not in the freeze: " + f for f in sorted(set(now["files"]) - set(rec["files"]))]
    return out + ["%s differs" % k for k in ("facts", "index_facts_sha256", "items", "prompts", "by_block") if rec.get(k) != now[k]]


def main(argv=None):
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    from v21_g0 import require_g0
    require_g0()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    for a in ("--prepare", "--check", "--freeze", "--verify"):
        g.add_argument(a, action="store_true")
    a = ap.parse_args(argv)
    if os.path.exists(os.path.join(HERE, FROZEN)) != a.verify:
        print("not frozen yet: there is no " + FROZEN if a.verify else "already frozen: " + FROZEN)
        return 1
    spec = importlib.util.spec_from_file_location("dev_v21_full_builder", os.path.join(HERE, "build_dev_v21_full.py"))
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    if a.verify:
        off = frozen_problems(_json(FROZEN), manifest(B.X.frozen_texts()))
        print("NOT THE FROZEN SET:\n  " + "\n  ".join(off) if off else "every frozen file is unchanged; FROZEN.json sha256 " + file_sha(os.path.join(HERE, FROZEN)))
        return 1 if off else 0
    L, F, chk, writer, frames, waiting = B.load()
    now = manifest(chk.T)
    if a.prepare:
        _write(DRAFT, now)
        print("draft manifest written: %d files" % len(now["files"]))
        return 0
    with io.open(REVIEW, encoding="utf-8") as f:
        sheet = f.read()
    with io.open(os.path.join(HERE, "dev_v21_full.jsonl"), encoding="utf-8") as f:
        same = [json.loads(l) for l in f] == B.prompt_rows(writer, frames, chk.T)
    why = blockers(sheet, B.waiting_list(writer, waiting, _json("index_freeze.json")), _json("index_freeze.json"), chk.T, _json(DRAFT) if os.path.exists(os.path.join(HERE, DRAFT)) else None, now, same,
                   B.V.required_without_verdict(B.V.load(), writer + frames), B.V.read_on_an_older_text(B.V.load(), writer, _json("index_freeze.json")["text_sha256_when_read"], chk.T))
    if why:
        print("NOT FROZEN. %d blockers:\n%s" % (len(why), "\n".join("  - " + w for w in why)))
        return 1
    if a.freeze:
        _write(FROZEN, dict(now, frozen_on="2026-12-29", index={"file": "scripts/v21_index_frozen.json", "sha256": file_sha(os.path.join(REPO, "scripts", "v21_index_frozen.json"))}, scoring=SCORING, note="frozen by hash before any training; never trained on; read once at the DEV gate"))
        _write("STATUS.json", dict(_json("STATUS.json"), frozen=True, why="every condition of freeze_dev_v21_full.py held"))
    print("FROZEN" if a.freeze else "nothing blocks the freeze")
    return 0


if __name__ == "__main__":
    sys.exit(main())
