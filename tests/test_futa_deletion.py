# -*- coding: utf-8 -*-
"""FUTA IS REAL (founder, 2026-12-06): (a) a participant who sent FUTA is also purged from the LOCAL BACKUPS; (b) a deletion-list check sits in the qwen17 builder and every training-data path, so a FUTA'd
participant's text never enters training. Every limb is planted (R26): a deleted participant AND a kept one, a positive control (an empty list changes nothing), idempotence, a log with no hash/number/text."""
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import backup_dicts_local as BK  # noqa: E402
import futa_deletion as FD  # noqa: E402
import futa_sync as FS  # noqa: E402

HA = hashlib.sha256(b"salt|participant-A").hexdigest()          # the participant who sent FUTA
HA2 = hashlib.sha256(b"salt|participant-A|alias").hexdigest()   # the same person under a second identity form
HB = hashlib.sha256(b"salt|participant-B").hexdigest()          # a participant who did NOT
TEXT_A = "SIRI-YA-A-12345 PAYE ya mshahara wangu ni ngapi"
TEXT_B = "swali la B kuhusu SDL"


def _stores():
    return {
        "review_queue": ("chike-review-queue-kv", [("r-1", {"review_id": "r-1", "sender": "255700000001", "sender_hash": HA, "draft": TEXT_A}), ("r-2", {"review_id": "r-2", "sender": "255700000002", "sender_hash": HB, "draft": TEXT_B})]),
        "transcripts": ("chike-transcripts-kv", [("t-1", {"sender_hash": HA, "question": TEXT_A, "reply": "jibu"}), ("t-2", {"sender_hash": HB, "question": TEXT_B, "reply": "jibu"}), ("t-3", {"sender_hash": HA2, "question": TEXT_A})]),
        "disclosures": ("chike-disclosures-kv", [(HA, {"ts": 1}), (HB, {"ts": 2})]),
        "autosend_claims": ("chike-autosend-kv", [("c-1", {"ts": 1})]),
        "archive_state": ("chike-archive-state-kv", [(f"futa_running:{HA}", {"ts": 1}), ("last", {"ts": 2})]),
        "identity_aliases": ("chike-identity-aliases-kv", [(f"{HA}|{HA2}", "1"), (f"{HB}|{HB[:63]}x", "1")]),
    }


def _make_backup(root, name="20261201T000000Z"):
    out = os.path.join(str(root), name)
    BK.write_backup(_stores(), out, ignored_check=lambda p: True)
    return out


def _all_bytes(d):
    return b"".join(open(os.path.join(d, f), "rb").read() for f in sorted(os.listdir(d)))


# ---------------------------------------------------------------- (a) local backups
def test_a_positive_control_an_empty_deletion_list_changes_nothing(tmp_path):
    out = _make_backup(tmp_path)
    before = _all_bytes(out)
    FD.purge_all_backups(str(tmp_path), set(), log_path=str(tmp_path / "log.jsonl"))
    assert _all_bytes(out) == before                                # the purge is not simply deleting things


def test_futa_purges_the_participant_from_every_store_of_a_local_backup_and_leaves_the_other(tmp_path):
    out = _make_backup(tmp_path)
    assert TEXT_A.encode() in _all_bytes(out) and HA.encode() in _all_bytes(out)      # the plant is really there
    res = FD.purge_all_backups(str(tmp_path), {HA, HA2}, log_path=str(tmp_path / "log.jsonl"))
    raw = _all_bytes(out)
    assert TEXT_A.encode() not in raw and b"SIRI-YA-A-12345" not in raw and b"255700000001" not in raw, "A's text and number are gone from every file"
    assert HA.encode() not in raw and HA2.encode() not in raw
    assert TEXT_B.encode() in raw and HB.encode() in raw and b"255700000002" in raw, "B is untouched"
    assert FD.verify_dir(out) is True and BK.verify_backup(out) is True, "manifest count and sha256 were rewritten and the backup reads back clean"
    removed = res["20261201T000000Z"]
    assert removed["review_queue"] == 1 and removed["transcripts"] == 2 and removed["disclosures"] == 1 and removed["archive_state"] == 1 and removed["identity_aliases"] == 1


