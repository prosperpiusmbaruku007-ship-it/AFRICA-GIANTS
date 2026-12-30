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
    return sha({k: sorted(it[k]) if k == "added_keys" else it[k] for k in ("question", "label", "key", "expected_values", "expected_lead", "expected_answer", "optional_values", "expression", "missing_part", "added_keys", "expected_frame", "history") if k in it})


def item_text_sha(it, texts):
    """item_sha plus the TEXT of every shown fact: the pin of a verdict given in the section on the final index."""
    return sha([item_sha(it), {k: texts[k] for k in sorted({it["key"], *it["added_keys"]})}])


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


def read_on_an_older_text(verdicts, items, when_read, texts):
    """judged items that show (in any shape) a fact whose text is no longer the one the verdict was given on. A verdict is pinned to the fact keys, so a re-worded fact would otherwise keep it."""
    changed = {k for k, h in when_read.items() if hashlib.sha256(texts.get(k, "").encode("utf-8")).hexdigest() != h}
    return [i["item_id"] for i in items if i["item_id"] in verdicts["items"] and changed & {k for s in i.get("shapes", {}).values() for k in s["fact_keys"]}
            and not current(verdicts.get("index_items", {}), i["item_id"], item_text_sha(i, texts))]                       # read again with the new text


def load(path=FILE):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def current(section, item_id, digest):
    """the verdict text to print, or "" when none was given for exactly this content."""
    v = section.get(item_id)
    return "%s (%s)" % (v["verdict"] + (": " + v["reason"] if v.get("reason") else ""), v["date"]) if v and v["sha256"] == digest else ""
