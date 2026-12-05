"""ANSWER CARDS, batch tool and batch 1 (founder's decision 5). The mechanical checks are pure functions, planted here with BAD cards that must each FAIL (a checker that passes everything is inert, R26), a clean
card that must PASS, approvals pinned to the exact card text AND fact, and the batch file itself. Also pinned: NOTHING in product code reads the cards. Planted by scratch/plants_answer_cards.py."""
import copy
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import answer_cards as A  # noqa: E402

FACTS = A.load_facts()
BATCH = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01.json"), encoding="utf-8"))["cards"]
BY_ID = {c["id"]: c for c in BATCH}
CARD = BY_ID["card_001"]                                  # APPROVED (as written, founder 2026-12-04)
DRAFT = {k: v for k, v in BY_ID["card_004"].items() if not k.startswith("approv")}; DRAFT["status"] = "DRAFT"   # card_004 text WITHOUT its approval data: text defects are tested without the approval pins interfering
FACT = FACTS[CARD["fact_key"]]
APPROVED = {"card_001", "card_002", "card_003", "card_004", "card_005", "card_006", "card_007", "card_008", "card_009", "card_010", "card_013", "card_014", "card_015", "card_018", "card_020", "card_011", "card_021", "card_022", "card_012", "card_016", "card_017", "card_019"}


def bad(card=CARD, **kw):
    c = copy.deepcopy(card)
    c.update(kw)
    if "text_sw" in kw:
        c["card_sha256"] = A.sha(kw["text_sw"])
    return A.check_card(c, FACTS[c["fact_key"]])


def test_the_clean_cards_pass_both_an_approved_one_and_a_draft_one():
    assert A.check_card(CARD, FACT) == []
    assert A.check_card(DRAFT, FACTS[DRAFT["fact_key"]]) == []


def test_every_check_fires_on_a_planted_bad_card():
    t = DRAFT["text_sw"]                                  # a DRAFT card: text defects are tested without the approval pins interfering
    cases = {
        "an invented figure": bad(DRAFT, text_sw=t.replace("270,000", "290,000", 1)),
        "a yes/no lead": bad(DRAFT, text_sw="Ndiyo. " + t),
        "a Hapana lead": bad(DRAFT, text_sw="Hapana. " + t),
        "a question": bad(DRAFT, text_sw=t + " Je, inakuhusu?"),
        "a key row": bad(DRAFT, text_sw="paye_bands: " + t),
        "an internal note": bad(DRAFT, text_sw=t + " (si nssf.go.tz)"),
        "a section number": bad(DRAFT, text_sw=t + " (Kifungu 14)"),
        "a Thibitisha sentence": bad(DRAFT, text_sw=t + " Thibitisha na TRA."),
        "too short": bad(DRAFT, text_sw="PAYE ni 8%"),
        "too long": bad(DRAFT, text_sw=t * 6),
        "a stale fact hash": bad(DRAFT, fact_sha256="0" * 64),
        "a wrong card hash": bad(DRAFT, card_sha256="0" * 64),
        "no register": bad(DRAFT, register=None),
        "an unknown register": bad(DRAFT, register="slang"),
        "no authority": bad(DRAFT, authority=""),
        "no churn marking": bad(DRAFT, churn=None),
        "an unknown churn value": bad(DRAFT, churn="sometimes"),
        "a rebuttal 'si asilimia 6'": bad(DRAFT, text_sw=t + " Si asilimia 6."),
        "a rebuttal 'si sahihi'": bad(DRAFT, text_sw=t + " Namba nyingine si sahihi."),
        "history 'hakijawahi'": bad(DRAFT, text_sw=t + " Hakijawahi kuwa asilimia 14."),
        "history 'ilishusha'": bad(DRAFT, text_sw=t + " Sheria ilishusha kiwango."),
        "history 'ilikuwa'": bad(DRAFT, text_sw=t + " Kiwango ilikuwa kikubwa."),
        "history 'hakijabadilika'": bad(DRAFT, text_sw=t + " Hakijabadilika tangu 2015."),
    }
    inert = [k for k, v in cases.items() if not v]
    assert not inert, f"these planted defects were NOT caught: {inert}"


# ---- approvals are pinned to the exact card text AND the fact ----
def test_an_approved_card_needs_an_approver_a_date_and_pins_that_still_match():
    assert bad(approved_by="") and bad(approved_date=""), "APPROVED without an approver or a date"
    assert bad(approved_card_sha256="0" * 64), "the approval was recorded for different text"
    assert bad(approved_fact_sha256="0" * 64), "the approval was recorded for a different fact"
    assert any("changed after approval" in x for x in bad(text_sw=CARD["text_sw"] + " Kiwango hiki kinatumika."))