def test_the_purge_is_idempotent_and_the_log_holds_counts_only(tmp_path):
    out = _make_backup(tmp_path)
    log = str(tmp_path / "log.jsonl")
    FD.purge_all_backups(str(tmp_path), {HA, HA2}, log_path=log)
    n_lines = len(open(log, encoding="utf-8").read().splitlines())
    again = FD.purge_all_backups(str(tmp_path), {HA, HA2}, log_path=log)
    assert not any(again["20261201T000000Z"].values()) and len(open(log, encoding="utf-8").read().splitlines()) == n_lines == 1, "a second run removes nothing and logs nothing"
    logged = open(log, encoding="utf-8").read()
    for secret in (HA, HA2, TEXT_A, "255700000001", "SIRI"):
        assert secret not in logged, "the log must hold no hash, number or text"
    rec = json.loads(logged.splitlines()[0])
    assert rec["backup"] == "20261201T000000Z" and rec["removed"]["transcripts"] == 2 and rec["hashes_on_list"] == 2


def test_every_existing_backup_folder_is_purged_not_only_the_newest(tmp_path):
    a = _make_backup(tmp_path, "20261201T000000Z")
    b = _make_backup(tmp_path, "20261202T000000Z")
    FD.purge_all_backups(str(tmp_path), {HA, HA2}, log_path=str(tmp_path / "log.jsonl"))
    assert TEXT_A.encode() not in _all_bytes(a) and TEXT_A.encode() not in _all_bytes(b)


def test_the_local_list_only_grows_and_sync_applies_a_remote_list(tmp_path):
    lst = str(tmp_path / "list.json")
    log = str(tmp_path / "log.jsonl")
    root = tmp_path / "bk"
    root.mkdir()
    out = _make_backup(root)
    r = FS.sync(offline=True, backups_root=str(root), list_path=lst, log_path=log, remote=None)
    assert r["list_size"] == 0 and TEXT_A.encode() in _all_bytes(out), "an empty list purges nothing"
    r = FS.sync(backups_root=str(root), list_path=lst, log_path=log, remote={HA: "2026-12-06", HA2: "2026-12-06"})
    assert r["new_entries"] == 2 and r["list_size"] == 2 and TEXT_A.encode() not in _all_bytes(out)
    r = FS.sync(backups_root=str(root), list_path=lst, log_path=log, remote={HB: "2026-12-07"})
    assert r["list_size"] == 3
    FD.merge_list({HA: "9999-01-01"}, lst)                           # a changed date never rewrites an entry
    assert FD.load_list(lst)[HA] == "2026-12-06"
    r = FS.sync(backups_root=str(root), list_path=lst, log_path=log, remote={})
    assert r["list_size"] == 3, "an empty or shorter remote list never shrinks the local list"


def test_a_new_backup_is_written_already_filtered_by_the_local_list(tmp_path, monkeypatch):
    lst = str(tmp_path / "list.json")
    FD.merge_list({HA: "2026-12-06", HA2: "2026-12-06"}, lst)          # the handler records EVERY identity form of the person (_futa_hashes), so the list holds both
    monkeypatch.setenv(FD.LIST_ENV, lst)
    local = FD.load_list()
    filtered = {}
    for label, (name, items) in _stores().items():
        kept, _ = FD.purge_mapping({k: v for k, v in items}, set(local))
        filtered[label] = (name, list(kept.items()))
    out = os.path.join(str(tmp_path), "new")
    BK.write_backup(filtered, out, ignored_check=lambda p: True)
    assert TEXT_A.encode() not in _all_bytes(out) and TEXT_B.encode() in _all_bytes(out)


# ---------------------------------------------------------------- the Modal side and the reply
def test_the_futa_handler_records_the_hashes_before_it_purges_and_never_inside_the_purged_stores():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    body = src[src.index("async def futa_confirm"):]
    assert body.index("FUTA_DELETIONS.put(") < body.index("core.futa_purge(stores"), "the list is written BEFORE the purge: a crash mid-deletion must still leave the person on the list"
    stores = src[src.index("def _futa_stores"):src.index("def _record_alias")]
    assert "FUTA_DELETIONS" not in stores, "the deletion list must SURVIVE a FUTA deletion"
    assert 'FUTA_DELETIONS = modal.Dict.from_name("chike-futa-deletions-kv", create_if_missing=True)' in src
    assert FS.DICT_NAME == "chike-futa-deletions-kv"


