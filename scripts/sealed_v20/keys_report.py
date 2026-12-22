# -*- coding: utf-8 -*-
"""Sealed v20: the SHAPE of the two frozen files, and nothing else, by an ALLOW-LIST. The founder runs it once to settle the field names `eval_sealed_v20.load_safety` reads (`message`, `class` / `label`), which the manifest does not show.
    python -X utf8 scripts/sealed_v20/keys_report.py <answers.jsonl> <safety.jsonl>

WHAT IT PRINTS (and nothing else):
  * the ANSWERS file: the row count and the sorted field NAMES. NEVER ANY VALUE, of any field, however short or low-cardinality: the answers file carries gold answers (amounts, rates, booleans) and a value rule keyed on a name pattern or a cardinality
    would print them (the 2026-12-22 review found that the first version could).
  * the SAFETY file: the row count and the sorted field NAMES; and VALUES (with their counts) ONLY for a field whose name is EXACTLY one of ALLOWED_VALUE_FIELDS (class, label, must_trigger, block, tier: an allow-list, not a pattern), and only if every value is
    a bool or a string of at most 20 characters with no space, with at most 12 distinct values. An allow-listed field that fails that rule prints `<values not shown>`. EVERY other field is names only: no value, and no count of distinct values either.
Both files' sha256 must equal the frozen ones in eval/sealed_v20/MANIFEST.json BEFORE a row is parsed (OVERLAP_MANIFEST overrides the manifest path, for tests only). Exit 0 ok; 2 cannot evaluate (a wrong or unreadable file, a malformed row): nothing about content is printed then either."""
import collections
import hashlib
import io
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ALLOWED_VALUE_FIELDS = ("class", "label", "must_trigger", "block", "tier")          # EXACT names; a safety-file field may show its values only if it is one of these
MAX_LEN, MAX_DISTINCT = 20, 12
NOT_SHOWN = "<values not shown>"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _token(v):
    return isinstance(v, bool) or (isinstance(v, str) and 0 < len(v) <= MAX_LEN and " " not in v and "\n" not in v and "\t" not in v)


def describe_answers(rows):
    """PURE. The answers file's shape: the row count and the sorted field names. There is no `values` key and no code path that reads a value."""
    return {"rows": len(rows), "fields": sorted({k for r in rows for k in r})}


def describe_safety(rows):
    """PURE. The safety file's shape: the row count, the sorted field names, and values for the allow-listed names only (and only if they pass the value rule)."""
    out = {"rows": len(rows), "fields": sorted({k for r in rows for k in r}), "values": {}}
    for k in out["fields"]:
        if k not in ALLOWED_VALUE_FIELDS:
            continue
        col = [r[k] for r in rows if k in r]
        distinct = collections.Counter(json.dumps(v, ensure_ascii=False) for v in col)
        if all(_token(v) for v in col) and len(distinct) <= MAX_DISTINCT:
            out["values"][k] = {str(json.loads(s)): c for s, c in sorted(distinct.items(), key=lambda x: (-x[1], x[0]))}
        else:
            out["values"][k] = NOT_SHOWN
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 2:
        print("usage: keys_report.py <answers.jsonl> <safety.jsonl>")
        return 2
    mp = os.environ.get("OVERLAP_MANIFEST") or os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json")
    want = json.load(open(mp, encoding="utf-8")).get("files", {})
    parsed = {}
    for name, path in zip(("answers", "safety"), paths):
        try:
            got = sha256_file(path)
        except OSError:
            print("STOP: cannot read the %s file" % name)
            return 2
        match = got == want.get(name, {}).get("sha256")
        print("%s sha256 matches the committed manifest: %s" % (name, match))
        if not match:
            print("STOP: not the frozen file")
            return 2
        try:
            rows = [json.loads(line) for line in io.open(path, encoding="utf-8") if line.strip()]
            assert all(isinstance(r, dict) for r in rows)
        except Exception:                                                                    # noqa: BLE001
            print("STOP: the %s file is not a JSON-lines file of objects" % name)
            return 2
        parsed[name] = describe_answers(rows) if name == "answers" else describe_safety(rows)
    a, s = parsed["answers"], parsed["safety"]
    print("== answers: %d rows" % a["rows"])
    print("   fields: %s" % ", ".join(a["fields"]))
    print("== safety: %d rows" % s["rows"])
    print("   fields: %s" % ", ".join(s["fields"]))
    for k, v in s["values"].items():
        print("   %s: %s" % (k, json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