def test_editing_an_approved_card_voids_its_approval_loudly_it_is_not_dropped_silently():
    edited = copy.deepcopy(CARD)
    edited["text_sw"] = CARD["text_sw"].replace("3.5", "3.5 ")
    edited["card_sha256"] = A.sha(edited["text_sw"])
    fails = A.check_card(edited, FACT)
    assert any("card changed after approval" in x for x in fails), fails


def test_changing_the_fact_voids_every_approval_pinned_to_it():
    f2 = dict(FACT)
    f2["correct_value"] = str(f2.get("correct_value")) + " (amended)"
    fails = A.check_card(CARD, f2)
    assert any("fact_sha256 does not match" in x for x in fails) and any("different fact" in x for x in fails), fails


def test_a_draft_card_must_carry_no_approval_data_and_an_unknown_status_fails():
    assert bad(DRAFT, approved_by="founder") and bad(DRAFT, approved_card_sha256="x")
    assert bad(DRAFT, status="PENDING") and bad(DRAFT, status="SERVED")


def test_the_approval_command_refuses_a_card_that_fails_the_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "DIR", str(tmp_path))
    texts = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_texts.json"), encoding="utf-8"))
    texts["cards"][0]["text_sw"] = "Ndiyo. " + texts["cards"][0]["text_sw"]
    json.dump(texts, open(tmp_path / "batch_09_texts.json", "w", encoding="utf-8"))
    try:
        A.approve("09", ["card_001"])
    except SystemExit as e:
        assert "REFUSED to approve card_001" in str(e)
    else:
        raise AssertionError("a card that fails the checks was approved")
    assert not (tmp_path / "batch_09_approvals.json").exists()


def test_the_founder_is_recorded_as_the_approver_of_exactly_the_cards_he_approved():
    assert {c["id"] for c in BATCH if c["status"] == "APPROVED"} == APPROVED
    for c in BATCH:
        if c["status"] == "APPROVED":
            assert c["approved_by"] == "founder" and c["approved_date"] == ("2026-12-05" if c["id"] in ("card_011", "card_021") else "2026-12-04")
        else:
            assert not c.get("approved_by") and not c.get("approved_card_sha256")
    ap = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_approvals.json"), encoding="utf-8"))
    assert set(ap) == APPROVED and all(v["by"] == "founder" for v in ap.values())


# ---- the rebuttal rule and its single waiver ----
def test_the_rebuttal_waiver_is_for_card_001_only_and_covers_only_its_own_phrases():
    t = "SDL ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi (Sheria ya Fedha 2023 ilishusha kutoka asilimia 4). Kinahusu waajiri wenye wafanyakazi 10 au zaidi."
    assert A.check_text(t, "card_001") == [], "the approved-as-written parenthetical is waived for card_001"
    assert any("rebuttal or history" in x for x in A.check_text(t, "card_002")), "the same text on any other card fails"
    assert any("rebuttal or history" in x for x in A.check_text(t + " Hakijawahi kubadilika.", "card_001")), "card_001 may not add NEW history"
    assert set(A.WAIVED_REBUTTAL) == {"card_001"}


def test_the_trimmed_cards_state_the_fact_only_and_the_old_rebuttals_are_gone():
    assert BY_ID["card_002"]["text_sw"] == "SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara."
    assert "26,000" not in BY_ID["card_005"]["text_sw"] and "27,000" not in BY_ID["card_005"]["text_sw"] and "si sahihi" not in BY_ID["card_005"]["text_sw"]
    assert "asilimia 6" not in BY_ID["card_008"]["text_sw"] and BY_ID["card_008"]["text_sw"] == "Sehemu ya mwajiri ya NSSF ni asilimia 10 ya mshahara ghafi."
    assert "asilimia 6" not in BY_ID["card_007"]["text_sw"]


# ---- the cards rewritten after the R28 passes ----
def test_card_004_is_in_marginal_form_with_the_three_fixed_amounts_and_the_date_and_source():
    c = BY_ID["card_004"]
    t = c["text_sw"]
    for needle in ("1 Julai 2021", "270,000", "520,000", "760,000", "1,000,000", "TZS 20,000", "TZS 68,000", "TZS 128,000", "asilimia 8", "asilimia 20", "asilimia 25", "asilimia 30", "kinachozidi"):
        assert needle in t, needle
    assert "2025/26" not in t and "2026/27" not in t, "the label is the EFFECTIVE DATE the sources support, never an assumed fiscal year"
    assert "tra.go.tz" in c["primary_source"] and "First Schedule para 1(1)" in c["primary_source"] and "2021-07-01" in str(c["effective_date"]) and "Finance Act 2026" in c["primary_source"]
    assert c["status"] == "APPROVED" and c["approved_by"] == "founder" and c["churn"] == "high"


