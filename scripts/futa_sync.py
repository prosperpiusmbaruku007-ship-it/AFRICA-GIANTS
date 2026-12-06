# -*- coding: utf-8 -*-
"""FUTA SYNC (founder, 2026-12-06): make a FUTA deletion real on THIS machine too.

    python scripts/futa_sync.py            # refresh the deletion list from Modal (read-only), then purge EVERY local backup folder and log it
    python scripts/futa_sync.py --offline  # no Modal: apply the existing local list to the backups

Reads the permanent hash-only list `chike-futa-deletions-kv` (written by the FUTA handler BEFORE it purges), merges it into `scratch/futa/deletion_list.json` (monotonic: nothing is ever removed) and purges every
folder under `scratch/backups/` (scripts/futa_deletion.py). Counts only are printed and logged. Nothing here writes to Modal, uploads, or commits; `scratch/` is git-ignored.
`backup_dicts_local.py` runs this after every backup, and a new backup is written already filtered by the local list.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import futa_deletion as FD  # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, ".."))
DICT_NAME = "chike-futa-deletions-kv"


def read_modal_list():
    """{hash: date} from the Modal Dict, or None when the Dict does not exist yet (no FUTA has ever run)."""
    import modal
    try:
        d = modal.Dict.from_name(DICT_NAME)                          # never create_if_missing from here
        return {str(k): str((v or {}).get("date", "")) for k, v in d.items()}
    except modal.exception.NotFoundError:
        return None


def sync(offline=False, backups_root=None, list_path=None, log_path=None, quiet=True, remote=None):
    """-> {'list_size', 'new_entries', 'purged': {folder: {store: n}}}. `remote` lets a test inject the Modal list."""
    backups_root = backups_root or os.path.join(REPO, "scratch", "backups")
    cur = FD.load_list(list_path) or {}
    new = {}
    if not offline:
        got = remote if remote is not None else read_modal_list()
        if got:
            new = {h: d for h, d in got.items() if h not in cur}
    merged = FD.merge_list(new, list_path) if (new or not cur) else cur
    purged = FD.purge_all_backups(backups_root, set(merged), log_path)
    n_removed = sum(n for r in purged.values() for n in r.values())
    if not quiet:
        print(f"FUTA sync: deletion list {len(merged)} hash(es), {len(new)} new; backups checked {len(purged)}, entries purged {n_removed}")
    return {"list_size": len(merged), "new_entries": len(new), "purged": purged}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    r = sync(offline="--offline" in argv, quiet=False)
    return 0 if r is not None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
