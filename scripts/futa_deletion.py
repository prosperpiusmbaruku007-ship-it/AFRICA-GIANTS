# -*- coding: utf-8 -*-
"""THE FUTA DELETION LIST, ON THIS MACHINE (founder, 2026-12-06): a participant who sent FUTA is deleted from OUR RECORDS and from FUTURE TRAINING DATA. Two enforcement points live here, one pure module:

  (a) LOCAL BACKUPS. `scripts/backup_dicts_local.py` writes participant text to `scratch/backups/<stamp>/` (git-ignored, never uploaded). FUTA used to stop at the Modal stores, so a backup kept the text.
      Now `scripts/futa_sync.py` reads the permanent deletion list from Modal (hashes only, `chike-futa-deletions-kv`), merges it into the local list, and PURGES every backup folder: every entry whose key or
      value mentions a deleted hash is removed, the manifest (count and sha256) is rewritten and the backup is read back and verified; each purge is LOGGED (counts only: never a hash, a number or text).
  (b) TRAINING PATHS. Every code path that turns text into a training row calls `filter_rows`: a row that carries a participant hash on the list never enters training, and if participant rows exist while the
      list is MISSING or unreadable the path REFUSES (fail closed: "no list" must never read as "nobody deleted").

The list holds salted sender hashes and dates, nothing else (like the ACHA blocklist). It only grows: nothing here removes an entry. Pure functions plus plain-file I/O; no Modal import, no import-time side effects (R40).
"""
import hashlib
import io
import json
import os
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
LIST_ENV = "CHIKE_FUTA_LIST"
LOG_ENV = "CHIKE_FUTA_PURGE_LOG"
PARTICIPANT_KEYS = ("participant_hash", "sender_hash")          # provenance fields a participant-derived training row may carry
PARTICIPANT_LIST_KEYS = ("participant_hashes", "sender_hashes")


class DeletionListMissing(RuntimeError):
    """Participant rows exist and the deletion list is missing or unreadable: refuse, never guess."""


def default_list_path():
    return os.environ.get(LIST_ENV) or os.path.join(REPO, "scratch", "futa", "deletion_list.json")


def default_log_path():
    return os.environ.get(LOG_ENV) or os.path.join(REPO, "scratch", "futa", "purge_log.jsonl")


# ---------------------------------------------------------------- the list
def load_list(path=None):
    """{hash: date} or None when the file does not exist or cannot be read (None is NOT 'empty')."""
    path = path or default_list_path()
    try:
        with io.open(path, encoding="utf-8") as f:
            d = json.load(f)
        return {str(k): str(v) for k, v in d.items()} if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def merge_list(new_entries, path=None):
    """Union the new {hash: date} entries into the local list (atomic replace). MONOTONIC: an existing entry is never removed or changed. Returns the merged dict."""
    path = path or default_list_path()
    cur = load_list(path) or {}
    merged = dict(cur)
    for h, d in (new_entries or {}).items():
        merged.setdefault(str(h), str(d))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, sort_keys=True, indent=1)
    os.replace(tmp, path)
    return merged


# ---------------------------------------------------------------- (a) backups
def entry_mentions(key, value, hashes):
    """True when any deleted hash appears in the entry's key or anywhere in its value (nested). A hash is a long salted digest, so a substring match cannot hit by accident."""
    k = str(key)
    blob = json.dumps(value, ensure_ascii=False, default=str)
    return any(h and (h in k or h in blob) for h in hashes)


def purge_mapping(mapping, hashes):
    """-> (kept mapping, number removed). PURE."""
    kept = {k: v for k, v in mapping.items() if not entry_mentions(k, v, hashes)}
    return kept, len(mapping) - len(kept)


def _json_bytes(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1, default=str).encode("utf-8")      # IDENTICAL to backup_dicts_local._json_bytes, so hashes stay comparable


def purge_backup_dir(out_dir, hashes):
    """Purge one backup folder IN PLACE and re-verify it. -> {store label: removed count}. Idempotent: a second run removes nothing."""
    mpath = os.path.join(out_dir, "manifest.json")
    manifest = json.load(io.open(mpath, encoding="utf-8"))
    removed = {}
    for label, e in manifest["stores"].items():
        if not e.get("exists") or not e.get("file") or e["file"] is None:
            continue
        fpath = os.path.join(out_dir, e["file"])
        data = json.load(io.open(fpath, encoding="utf-8"))
        if isinstance(data, dict):
            kept, n = purge_mapping(data, hashes)
        else:                                                    # a list (the aggregates): remove an element that mentions a hash
            kept = [x for x in data if not entry_mentions("", x, hashes)]
            n = len(data) - len(kept)
        removed[label] = n
        if n:
            raw = _json_bytes(kept)
            with open(fpath, "wb") as f:
                f.write(raw)
            e["count"], e["sha256"] = len(kept), hashlib.sha256(raw).hexdigest()
    if any(removed.values()):
        with open(mpath, "wb") as f:
            f.write(_json_bytes(manifest))
    verify_dir(out_dir)
    return removed