def test_card_011_follows_the_WCF_page_monthly_gross_earnings_not_the_annual_wording():
    t = BY_ID["card_011"]["text_sw"]
    assert "asilimia 0.5" in t and "kila mwezi" in t and "mapato ghafi" in t and "kila mwaka" not in t and "haukatwi" in t
    assert "ndani ya mwezi mmoja baada ya mwisho wa mwezi husika" in t and "mwezi husika au mwezi unaofuata" not in t, "the exact rule of GN 185/2016 reg 13(3), not the page's vague wording (founder, 2026-12-04)"
    assert "wcf.go.tz/pages/contribution" in BY_ID["card_011"]["primary_source"] and "reg 13(3)" in BY_ID["card_011"]["primary_source"] and "within a period of one month after the end of the month" in BY_ID["card_011"]["primary_source"]


def test_card_012_cites_regulation_9_1_and_says_calendar_days_not_stated_elsewhere():
    c = BY_ID["card_012"]
    assert "siku 30 za kalenda" in c["text_sw"] and "WCR-1" in c["text_sw"]
    assert "regulation 9(1)" in c["primary_source"] and "thirty calendar days" in c["primary_source"] and "stated elsewhere" not in c["primary_source"]


def test_cards_016_and_017_cite_the_amendments_act_and_017_also_the_ELRA_base_text():
    assert "Act No. 4 of 2025" in BY_ID["card_016"]["primary_source"] and "s.8" in BY_ID["card_016"]["primary_source"]
    s17 = BY_ID["card_017"]["primary_source"]
    assert "Act No. 4 of 2025" in s17 and "section 9" in s17 and "ELRA's own text" in s17, "the 2025 Act inserts only the premature words; the base days are the ELRA's"


def test_card_022_is_the_founders_wording_states_18_and_the_16_rule_and_that_TRA_has_not_started_applying_it():
    c = BY_ID["card_022"]
    t = c["text_sw"]
    assert t == ("Kiwango cha VAT Tanzania Bara ni asilimia 18. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki "
                 "ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia.")
    assert "Thibitisha" not in t, "the authority line is appended deterministically; the card never carries the sentence"
    assert c["churn"] == "high" and c["status"] == "APPROVED" and c["approved_by"] == "founder"
    assert "PENDING" in str(c["fact_status"]).upper() and "2 September 2025" in c["primary_source"]


def test_card_020_changed_with_Finance_Act_2026_its_old_approval_is_voided_and_the_NEW_text_is_approved_separately():
    c = BY_ID["card_020"]
    t = c["text_sw"]
    assert c["status"] == "APPROVED" and c["approved_by"] == "founder" and c["approved_date"] == "2026-12-04"
    assert "ajira" in t and "uwekezaji" in t and "siku 15" in t and "siku 7" in t and "Anayeanza biashara" not in t
    v = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_voided.json"), encoding="utf-8"))
    assert set(v) == {"card_020", "card_021"} and "s.72" in v["card_020"]["reason"] and v["card_020"]["voided"] == "2026-12-04" and v["card_021"]["voided"] == "2026-12-05"
    ap = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_approvals.json"), encoding="utf-8"))
    assert "card_020" in ap, "the new text is approved"
    old = {x for k, x in v["card_020"].items() if "sha256" in k}
    new_ = {x for k, x in ap["card_020"].items() if "sha256" in k}
    assert old and new_ and not (old & new_), "the NEW approval is pinned to the NEW text and fact, not the voided ones"
    assert "section 72" in c["primary_source"] and "employment" in c["primary_source"]


def test_every_Finance_Act_driven_card_has_its_Finance_Act_2026_R28_result_recorded_in_its_fact():
    for cid in ("card_001", "card_002", "card_003", "card_004", "card_005", "card_006", "card_020", "card_021", "card_022"):
        f = FACTS[BY_ID[cid]["fact_key"]]
        vb = str(f.get("verified_by"))
        assert "Finance Act 2026" in vb or "Finance Act 2026" in str(f.get("primary_source")), cid
        assert "2026-12-04" in vb, cid
    assert "CHANGED by Finance Act 2026 s.72" in str(FACTS["tin_apply_deadline"]["verified_by"])
    for cid in ("card_001", "card_002", "card_003", "card_005", "card_006"):
        assert "UNCHANGED by Finance Act 2026" in str(FACTS[BY_ID[cid]["fact_key"]]["verified_by"]), cid


