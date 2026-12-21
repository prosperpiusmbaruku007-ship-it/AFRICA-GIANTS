# -*- coding: utf-8 -*-
"""v20 index package (founder-approved 2026-12-20/21): the ONE batched regen package of R48.

    python scripts/v20_index_rows.py                       # (re)write scripts/v20_index_rows.json from the approved notes (deterministic)
    python scripts/v20_index_rows.py --check               # fail if the JSON is not what the approved notes say
    python scripts/v20_index_rows.py --apply-locked-facts  # append the 21 new W3 keys to scripts/locked_facts.json (idempotent; refuses to touch an existing key, R27)

What it carries (all founder-approved, each text pinned by sha256 in docs/answer_statements/approvals.json, batches 14-20):
  new_rows   21 W3 facts (batch 01: 13, batch 02: 8), APPENDED after every existing row (like v19) so no existing row moves because of them
  rewrites   the W3b rewrites of English key:value rows (batches 03-07: 106) plus the approved wording of rows 95/163/164/165 (batch 00b) + 1 founder-directed draft
             -> they REPLACE the text of an existing key in place (CONCISE_BILINGUAL_FACTS), so they move nothing
  removed    12 keys dropped from the served index (this DOES shift later row numbers; every pin is by key or re-derived by scripts/verify_v20_package.py)
Aliases are RETRIEVAL TEXT ONLY (embedded, never served), exactly like v19.
"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
NOTES = os.path.join(REPO, "docs", "answer_statements")
OUT = os.path.join(HERE, "v20_index_rows.json")
LOCKED = os.path.join(HERE, "locked_facts.json")

# (approvals batch, file, name of the dict inside it, new-fact batch label)
NEW_SOURCES = [("14", "v20_batch_01_approved_statements.json", "statements", "v20_batch_01", 13),
               ("15", "v20_batch_02_approved_statements.json", "statements", "v20_batch_02", 8)]
REWRITE_SOURCES = [("16", "v20_batch_03_approved_rewrites.json", 20), ("17", "v20_batch_04_approved_rewrites.json", 17),
                   ("18", "v20_batch_05_approved_rewrites.json", 20), ("19", "v20_batch_06_approved_rewrites.json", 17),
                   ("20", "v20_batch_07_approved_rewrites.json", 30)]
# the two WCF rows of batch 04 (#18, #19) were approved with batch 05; their pins are in approvals batch 17
WCF_ROWS_FILE = "v20_batch_05_approved_rewrites.json"

# batch 00b, founder-approved 2026-12-20 (docs/answer_statements/v20_batch_00b_wording_for_approval_2026_12_20.md + docs/regen_pending.md): in-place wording of four served Swahili rows
ROW_WORDING = {
    "efd_tra_closure_authority": "Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi alama 200 (TZS 4,000,000); au kifungo kisichozidi miaka 3, au vyote viwili (Sheria ya Usimamizi wa Kodi, kama ilivyorekebishwa na Sheria ya Fedha 2024).",
    "paye_bands_with_examples": "Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.",
    "sdl_calculation_example": "Mfano wa hesabu ya SDL (kwa mwajiri mwenye wafanyakazi 10 au zaidi): mfanyakazi mmoja mwenye mshahara TZS 600,000: SDL = asilimia 3.5 × TZS 600,000 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo: 12 × TZS 21,000 = TZS 252,000 jumla.",
    # 2026-12-21, founder-DIRECTED draft (the third MIXED row of the W1c list, missed by the English-fallback scan): same meaning as the served row. Shown to the founder with its gate re-pin; NOT pinned in approvals.json until he reviews it.
    "vat_withholding_certificate_timing": "Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa inalipwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, kuanzia 1 Julai 2026 (Sheria ya Fedha 2026 Kifungu 95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.",
    "nssf_calculation_example": "Mfano wa hesabu ya NSSF: kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Kwa kila mfanyakazi, NSSF ni asilimia 20 ya mshahara wake = TZS 120,000, yaani asilimia 10 ya mwajiri (TZS 60,000) na asilimia 10 ya mfanyakazi (TZS 60,000); zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.",
}
# keys dropped from the served index (founder decisions 2026-12-20/21). Their locked facts stay (the checkers know them as `removed_v20`).
REMOVED = [
    "brela_partnership_registration", "gn487a_transitional_provision",            # unsourced claim; replaced by the approved gn487a_licensing_authority_no_issue_renew
    "_unresolved_items", "brave_search_blocked_tanzania", "BRELA_fees_hedge",      # non-fact notes
    "course_fee", "minimum_contribution_months_health_insurance",                  # unverified remarks
    "paye_all_bands_sequence",                                                      # duplicate of the approved paye_bands_monthly_2025_26
    "beneficial_owner_information_penalty_maximum", "trademark_renewal_period",    # unsourced / unconfirmed (C12, C13)
    "gn487a_salon_exception",                                                       # duplicate of gn487a_prohibited_activity_4
    "council_service_levy_non_corporate_conflict",                                  # superseded by two approved statements already served
    "vat_registration_threshold",                                                   # 2026-12-21 (founder, after the Kaggle run of 428ba2a): INDEX-ONLY removal; near-duplicate of its two split rows (self-retrieval 0.960), citation carried by them
]


def _read(name):
    with io.open(os.path.join(NOTES, name), encoding="utf-8") as f:
        return json.load(f)


def _sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def build():
    ap = _read("approvals.json")
    new_rows, rewrites = {}, {}
    for b, fn, dkey, label, expect in NEW_SOURCES:
        d = _read(fn)[dkey]
        items = {k: v for k, v in d.items() if not str(v.get("status", "")).startswith("REJECTED")}
        assert len(items) == expect, (fn, len(items), expect)
        for k, v in items.items():
            rec = ap[b][k]
            assert rec["text_sha256"] == _sha(v["statement"]), "approved text moved after approval: " + k
            assert k not in new_rows
            new_rows[k] = {"batch": label, "text": v["statement"], "aliases": v["aliases"], "source": v["source"], "note": v.get("note", "")}
    # 2026-12-21 (founder): R15 lead revision of a NEW row (batch 23): the served text of the key replaces its batch-14 text; the body is word for word.
    for k, t in _read("v20_founder_revisions_2026_12_21.json").get("new_row_texts", {}).items():
        assert k in new_rows and ap["23"][k]["text_sha256"] == _sha(t), "new-row revision moved after approval: " + k
        assert t.split("? ", 1)[1] == new_rows[k]["text"].split("? ", 1)[1], "the body must stay word for word"
        new_rows[k]["text"] = t
    # 2026-12-21 (founder): retrieval-only alias supplement (never served), pinned in approvals.json batch 22
    sup = _read("v20_alias_supplement_2026_12_21.json")["rows"]
    for k, al in sup.items():
        assert k in new_rows, k
        assert ap["22"][k]["text_sha256"] == _sha("; ".join(al)), "alias supplement moved after approval: " + k
        new_rows[k]["aliases"] = list(new_rows[k]["aliases"]) + [a for a in al if a not in new_rows[k]["aliases"]]
    for b, fn, expect in REWRITE_SOURCES:
        d = _read(fn)
        rows = d["rows"]
        assert len(rows) == expect, (fn, len(rows), expect)
        for k, v in rows.items():
            rec = ap[b][k]
            assert rec["text_sha256"] == _sha(v["statement"]), "approved text moved after approval: " + k
            assert k not in rewrites, "duplicate rewrite " + k
            rewrites[k] = v["statement"]
    for k, v in _read(WCF_ROWS_FILE)["wcf_rows_batch04"].items():
        assert ap["17"][k]["text_sha256"] == _sha(v["statement"]), k
        rewrites[k] = v["statement"]
    assert len(rewrites) == 20 + 19 + 20 + 17 + 30 == 106 and len(new_rows) == 21, (len(rewrites), len(new_rows))
    for k, t in ROW_WORDING.items():
        assert k not in rewrites
        rewrites[k] = t
    # 2026-12-21, after the Kaggle verification failure: founder-signed R15 lead revisions (batch 21). Two of the keys are W3b rewrites whose approved text gains one sentence; three are existing served rows.
    rev = _read("v20_founder_revisions_2026_12_21.json")["texts"]
    for k, t in rev.items():
        assert ap["21"][k]["text_sha256"] == _sha(t), "founder revision moved after approval: " + k
        rewrites[k] = t
    assert ap["21"]["vat_withholding_certificate_timing"]["text_sha256"] == _sha(rewrites["vat_withholding_certificate_timing"]), "vat_withholding_certificate_timing moved after approval"
    # 2026-12-21 (founder): the two split threshold rows carry the citation of the removed vat_registration_threshold (batch 24)
    for k, t in _read("v20_founder_revisions_2026_12_21.json")["split_rows"].items():
        assert ap["24"][k]["text_sha256"] == _sha(t), "split-row text moved after approval: " + k
        rewrites[k] = t
    rewrites.pop("vat_registration_threshold")    # its C4 rewrite (batch 03) is superseded by the index-only removal
    assert not (set(rewrites) & set(new_rows)) and not (set(REMOVED) & set(rewrites)) and not (set(REMOVED) & set(new_rows))
    return {"_what": "GENERATED by scripts/v20_index_rows.py from the founder-approved v20 notes (2026-12-20/21); do not edit. new_rows = W3 statements APPENDED after every existing row; rewrites = in-place text of existing keys (W3b + batch 00b wording); removed = keys dropped from the served index. Aliases are retrieval text only.",
            "counts": {"new_rows": len(new_rows), "rewrites": len(rewrites), "removed": len(REMOVED)},
            "new_rows": new_rows, "rewrites": rewrites, "removed": list(REMOVED)}


def dump(d):
    return json.dumps(d, ensure_ascii=False, indent=1) + "\n"


def entries(d):
    """the locked_facts entries (new keys only, R27: never an existing key)."""
    out = {}
    for k, r in d["new_rows"].items():
        out[k] = {"fact": r["text"], "correct_value": r["text"], "primary_source": r["source"],
                  "verified_by": "Primary text read by Claude Code on 2026-12-20 in the clean fact session (editions asserted in data/source_documents/MANIFEST.json; Finance Acts 2024-2026 read forward from each consolidation, R28/R29); the statement was approved by the founder on 2026-12-20 (docs/answer_statements/approvals.json, batch " + ("14" if r["batch"] == "v20_batch_01" else "15") + ").",
                  "status": "CONFIRMED", "jurisdiction": "mainland", "effective_date": "in force", "verified_as_at": "2026-12-20", "coverage_batch": r["batch"],
                  "_note": "MAINLAND ONLY. " + (r["note"] or "No discrepancy recorded.")}
    return out


def apply_locked_facts():
    d = _read_gen()
    raw = io.open(LOCKED, encoding="utf-8", newline="").read()
    have = json.loads(raw)
    ent = entries(d)
    todo = {k: v for k, v in ent.items() if k not in have}
    clash = [k for k in ent if k in have and have[k].get("coverage_batch") not in ("v20_batch_01", "v20_batch_02")]
    assert not clash, ("refusing to touch an existing key (R27)", clash)
    if not todo:
        print("locked_facts.json already carries the 21 v20 keys")
        return
    nl = "\r\n" if "\r\n" in raw else "\n"
    body = raw.rstrip()
    assert body.endswith("}")
    body = body[:-1].rstrip()
    chunks = []
    for k, v in todo.items():
        blob = json.dumps({k: v}, ensure_ascii=False, indent=2).split("\n")
        chunks.append(nl.join(blob[1:-1]))
    new = body + "," + nl + ("," + nl).join(chunks) + nl + "}" + (nl if raw.endswith("\n") else "")
    json.loads(new)
    io.open(LOCKED, "w", encoding="utf-8", newline="").write(new)
    print("appended", len(todo), "keys to locked_facts.json")


def _read_gen():
    with io.open(OUT, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    d = build()
    if "--check" in sys.argv:
        cur = io.open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != dump(d):
            sys.exit("scripts/v20_index_rows.json is not what the approved notes say: rerun scripts/v20_index_rows.py")
        print("OK:", d["counts"])
    elif "--apply-locked-facts" in sys.argv:
        apply_locked_facts()
    else:
        io.open(OUT, "w", encoding="utf-8", newline="\n").write(dump(d))
        print("wrote", OUT, d["counts"])