def test_the_futa_reply_promises_only_records_and_future_training():
    sys.path.insert(0, os.path.join(REPO, "chike-whatsapp"))
    import handler_core as core
    t = core.FUTA_DONE_TEXT
    assert "zimefutwa kwenye rekodi zetu" in t and "hayatatumika kwenye mafunzo ya baadaye" in t
    assert "simu yako au WhatsApp hayabadiliki" in t, "WhatsApp's own copies are still disclosed"
    assert "mafunzo yaliyopita" not in t and "model" not in t.lower(), "no promise to un-train what was already trained"


# ---------------------------------------------------------------- (b) training paths
def _row(h, text="swali", **kw):
    return {"question": text, "participant_hash": h, **kw}


def test_a_deleted_participants_row_never_enters_training_and_the_others_do():
    rows = [{"question": "authored"}, _row(HA, "A's question"), _row(HB, "B's question"), {"question": "multi", "participant_hashes": [HB, HA2]}]
    kept, n = FD.filter_rows(rows, deleted={HA: "d", HA2: "d"})
    assert n == 2 and [r["question"] for r in kept] == ["authored", "B's question"]


def test_a_missing_list_with_participant_rows_refuses_but_without_participant_rows_it_is_fine(tmp_path):
    with pytest.raises(FD.DeletionListMissing):
        FD.filter_rows([_row(HB)], path=str(tmp_path / "nope.json"))
    kept, n = FD.filter_rows([{"question": "authored"}], path=str(tmp_path / "nope.json"))
    assert n == 0 and len(kept) == 1
    (tmp_path / "bad.json").write_text("not json", encoding="utf-8")
    with pytest.raises(FD.DeletionListMissing):
        FD.filter_rows([_row(HB)], path=str(tmp_path / "bad.json"))               # an unreadable list is not an empty list


def test_the_qwen17_builder_applies_the_list_and_counts_the_drop():
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    src = open(os.path.join(REPO, "scripts", "qwen17", "build_dataset.py"), encoding="utf-8").read()
    body = src[src.index("def build():"):]
    assert "FD.filter_rows(ROWS)" in body and body.index("FD.filter_rows(ROWS)") < body.index("kept, dropped, seen = [], {}, set()")
    assert 'dropped["futa_deleted"]' in body