def test_card_019_matches_the_four_GN605A_monthly_rates_read_from_the_primary_pdf():
    t = BY_ID["card_019"]["text_sw"]
    for n in ("328,000", "265,000", "160,000", "80,000"):
        assert n in t
    assert "RE-READ 2026-12-04" in str(BY_ID["card_019"]["verified_by"])


# ---- the figures check, the fact check, hashes ----
def test_a_figure_only_in_verified_by_is_weak_not_missing_and_a_figure_nowhere_is_missing():
    fact = {"fact": "kiwango ni 5%", "correct_value": "5%", "primary_source": "x", "effective_date": "2020-01-01", "verified_by": "Finance Act 2019 ilibadilisha"}
    assert A.check_numbers("kiwango ni 5% (2019)", fact) == ([], ["2019"])
    assert A.check_numbers("kiwango ni 9%", fact) == (["9"], [])
    assert A.check_numbers("kiwango ni 5% tangu 2020", fact) == ([], [])


def test_the_fact_must_be_confirmed_and_have_verified_by():
    assert A.check_fact({"status": "LOCKED", "verified_by": "x"})
    assert A.check_fact({"status": "PARTIAL -- x", "verified_by": "x"})
    assert A.check_fact({"status": "HEDGE", "verified_by": "x"})
    assert A.check_fact({"status": "CONFIRMED", "verified_by": ""})
    assert A.check_fact({"status": "CONFIRMED"}) and A.check_fact({"verified_by": "x"}) and A.check_fact(None)
    assert A.check_fact({"status": "CONFIRMED (statute-tier)", "verified_by": "x"}) == [] and A.check_fact({"status": "CORRECTED 2026", "verified_by": "x"}) == []


def test_the_fact_hash_changes_when_any_of_its_three_parts_change():
    base = A.fact_hash(FACT)
    for k in ("fact", "correct_value", "primary_source"):
        f = dict(FACT)
        f[k] = str(f.get(k)) + " x"
        assert A.fact_hash(f) != base, k


# ---- batch 1 ----
def test_batch_1_passes_the_mechanical_checks():
    assert 18 <= len(BATCH) <= 25
    ids = [c["id"] for c in BATCH]
    assert len(set(ids)) == len(ids)
    for c in BATCH:
        assert A.check_card(c, FACTS.get(c["fact_key"])) == [], c["id"]


def test_no_card_is_for_a_fact_without_verified_by_or_outside_the_confirmed_family():
    for c in BATCH:
        f = FACTS[c["fact_key"]]
        assert str(f.get("status")).upper().startswith(A.CONFIRMED_PREFIXES) and str(f.get("verified_by") or "").strip(), c["fact_key"]


def test_the_texts_file_and_the_pinned_file_agree():
    texts = json.load(open(os.path.join(ROOT, "docs", "answer_cards", "batch_01_texts.json"), encoding="utf-8"))["cards"]
    assert [(c["id"], c["fact_key"], c["text_sw"]) for c in texts] == [(c["id"], c["fact_key"], c["text_sw"]) for c in BATCH]


def test_NOTHING_in_product_code_reads_the_answer_cards():
    hits = []
    for base in ("chike", "chike-core", "chike-inference", "chike-whatsapp", "kaggle"):
        for dp, _dn, files in os.walk(os.path.join(ROOT, base)):
            if "__pycache__" in dp:
                continue
            for f in files:
                if f.endswith((".py", ".json")):
                    s = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
                    if "answer_cards" in s or re.search(r"batch_01(?:\.json|\.md|_texts|_approvals)", s):
                        hits.append((base, f))
    # WIRED 2026-12-04 (founder approved the card-serving path; OFF unless CORE_V2_CARD_SENDERS lists a sender). Product code may carry exactly TWO references: the card module (its docstring names the
    # exporter) and the GENERATED file it serves. It must NEVER read the SOURCE batch files (docs/answer_cards/...): the served file is what carries the approvals and pins, and a second reader of the
    # drafts could serve an unapproved card.
    allowed = {("chike", "cards.py"), ("chike", "cards_served.json")}
    assert sorted(hits) == sorted(allowed) or set(hits) <= allowed, f"product code references the answer cards outside the card module and its generated file: {hits}"
    for base, f in hits:
        s = open(next(os.path.join(dp, f) for dp, _dn, fs in os.walk(os.path.join(ROOT, base)) if f in fs and "__pycache__" not in dp), encoding="utf-8", errors="ignore").read()
        assert not re.search(r"batch_01(?:\.json|\.md|_texts|_approvals)", s), f"{f} reads the SOURCE batch files"


