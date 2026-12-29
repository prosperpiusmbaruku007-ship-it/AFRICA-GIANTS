# -*- coding: utf-8 -*-
"""EVERY FIXED GATE KEY RESTS ON A QUOTED LINE OF A PRIMARY SOURCE (founder, 2026-12-29). This reads each source file named in verdicts.json, asserts its edition first (scripts/check_source_editions.assert_edition: the bytes, not the name), and looks for the
quoted words in its text. Needs the gitignored source documents, pdftotext and, for the one Word file, soffice.
    python eval/controls/v21_gate_keys/check_quotes_v21.py            # writes quotes_checked.json
    python eval/controls/v21_gate_keys/check_quotes_v21.py --check    # the record covers the quotes as they are now (no source file needed)
Words are compared as letters and digits only, lower case. The statutes of the Attorney General's office carry a diagonal watermark that breaks lines: a copy without its short stray lines is read as well."""
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(REPO, "data", "source_documents")
VERDICTS, RECORD = os.path.join(HERE, "verdicts.json"), os.path.join(HERE, "quotes_checked.json")


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", s).lower())      # NFKC: a PDF prints "fi" as one joined letter


def texts(path):
    """the ways one file can be read: as extracted, and without watermark lines."""
    if path.endswith(".pdf"):
        t = [subprocess.run(["pdftotext"] + a + [path, "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace") for a in (["-layout"], [])]
    elif path.endswith(".doc"):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["soffice", "-env:UserInstallation=file://" + d + "/p", "--headless", "--convert-to", "txt:Text", "--outdir", d, path], capture_output=True, check=True)
            with io.open(os.path.join(d, os.path.basename(path)[:-4] + ".txt"), encoding="utf-8", errors="replace") as f:
                t = [f.read()]
    else:
        with io.open(path, encoding="utf-8", errors="replace") as f:
            t = [html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", f.read())))]
    clean = ["\n".join(ln for ln in x.splitlines() if len(re.sub(r"\s", "", ln)) > 9 or re.search(r"[;:.)]$", ln.strip()) and re.search("[a-z]{3}", ln)) for x in t]
    return [norm(x) for x in t + clean]


def quotes(v):
    return [(i, q) for i in sorted(v["conflicts"]) for q in v["conflicts"][i].get("quotes", [])]


def digest(v):
    return hashlib.sha256(json.dumps([[i, q["file"], q["edition"], q["sha256"], q["quote"]] for i, q in quotes(v)], ensure_ascii=False).encode("utf-8")).hexdigest()


def find(v, read=texts, assert_edition=None):
    """[(id, file, reason)] of every quote that is NOT in its source."""
    if assert_edition is None:
        sys.path.insert(0, os.path.join(REPO, "scripts"))
        from check_source_editions import assert_edition
    bad, seen = [], {}
    for i, q in quotes(v):
        f = q["file"]
        if f not in seen:
            assert_edition(os.path.join(SRC, f), q["edition"])
            seen[f] = read(os.path.join(SRC, f))
        if len(norm(q["quote"])) < 25 or not any(norm(q["quote"]) in t for t in seen[f]):
            bad.append((i, f, "the quoted words are not in the file"))
    return bad


def main(argv):
    with io.open(VERDICTS, encoding="utf-8") as f:
        v = json.load(f)
    if "--check" in argv:
        with io.open(RECORD, encoding="utf-8") as f:
            r = json.load(f)
        ok = r["quotes_sha256"] == digest(v) and r["found"] == r["quotes"] == len(quotes(v))
        print("OK: all %d quotes were found in their sources" % r["found"] if ok else "STALE: run check_quotes_v21.py beside the source documents")
        return 0 if ok else 1
    bad = find(v)
    for b in bad:
        print("NOT FOUND", *b)
    n = len(quotes(v))
    if not bad:
        with io.open(RECORD, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"what": "every quote of verdicts.json was found in its source file, whose edition and sha256 match data/source_documents/MANIFEST.json", "quotes": n, "found": n, "files": sorted({q["file"] for _i, q in quotes(v)}), "quotes_sha256": digest(v)}, ensure_ascii=False, indent=1) + "\n")
    print("%d quotes, %d not found" % (n, len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
