# -*- coding: utf-8 -*-
"""THE PAYLOAD GATES FOR AN R15 RAG REGEN — ONE DEFINITION, EXECUTED BY BOTH RUNS.

⛔ WHY THIS FILE EXISTS, AND IT IS A DRY-RUN DEFECT, NOT A GATE DEFECT.

On 2026-10-06 the local dry run (eval/index_quality/dryrun_regen_2026_10_06.py) reported
`VERDICT: SAFE TO RUN` — 0 displacement across 40 committed guards, both new guards hit, 184 -> 184
rows. The Kaggle regen then aborted, on the same commit, on a payload gate:

    [FATAL] brela_foreign_late_filing_penalty ASSERTS the superseded value ['USD 25']

Nothing uploaded, so the gate earned its place. But the founder's question is the one that matters:
how did the dry run pass? **Because it did not execute these gates at all.** It hand-wrote payload
assertions for the two rows whoever wrote it remembered changing, and a third row had moved.

That is R33 in the validator layer: a check authored by the author of the change, scoped to the
change the author had in mind. And it is sharper than a plain omission, because the dry run ALREADY
KNEW not to re-derive the regen's tables — it parses ACCEPTED_AMBIGUOUS and the committed critical
queries straight out of regenerate_rag_e5.py precisely so the two cannot disagree. It applied that
discipline to two tables and hand-wrote the third.

**A dry run that cannot see the gate the real run enforces is not a dry run of that run.** So the
gates moved here, verbatim, and both callers import them:

    kaggle/regenerate_rag_e5.py                      — the real run, on Kaggle
    eval/index_quality/dryrun_regen_2026_10_06.py    — the local dry run

⚠️ THE MOVE IS PURE. Every line below is byte-identical to what ran on Kaggle, including the
commentary, which is the institutional record of four distinct defect classes and one inverted
gate. The only change is that `fact_keys` and `fact_texts_to_embed` arrive as parameters instead of
module globals — asserted by the extractor that performed the move: the block referenced no other
free name.

⚠️ AND THE IMPORT MUST ABORT, NEVER SKIP. This file is now a hard dependency of the regen and is
listed in its SOURCE_FILES. A clone or raw-fetch that lacks it must fail loudly: a regen that
silently runs with no payload gates is the inert-control shape this project keeps finding — the
run would succeed, print nothing missing, and upload whatever it built. R36's lesson in the gate
layer: ask where the control ACTS, not whether it works.
"""
import re


