# -*- coding: utf-8 -*-
"""The founder's recorded verdicts (verdicts.json), by DEV id. Each is pinned to the sha256 of what was read, so an item that changes afterwards loses its verdict and goes back to be read. Pure functions; no import-time work."""
import hashlib
import io
import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verdicts.json")


def sha(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def item_sha(it):
    """what a reviewer judges in a batch item: question, label, expected answer and shown facts. The order of the facts and the `why` note are not judged."""
    return sha({k: sorted(it[k]) if k == "added_keys" else it[k] for k in ("question", "label", "key", "expected_values", "expected_lead", "expression", "missing_part", "added_keys", "expected_frame", "history") if k in it})


def talk(it):
    return [t for role, t in it.get("history") or [] if role == "user"] + [it["question"]]


def pair_sha(it, row):
    return sha([talk(it), row["file"], row["row_id"]])


def same_fact_sha(it):
    return sha([it["question"], it["key"]])


def same_fact_verdict(section, it, neighbours, floor):
    """the recorded verdict, "" when the item changed or when a neighbour at or above `floor` was not on the page the verdict was given on."""
    v = section.get(it["item_id"])
    if not v or [n for n in neighbours if n["score"] >= floor and [n["file"], n["row_id"]] not in v["shown"]]:
        return ""
    return current(section, it["item_id"], same_fact_sha(it))


def required_without_verdict(verdicts, items):
    """ids in verdicts.json `required` (items the founder reads although the review sheet has no field for them) whose current content has no OK. Nothing else on the sheet shows these, so the freeze check asks here."""
    by = {i["item_id"]: i for i in items}
    return [k for k in verdicts["required"] if k not in by or not current(verdicts["items"], k, item_sha(by[k])).startswith("OK")]


def load(path=FILE):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def current(section, item_id, digest):
    """the verdict text to print, or "" when none was given for exactly this content."""
    v = section.get(item_id)
    return "%s (%s)" % (v["verdict"] + (": " + v["reason"] if v.get("reason") else ""), v["date"]) if v and v["sha256"] == digest else ""