def verify_dir(out_dir):
    manifest = json.load(io.open(os.path.join(out_dir, "manifest.json"), encoding="utf-8"))
    for label, e in manifest["stores"].items():
        if not e.get("exists"):
            continue
        raw = open(os.path.join(out_dir, e["file"]), "rb").read()
        assert hashlib.sha256(raw).hexdigest() == e["sha256"], f"{label}: file hash differs from the manifest"
        assert len(json.loads(raw.decode("utf-8"))) == e["count"], f"{label}: entry count differs from the manifest"
    return True


def purge_all_backups(backups_root, hashes, log_path=None, now=None):
    """Purge every backup folder under `backups_root`. Appends ONE log line per folder that changed: UTC time, folder name, per-store removed counts, how many hashes were on the list.
    The log holds NO hash, NO number and NO text. -> {folder: {store: removed}}."""
    import datetime as dt
    log_path = log_path or default_log_path()
    out = {}
    if not hashes or not os.path.isdir(backups_root):
        return out
    for name in sorted(os.listdir(backups_root)):
        d = os.path.join(backups_root, name)
        if not os.path.isfile(os.path.join(d, "manifest.json")):
            continue
        removed = purge_backup_dir(d, set(hashes))
        out[name] = removed
        if any(removed.values()):
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            with io.open(log_path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"at_utc": (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="seconds"), "backup": name,
                                    "removed": {k: v for k, v in removed.items() if v}, "hashes_on_list": len(hashes)}, ensure_ascii=False) + "\n")
    return out


# ---------------------------------------------------------------- (b) training paths
def row_hashes(row):
    out = []
    for k in PARTICIPANT_KEYS:
        v = row.get(k) if isinstance(row, dict) else None
        if v:
            out.append(str(v))
    for k in PARTICIPANT_LIST_KEYS:
        v = row.get(k) if isinstance(row, dict) else None
        if isinstance(v, (list, tuple)):
            out.extend(str(x) for x in v if x)
    return out


def has_participant_provenance(row):
    return bool(row_hashes(row))


def filter_rows(rows, deleted=None, path=None):
    """The ONE check every training-data path calls. -> (kept rows, number dropped).
    * a row with no participant provenance passes untouched (statements, cards, authored questions);
    * a row with participant provenance is DROPPED when any of its hashes is on the deletion list;
    * if ANY row carries participant provenance and the list is missing/unreadable, raise DeletionListMissing (fail closed)."""
    participant = [r for r in rows if has_participant_provenance(r)]
    if not participant:
        return list(rows), 0
    if deleted is None:
        deleted = load_list(path)
    if deleted is None:
        raise DeletionListMissing("participant rows are present but the FUTA deletion list is missing or unreadable: refusing (run scripts/futa_sync.py)")
    dset = set(deleted)
    kept = [r for r in rows if not (has_participant_provenance(r) and any(h in dset for h in row_hashes(r)))]
    return kept, len(rows) - len(kept)


class ParticipantRowNotCleared(RuntimeError):
    """A training file holds a participant row that is deleted, or that is not marked PII-scrubbed: it must not leave the machine."""


def assert_files_clean(paths, path=None):
    """Before ANY training file is uploaded (Kaggle, Hugging Face are external): scan every JSONL line. A row with participant provenance needs (1) `pii_scrubbed: true` (the scrub of the participant
    pipeline ran) and (2) a hash that is not on the FUTA deletion list; a missing list refuses. Files with no participant rows pass untouched. Returns the number of participant rows seen (0 today)."""
    seen = 0
    deleted = None
    for p in paths:
        with io.open(p, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if not has_participant_provenance(row):
                    continue
                seen += 1
                if row.get("pii_scrubbed") is not True:
                    raise ParticipantRowNotCleared(f"{p}:{n}: a participant row is not marked pii_scrubbed: raw participant text never leaves the machine")
                if deleted is None:
                    deleted = load_list(path)
                    if deleted is None:
                        raise DeletionListMissing("participant rows are present but the FUTA deletion list is missing or unreadable: refusing (run scripts/futa_sync.py)")
                if any(h in deleted for h in row_hashes(row)):
                    raise ParticipantRowNotCleared(f"{p}:{n}: a participant row belongs to a FUTA-deleted participant")
    return seen