def test_generate_sft_filters_the_pairs_before_provenance_is_stripped(tmp_path, monkeypatch):
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import generate_sft as G
    d = tmp_path / "pairs"
    d.mkdir()
    rows = [{"question_sw": "swali la mwandishi", "answer_sw": "jibu", "eval_set": False},
            {"question_sw": "swali la A", "answer_sw": "jibu", "eval_set": False, "participant_hash": HA},
            {"question_sw": "swali la B", "answer_sw": "jibu", "eval_set": False, "participant_hash": HB}]
    (d / "pairs.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    lst = str(tmp_path / "list.json")
    FD.merge_list({HA: "2026-12-06"}, lst)
    monkeypatch.setenv(FD.LIST_ENV, lst)
    monkeypatch.setattr(G, "CLEANED_DIRS", [str(d)])
    kept = G.load_all_pairs()
    assert [p["question_sw"] for p in kept] == ["swali la mwandishi", "swali la B"]


def test_a_file_with_a_deleted_or_unscrubbed_participant_row_cannot_be_uploaded(tmp_path):
    lst = str(tmp_path / "list.json")
    FD.merge_list({HA: "2026-12-06"}, lst)
    clean = tmp_path / "clean.jsonl"
    clean.write_text(json.dumps({"instruction": "q", "output": "a"}) + "\n", encoding="utf-8")
    assert FD.assert_files_clean([str(clean)], path=lst) == 0
    raw = tmp_path / "raw.jsonl"
    raw.write_text(json.dumps(_row(HB)) + "\n", encoding="utf-8")
    with pytest.raises(FD.ParticipantRowNotCleared):                                   # not scrubbed: raw participant text never leaves the machine
        FD.assert_files_clean([str(raw)], path=lst)
    scrubbed_deleted = tmp_path / "sd.jsonl"
    scrubbed_deleted.write_text(json.dumps(_row(HA, pii_scrubbed=True)) + "\n", encoding="utf-8")
    with pytest.raises(FD.ParticipantRowNotCleared):
        FD.assert_files_clean([str(scrubbed_deleted)], path=lst)
    ok = tmp_path / "ok.jsonl"
    ok.write_text(json.dumps(_row(HB, pii_scrubbed=True)) + "\n", encoding="utf-8")
    assert FD.assert_files_clean([str(ok)], path=lst) == 1
    with pytest.raises(FD.DeletionListMissing):
        FD.assert_files_clean([str(ok)], path=str(tmp_path / "missing.json"))


# ---------------------------------------------------------------- every training-data path goes through the check
TRAINING_PATHS = ["scripts/qwen17/build_dataset.py", "scripts/generate_sft.py", "scripts/qwen17/build_v18.py", "scripts/qwen17/build_v19.py", "scripts/qwen17/build_v20.py", "scripts/qwen17/build_pilot_v21p.py", "scripts/qwen17/build_pilot_v21p2.py", "scripts/qwen17/build_v21_dataset.py", "scripts/qwen17/build_v22_valid.py"]   # 2026-12-21: build_v20.py calls FD.filter_rows on every new row. 2026-12-16: build_v19.py calls FD.filter_rows on the authored rows (no participant rows exist in v19)
UPLOAD_PATHS = ["scripts/upload_dataset.py", "scripts/hf_clean_upload.py", "scripts/qwen17/make_kaggle_bundle.py", "scripts/qwen17/v21_train_run.py", "scripts/qwen17/v22_train_smoke.py", "scripts/qwen17/v22_train_run.py", "scripts/qwen17/build_v22_dataset.py"]


def _uses_the_check(source, names):
    return "futa_deletion" in source and any(n in source for n in names)


def test_every_training_path_and_every_upload_path_calls_the_deletion_list_check():
    for rel in TRAINING_PATHS:
        assert _uses_the_check(open(os.path.join(REPO, rel), encoding="utf-8").read(), ["filter_rows"]), rel
    for rel in UPLOAD_PATHS:
        assert _uses_the_check(open(os.path.join(REPO, rel), encoding="utf-8").read(), ["assert_files_clean"]), rel


def test_the_path_scanner_is_not_inert():
    assert _uses_the_check("import futa_deletion as FD\nFD.filter_rows(rows)", ["filter_rows"])
    assert not _uses_the_check("rows = load()\nwrite(rows)", ["filter_rows"])
    assert not _uses_the_check("import futa_deletion\n# never calls anything", ["filter_rows"])


def test_a_new_script_that_writes_a_training_jsonl_must_be_registered():
    """Any script that writes `train*.jsonl` / `*_sft.jsonl` must be in TRAINING_PATHS, or be a one-off repair of the AUTHORED corpus (which never carries participant rows)."""
    writers = []
    for root, _d, files in os.walk(os.path.join(REPO, "scripts")):
        for f in files:
            if not f.endswith(".py"):
                continue
            rel = os.path.relpath(os.path.join(root, f), REPO).replace(os.sep, "/")
            src = open(os.path.join(root, f), encoding="utf-8").read()
            if ('"train_sft.jsonl"' in src or "'train_sft.jsonl'" in src or '"train.jsonl"' in src) and ("write(" in src or "json.dump" in src) and "open(" in src:
                writers.append(rel)
    assert set(writers) <= set(TRAINING_PATHS) | {"scripts/qwen17/v22_train_run.py", "scripts/qwen17/build_v22_dataset.py",                      # 2027-01-01: both call assert_files_clean (UPLOAD_PATHS above holds them to it)
                                                  "scripts/qwen17/v22_gates.py", "scripts/qwen17/v22_sample.py", "scripts/qwen17/v22_overlap_guard.py",      # 2027-01-01: these only READ v22's train.jsonl and write hashes, ids and counts
                                                  "scripts/qwen17/v22_train_smoke.py", "scripts/qwen17/train_worker_v22.py", "scripts/qwen17/w6_new_rows_sample.py",   # 2027-01-01: the v22 smoke writes its rows after assert_files_clean; the worker only reads them
                                                                         "scripts/upload_dataset.py", "scripts/hf_clean_upload.py", "scripts/qwen17/outputs.py", "scripts/qwen17/audit_dataset.py", "scripts/qwen17/make_kaggle_bundle.py", "scripts/qwen17/make_kaggle_notebook.py",
                                                                        "scripts/qwen17/v21_wording_scan.py", "scripts/qwen17/v21_g2_round.py", "scripts/qwen17/make_v21_g2_sheets.py", "scripts/qwen17/v21_reserve_fit.py",      # 2026-12-28: v21_reserve_fit.py only READS train.jsonl (to count which existing rows fit the v21 design) and writes one counts JSON
                                                                        "scripts/qwen17/measure_tokens.py", "scripts/qwen17/make_v20_train_cell.py", "scripts/qwen17/pilot_gate.py", "scripts/qwen17/pilot2_gate.py", "scripts/qwen17/make_pilot2_train_cell.py", "scripts/qwen17/make_pilot_armA_abstain_review.py", "scripts/qwen17/make_v21_review_sheets.py", "scripts/qwen17/make_pilot_train_cell.py", "scripts/qwen17/w5_train_classifier_v20.py", "scripts/qwen17/short_prompts.py", "scripts/qwen17/train_worker.py",
                                                                        "scripts/qwen17/requant_calibration.py", "scripts/qwen17/make_requant_notebook.py", "scripts/qwen17/v18_authored.py", "scripts/qwen17/topup_stop_conflicts.py", "scripts/qwen17/v21_register_measure.py", "scripts/qwen17/v20_finish.py", "scripts/qwen17/w6_paraphrase_cell.py",
                                                                        "scripts/qwen17/v21_train_run.py", "scripts/qwen17/train_worker_v21.py", "scripts/qwen17/make_v21_train_cell.py", "scripts/qwen17/w5_train_classifier_v21.py", "scripts/qwen17/make_v21_stage2_sources.py",
                                                                        "scripts/qwen17/w5_train_classifier_v22.py", "scripts/qwen17/make_v22_stage2_sources.py",      # 2027-01-02: the v22 classifier only READS the signed train.jsonl; it writes a classifier and counts
                                                                        # 2026-12-31: diagnose_dev_v21.py only READS train.jsonl (item F counts); it writes one file, v21_dev_diagnosis.json (ids and counts)
                                                                        "scripts/qwen17/diagnose_dev_v21.py",
                                                                            # 2026-12-31: v22_rows.py only READS v21's train.jsonl and writes no file; v22_index_draft.py counts its rows and writes one review sheet
                                                                            "scripts/qwen17/v22_rows.py", "scripts/v22_index_draft.py"} | _AUTHORED_ONLY_REPAIRS      # 2026-12-29: the v21 driver copies the frozen dataset on Kaggle and calls assert_files_clean first (UPLOAD_PATHS); the worker and the cell generator only READ it
                                                                        #      # 2026-12-28: v21_register_measure.py only READS train.jsonl (the unique v17-v20 rows, to measure the register detector) and writes a review sheet, the lexicon and a counts JSON; no training file is written      # 2026-12-12: topup_stop_conflicts.py only READS train.jsonl (to flag old-valid questions that sit in v17 train) and writes one results JSON      # 2026-12-10: these two only READ train.jsonl (a pinned calibration selection and a notebook cell); neither writes a training file      # 2026-12-08 measurement scripts: READ train.jsonl, write only reports and checkpoints (train_worker.py: the Kaggle training process reads the already-filtered bundle); no training data is produced, sorted(set(writers) - set(TRAINING_PATHS))


_AUTHORED_ONLY_REPAIRS = {p for p in (
    "scripts/apply_proposed_repairs_2026_11_17.py", "scripts/correct_corpus_defects.py", "scripts/correct_corpus_defects_v2.py", "scripts/correct_corpus_defects_v9.py", "scripts/propose_tail_conflation_repairs_2026_11_17.py",
    "scripts/quarantine_efd_fabrication_and_quarantine_survivors.py", "scripts/quarantine_licence_31_machi_training_pairs_2026_11_17.py", "scripts/quarantine_paye_annual_statement_31_machi_2026_11_17.py",
    "scripts/quarantine_pkf_issuer_pair_2026_11_17.py", "scripts/quarantine_stale_figures_2026_12_06.py", "scripts/quarantine_voluntary_vat_training_pairs_2026_11_16.py",
    "scripts/quarantine_wcf_accident_trigger_rows_2026_11_16.py", "scripts/repair_annual_return_pair_2026_11_17.py", "scripts/repair_tail_pairs_2026_11_17.py", "scripts/restore_part_xii_quarantine.py")}