def test_the_volatile_cards_are_marked_high_churn_so_they_get_an_R28_current_version_check():
    high = {c["id"] for c in BATCH if c["churn"] == "high"}
    assert high == {"card_004", "card_005", "card_018", "card_019", "card_021", "card_022"}, high
    by_key = {c["fact_key"]: c["churn"] for c in BATCH}
    assert by_key["paye_bands_monthly_2025_26"] == "high" and by_key["domestic_worker_minimum_wage"] == "high" and by_key["vat_registration_threshold"] == "high"
    md = open(os.path.join(ROOT, "docs", "answer_cards", "batch_01.md"), encoding="utf-8").read()
    assert md.count("R28 CURRENT-VERSION CHECK REQUIRED") == 6


def test_R2_records_the_no_rebuttal_no_history_rule_and_the_instrument_wording():
    claude = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
    assert "no rebuttals and no history in cards" in claude.lower() or "no rebuttal and no history" in claude.lower()
    assert "the instrument that sets the figure" in claude
    assert "EVERY ANSWER-CARD BATCH CHECKS THE LATEST FINANCE ACT FIRST" in claude and "public\nnotices page" in claude.replace("\r\n", "\n")


def test_re_pinning_from_the_texts_and_approvals_reproduces_the_committed_batch_file_exactly(tmp_path, monkeypatch):
    import shutil
    for f in ("batch_01_texts.json", "batch_01_approvals.json"):
        shutil.copy(os.path.join(ROOT, "docs", "answer_cards", f), tmp_path / f)
    monkeypatch.setattr(A, "DIR", str(tmp_path))
    A.pin("01")
    again = json.load(open(tmp_path / "batch_01.json", encoding="utf-8"))["cards"]
    assert again == BATCH, "the committed batch_01.json is not what `pin` builds from the texts and the recorded approvals"


def test_an_approval_whose_card_text_moved_stays_on_the_card_and_fails_check_it_is_never_dropped_silently(tmp_path, monkeypatch):
    import shutil
    for f in ("batch_01_texts.json", "batch_01_approvals.json"):
        shutil.copy(os.path.join(ROOT, "docs", "answer_cards", f), tmp_path / f)
    texts = json.load(open(tmp_path / "batch_01_texts.json", encoding="utf-8"))
    for c in texts["cards"]:
        if c["id"] == "card_003":
            c["text_sw"] += " Hii inahusu waajiri wote."
    json.dump(texts, open(tmp_path / "batch_01_texts.json", "w", encoding="utf-8"))
    monkeypatch.setattr(A, "DIR", str(tmp_path))
    A.pin("01")
    cards = {c["id"]: c for c in json.load(open(tmp_path / "batch_01.json", encoding="utf-8"))["cards"]}
    assert cards["card_003"]["status"] == "APPROVED" and A.check_card(cards["card_003"], FACTS[cards["card_003"]["fact_key"]]), "still APPROVED on its card, and check fails it loudly"
    assert A.check("01") == 1


def test_approve_records_the_current_card_and_fact_hashes_the_reviewer_and_the_date(tmp_path, monkeypatch):
    import shutil
    shutil.copy(os.path.join(ROOT, "docs", "answer_cards", "batch_01_texts.json"), tmp_path / "batch_01_texts.json")
    monkeypatch.setattr(A, "DIR", str(tmp_path))
    A.approve("01", ["card_003", "card_006"], by="founder", date="2026-12-04", note="n")
    rec = json.load(open(tmp_path / "batch_01_approvals.json", encoding="utf-8"))
    texts = {c["id"]: c for c in json.load(open(tmp_path / "batch_01_texts.json", encoding="utf-8"))["cards"]}
    assert set(rec) == {"card_003", "card_006"}
    for cid, a in rec.items():
        assert a["card_sha256"] == A.sha(texts[cid]["text_sw"]) and a["fact_sha256"] == A.fact_hash(FACTS[texts[cid]["fact_key"]]) and a["by"] == "founder" and a["date"] == "2026-12-04"