def run_payload_gates(fact_keys, fact_texts_to_embed):
    """Assert the built index carries the payload this regen exists to ship.

    Raises AssertionError / SystemExit on any failure. Returns the number of gates exercised, so a
    caller can refuse a run in which the gate count silently fell to zero.
    """
    _gates_run = 0
    # ── PAYLOAD GATE: is the change THIS RUN EXISTS FOR actually in the built texts? ─────
    # HARD, and hard is defensible here in a way the correction-sync gate below is not. That
    # gate is a LEXICAL match over free text whose own first-run false-positive rate was 7 of 8,
    # so a hard fail there could block a regen over a CORRECT fact (R21: a mechanism that can
    # refuse is expensive to get wrong). This gate asserts an exact string in text THIS REPO
    # AUTHORS, in a row identified by KEY, not by pattern matching. There is no sentence it can
    # misread: either the corrected citation is in the row or it is not.
    #
    # WHY IT EXISTS (2026-09-24). `brela_foreign_late_filing_penalty` said "(Section XII)" for
    # the entire life of the corpus. The fact was corrected 2026-08-31, the training corpus was
    # swept 2026-09-01, CLAUDE.md was fixed -- and the string still shipped, because this row is
    # hand-authored in precompute_rag_embeddings.py and is NOT derived from locked_facts.json.
    # It reached a live user reply on 2026-09-05 (ext_15). THREE standing checks were green on
    # it: check_facts_index_sync (content-shaped -- the USD 25 figure was present),
    # check_rag_index_freshness (time-shaped -- the index HAD been rebuilt after the correction;
    # the string survived a regeneration), and check_correction_sync (blind, because its
    # patterns assumed English word order and this row is Swahili, and because it resolves each
    # fact to its OWN row while the patterns live under a different key).
    #
    # So this is deliberately NOT another general detector. It is a per-run payload assertion:
    # name the exact thing this regen is for and refuse to upload without it. The cost of
    # carrying it forward is one line per shipped correction; the cost of not having it was five
    # weeks of a wrong citation served under three green checks.
    #
    # ⛔⛔ THIS GATE WAS INVERTED ON 2026-10-05, AND IT IS THE MOST IMPORTANT ENTRY IN THIS FILE.
    # As written on 2026-09-24 it asserted `'part xiii' in row` and refused to upload without it.
    # The Companies Act Cap.212 R.E. 2023, read directly (brela.go.tz, HTTP 200, 394pp, 2026-10-04),
    # says `PART XII COMPANIES INCORPORATED OUTSIDE TANZANIA`, ss.437-447. So this gate would have
    # REFUSED TO BUILD THE CORRECTED INDEX and demanded the wrong citation as its entry price.
    #
    # Everything in the paragraph above it is well-reasoned: it is keyed, not lexical; it fails
    # loudly on absence rather than passing by it; it was built in direct response to a real live
    # defect. NONE OF THAT PROTECTED IT, because a control can only be as right as the fact it
    # encodes -- and this one encoded a reversed fact. A better-built gate on a wrong premise is
    # strictly WORSE than a weak one: it has more power to keep the error in place. That is the
    # whole shape of the Part XII reversal in one control.
    #
    # ⚠️ SUBSTRING TRAP, and it is why this uses a regex and not `in`: 'part xii' IS A SUBSTRING OF
    # 'part xiii'. A naive `'part xii' in row.lower()` passes on the STALE text and would have made
    # the inverted gate vacuous in exactly the R20 way -- a check that cannot fail. The `(?!i)`
    # boundary is the same device act_section_12's wrong_patterns already needed for the same reason.
    _XII_KEY = 'brela_foreign_late_filing_penalty'
    if _XII_KEY in fact_keys:
        _xii_row = fact_texts_to_embed[fact_keys.index(_XII_KEY)]
        _stale_xiii = re.search(r'part\s*xiii\b|ss?\.?\s*320\s*[-–]\s*328', _xii_row, re.I)
        assert not _stale_xiii, (
            f'[FATAL] {_XII_KEY} carries the REVERSED citation "Part XIII / ss.320-328":\n'
            f'  {_xii_row}\n'
            f'The Act says PART XII, ss.437-447 (s.437(1), Cap.212 R.E.2023). The clone predates '
            f'the 2026-10-05 reversal, or it was reverted. Refusing to build.')
        assert re.search(r'part\s*xii\b(?!i)', _xii_row, re.I), (
            f'[FATAL] {_XII_KEY} no longer names Part XII:\n  {_xii_row}\n'
            f'The reversed citation is gone but the correct one is missing -- a different defect, '
            f'not a pass.')
        _gates_run += 1
        print(f'[OK] payload gate: {_XII_KEY} carries Part XII, no "Part XIII"/ss.320-328')
    else:
        # NOT a silent skip. If the key is renamed or dropped, this gate stops watching the
        # thing it was built for and must say so rather than passing by absence (R20: a check
        # that cannot fail is worse than the gap it replaced).
        raise SystemExit(
            f'[FATAL] {_XII_KEY} is not in the built fact set at all. Either it was renamed '
            f'(update this gate) or dropped (a regression). A payload gate that silently stops '
            f'applying is exactly the inert-control shape this project keeps finding.')

    # Nothing anywhere else in the built texts may carry the stale citation either -- the row
    # above is the one known instance, not a guarantee it is the only one.
    # INVERTED 2026-10-05 with the gate above. This swept for "Section XII" across every built row
    # and refused to upload if it found any -- i.e. it banned the CORRECT numeral corpus-wide. It now
    # sweeps for the reversed citation instead. Note it never fired in its original form on anything
    # but the one known row, so inverting it loses no coverage.
    _stale = [k for k, t in zip(fact_keys, fact_texts_to_embed)
              if re.search(r'part\s*xiii\b.{0,60}(?:foreign|kigeni)|'
                           r'(?:foreign|kigeni).{0,60}part\s*xiii\b|'
                           r'ss?\.?\s*320\s*[-–]\s*328', t, re.I)]
    assert not _stale, (f'[FATAL] the reversed "Part XIII / ss.320-328" foreign-company citation is '
                        f'still present in: {_stale}. The Act says PART XII, ss.437-447.')
    _gates_run += 1
    print('[OK] payload gate: no row in the built index carries the reversed Part XIII citation')

    # SECOND PAYLOAD IN THIS RUN. 9c43143 (2026-09-05) also reworded `minimum_turnover_tax`, and
    # it has been sitting unshipped since: "kodi ya chini (AMT) ya asilimia 1" was intended as
    # "the MINIMUM tax (AMT), of 1%" but "ya chini ya asilimia 1" is equally the ordinary Swahili
    # for "LESS THAN 1%", and a live reply resolved it the wrong way -- a rate a user could act on
    # wrongly (eval/controls/corporate_domain_live_probe_2026_09_05.json). Gated here for the same
    # reason as the citation above: this regen is the first to carry it, so "did it actually get
    # in" is a question worth answering before upload rather than after a user finds out.
    _AMT_KEY = 'minimum_turnover_tax'
    if _AMT_KEY in fact_keys:
        _amt_row = fact_texts_to_embed[fact_keys.index(_AMT_KEY)]
        assert 'kodi ya chini' not in _amt_row.lower(), (
            f'[FATAL] {_AMT_KEY} still carries the ambiguous "kodi ya chini" gloss, which reads '
            f'as "less than 1%":\n  {_amt_row}')
        assert 'alternative minimum tax' in _amt_row.lower(), (
            f'[FATAL] {_AMT_KEY} no longer names Alternative Minimum Tax:\n  {_amt_row}')
        _gates_run += 1
        print(f'[OK] payload gate: {_AMT_KEY} reworded, ambiguous gloss gone')
    else:
        raise SystemExit(f'[FATAL] {_AMT_KEY} absent from the built fact set -- gate cannot apply.')

    # THIRD PAYLOAD (2026-09-24, ext_31). Carried forward at the stated cost of one line per
    # shipped correction. DIFFERENT DEFECT CLASS FROM THE TWO ABOVE, and that is the point worth
    # noting: both of those shipped a WRONG STRING. This one's fact was entirely CORRECT and
    # still failed, because the served row was the `key: value` fallback -- English-first and
    # LABEL-LED ('OSHA safety officer threshold: Occupational Health and Safety Act Cap.297
    # s.11(1)...'). It measured at BOUNDARY (rank 4-16) for the real user phrasing 'Kiwandani
    # kwetu tuna wafanyakazi zaidi ya ishirini. Ni lazima tuwe na afisa maalum wa usalama
    # kazini?' while the live reply asserted exactly the phrasing the fact's own text forbids.
    #
    # So the gate asserts REACHABILITY-SHAPED content, not correctness: that the row now LEADS
    # with the asker's vocabulary rather than the regulatory label. A payload gate that only ever
    # checked for wrong strings would pass this row in both its broken and its fixed state.
    _OSHA_REP_KEY = 'OSHA_safety_officer_threshold'
    if _OSHA_REP_KEY in fact_keys:
        _rep_row = fact_texts_to_embed[fact_keys.index(_OSHA_REP_KEY)]
        assert not _rep_row.lower().startswith('osha safety officer threshold:'), (
            f'[FATAL] {_OSHA_REP_KEY} is still the label-led `key: value` fallback:\n  '
            f'{_rep_row[:160]}\nThis regen exists to replace it with the ask-aligned Swahili '
            f'text. The clone predates bb2c1ff, or the CONCISE_BILINGUAL_FACTS entry was '
            f'removed.')
        assert _rep_row.lower().startswith('afisa wa usalama kazini'), (
            f'[FATAL] {_OSHA_REP_KEY} no longer LEADS with the asker\'s vocabulary:\n  '
            f'{_rep_row[:160]}\nLeading with the user\'s words is the entire mechanism here '
            f'(the nat_36 lever, rank 17 -> 1). A row that merely CONTAINS them is not the fix.')
        assert 'cap.297' not in _rep_row.lower() and 's.11' not in _rep_row.lower(), (
            f'[FATAL] {_OSHA_REP_KEY} carries a statutory citation in the EMBEDDED text:\n  '
            f'{_rep_row[:160]}\nThe standing rule in precompute_rag_embeddings.py forbids this '
            f'-- folding citations in cost nat_05 ranks 24 -> 59. Citations belong in '
            f'locked_facts.json, which R13 reads directly.')
        assert "NOT a professionally hired/dedicated 'safety officer'" in _rep_row, (
            f'[FATAL] {_OSHA_REP_KEY} lost the ext_31 needle:\n  {_rep_row[:160]}\n'
            f'eval/grounding/bucket_e_reach_probes_014.jsonl matches on that exact substring. '
            f'Dropping it silently breaks the fixture that MEASURED this defect, so the next '
            f'reach run would report on a probe that can no longer resolve.')
        _gates_run += 1
        print(f'[OK] payload gate: {_OSHA_REP_KEY} is ask-aligned, uncited, needle intact')
    else:
        raise SystemExit(
            f'[FATAL] {_OSHA_REP_KEY} absent from the built fact set -- gate cannot apply.')

    # FOURTH PAYLOAD (2026-10-05, rent_wht_rate). A FOURTH DEFECT CLASS, and naming it is the
    # point: the first two shipped a WRONG STRING, the third shipped CORRECT TEXT THAT WAS NEVER
    # REACHED, and this one was NEVER IN THE INDEX AT ALL. Measured, not assumed: the deployed
    # 183-row index contains ZERO rows mentioning pango/rental/rent, so `rent_wht_rate` has been
    # unretrievable for its entire life since being locked in b5bb445 -- the rate engine was fixed
    # (1f32973, 0/5 -> 5/5 natural reach) while the FACT behind it could not be retrieved.
    #
    # The gate asserts presence, ask-alignment and both qualifiers, because the two qualifiers ARE
    # the defect this fact exists to prevent: a residency split that does not exist, and a
    # withholding duty asserted against someone who is not an agent.
    _RENT_KEY = 'rent_wht_rate'
    if _RENT_KEY in fact_keys:
        _rent_row = fact_texts_to_embed[fact_keys.index(_RENT_KEY)]
        assert not _rent_row.lower().startswith('rent wht rate:'), (
            f'[FATAL] {_RENT_KEY} is the label-led `key: value` fallback:\n  {_rent_row[:160]}\n'
            f'This regen exists to ship the ask-led CONCISE entry. The clone predates it, or the '
            f'CONCISE_BILINGUAL_FACTS entry was removed.')
        assert _rent_row.lower().startswith('unalipa pango'), (
            f'[FATAL] {_RENT_KEY} no longer LEADS with the asker\'s vocabulary:\n  '
            f'{_rent_row[:160]}\nThe nat_36 lever is the whole mechanism; a row that merely '
            f'CONTAINS "pango" is not the fix.')
        assert 'hakuna tofauti ya ukaazi kwenye pango' in _rent_row.lower(), (
            f'[FATAL] {_RENT_KEY} lost the no-residency-split clause:\n  {_rent_row[:200]}\n'
            f'That clause is the DEFECT the locked fact exists to prevent (there is no '
            f'resident/non-resident split on rent), and it is the critical-query guard\'s anchor '
            f'-- dropping it breaks the guard too.')
        assert 'wakala wa kuzuia' in _rent_row.lower(), (
            f'[FATAL] {_RENT_KEY} lost the withholding-agent qualifier:\n  {_rent_row[:200]}\n'
            f'Without it the row tells every ordinary payer to withhold 10%, which is wrong and '
            f'is the second defect the locked fact exists to prevent.')
        assert 'cap.332' not in _rent_row.lower() and 'first schedule' not in _rent_row.lower(), (
            f'[FATAL] {_RENT_KEY} carries a statutory citation in the EMBEDDED text:\n  '
            f'{_rent_row[:200]}\nForbidden by the standing rule in precompute_rag_embeddings.py '
            f'-- folding citations in cost nat_05 ranks 24 -> 59.')
        _gates_run += 1
        print(f'[OK] payload gate: {_RENT_KEY} present, ask-led, both qualifiers intact, uncited')
    else:
        raise SystemExit(
            f'[FATAL] {_RENT_KEY} absent from the built fact set -- this regen exists to ADD it, '
            f'so its absence is the whole failure, not a skippable gate.')

    # ── PAYLOAD GATE: THE TWO Cap.50 ROWS THAT WERE WRONG IN THE DEPLOYED INDEX ─────
    # Both of these were LIVE and wrong in the 184-row index this regen replaces, and both are the
    # same shape: locked_facts.json was corrected and the embedded text was not. A retrieval guard
    # cannot catch that -- a row can be reached perfectly and still state the superseded value --
    # so each needs a TEXT gate here as well as its critical query below.
    #
    # ⚠️ THESE GATES MUST CHECK POLARITY, NOT PRESENCE, and the first draft of them did not -- it
    # would have failed on the very rows it was written to protect. BOTH new rows deliberately NAME
    # the superseded value under a negation ('SI TZS 100,000', 'si tarehe 10'), because four training
    # rows assert the old fine and the model therefore carries a prior for it; a retrieved row that
    # merely states the right number competes with that prior, while one that explicitly contradicts
    # the wrong number overrides it. So the superseded figure APPEARING is correct and expected --
    # what must never happen is it appearing as the ASSERTION.
    #
    # A presence gate and a polarity gate are indistinguishable until the protected text contains
    # the thing being banned, and then they are opposites. Same lesson as the citation-attached-to-a-
    # no-threshold-gold limb: no subject or quantity pattern can see polarity, so it has to be
    # checked for directly.
    _NEGATED = r'(?:\bsi\b|\bnot\b|\bsio\b|\bhapana\b)[\s:,]*(?:TZS\s*|USD\s*)?$'
    # ⛔ FIFTH ELEMENT ADDED 2026-10-06: `require_contradiction`.
    #
    # The first four gates all protect rows that DELIBERATELY NAME the superseded value under a
    # negation, because training rows assert the old figure and an explicit contradiction is what
    # overrides that prior. For those, the third assertion below -- "the row must still CONTRADICT the
    # old value" -- is load-bearing: it stops a tidy-up silently deleting the override.
    #
    # The BRELA fee rows added today are not all like that, and forcing them to be would have been
    # the wrong call in two directions at once:
    #   * `company_registration_ladder` never mentioned 440,000 or 300,000 as wrong -- it simply
    #     stated them as right. There is no prior to override, and the row is ALREADY LONG (nine
    #     bands). Adding "SI TZS 440,000" would lengthen a row whose rank is measured (nat_34's
    #     displacement guard), and the row-57 measurement showed length is what costs rank, not
    #     correctness. So: presence-ban only, no contradiction required.
    #   * `brela_filing_fees` DOES carry the contradiction ("SI USD 220 na SI USD 25"), because the
    #     USD figures were live in the deployed index and were the live wrong answer on ext_15.
    #
    # Demanding a contradiction clause everywhere would have been R20's vacuous-fix shape in reverse:
    # a uniform rule inserted because it is uniform, costing rank on a row that needed nothing.
    for _k, _must_not, _must, _require_contradiction, _why in [
        ('fine_limit',
         r'one\s+hundred\s+thousand|laki\s+moja|100[,.]?000(?![,.\d])',
         r'10,000,000|milioni\s+kumi',
         True,
         'Cap.50 R.E.2023 s.76(1) reads "ten million shillings". TZS 100,000 is R.E.2015 s.72(1) '
         '-- superseded, and it was row 159 of the deployed index, understated 100x.'),
        ('nssf_payment_deadline',
         # `tarehe 10`, NOT `ifikapo tarehe 10` -- the ban pattern must match the CLAIM (the date),
         # not the one phrasing the replaced row happened to use. Caught in the dry run: the longer
         # form reported "does not contradict it" on a row reading "si tarehe 10".
         r'tarehe\s+10\b|the\s+10th',
         r'mwezi\s+mmoja',
         True,
         'Cap.50 R.E.2023 s.14(1): "within one month after the end of the month in respect of '
         'which the contributions are due and payable". The 10th appears in NO source -- the '
         'fact\'s own verified_by says so -- and was row 63 of the deployed index.'),
        # Added 2026-10-06. Row 57 asserted a FABRICATED TZS 11,000,000 EFD turnover threshold for
        # five and a half weeks after the 2026-08-29 re-verification found it invented -- while the
        # critical query above DEMANDED that figure be retrievable, and the comment above the row
        # told maintainers not to change it. Three things defending one fabrication.
        # REVERSED 2026-12-07 (founder; R28 reversal, R37): TRA's own current guidance (three documents, capture 2026-12-07) sets the EFD line at TZS 11,000,000 of annual turnover for a person not registered for VAT; VAT-registered use EFD always.
        # The gate that banned 11,000,000 and demanded 'haina kizingiti' (2026-10-06) read the Act alone; it now demands the 11,000,000 line and bans the superseded 'no threshold' wording and the older TZS 14,000,000.
        ('efd_threshold_tzs_11m',
         r'haina\s+kizingiti|hakuna\s+kizingiti|14[,.]?000[,.]?000',
         r'11,000,000.*maduka ya dawa',
         False,
         'TRA EFD/VFD page (capture 2026-12-07, sha256 b8c63ba2...): turnover of TZS 11,000,000 or above issues a fiscal receipt; TRA E-Fiscal Devices page (sha256 820dfdaf...): second phase also lists prime-area traders (rent payable) and selected sectors (pharmacies, bars, petrol stations, ...). The manual receipt in duplicate is stated ONLY for the leftover group (not VAT-registered, not listed, below TZS 11,000,000), from the At a Glance 2025/26 guide p.17 (founder 2026-12-08). '
         'The Act (s.44) and GN 101/2016 carry no figure; the Commissioner General s.44(2) list is unlocated. TZS 14,000,000 is in older sources only.'),
        ('efd_not_every_business',
         r'bila\s+kujali\s+kiasi|hakuna\s+kizingiti',
         r'11,000,000.*maduka ya dawa',
         False,
         'Same sources: a person registered for VAT uses EFD always; one not registered uses it at TZS 11,000,000 or more of annual turnover or when listed by TRA (prime areas, selected sectors). The manual receipt is stated only for the leftover group (founder 2026-12-08, At a Glance 2025/26 p.17).'),
        # ── BRELA REPLACED ITS PUBLISHED FEE SCHEDULE, 2026-10-06 ──────────────────────
        # Not a correction of a misreading: BRELA's own 'Ada za Kampuni' page changed between two
        # dated, hashed captures (brela_ada_kampuni_v2.html sha256 cb1353fc..., 2026-06-30 ->
        # brela_ada_kampuni_20261006T140442Z.html sha256 8d5543ac..., 2026-10-06T14:04:42Z). The
        # whole foreign-company block moved from USD into TZS, the share-capital table went from five
        # bands to nine, and several local fees moved. R29 mode 3 -- the June figures were correct as
        # at their own date, which is why the gold row ext_15 is STALE rather than the model wrong.
        #
        # Rows 181 and 182 of the deployed index are serving USD 220 / USD 25 / 440,000 / 300,000.
        ('brela_filing_fees',
         r'USD\s*220|USD\s*25\b',
         r'faini ya kuchelewa TZS 70,000',
         True,
         'BRELA fee schedule items 15(ii)/(iii)/(iv) now read 600,000/600,000/70,000 in SHILLINGS. '
         'This group passage was the live source of the USD figures. The contradiction clause IS '
         'required here: the USD values were live in the deployed index and were the figure ext_15 '
         'was scored against, so a trained prior for them exists.'),
        ('company_registration_ladder',
         r'(?<![\d,])440,000(?![\d,])|(?<![\d,])300,000(?![\d,])',
         r'hadi TZS 100,000,000 ni TZS 400,000',
         False,
         'BRELA fee schedule item 1 now has NINE bands: the old open-ended "above TZS 50,000,000 = '
         '440,000" became 50M-100M = 400,000 with four bands above it, and item 2 (no share capital) '
         'went 300,000 -> 500,000. require_contradiction is FALSE on purpose -- this row never named '
         'those figures as wrong, so there is no override to preserve, and it is already nine bands '
         'long where length is what costs rank (the row-57 measurement).'),
        ('brela_foreign_late_filing_penalty',
         r'USD\s*25\b|Dola\s*za\s*Kimarekani\s*25',
         r'TZS\s*70,000',
         False,
         'The standalone row for this fact. Its PINNED needle in check_facts_index_sync used to be '
         '"faini ni USD 25 kwa kila mwezi" -- a pin REQUIRING the superseded figure -- and was '
         're-pinned pending_r15 today after scripts/check_anchor_provenance.py caught it. '
         'require_contradiction is FALSE: this CONCISE row states the current figure plainly and the '
         'group passage above carries the explicit USD contradiction for the trained prior.'),
    ]:
        assert _k in fact_keys, (
            f'[FATAL] {_k} absent from the built fact set -- it was present in the 184-row index '
            f'this regen replaces, so its disappearance is a defect, not a skippable gate.')
        _row = fact_texts_to_embed[fact_keys.index(_k)]
        _asserted = [m.group(0) for m in re.finditer(_must_not, _row, re.I)
                     if not re.search(_NEGATED, _row[max(0, m.start() - 14):m.start()], re.I)]
        assert not _asserted, (
            f'[FATAL] {_k} ASSERTS the superseded value {_asserted!r} (not under a negation):\n'
            f'  {_row}\n{_why}\nThis gate exists so the correction cannot silently revert.')
        assert re.search(_must, _row, re.I), (
            f'[FATAL] {_k} does not state the current value:\n  {_row}\n{_why}')
        # And the negation device itself is asserted, so a future "tidy-up" that simply deletes the
        # "SI TZS 100,000" clause fails here rather than quietly weakening the override.
        if _require_contradiction:
            assert re.search(_must_not, _row, re.I), (
                f'[FATAL] {_k} no longer CONTRADICTS the superseded value at all:\n  {_row}\n'
                f'The explicit contradiction is deliberate -- it is what overrides the trained prior '
                f'from the rows that assert the old value. Stating the right number is not enough.')
        elif re.search(_must_not, _row, re.I):
            # NOT an error: the ban above already proved it is not ASSERTED. Printed rather than
            # silent so a row that GROWS a contradiction clause is visible -- the opposite direction
            # from the one the assertion guards, and equally worth seeing.
            print(f'[note] payload gate: {_k} mentions the superseded value under a negation; no '
                  f'contradiction clause was required for this row.')
        _gates_run += 1
        print(f'[OK] payload gate: {_k} states the current value and contradicts the superseded '
              f'one (polarity-checked, not presence-checked)')
    # ── PAYLOAD GATE (2026-12-04): the TIN duty covers EMPLOYMENT and INVESTMENT, not only a business start ──
    # Finance Act 2026 s.72 substituted Tax Administration Act s.22(1). The served row said "Anayeanza biashara" (a
    # business start only) after the law changed, a live wrong answer. A presence check is correct here: the row must
    # STATE the new scope, and nothing legitimate quotes the old business-only phrase (it is not a superseded FIGURE
    # that a correction names in order to reject it, so the mention-vs-assertion hazard of the gates above does not apply).
    _k = 'tin_apply_deadline'
    assert _k in fact_keys, f'[FATAL] payload gate: {_k} is not in the built fact keys'
    _row = fact_texts_to_embed[fact_keys.index(_k)]
    assert 'ajira' in _row and 'uwekezaji' in _row and 'siku 15' in _row, (
        f'[FATAL] {_k} does not state that the 15-day TIN duty covers employment and investment (Finance Act 2026 s.72):\n  {_row}')
    assert 'Anayeanza biashara aombe' not in _row, (
        f'[FATAL] {_k} still carries the superseded business-only wording:\n  {_row}')
    _gates_run += 1
    print(f'[OK] payload gate: {_k} states employment, business or investment (Finance Act 2026 s.72)')
    # ── PAYLOAD GATES (2026-12-05): four rows revised in place; each must STATE the primary-source claim and must not carry the superseded wording ──
    # Presence checks are correct for the same reason as the TIN gate: none of the superseded phrases below is a figure that a correction names in order to reject it
    # (the new rows contain none of them at all), so the mention-vs-assertion hazard of the gates above does not apply.
    for _k, _needles, _banned, _why in (
        ('objection_extension_statutory_right', ('haki ya kisheria', 'siku 30', 'Kamishna Mkuu'), ('before expiry', 'siku 7 kabla'),
         'TAA s.62(2)-(3): a reasonable ground may apply and the Commissioner General, once satisfied, shall grant; the Act has NO "apply within 7 days before expiry"'),
        ('brela_share_transfer_legal_effect', ('siku 28', 'Msajili', 'cheti cha kibali cha kodi'), ('lack legal effect', 'hana nguvu', 'batili'),
         'Companies Act s.86: notify the Registrar within 28 days, attaching a tax clearance certificate; the "may lack legal effect against third parties" claim has no primary source'),
        ('wcf_new_employer_registration', ('siku 30 za kalenda', 'WCR-1', 'GN 185/2016'), ('hiring their first employee',),
         'GN 185/2016 reg.9(1): thirty CALENDAR days from recruitment of the first employee, Form WCR-1'),
        ('paye_bands_monthly_2025_26', ('KIASI KINACHOZIDI', 'TZS 20,000 + 20%', 'TZS 68,000 + 25%', 'TZS 128,000 + 30%'), ('Band 2:', '=8%'),
         'the bands are MARGINAL with base amounts (TRA 2025/26 s.4.0; ITA First Schedule para 1(1)); the old "Band 2: ...=8%" form reads as a flat rate'),
        # 2026-12-06 (founder, statement batch 2 #13 and #15): the Order states no sub-sector count, and item 5(c) groups bars and restaurants with one- and two-star hotels and lodgings.
        # 2026-12-06 (founder, statement batch 2 #4, R28): the served row carried the penalty of the repealed 1997 VAT Act (fine up to TZS 200,000, 2-12 months); the current offence is Tax Administration Act s.103.
        ('vat_late_registration_penalty', ('alama 50 hadi 100', 'alama 100 hadi 200', 'TZS 20,000'), ('TZS 200,000', '2-12 months'),
         'the offence of failing to apply for VAT registration is TAA Cap.438 R.E.2023 s.103(1)(a),(2); one currency point is TZS 20,000 after Finance Act 2024 s.97. RE-PINNED 2026-12-21 (v20, founder-approved) to the Swahili figures of the rewritten row (R44 forbids the section number in served text; the forbids are unchanged): the same check in new wording, not a loosening'),
        # 2026-12-06 (founder item 3, R37): the served row called TZS 175,000 the "floor"; a live reply said the range STARTS at 175,000. The lowest rate is 80,000 (Domestic Work 4(d)).
        ('GN605A_rate_range', ('cha chini kabisa ni TZS 80,000', 'TZS 765,900', 'TZS 175,000 ni kiwango cha kilimo'), ('floor', 'kuanzia TZS 175,000', 'kutoka TZS 175,000'),
         'GN 605A: the lowest monthly rate is TZS 80,000 (Domestic Work item 4(d)); TZS 175,000 is agriculture and the unspecified-sector rate, not the start of the range'),
        # 2026-12-06 (founder: PAYE penalty approved with shilling values; batch-04 rank measurement): the currency point is TZS 20,000 (FA2024 s.97), so 5 points = TZS 100,000 and 15 points = TZS 300,000.
        ('paye_penalty_rate', ('TZS 100,000 kwa mtu binafsi', 'TZS 300,000 kwa kampuni', 'Currency point moja ni TZS 20,000'), ('alama 5', 'alama 15'),
         'Tax Administration Act s.89(2) with the Second Schedule currency point TZS 20,000 (FA2024 s.97): 5 x 20,000 = 100,000 and 15 x 20,000 = 300,000'),
        ('late_return_penalty', ('TZS 100,000 (mtu binafsi)', 'TZS 300,000 (kampuni)', 'currency point moja ni TZS 20,000'), ('alama 5', 'alama 15'),
         'same s.89(2) penalty and the same currency point as paye_penalty_rate'),
        # severance row 214 ranked 7 for 'nikipewa kiinua mgongo nakatwa kodi gani': the colloquial word was absent (eval 2026-12-06, candidate B: ranks 1/1/2/1/1).
        ('severance_pay_income_tax', ('kiinua mgongo', 'asilimia 15', 'PAYE'), ('alama',),
         'Income Tax Act s.7(2)(e): a termination payment is employment income; the colloquial word kiinua mgongo leads the row so the vocabulary of the asker matches'),
        # 2026-12-06 (founder, Zanzibar scope; R28 read of TRA's own pages): individual income tax / PAYE bands are the SAME for Mainland and Zanzibar. A NEW row (224 -> 225) in the pending package (R48).
        ('zanzibar_individual_income_tax_same_bands', ('mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara', 'vilevile', 'TZS 270,000', 'TZS 128,000 + 30%'), ('ZRA', 'tofauti'),
         'TRA Income Tax for Individuals (capture 2026-12-04) prints identical Mainland and Zanzibar PAYE tables; At-a-Glance 2025/26 section 4.0 is one table for both; the row must never send a PAYE question to ZRA'),
        # 2026-12-07 (founder: scope facts as locked facts now): EIGHT NEW rows (225 -> 233) in the pending package (R48). Each gate pins the value and refuses the commonest wrong reading.
        ('vat_exempt_unprocessed_agricultural_produce', ('mifugo hai', 'maziwa ya ng\'ombe na mbuzi', 'unga wa mahindi na wa ngano', 'ambazo hazijasindikwa'), ('asilimia 18',), 'VAT Act Schedule Part I, the livestock and basic agricultural products item'),
        ('vat_exports_zero_rated', ('Asilimia 0 (zero-rated)', 'nje ya Jamhuri ya Muungano', 'duty-free'), ('asilimia 18',), 'VAT Act: goods exported are zero-rated; export means removal to a place outside the United Republic, so Zanzibar is not an export'),
        ('vat_education_services_exempt', ('imesamehewa VAT', 'iliyoidhinishwa na Waziri wa elimu', 'vyuo vikuu'), ('asilimia 18',), 'VAT Act Schedule Part I, the educational services item'),
        ('vat_residential_property_exempt', ('ardhi wazi', 'nyumba ya kuishi', 'TZS 50,000,000', 'miaka miwili'), ('asilimia 18',), 'VAT Act Schedule Part I, the immovable property item'),
        ('vat_insurance_exempt_kinds', ('bima ya maisha na ya afya', 'bima ya fidia ya wafanyakazi', 'bima mtawanyo (reinsurance)', 'Sheria ya Fedha 2025'), ('bima zote',), 'VAT Act Schedule Part I, the intermediary services item; Finance Act 2025 adds reinsurance'),
        ('vat_exempt_education_materials', ('vitabu vilivyochapishwa', 'kamusi', 'ramani', 'mtu mwenye leseni'), ('asilimia 18',), 'VAT Act Schedule Part I, the education material item; Finance Act 2025 narrows newspapers'),
        ('nssf_coverage_scope', ('Sheria inahusu Tanzania Bara', 'waliojiajiri', 'wageni walioajiriwa Tanzania Bara', 'Sheria haisemi kama ni lazima au kwa hiari'), ('ya lazima', 'ya hiari'), 'NSSF Act Part III: the Act applies to ...; it says neither compulsory nor voluntary'),
        ('tin_apply_duty_scope', ('Mtu yeyote', 'siku 15', 'Sheria ya Fedha 2026'), ('raia pekee', 'wageni'), 'Tax Administration Act TIN section as substituted by Finance Act 2026 s.72: a person, no citizenship limb; the row states nothing about non-citizens'),
        # 2026-12-07 (founder: the royalties row is a LIVE wrong answer and ships first): Swahili-first row, FA2026 s.27(c)(i)(aa) deleted the sports-entity limb. It must say 15% and 10%, and name NO separate sports-club rate.
        ('royalties_wht_rate', ('Asilimia 15 kwa wakazi na wasio wakazi', 'filamu, kanda za video na kurekodi sauti ni asilimia 10', 'haina kiwango tofauti tangu 1 Julai 2026'), ('5%', 'five percent', 'asilimia 5 kwa klabu'), 'First Schedule para 4(b) after Finance Act 2026 s.27(c)(i)(aa)'),
        ('company_name_maintenance_fee', ('TZS 50,000', 'utunzaji wa jina la kampuni'), ('kuhifadhi', 'reservation', 'kuhifadhi jina'), 'BRELA item Ada ya utunzaji wa Jina la Kampuni: maintenance, not reservation'),
        # 2026-12-07: seven ELRA rows (TanzLII 14 March 2025), Swahili-first, no section numbers (R44)
        ('elra_application_scope', ('wakiwemo watumishi wa umma', 'Zimamoto na Uokoaji', 'ubaguzi kazini'), ('haiwahusu watumishi wa umma',), 'ELRA Cap.366, TanzLII 14 March 2025: s.2 Application (read in full; amended by Acts 8 of 2021 s.17 and 9 of 2021 s.22)'),
        ('elra_night_work', ('baada ya saa 20:00', 'asilimia 5', 'kabla ya saa 06:00'), ('asilimia 10', 'asilimia 15', 'asilimia 20'), 'ELRA Cap.366, TanzLII 14 March 2025: s.21 Night work (read in full)'),
        ('elra_sick_leave', ('siku 126', 'siku 63', 'nusu mshahara'), ('siku 90', 'siku 180'), 'ELRA Cap.366, TanzLII 14 March 2025: s.33 Sick leave and s.31(1)(b) leave cycle (both read in full)'),
        ('elra_other_paid_leave', ('siku 4', 'mzunguko wa miezi 36', 'kaka au dada'), ('siku 3 za msiba',), 'ELRA Cap.366, TanzLII 14 March 2025: s.35(1)(b) and (2)-(3) (read in full)'),
        ('elra_unpaid_leave', ('siku 30', 'ombi la maandishi', 'makubaliano ya pande mbili'), ('siku 60', 'siku 90'), 'ELRA Cap.366, TanzLII 14 March 2025: s.35A Unpaid leave (added by s.10 of Act 4 of 2025)'),
        ('elra_paid_leave_six_months', ('chini ya miezi 6', 'mfanyakazi wa msimu'), ('miezi 3',), 'ELRA Cap.366, TanzLII 14 March 2025: s.30 Application of this Sub-Part (read in full)'),
        ('elra_unfair_termination_six_months', ('chini ya miezi 6', 'isivyo haki'), ('chini ya miezi 12',), 'ELRA Cap.366, TanzLII 14 March 2025: s.36 Application of this Sub-Part (read in full)'),
        # 2026-12-07 (founder, batch 09; R37, the served rows are stale): minimum_directors omitted the single-shareholder exception the Act states in the same sentence; brela_filing_fees still carried three line items that BRELA's own page (capture 2026-12-05) no longer prints. Both ship in the held package.
        ('minimum_directors', ('wasiopungua wawili', 'kampuni ya mwanahisa mmoja yenye dhima ndogo', 'mkurugenzi mmoja'), ('not been confirmed', 'minimum of 2 directors', 'haijathibitishwa'),
         'Companies Act Cap.212 R.E.2023, the directors section (read directly 2026-12-07): at least two directors, save for a limited single shareholder company, which has one'),
        ('brela_filing_fees', ('TZS 22,000', 'TZS 5,000', 'TZS 30,000', 'TZS 600,000', 'TZS 70,000'), ('66,000', '1,200', 'memorandum', 'stempu', '14B'),
         'BRELA Ada za Kampuni, capture 2026-12-05T19:39:34Z: the memorandum/articles TZS 66,000, stamp TZS 10,000 and Form 14B TZS 1,200 lines are absent; absence is not a value, so the served row asserts none of them'),
        ('GN605A_sector_count', ('sekta 16', 'hakina kiwango kimoja'), ('ndogo 46', 'sekta ndogo'),
         'GN 605A First Schedule lists 16 sectors; the Order does not state a sub-sector count (46 was our count of lettered sub-items, not a figure the Order states)'),
        ('GN605A_key_sector_rates', ('hoteli na nyumba za wageni za nyota moja na mbili', 'TZS 195,000'), ('Hotel bars/restaurants', 'baa za hoteli'),
         'GN 605A Second Schedule item 5(c) groups bars and restaurants with one- and two-star hotels and lodgings; it is not a rate for bars inside hotels'),
        # 2026-12-06 (founder, statement batch 2 #16 and #23, R28 from the TanzLII consolidation eng@2023-12-31): the penalty is s.17(6) with a continuing-offence figure of UP TO TZS 100,000 a day, and the compliance licence is issued every twelve months (the served row said the renewal period is not stated).
        ('OSHA_penalties', ('TZS 1,000,000', 'TZS 5,000,000', 'miezi 12', 'hadi TZS 100,000'), ('additional TZS 100,000', 'Failure to register or obtain'),
         'Cap. 297 s.17(6): fine 1M-5M or up to 12 months or both; a continuing offence is UP TO TZS 100,000 a day, not a flat additional amount'),
        ('osha_licence_renewal_frequency', ('miezi 12', 'kila mwaka'), ('not explicitly stated', 'haijatajwa'),
         'Cap. 297 s.17(3): the compliance licence is issued to the occupier every twelve months; the old HEDGE said the renewal period is not stated'),
        # 2026-12-05 (R37, advisor review of statement batch 2 item 20): the served row said the withheld amount is remitted on the 20th; Finance Act 2026 s.95 made it within 10 days after the end of the tax period.
        ('vat_withholding_certificate_timing', ('si baadaye ya tarehe ambayo VAT inakuwa inalipwa', 'ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi', 'Sheria ya Fedha 2026 Kifungu 95', 'tarehe mbili tofauti'), ('20th', 'remitting the withheld amount', 'tarehe 20'),
         'Finance Act 2026 s.95 replaced VAT Act s.71(5): the withheld VAT is paid within ten days after the end of each tax period from 1 July 2026; the 20th is the return deadline and is not stated in this row. RE-PINNED 2026-12-21 (v20) to the Swahili rewrite of the row (the same four claims, plus the Swahili forbid tarehe 20): the same check in new wording, not a loosening'),
        # 2026-12-10 (stage-2 index-gap read): the GN 487A overview row names the 15 activities in Swahili and says it is not an immigration order; the old English fragment ranked 7 / 2 / 8.
        ('gn487a_nature', ('shughuli 15', 'si masuala ya uhamiaji', 'rejareja na jumla', 'clearing and forwarding', 'Baadhi zina vighairi'), ('Prohibited activity', 'GN487A is a BUSINESS PROHIBITION ORDER'),
         'GN 487A lists 15 prohibited activities; the Swahili-first overview row replaced the English key: value fragment'),
    ):
        assert _k in fact_keys, f'[FATAL] payload gate: {_k} is not in the built fact keys'
        _row = fact_texts_to_embed[fact_keys.index(_k)]
        _missing = [n for n in _needles if n not in _row]
        assert not _missing, f'[FATAL] {_k} does not state {_missing!r}:\n  {_row}\n{_why}'
        _present = [b for b in _banned if b.lower() in _row.lower()]
        assert not _present, f'[FATAL] {_k} still carries the superseded wording {_present!r}:\n  {_row}\n{_why}'
        _gates_run += 1
        print(f'[OK] payload gate: {_k} states the primary-source claim and carries no superseded wording')
    return _gates_run
