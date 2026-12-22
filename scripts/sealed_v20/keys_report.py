# -*- coding: utf-8 -*-
"""Sealed v20: the SHAPE of the two frozen files, and nothing else. For each file it prints ONLY: the row count, the sorted set of top-level field NAMES, and, for each field that looks like a label / class field, the distinct VALUES with their counts
IF they are short category tokens. It NEVER prints a message, a question, an answer, or any other free text. The founder runs it once to settle the field names `eval_sealed_v20.load_safety` reads (`message`, `class` / `label`), which are not visible in the manifest.
    python -X utf8 scripts/sealed_v20/keys_report.py <answers.jsonl> <safety.jsonl>
Both files' sha256 must equal the frozen ones in eval/sealed_v20/MANIFEST.json BEFORE a row is parsed (OVERLAP_MANIFEST overrides the manifest path for tests only). Exit 0 ok; 2 cannot evaluate (a wrong file, an unreadable file, a malformed row): nothing is printed about content in that case either.

WHAT COUNTS AS A VALUE THAT MAY BE PRINTED (all four must hold): the field's NAME looks like a label (class, label, block, kind, type, category, must..., register, form, ask...) OR its distinct values number at most 12; AND the field is not unique per row (a field with as many distinct values as rows
is an identifier or free text); AND every value is a bool, an int, or a string of at most 20 characters with no space; AND the distinct values number at most 30. Anything else prints as `<n distinct values, not shown>`."""
import collections
import hashlib
import io
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LABELISH = re.compile(r"(class|label|block|kind|type|categor|must|regist|form|ask|expected)", re.I)
MAX_LEN, MAX_DISTINCT, MAX_DISTINCT_UNNAMED = 20, 30, 12


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _token(v):
    return isinstance(v, bool) or isinstance(v, int) or (isinstance(v, str) and 0 < len(v) <= MAX_LEN and " " not in v and "\n" not in v)


def describe(rows):
    """PURE: rows (list of dicts) -> {'rows', 'fields', 'values': {field: {value: count} | '<n distinct values, not shown>'}}. Free text can never appear in the result."""
    fields = sorted({k for r in rows for k in r})
    values = {}
    for k in fields:
        col = [r.get(k) for r in rows if k in r]
        try:
            distinct = collections.Counter(json.dumps(v, sort_keys=True, ensure_ascii=False) for v in col)
        except TypeError:
            continue
        n = len(distinct)
        named = bool(LABELISH.search(k))
        ok = (named or n <= MAX_DISTINCT_UNNAMED) and n < len(rows) and n <= MAX_DISTINCT and all(_token(v) for v in col)
        if named or n <= MAX_DISTINCT_UNNAMED:
            values[k] = {str(json.loads(s)): c for s, c in sorted(distinct.items(), key=lambda x: (-x[1], x[0]))} if ok else "<%d distinct values, not shown>" % n
    return {"rows": len(rows), "fields": fields, "values": values}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 2:
        print("usage: keys_report.py <answers.jsonl> <safety.jsonl>")
        return 2
    mp = os.environ.get("OVERLAP_MANIFEST") or os.path.join(REPO, "eval", "sealed_v20", "MANIFEST.json")
    want = json.load(open(mp, encoding="utf-8")).get("files", {})
    out = {}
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
            rows = [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]
            assert all(isinstance(r, dict) for r in rows)
        except Exception:                                                                    # noqa: BLE001
            print("STOP: the %s file is not a JSON-lines file of objects" % name)
            return 2
        out[name] = describe(rows)
    for name, d in out.items():
        print("== %s: %d rows" % (name, d["rows"]))
        print("   fields: %s" % ", ".join(d["fields"]))
        for k, v in d["values"].items():
            print("   %s: %s" % (k, json.dumps(v, ensure_ascii=False, sort_keys=False) if isinstance(v, dict) else v))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
