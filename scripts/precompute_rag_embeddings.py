#!/usr/bin/env python3
"""
Rebuild the RAG index from scripts/locked_facts.json (Fix 2 — concise bilingual).

High-stakes facts are embedded as SHORT, Swahili-dominant strings that contain the
value in both Swahili number words and TZS digits. Short text keeps the mean-pooled
embedding close to short Swahili queries (a long English tail dilutes it — that was
why the GN487A 10M penalty sank to rank 8). Bare citations / exemption lists / the
low-value signatory fact are dropped as noise.

build_fact_texts() is importable (used by the dry-run) WITHOUT triggering a rebuild;
embedding + save only runs under `__main__`.

STANDING RULE FOR CONCISE_BILINGUAL_FACTS TEXT (added 2026-08-17, C4 reachability
cycle): do not put effective dates, Act/section citations, or statutory-basis phrasing
("Finance Act 2023", "gross cash emoluments", "effective 1 July 2023") in the embedded
text. Measured directly: folding sdl_rate_2025's citation precision into sdl_rate's
CONCISE text pulled it toward legal-citation-shaped neighbours and away from the
conversational question a real user asks (nat_05 only reached rank 59/217 with that
material included; a version with it stripped reached rank 24; an overfit probe with
it stripped and the query's own tokens echoed reached rank 1 -- see
scratch/factpath_ceiling_and_topk.py). That precision is not lost: it belongs in
locked_facts.json's own fields (verified_by, effective_date, primary_source), which
downstream training-pair generation (R13, generate-from-facts) reads directly and
does not go through this embedding at all. Every future fact will be tempted to
include this material for good reasons (it IS more complete, more auditable) --
resist it here specifically, in the text that gets embedded for retrieval.

Run: python scripts/precompute_rag_embeddings.py
"""
import json
import os
import re
import numpy as np

FACTS_PATH   = 'scripts/locked_facts.json'
OUTPUT_NPY   = 'chike-inference/rag_embeddings.npy'
OUTPUT_TEXTS = 'chike-inference/rag_facts_text.json'
# intfloat/multilingual-e5-base: 768-dim, trained for multilingual retrieval.
# e5 REQUIRES an asymmetric prefix — facts are 'passage: ', queries are 'query: '
# (the query prefix is applied at retrieval time in chike-inference/modal_app.py).
EMBED_MODEL  = 'intfloat/multilingual-e5-base'
E5_PASSAGE_PREFIX = 'passage: '

# --- Concise, Swahili-dominant text for high-stakes facts (SHORT, no long English tail) ---
CONCISE_BILINGUAL_FACTS = {
    # 2026-12-12 coverage batch (founder-approved split of the education-materials statement): the served row IS the approved statement
    'vat_exempt_education_materials_other': 'Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.',
    # 2026-12-12 business-licence batch (founder-approved texts, Mainland only): the served row IS the approved statement
    'business_licence_who_needs': 'Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.',
    'business_licence_one_per_place': 'Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.',
    'business_licence_renewal_tax_clearance': 'Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).',
    'business_licence_late_penalty': 'Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.',
    'business_licence_penalty_trading_without': 'Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa biashara ya kitaifa au kimataifa; au kifungo hadi miaka 2, au vyote viwili.',
    'business_licence_penalty_within_21_days': 'Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.',
    'business_licence_group_a_brela_vs_council': 'Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.',
    'business_licence_fee_paid_where': 'Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.',
    'business_licence_display_inspection': 'Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.',
    'business_licence_eligibility_age_other_permits': 'Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.',
    'council_service_levy_rate_current': 'Ushuru wa huduma wa halmashauri (Tanzania Bara) ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025).',
    'council_service_levy_who_pays_threshold': 'Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kampuni hulipa kwa halmashauri ambako tawi lipo.',
    'council_service_levy_non_corporate_schedule_conflict_current': 'Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma, ingawa kifungu cha msingi kinamtaja pia mtu mwenye leseni ya biashara na mauzo yanayozidi TZS 4,000,000; sheria inagongana. Uliza halmashauri yako na omba jibu kwa maandishi.',
    'council_service_levy_in_lieu_of_produce_cess': 'Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).',
    'council_hotel_levy_rate_current': 'Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.',
    'gn487a_penalty_noncitizen':
        'Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa.',

    # Swahili-first grounding for the phone-repair activity. The 15 prohibited-activity
    # facts are otherwise English-only (key: value fallback) and match Swahili queries
    # only cross-lingually (weak e5 signal) — see PROGRESS.md systemic-gap note. This
    # entry gives activity 3 real same-language tokens (mgeni/kutengeneza/simu) so it
    # wins its own query on grounding, not luck, instead of being displaced by any
    # Swahili-dense GN487A fact. English tail keeps the 'phone'/'activity 3' guard keys.
    'gn487a_prohibited_activity_3':
        'Kutengeneza au ukarabati wa simu na vifaa vya kielektroniki ni shughuli '
        'iliyozuiliwa kwa wasio raia chini ya GN487A. Mgeni hawezi kufanya biashara '
        'ya kutengeneza simu. (Prohibited activity 3: repair of mobile phones and '
        'electronic devices.)',

    'gn487a_penalty_citizen_facilitator':
        'Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3.',

    # Retrieval-targeted restatement of the facilitator penalty using the exact
    # 'kukopesha leseni' collocation. lv_01/fp_01 showed the model overrides the
    # generic 'anayemsaidia mgeni' fact with a parametric 'licensed Tanzanian may
    # operate' prior for THIS phrasing only (2x2 factorial: swapping either the verb
    # or the object alone fixes it). Same TZS 5M/3-month figure — no new claim.
    # NARROWED (v2): the first draft carried generic GN487A-penalty mass
    # (kumsaidia/kukiuka/msaidizi/adhabu/faini prose) that made it a generic Swahili
    # GN487A-penalty magnet — it displaced gn487a_prohibited_activity_3 from the
    # 'Mgeni anaweza kutengeneza simu?' top-3 (caught by the regen verification gate).
    # This version concentrates the embedding centroid on license-transfer (kukopesha/
    # kukodisha/kukabidhi + leseni — tokens absent from every competing fact, so lv_01
    # still wins) and drops the generic penalty/facilitation prose.
    # NARROWED AGAIN (v3): v2 still carried the explicit 'faini ya TZS 5,000,000 au
    # kifungo cha miezi 3' penalty-amount tail. That residual penalty-amount vocabulary
    # made it rank #2 (in top-3) for eval_380's non-citizen-penalty-AMOUNT query
    # ('Faini ya chini kabisa ... asiye raia ... TZS ngapi?'), injecting a SECOND 5M
    # figure alongside the correct 10M non-citizen fact (which is already rank 0). Two
    # 5M facts vs one 10M in context tipped the model to answer 5M — a wrong number
    # (10M->5M gate regression at 19fce68, eval_380). Dropping the figure tail and
    # ending on 'anaadhibiwa kama msaidizi wa mgeni' keeps the kukopesha+leseni
    # collocation (lv_01/eval_213 still retrieves it at rank 0 and stays faithful) while
    # pushing it OUT of eval_380's top-3 (verified rank 3). The 5M figure for eval_213's
    # answer is still available from gn487a_penalty_citizen_facilitator (idx 21).
    'gn487a_license_lending_is_facilitation':
        'Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN487A. '
        'Raia anayekopesha leseni yake kwa mgeni anaadhibiwa kama msaidizi wa mgeni.',

    # Swahili grounding for the marriage-exemption fact. Like the 15 prohibited-activity
    # facts, gn487a_marriage_no_exemption was English-only (key:value fallback) — it
    # ranked ~5 (outside top-3) for the Swahili marriage query, so eval_175 lost its
    # correct fact and the model deflected to a vague 'apply for citizenship' answer
    # (True->False at 19fce68). This gives it real same-language tokens (kuoa/kuolewa/
    # Mtanzania/msamaha/rejareja) so it wins its own query (verified rank 0), pulled
    # forward from the queued systemic English-only batch because it has a measured
    # gate cost. Same figure-free, action/status statement pattern as activity_3.
    'gn487a_marriage_no_exemption':
        'Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. '
        'Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. '
        'Tafuta ushauri wa wakili wa uhamiaji.',

    # C4 reachability rewrite, round 2 (2026-08-17). The round-1 draft folded in the
    # merged sdl_rate_2025 duplicate's legal-citation precision (effective date, Finance
    # Act reference, "gross cash emoluments") directly into this text and measured WORSE
    # (nat_05 rank 150->59, barely better than baseline) than a version with that material
    # stripped out. STANDING RULE (see module docstring): citation clutter belongs in
    # locked_facts.json's other fields for audit/training-pair generation, never in the
    # embedded CONCISE text -- it pulls the embedding toward legal-citation-shaped
    # neighbours and away from the conversational question a real user asks. This version
    # (lean, "mafunzo" colloquial anchor, word-form + digit-form rate) measured nat_05
    # rank 150->24. Ceiling-tested separately (scratch/factpath_ceiling_and_topk.py): an
    # overfit version of this same row reached rank 1, so the mechanism is real; this
    # text is the readable, general point on that curve, not the maximum.
    'sdl_rate':
        'SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu '
        '(asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.',

    'sdl_employee_threshold':
        'Kizingiti cha SDL: mwajiri mwenye wafanyakazi 10 AU ZAIDI analipa SDL. Mwenye wafanyakazi 10 YUKO NDANI ya kizingiti na analipa SDL. Chini ya 10 (yaani 9 au pungufu) hawalipi SDL.',

    # NOT rewritten this round (2026-08-17). nat_24 targets this row and moved 41->44->37
    # across two rounds of substantially different wording -- flat, unlike nat_05 (same
    # SDL cluster, same rewrite discipline, 150->24). Named as its own finding, not folded
    # into this pass: see PROGRESS "THE THREE FLAT ROWS". Text held at its pre-2026-08-17
    # wording deliberately, pending a ceiling test run ON nat_24 itself rather than on
    # nat_05, to establish whether the mechanism here is even reachable by phrasing.
    'sdl_threshold':
        'Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.',

    # NEW CONTENT (2026-08-17). Consolidates 10 individual exemption_category_* keys
    # (real content, not fragments -- verified by reading each value) that a blanket
    # noise regex (`^exemption_category_`) was previously dropping wholesale. One
    # retrievable Swahili fact instead of 10 English fallback rows that would have
    # recreated the ranking problem this whole cycle exists to fix. The 10 individual
    # keys stay in locked_facts.json for training-pair generation; they are excluded
    # from the RAG index by an explicit, individually-reviewed list in
    # _NOISE_KEYS_REVIEWED below, not by the prefix pattern that swept them up before.
    'sdl_exemption_categories':
        'Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, '
        'wanafunzi wa TaESA, mashamba (wafanyakazi wa kilimo), mamlaka ya maji (vibarua wa miradi); Waziri wa Fedha anaweza kusamehe kwa Gazeti.',

    'sdl_payment_deadline':
        'SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.',

    # 🔴 REWORDED 2026-10-09 BECAUSE THIS ROW INVITED THE DEFECT IT WAS MEANT TO PREVENT.
    #
    # It read: "mwajiri analipa asilimia 10 YA MSHAHARA WA MFANYAKAZI kila mwezi" — "of the
    # EMPLOYEE'S salary". That is true as a statement of the BASE (the 10% is calculated on the
    # employee's gross wage) and it reads in Swahili as a statement of SOURCE (the 10% comes OUT
    # of the employee's wage), which is false and is the opposite of the employer's obligation.
    #
    # eval_086 then served, live in the 2026-10-09 gate: "Kiasi kinachokatwa na mwajiri KWENYE
    # MSHAHARA wa mfanyakazi kwa ajili ya NSSF ni asilimia 10" — the rate right, the party
    # inverted, and close enough to this row's phrasing to be an echo of it rather than an
    # invention. An employer following it deducts 10% from wages unlawfully, ON TOP of the
    # employee's own 10%. The regex scorer passed it on `asilimia 10`.
    #
    # ⛔ THE GENERAL POINT, worth more than this row: a fact can be TRUE and still be the cause
    # of a wrong answer, when its wording is ambiguous in the one dimension the question turns
    # on. The classification pass called eval_086 a MODEL defect because the fact was "in the
    # index"; it was, and the fact was also complicit. "Is the governing fact present?" is not
    # the same question as "does the governing fact say it unambiguously?"
    #
    # BASE and SOURCE are now separated explicitly, and the employee's share is named so the
    # two 10%s cannot be read as one.
    'nssf_employer_rate':
        'NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi '
        'wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa '
        'mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz '
        '(si nssf.or.tz).',

    'nssf_total_rate':
        'NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).',

    # 🔴 CORRECTED 2026-10-05. THIS ROW SAID "ifikapo tarehe 10 ya mwezi unaofuata" -- the 10th
    # -- while its OWN locked fact says s.14(1): "within one month after the end of the month in
    # respect of which the contributions are due and payable", i.e. the end of the following
    # month. The fact's wrong_patterns even guard against the 10th/month-end conflation.
    #
    # AND THIS ROW IS THE "SOMEWHERE ELSE" ITS OWN FACT COULD NOT FIND. nssf_payment_deadline's
    # verified_by, written 2026-09-02, records: 'Neither source mentions a "10th" of the month
    # anywhere -- the prior hedge's "10th vs end of month" conflict traces to somewhere else in
    # the corpus, not to either of these two sources.' It traced to the embedded index row FOR
    # THAT VERY FACT, which nothing was looking at: the fact was grounded, corrected and
    # re-verified in September while the text actually served to users kept the unsourced date.
    # One more arrival point for the one-defect-several-enforcement-points lesson -- the fact and
    # its own index row disagreed for five weeks, in the same direction as the engine/docs split.
    'nssf_payment_deadline':
        'NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. '
        'Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.',

    # 🔴 NEW 2026-10-05, replacing an auto-generated `fine limit: one hundred thousand TZS` row
    # that was LIVE (row 159 of the deployed 184-row index) and understated the ceiling 100x.
    # The old value is a faithful copy of Cap.50 R.E.2015 s.72(1); R.E.2023 s.76(1) reads ten
    # million. See fine_limit.correction_note.
    #
    # THE "SI TZS 100,000" LIMB IS DELIBERATE AND IS THE REASON THIS NEEDS A CONCISE ENTRY AT
    # ALL. Four training rows (sft_shaped_pairs/cleaned_pairs_batch_014.jsonl:693-696) assert
    # the superseded figure, so the model carries a trained prior for it. A retrieved row that
    # merely states the right number competes with that prior; one that CONTRADICTS the wrong
    # number explicitly is what overrides it. Same device as nssf_calculation_example's
    # "SI TZS 120,000" and nssf_employer_rate's "NOT 6%".
    #
    # Per the standing rule above: no Act/section citation in the embedded text. s.76(1) lives
    # in the fact's primary_source/verified_by, which training-pair generation reads directly.
    'fine_limit':
        'Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au '
        'kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho '
        'kimepitwa na wakati.',

    # Its sibling, from the same statutory sentence. Leads with the imprisonment vocabulary
    # (kifungo/jela) rather than the fine, so the two rows win different questions instead of
    # competing for the same one.
    'imprisonment_term_limit':
        'Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi '
        'TZS 10,000,000, au vyote viwili.',

    # Ask-aligned rewrites, 2026-09-03 (R15's topic-alignment lever): both were bare
    # "key: five %" / "key: 100 %" context-free fragments before this, and both were found
    # crowding nat_27's (unrelated VAT-rate query) and/or nat_36's (unrelated EFD-threshold
    # query) post-regen top-3 alongside contribution_rate_emplyees (dropped as noise, see
    # _NOISE_KEYS_REVIEWED) -- the SAME fragment-displacement class the fee-schedule
    # consolidations were built to fix. NOT consolidation candidates the way the fee rows
    # were, though: a fee LADDER is naturally one composite answer ("what are BRELA's fees");
    # these two are independently-askable, unrelated NSSF questions (maternity benefit vs.
    # late-payment penalty) that happen to share only a bare-percentage shape and a source
    # document. Merging them would not address why they crowd unrelated queries -- it would
    # still be a bare-percentage passage. The remedy that already worked on this exact defect
    # shape (sdl_rate, efd_threshold_tzs_11m, nssf_total_rate) is ask-aligned rewriting, not
    # grouping, so that is what is applied here. Values unchanged from locked_facts.json's
    # existing correct_value -- no new claims added beyond restating the verified figure in
    # a natural Swahili question-shaped sentence.
    'maternity_cash_benefit_rate':
        # digit form '100%', not 'asilimia 100' -- the word form's substring 'asilimia 10'
        # collided with the NSSF-employer-rate guard's anchor (found by a local anchor-
        # uniqueness dry run against the prospective index before this was ever packaged
        # for Kaggle; every '1xx' percent value has this hazard against a bare '...10'
        # anchor and is worth checking for specifically, not just re-running the sweep).
        'NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara '
        'wakati wa likizo ya uzazi.',

    # 2026-12-08 (item 8, founder): the maternity row (153 before the two unsourced BRELA bare strings were dropped; 151 now) was an auto-generated 'key: value' English fragment and ranked 21 / 55 for the two natural
    # questions in the dry run. Swahili-first, ask-led (R15), the value unchanged from the fact (36 monthly contributions, 12 of them in the 36 months before confinement, R28 2026-12-07); the Act is named, the
    # section number stays in the metadata (R44); no 'asilimia 10' substring (the NSSF-employer guard's anchor).
    'minimum_monthly_contributions_maternity_benefit':
        'NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (Sheria ya NSSF).',

    'unpaid_contribution_penalty_rate':
        'Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi '
        'kisicholipwa.',

    # 2026-12-07 (founder, EFD reversal): re-led with the asker's own words ('ni mauzo ya kiasi gani kwa mwaka?'). The two rewritten EFD rows now sit beside this one for a VAT-threshold question and pushed it from
    # rank 3 to 4 (dry run: guard 'VAT registration threshold (displacement guard)'); leading with the question restores rank 1 (measured locally on all four EFD/VAT phrasings, scratch/rank_efd_variants.py).
    # The figure and period are unchanged and the old phrase 'mauzo ya TZS 200,000,000 kwa miezi 12' is still in the row.
    'vat_registration_threshold_annual':
        'Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12.',

    # NEW 2026-10-05. rent_wht_rate was locked (b5bb445) and HAS NEVER REACHED THE INDEX --
    # measured, not assumed: zero rows in the deployed 183-row index mention pango/rent at all.
    # Without a CONCISE entry it would arrive as the default English `key: value` fallback, and
    # this file already records what that costs: vat_standard_rate's fallback "never appeared in
    # top-3 across three regens". So the entry is written ask-led per the measured nat_36 lever
    # (rank 17 -> 1 from vocabulary alone): it opens with the OBJECT the user names (pango la
    # ofisi/duka/godown) and the VERB they use (nimkate), then the rate, then the two
    # qualifiers, and NO citation in embedded text (folding citations in cost nat_05 ranks
    # 24 -> 59 -- the standing rule in this file).
    #
    # ⚠️ DISPLACEMENT IS THE KNOWN RISK HERE, not correctness. The comment immediately below
    # records two VAT-withholding entries HELD BACK because a withholding-flavoured Swahili
    # rewrite pulled nat_27 (a correct STANDARD-rate row) out of its own top-3. This entry is
    # withholding-flavoured too. It was therefore dry-run verified locally against the full
    # prospective index before packaging -- see eval/index_quality/dryrun_regen_2026_10_05.py
    # and its artifact. The two qualifiers are kept because they are the actual defect the
    # locked fact exists to prevent: there is no resident/non-resident split, and the duty only
    # arises if the payer is a withholding agent.
    'rent_wht_rate':
        'Unalipa pango la ofisi, duka, godown au jengo la biashara? Mkate mwenye nyumba '
        'ASILIMIA 10 ya pango kabla ya kumlipa (kodi ya zuio). Kiwango ni asilimia 10 kwa '
        'mkazi NA kwa asiye mkazi -- hakuna tofauti ya ukaazi kwenye pango. Lakini wajibu huu '
        'unamhusu tu mlipaji ambaye ni WAKALA WA KUZUIA (withholding agent); mtu wa kawaida '
        'asiye wakala hazuii kitu.',

    # vat_withholding_goods / vat_withholding_services: HELD BACK, not applied
    # (2026-08-17). A round-2 rewrite (adding 'bidhaa'/'ushauri' vocabulary, the same
    # pattern that worked for every other C4 row) measured nat_44 33->4 and nat_28's
    # rate half 33->8 -- a real win. But local dry-run verification
    # (scratch/local_regen_verify.py) caught a cost the earlier stage-1/round-2 passes
    # never tested for: it also pulls nat_27 (a currently CORRECT row asking the
    # STANDARD 18% rate, not withholding) into the same neighbourhood and displaces the
    # 18% fact out of its own top-3. Three phrasings were tried to reconcile this (bare
    # rewrite, an explicit "Si kiwango cha kawaida (18%)" contrast -- which also
    # produced a FALSE keyword-match PASS, since the guard's '18%' substring check
    # matched the contrast clause itself while the actual retrieved content was still
    # wrong -- and a "makato"/deduction-framing variant); all three still displaced
    # nat_27. Both keys are left OUT of this dict, on the original fallback text,
    # rather than ship a nat_44/28 win that breaks a currently-correct row for zero net
    # gain in what production is allowed to answer. See PROGRESS "THE VAT WITHHOLDING
    # TRADEOFF" for the measured numbers on each attempt.

    # EFD-threshold Swahili grounding (eval_347). efd_threshold_tzs_11m was English-only
    # (key:value fallback), so a query naming EFD + "mauzo ya TZS 200,000,000" was hijacked
    # by the concise Swahili vat_registration_threshold_annual fact (same 200M magnitude, same
    # 'Kizingiti cha ... mauzo ya' phrasing). Probe v2 (ca2a0cf): the number-stripped arm DID
    # surface the EFD fact, but only at s#2 — it lost the single append-only promotion slot to
    # efd_approved_supplier_verification (s#1) by one rank. This concise, Swahili-first entry
    # (value at front, distinctive 'kuanza kutumia EFD' tokens) lifts it so it wins its own
    # query; the explicit '200M = VAT-registration, si EFD' contrast targets eval_347's exact
    # false premise. Same figure (TZS 11M) — no new claim. NOTE: the 200M/kusajili-VAT tokens
    # carry a displacement risk toward genuine VAT-registration queries (as the GN487A concise
    # facts did) — guarded by the two verification tuples in regenerate_rag_e5.py; narrow this
    # text (trim the 200M contrast) if the regen gate flags displacement.
    # 🔴 REWRITTEN 2026-10-06. THE TEXT THIS REPLACES ASSERTED THE FABRICATION, LIVE, FOR FIVE
    # AND A HALF WEEKS AFTER IT WAS FOUND, AND THE COMMENT ABOVE IT TOLD MAINTAINERS NOT TO
    # TOUCH IT. Both halves are the defect.
    #
    # The old text: 'Kizingiti cha kuanza kutumia mashine ya EFD: mauzo ya TZS 11,000,000
    # (milioni kumi na moja) kwa mwaka.' Re-verified against TAA Cap.438 R.E.2023 s.44 on
    # 2026-08-29 and found FABRICATED: s.44(1) makes fiscal-receipt issuance the DEFAULT for
    # every person supplying goods or rendering services, with exemption ONLY by a
    # Commissioner-General public notice naming a person or class (s.44(2)). No turnover figure
    # appears in the section or anywhere in the Act. TZS 11M and TZS 14M are adjacent
    # PRESUMPTIVE-INCOME-TAX band edges (Income Tax Act First Schedule para.2(3)) -- a different
    # provision entirely.
    #
    # ⛔ THE PRESERVATION INSTRUCTION THAT STOOD HERE IS WITHDRAWN, AND WHY IT HELD IS THE
    # LESSON. It read "KEPT PRISTINE ... Do NOT add applicability prose here", and its reason
    # was a RETRIEVAL RANK: adding the applicability correction "tipped eval_347 out of top-3".
    # That is a real measurement and it was traded against CORRECTNESS without the trade being
    # named. A row that wins its query by stating a fabricated threshold has not passed
    # eval_347 -- and eval_347's own gold was corrected on 2026-08-29 to say "EFD haina
    # kizingiti cha mauzo kabisa", so the tuple this text was "KEPT PRISTINE" to pass had
    # already stopped asking for it. Per R17's corollary, the instruction is inverted here with
    # its history intact rather than deleted: a note that tells a future maintainer not to fix a
    # real defect is worse than no note.
    #
    # THE SYNC GAP WAS DIAGNOSED ON THE SIBLING AND NOT ASKED OF THIS KEY. The comment block
    # immediately below (efd_not_every_business, rewritten 2026-09-03) records this exact
    # failure -- stale concise text, a wrong_patterns regex whose 40-char window "did not catch
    # its own violation (checked directly: re.search found no match)" -- and NAMES
    # efd_threshold_tzs_11m as where the fabrication finding lives. The sibling was fixed; the
    # key named in its own fix note was not.
    #
    # ASK-ALIGNMENT IS PRESERVED, not sacrificed to correctness (R15's lever): the row still
    # LEADS with the asker's words from eval_347 ("Kizingiti cha kuanza kutumia ... EFD") and
    # still carries the 200M contrast that targets that row's false premise. What changed is the
    # answer it gives to its own question -- from a fabricated figure to "there is no threshold".
    #
    # ⭐ AND THE OLD COMMENT'S TRADE WAS NOT A TRADE -- IT WAS DILUTION. MEASURED, 4 candidates,
    # eval/index_quality/measure_row57_candidates.py -> eval/results/row57_candidates.json.
    # The first corrected draft DID measure REGRESSED, exactly as the old comment predicted: it
    # fell out of eval_347's top-3, losing to the two 'Kizingiti cha kusajili VAT: mauzo ya TZS
    # ...' rows -- the same hijack the original note described. But the cause was LENGTH, not
    # correctness, and the relationship is monotonic:
    #
    #     415 chars -> rank 4      235 -> rank 3      237 -> rank 3      172 -> RANK 1
    #
    # Rank 1 is what the OLD, FABRICATED row scored on this query. So the corrected text matches
    # it exactly while being true. "Correct but unretrievable" was never the only alternative to
    # "wrong but rank 1" -- the third option was to state the correction BRIEFLY, and nobody had
    # measured it. That is why the preservation instruction survived five weeks: it recorded a
    # real measurement of ONE draft and was read as a property of correctness itself.
    #
    # The applicability mechanism (default for everyone, exemption only by Commissioner-General
    # notice) is deliberately NOT here -- it lives in the 200M-free efd_not_every_business row
    # below, which is the split the old comment itself specified and which still holds. This row
    # answers "what is the threshold?" with "there is none, and here is what 200M and 11M
    # actually are".
    #
    # WORDING CONSTRAINT, checked not assumed: this text must NOT contain the exact string
    # 'HAKUNA kizingiti cha mauzo', the committed anchor of TWO other guards pointing at
    # efd_not_every_business. 'haina kizingiti cha mauzo' is a different word and does not
    # collide -- verified unique against the prospective index, not by eye.
    'efd_threshold_tzs_11m':
        # REWRITTEN 2026-12-07 (founder; R28 reversal, R37 live error): TRA's own current guidance sets the EFD line at TZS 11,000,000 of annual turnover for a person NOT registered for VAT
        # (VAT-registered: always); the 2026-08-29 'no turnover figure' text read the Act alone. The CG's s.44(2) list is unlocated, so the row says 'mwongozo wa TRA'. Short on purpose (row-57 length lesson).
        # 2026-12-08 (item 8): SHORTENED after MEASURING (eval/index_quality/measure_row57_candidates_2026_12_08.py, harness committed before the result). With the leftover-group sentence the 623-char draft ranked 7 for the committed
        # eval_347 guard ('EFD ni mauzo ya TZS 200,000,000, sivyo?'; it was rank 1 as a 172-char row): the row-57 LENGTH lesson again. 257 chars (candidate F) = rank 3 there, rank 1 for the threshold phrasing, and the sibling row 58
        # (full sector list, rank 1 for the leftover-group questions) carries the long list. Content unchanged: VAT always; 11,000,000 or more; TRA-listed groups; the leftover group's manual receipt.
        'Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.',

    # REWRITTEN 2026-09-03 -- the text below this comment (Q16 fix, pre-2026-08-29) was
    # STALE, not just under-ranked: it stated a TZS 11,000,000 turnover threshold as the
    # criterion for a hand-receipt exemption. That framing was found FABRICATED on
    # 2026-08-29 (see efd_threshold_tzs_11m's locked_facts.json entry, and
    # efd_not_every_business's own locked entry, corrected the same day with wrong_patterns
    # specifically written to reject "chini ya TZS 11,000,000 ... risiti za mkono"). The
    # locked_facts.json TEXT was corrected on 2026-08-29; THIS CONCISE rendering was never
    # updated to match -- a sync gap between the fact's corrected content and its embedded
    # index text, found while re-adjudicating nat_36's KNOWN-FAIL guard (2026-09-03). The
    # old text's own wrong_pattern regex has a 40-char window and did not catch its own
    # violation (checked directly: re.search found no match) -- the regex gap does not
    # change that the CONTENT was wrong.
    #
    # New text is ask-aligned to nat_36's own phrasing ("mauzo yangu ya mwaka ni milioni
    # 15 na sijasajili vat"), not just correctness-fixed: measured locally (multilingual-
    # e5-base, cosine, prospective single-row swap) at RANK 1 for nat_36's verbatim query
    # (was rank >10, not in top-3, even after a correctness-only rewrite that dropped the
    # 11M figure -- ask-alignment is what recovers the rank, matching R15's lever).
    # Confirmed non-displacing on the original Q16 target (still rank 1), nat_38 (rank 1,
    # bonus), nat_26's VAT six-month threshold guard (row 57 falls to rank 11, unaffected
    # top-3), and nat_37's per-transaction question (row 57 rank 17 -- this rewrite does
    # NOT accidentally cover nat_37's distinct gap; see efd_receipt_per_transaction_no_
    # minimum below for that). Anchor for the KNOWN_FAILING/critical_queries guard in
    # regenerate_rag_e5.py updated to 'HAKUNA kizingiti cha mauzo', unique in the 183-row
    # index (checked). Old anchor 'milioni kumi na moja' no longer applies -- it was never
    # in this row's text (it was in efd_threshold_tzs_11m's, a different row) and would
    # have kept failing even after this fix.
    # Wording note added 2026-09-03, same pass: the first draft used "sijasajili VAT"
    # (VAT-unregistered) prominently and displaced vat_registration_threshold_annual's
    # own guard (row 103, "Kizingiti cha kusajili VAT... TZS 200,000,000 kwa miezi 12")
    # from top-3 to rank 4 for its OWN query -- found by
    # eval/index_quality/verify_regen_guard_retrievability.py before this was packaged,
    # not assumed clean. "-sajili VAT" is the shared root that pulled the two queries
    # together in embedding space even though they ask different things (an EFD
    # obligation vs a VAT-registration threshold). Reworded to "sina namba ya VAT" (no
    # VAT number), same meaning, no shared root -- re-verified row 103 back at rank 3.
    'efd_not_every_business':
        'Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.',

    # NEW FACT 2026-09-03, closing a genuine coverage gap exposed by nat_37's live
    # regression (readjudicate_changed_48_r15_2026_09_03.py): no locked fact anywhere
    # stated the PER-TRANSACTION rule (every sale needs a fiscal receipt regardless of
    # value) as distinct from efd_threshold_tzs_11m's PER-BUSINESS/turnover rule -- the
    # two are related but different claims, and only the turnover one was locked. With
    # no relevant fact ever retrieved for nat_37's exact question (checked: top-15
    # unpooled retrieval against BOTH the pre- and post-regen index returns zero EFD/
    # receipt content at all -- confirmed via eval/results/grounding_48.json's own prior
    # measurement, NO_OVERLAP even in 2026-08-22), the model answered this question from
    # weights alone in both eras; this cycle it fabricated a TZS 500 minimum-transaction
    # exemption that appears in NO locked fact and traces to no statute. Verified directly
    # against Tax Administration Act Cap.438 (fetched via curl per R30, R.E.2019 edition,
    # s.36(1) -- renumbered s.44(1) in R.E.2023, same renumbering efd_threshold_tzs_11m
    # already documents): "A person who supplies goods, renders services or receives
    # payment in respect of goods supplied or services rendered shall issue fiscal
    # receipt or fiscal invoice by using electronic fiscal device" -- no transaction-size
    # carve-out anywhere in the section; the only exemption is subsection (2)'s
    # Commissioner-General public notice, the same mechanism already locked for the
    # turnover-level claim. Ask-aligned to nat_37's own phrasing; measured locally at
    # RANK 2 (in top-3), anchors 'KWA KILA muamala' / 'hakuna kiwango cha chini' unique
    # in the 183-row index (checked).
    'efd_receipt_per_transaction_no_minimum':
        'Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya '
        'mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, '
        'bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.',

    # NEW ask-aligned rendering 2026-09-03, closing the last unaddressed row of the
    # original nine displacement cases. vat_standard_rate had no CONCISE entry -- it fell
    # to the default English "key: value" fallback ("vat standard rate: Tanzania's
    # GENERAL VAT standard rate is 18%..."), and across three separate regens (fc9b0c8,
    # 76e64ed, b002b96) its top-3 changed completely each time while the fact itself
    # never appeared in any of them -- not displacement by one competitor, the fact
    # simply was not close to the query in embedding space (rank 12 measured directly
    # against the currently-deployed index, nowhere near production's top_k=3). Diagnosis
    # was already on record (KNOWN_FAILING's own comment: "nat_27 answers correctly FROM
    # MODEL WEIGHTS, not from retrieval"); this is the measured remedy. Ask-aligned to
    # nat_27's own phrasing ("...naiweka kwenye bei ya bidhaa zangu"): measured locally
    # at RANK 1 (from rank 12), score 0.834. Guard anchor in regenerate_rag_e5.py updated
    # from 'NEVER 14%' to 'SIYO 14%' to match the Swahili-first text (Swahili-first is
    # the whole point of the fix; forcing an English anchor phrase back into the text
    # would undo it) -- unique in the 183-row index (checked).
    # Wording note added 2026-09-03, same pass and same cause as efd_not_every_business's
    # note above: "mteja asiyesajiliwa VAT" also carried the "-sajili VAT" root and
    # contributed to the same row-103 displacement (both rows share the root; fixing only
    # one was not sufficient -- confirmed by testing them independently before combining).
    # Reworded to "mteja wa kawaida (si VAT)" -- same meaning (an ordinary, non-VAT-
    # registered customer), no shared root. The 16%/B2B/exports/cash content is preserved
    # in full; only this one phrase changed.
    'vat_standard_rate':
        'Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 '
        '-- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). '
        'SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa '
        'mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- '
        'hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.',

    # Q14 companion — SHORT + high-concentration so it out-ranks the "minimum shareholders:
    # 2 employees" company-incorporation distractor that hijacked "wafanyakazi wawili tu...
    # nasajiliwa" (Q14). Registration-obligation framing (distinct from wcf_threshold_no_minimum,
    # which is about the 0.5% LEVY threshold, and from minimum_shareholders, which is company
    # incorporation) — no contradiction/duplication; see PROGRESS §FACT-ACCURACY guardrail 2.
    'small_headcount_still_register':
        'Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? '
        'Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na '
        'WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu '
        'wa kujisajili OSHA na WCF (mfuko wa fidia).',

    'vat_registration_threshold_six_months':
        'Kizingiti cha kusajili VAT: mauzo ya TZS 100,000,000 kwa miezi 6.',

    # C4 reachability, round 2 (2026-08-17). nat_33 best-of-two rank 113->25. Added
    # 'ritani' as the colloquial synonym for 'annual return' -- nat_33's own question
    # says 'ritani', not 'annual return'. Landed alongside the brela_annual_return_fee
    # duplicate-key deletion (that key bundled the same TZS 22,000 + TZS 2,500/month
    # content under a third name plus one genuine unique detail -- foreign Section XII
    # USD 25/month -- now its own key, brela_foreign_late_filing_penalty, below).
    'annual_return_filing_fee':
        'BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni '
        'TZS 22,000.',

    'late_filing_penalty_monthly_fee':
        'BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni '
        'TZS 2,500 kwa kila mwezi wa kuchelewa.',

    # ⛔ CITATION REVERSED 2026-10-05. THIS ROW WAS CORRECT BEFORE 2026-09-23 AND WAS BROKEN BY
    # THE "CORRECTION". It said "(Section XII)"; the Companies Act Cap.212 R.E. 2023 read
    # directly (394pp, brela.go.tz, HTTP 200, 2026-10-04) says `PART XII COMPANIES INCORPORATED
    # OUTSIDE TANZANIA`, s.437(1) "Sections 438 to 447 shall apply to all foreign companies".
    # Part XIII is `GENERAL PROVISIONS AS TO REGISTRATION` (s.454+); ss.320-328 are winding-up
    # machinery in Part VIII; winding up of UNREGISTERED companies is Part XI (s.429+).
    #
    # So the 2026-09-23 edit DELETED A CORRECT CITATION FROM WHAT USERS RECEIVE and served the
    # wrong one for twelve days. Not an edition mismatch -- the Act's own renumbering notes give
    # +5 (s.438 <- prior s.433), where ss.320-328 would need about -115.
    #
    # THE HISTORY BELOW IS KEPT BECAUSE IT IS STILL TRUE AND STILL THE REASON THIS ROW IS
    # REACHABLE AT ALL, and because it is the sharpest record of how a defect hides. What the
    # 2026-09-23 pass correctly discovered: this text is hand-authored HERE rather than derived
    # from locked_facts.json, so it was a fourth location nobody enumerated; and three standing
    # checks were green on it -- check_facts_index_sync.py is content-shaped and passed (the USD
    # 25 figure IS present); check_rag_index_freshness.py is time-shaped and passed (the index
    # HAD been rebuilt after the fact changed -- the string survived a regeneration); and
    # check_correction_sync.py, which exists precisely to catch "a corrected fact's
    # wrong_patterns match its deployed rendering", reported STRONG MATCH 0 because those
    # patterns assumed English word order and this row is Swahili.
    #
    # Every one of those findings is sound. They were all applied in the wrong direction,
    # because the baseline they were measured against was the 2026-08-31 error. That is the
    # lesson: a correct diagnosis of WHY a defect hid tells you nothing about WHICH side of it
    # is the defect.
    #
    # ⛔ FIGURE CORRECTED 2026-10-07 — AND THE DELAY IS THE FINDING, NOT THE FIGURE.
    # The comment that used to sit here read: "THE USD 25 FIGURE IS SEPARATELY UNRESOLVED ...
    # brela.go.tz read TZS 70,000 on 2026-10-04 against USD 25 on 2026-09-02. Left as the locked
    # fact still has it." On 2026-10-06 the locked fact WAS amended to TZS 70,000 from a dated,
    # sha256-pinned capture, and a payload gate demanding TZS 70,000 in THIS row was written in
    # the same commit — and this row was not touched. The gate aborted the Kaggle regen before
    # anything uploaded, which is the gate earning its place; but it is the FOURTH
    # corrected-fact-stale-rendering instance in this file (act_section_12, nssf_payment_deadline
    # row 63, efd_threshold row 57, this), and the first caught before shipping.
    #
    # ⚠️ "Left as the locked fact still has it" was TRUE WHEN WRITTEN and became the reason the
    # row was skipped once it stopped being true. A deferral note that names no condition for its
    # own removal is R35's lapsed hold in a source comment: it does not get overruled, it is read
    # as current by whoever arrives next. The condition it was waiting for was met the next day.
    #
    # Shortest edit that clears the gate: the figure, plus item 15(iv)'s own "au sehemu ya mwezi".
    # NOT lengthened with a "SI USD 25" contradiction clause — the group passage brela_filing_fees
    # carries that explicitly for the trained prior, and the row-57 measurement is that length,
    # not correctness, is what costs rank (415 chars -> rank 4; 172 -> rank 1).
    'brela_foreign_late_filing_penalty':
        'Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa '
        'kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya '
        'mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).',

    # 2026-12-06 (R15 step zero, measured): the English `key: value` row ranked 92 / 89 / 57 for the three natural phrasings of 'when is the certificate issued and when is the withheld VAT paid',
    # so the committed row-80 guard could not pass whatever the row said. Swahili-first with the asker's words first, 354 chars: rank 1 / 1 / 1 (scratch/rank80.py). The gate needles and the guard anchor are kept verbatim.
    'vat_withholding_certificate_timing':
        'Certificate ya VAT withholding (cheti cha VAT ya zuio) inatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes payable. Kiasi kilichozuiwa kinalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.',

    # 2026-12-06 (R37): the HEDGE ('renewal frequency not stated') was wrong -- the Act (OSH Act No.5 of 2003 s.17(3), read by the advisor) says the compliance licence is issued every twelve months.
    # Swahili-first, asker's words first (R15), no section number in the served text (R44). The 2017 amendment is not yet checked; see the fact's verified_by.
    # 2026-12-06 (founder, statement batch 2 #16): the penalty is s.17(6) of the current consolidation (eng@2023-12-31); the continuing-offence figure is UP TO TZS 100,000 a day. Swahili-first, asker's words first (R15), no section number (R44).
    # 2026-12-06 (founder, item 3, R37): the served `key: value` row said "Agricultural/general floor is TZS 175,000" and a live reply read it as the START of the range ("kutoka TZS 175,000 hadi TZS 765,900"); the lowest monthly rate in GN 605A is TZS 80,000 (Domestic Work 4(d)). Swahili-first, asker's words first (R15), no section number (R44).
    'GN605A_rate_range':
        'Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wengine wa nyumbani); cha juu ni TZS 765,900 (sekta ya nishati, kampuni za kimataifa). TZS 175,000 ni kiwango cha kilimo na cha sekta yoyote isiyotajwa kwenye Agizo, si cha chini kabisa.',
    'OSHA_penalties':
        'Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku (Sheria ya Afya na Usalama Mahali pa Kazi).',

    'osha_licence_renewal_frequency':
        'Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na Usalama Mahali pa Kazi). Kuendesha mahali pa kazi bila cheti cha usajili au leseni ya utii ni kosa.',

    'osha_registration_threshold_b004':
        'OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.',

    # NEW CONTENT, not a rewrite (2026-08-17). nat_41 ("nimefungua karakana mpya nina
    # muda gani wa kusajili sehemu ya kazi") was classified RANKING against rows 53/72
    # (no minimum headcount) -- but those answer a DIFFERENT question. nat_41 asks about
    # a DEADLINE; no locked fact stated one. Verified against OSH Act 2003 s.16(2) via
    # two independent Tanzania government sources before writing this (see PROGRESS,
    # "nat_41 flips back to ABSENCE"). Genuinely absent content, not a phrasing gap --
    # ceiling-tested to rank 5/217 on the round-2 text, the closest of the non-clearing
    # rows, but still new rather than reachable-by-rewording.
    'osha_registration_before_operations':
        'Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike '
        'KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. '
        '(Sheria ya Afya na Usalama Mahali pa Kazi Na.5 ya 2003.)',

    'OSHA_annual_inspection':
        'OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.',

    # ext_31 FIX (2026-09-24). THE FACT WAS ALREADY CORRECT AND WAS NEVER A CORPUS DEFECT --
    # this is a REACH defect of the R15 kind, and naming it precisely matters because the
    # obvious reading ("the model said the wrong thing, so fix what it knows") is wrong here.
    #
    # The served row was the `key: value` fallback, i.e. the locked fact's own text, which
    # opens 'OSHA safety officer threshold: Occupational Health and Safety Act Cap.297
    # s.11(1) requires...' -- English-first and LABEL-LED. Measured at BOUNDARY (rank 4-16)
    # for the real user phrasing 'Kiwandani kwetu tuna wafanyakazi zaidi ya ishirini. Ni
    # lazima tuwe na afisa maalum wa usalama kazini?' (bucket-E reach run, 2026-09-24), and
    # the live reply asserted exactly the phrasing the fact itself forbids.
    #
    # Re-led with the asker's words -- `afisa wa usalama kazini`, `wafanyakazi zaidi ya 20`,
    # `kiwandani` -- then the answer, then the mechanism. This is the nat_36 lever (rank 17 ->
    # 1 from vocabulary choice alone), applied per-row and measurable, not a bulk reword.
    #
    # Citations are DELIBERATELY ABSENT per the standing rule above: 'Cap.297 s.11(1)' is
    # exactly the legal-citation-shaped material that pulled nat_05 from rank 24 to 59. It is
    # NOT lost -- it stays in locked_facts.json's `fact`/`primary_source`, which R13
    # generate-from-facts reads directly and which never passes through this embedding.
    # locked_facts.json is therefore left UNTOUCHED (no R27 exposure).
    #
    # The short English tail preserves 'NOT a professionally hired/dedicated 'safety officer''
    # verbatim, because that string is bucket_e_reach_probes_014's needle for ext_31 -- same
    # reason gn487a_prohibited_activity_3 keeps its English guard keys. Changing the embedded
    # text without it would silently break the fixture that measured the defect.
    'OSHA_safety_officer_threshold':
        'Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na '
        'wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi '
        'ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila '
        'wafanyakazi 50. Dukani au ofisini: 1 kwa kila 100. Mkaguzi anaweza kuagiza uteuzi hata '
        'kwa wafanyakazi 4 au chini ya hapo. Kamati ya usalama inahitajika ukiwa na wawakilishi '
        '2 au zaidi. (NOT a professionally hired/dedicated \'safety officer\'.)',

    'wcf_rate_0_5_percent_confirmed':
        'WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.',

    # C4 reachability, round 2 (2026-08-17). nat_43 ("mimi ni mkulima ... je kima cha
    # chini kinatofautiana kwa sekta") rank 127->1 -- the row that CLEARS top-3, the
    # only one of nine. Added 'mkulima'/'kilimo' because that is nat_43's own framing
    # (a farmer asking whether agriculture has its own rate). Wired as a positive
    # critical_queries guard in regenerate_rag_e5.py.
    'GN605A_sector_count':
        'Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — '
        'kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina '
        'kiwango chake tofauti na sekta nyingine.',

    'paye_bands_with_examples':
        'PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada.',

    'sdl_calculation_example':
        'Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000, SDL ni asilimia 3.5 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo, SDL jumla ni TZS 252,000 (12 × 21,000).',

    'nssf_calculation_example':
        'Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakazi analipa NSSF ya TZS 120,000 (asilimia 20 ya mshahara wake), kisha zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.',

    # Swahili-first grounding for the BRELA striking-off rule (edge Q13). The model
    # fabricated a "company must finish its term first" bar (companies have no term);
    # the correct rule is the non-filing -> defunct -> 30-day notice -> strike-off
    # procedure. English-only would match the Swahili query only cross-lingually.
    'brela_striking_off_non_filing':
        'Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la '
        'BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina '
        'muda maalum. Kampuni isipowasilisha ritani za mwaka (annual returns) inaweza '
        'kuhesabiwa haifanyi kazi (defunct) na kufutwa kwenye Daftari la Makampuni: Msajili '
        'hutoa notisi ya siku 30, kisha jina hufutwa chini ya Sheria ya Makampuni (Sura 212). '
        'Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.',

    # Swahili-first grounding for the OSHA-vs-WCF role distinction (edge Q14). The model
    # answered the wrong agency and fabricated a 2-employee WCF threshold after retrieval
    # pulled a company-shareholders fact for a WCF question — a same-language grounding
    # entry stops that cross-lingual displacement.
    'osha_vs_wcf_roles':
        'OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria '
        'ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia '
        'ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya '
        'mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu '
        'mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.',

    # ASK-ALIGNED FROM THE FIRST DRAFT, not retrofitted after a rank-check failure — the nat_34
    # cost (five candidates, two rank-check passes) is what re-leading AFTER the fact costs, so
    # this was written topic-word-first per the standing rule (CLAUDE.md, "SWAHILI-FIRST IS
    # NECESSARY AND NOT SUFFICIENT"). Leads with 'Kodi ya kampuni' (what a company owner types),
    # not the regulatory label ('First Schedule para 3'); the citation stays in locked_facts.json
    # only, per the standing "no citation clutter in the embedded text" rule two entries above.
    'corporate_tax_rate':
        'Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa '
        'DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa zao kwa umma '
        'hulipa asilimia 25 kwa miaka mitatu tangu tarehe ya kuorodheshwa.',

    # ASK-ALIGNED FROM THE FIRST DRAFT. Leads with the SITUATION a company owner would describe
    # ('kampuni yenye hasara miaka mitatu mfululizo') rather than the technical term 'Alternative
    # Minimum Tax' or 'AMT', which is not vocabulary a Tanzanian trader searches in. Includes the
    # s.4(8) exemptions found missing from both source facts during the 2026-09-01 corporate/
    # partnership source pass — an omitted exemption is as misleading as a wrong rate, so it
    # belongs in the retrieval-facing text too, not only in locked_facts.json's fuller `fact`
    # field.
    # REWORDED 2026-09-05 -- "kodi ya chini (AMT) ya asilimia 1" was found live to be read as
    # "a tax of LESS THAN 1%" rather than the intended "the MINIMUM tax (AMT), of 1%" -- "kodi
    # ya chini" was meant as a Swahili gloss for "minimum tax", but "ya chini ya asilimia 1" is
    # also the ordinary way to say "less than 1%" in Swahili, and a live reply
    # (eval/controls/corporate_domain_live_probe_2026_09_05.json, amt_ordinary_loss_making)
    # resolved the ambiguity the wrong way -- a rate a user could act on wrongly. Dropped the
    # ambiguous gloss entirely; "AMT (Alternative Minimum Tax)" is already the unambiguous
    # technical anchor and needs no Swahili paraphrase alongside it.
    'minimum_turnover_tax':
        'Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya '
        'asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilimia 0.5). '
        'Haitumiki kwa kampuni za kilimo, afya, elimu, wala kampuni za usindikaji chai hadi '
        'Juni 2027.',
}

# --- FACT GROUPS: many `key: number` rows collapsed into ONE contextual passage ------------
#
# THIS IS NOT NOISE-DROPPING. Every figure below stays in locked_facts.json (it is still the
# truth table that check_locked_facts.py enforces) and every figure stays IN THE INDEX -- what
# changes is that 42 context-free rows become 3 rows that say what the numbers are about.
#
# ⛔ THE TRADE I EXPECTED DID NOT EXIST, and that is the finding worth recording here rather
# than in a commit message. Deletion vs consolidation was framed as "crowding removed" against
# "answer lost". Measured (eval/results/feerow_curation.json, eval/results/feegroup_curation.json,
# 2026-08-25) the second half is not real:
#
#     a `key: number` row is retrieved for the WRONG questions AND fails the RIGHT ones.
#
# Deleting 17 trademark rows moved 6/7 buried anchors and REGRESSED 1 control. Consolidating all
# 42 moved 7/7 (nat_23: 86 -> 45, nat_05: 24 -> 8) and GAINED 2 controls with 0 regressed --
# including a trademark-fee question the BASELINE index could not answer, because "trademark fee
# for single mark registration: 60,000 TZS" does not look like the question a person types. So
# there was never a coverage cost to weigh against the crowding: consolidation wins on BOTH sides
# and the deliberation about the trade-off was deliberation about a trade that does not exist.
#
# ⚠️ FOUR OF THE ABSORBED ROWS ARE TRACEABLE SOURCES OF NAMED LIVE DEFECTS:
#   [167] `registration certificate processing time new: 1 days`  -> nat_41's fabricated "siku 1"
#         for OSHA registration. It is a BRELA row; [155] says 3 days for a same-sounding thing.
#         (Absorbed by no group below -- see the BOARDED note at the bottom of this block.)
#   [120] `company registration fee 3: 260,000 TZS`               -> nat_05's fabricated BRELA fee
#         offered in answer to an SDL question.
#   [209] `contribution rate emplyees: 10 %`                      -> the NSSF 10%-vs-20% collapse.
#   [157] `beneficial owner information penalty maximum: 10000000 TZS` -> HYPOTHESIS ONLY for
#         pic_11's "milioni 10" presumptive-ceiling belief. Untested; do not cite as established.
#
# 🔑 AND [209] DESERVES ITS OWN LINE: THE KEY IS MISSPELLED -- `contribution_rate_emplyees`.
# A typo in a key is not cosmetic here, because build_fact_text() renders the KEY as the
# retrievable label: the row a user's NSSF question matches literally reads "contribution rate
# emplyees: 10 %". It is context-free (no "of 20% total", no "employee share"), it is highly
# retrievable on any NSSF rate question, and it is one of the two rows behind a live wrong
# answer. That argues for a KEY-HYGIENE PASS across all 252 locked facts -- boarded, not done
# here, because renaming keys moves what the drift check and the guards match on and deserves
# its own measured cycle. [209] and [167] are NOT in the groups below for the same reason:
# they are not fee-schedule rows and each needs its own fix, not absorption.
FACT_GROUPS = {
    'trademark_fees': {
        'keys': [
            'trademark_fee_for_single_mark_registration',
            'trademark_fee_for_renewal_of_registration',
            'trademark_fee_for_series_of_marks_first_mark',
            'trademark_fee_for_series_of_marks_subsequent_mark',
            'trademark_fee_for_renewal_of_series_of_marks_first_mark',
            'trademark_fee_for_renewal_of_series_of_marks_subsequent_mark',
            'trademark_fee_for_opposition_notice',
            'trademark_fee_for_responding_to_opposition',
            'trademark_fee_for_hearing_opposition',
            'trademark_fee_for_explanation_of_decision',
            'trademark_fee_for_registration_of_subsequent_proprietor',
            'trademark_fee_for_change_of_proprietor_or_user_same_address',
            'trademark_fee_for_change_of_business_address',
            'trademark_fee_for_dissolution_of_partnership',
            'trademark_fee_for_refund_of_fee',
            'trademark_fee_for_additional_fee_by_regulation_54',
            'trademark_fee_for_any_other_entry',
        ],
        'text': (
            'Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha '
            '(renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS '
            '30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa '
            'ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS '
            '70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili '
            'mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja '
            'ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; '
            'kiingizo kingine chochote TZS 10,000.'),
    },
    'company_registration_ladder': {
        # A LADDER belongs in one passage anyway: the fee is meaningless without the share-capital
        # band it attaches to, and split across 14 rows the bands and fees can be paired wrongly
        # by whatever retrieves three of them.
        'keys': [
            'company_share_value_threshold_1_max', 'company_registration_fee_1',
            'company_share_value_threshold_2_min', 'company_share_value_threshold_2_max',
            'company_registration_fee_2',
            'company_share_value_threshold_3_min', 'company_share_value_threshold_3_max',
            'company_registration_fee_3',
            'company_share_value_threshold_4_min', 'company_share_value_threshold_4_max',
            'company_registration_fee_4',
            'company_share_value_threshold_5_min', 'company_registration_fee_5',
            'company_registration_fee_no_share_capital',
            # ADDED 2026-10-06. `company_registration_fee_bands` is the RE-AUTHORED nine-band
            # table, and it belongs in this group rather than as its own row for the reason the
            # group exists: a fee is meaningless without the band it attaches to, and two rows
            # both carrying band tables would compete for the same query while giving whichever
            # retrieves three of them a chance to pair a band with the wrong fee. Joining the
            # group also means the consolidation test checks every one of its figures against
            # this passage, which is the check that caught the stale 440,000/300,000 here.
            'company_registration_fee_bands',
        ],
        # RE-LED 2026-08-26 (nat_34 retrieval regression, R15 ask-alignment lever -- see
        # PROGRESS.md "nat_34 rank-4 fix"). The prior text opened with the regulatory frame
        # ("hutegemea thamani ya hisa / share capital") and buried the number nat_34 actually
        # asks for -- "gharama ya kuanzia" (starting cost) -- inside the band table. Consolidation
        # then let a neighboring untouched row (business_name_maintenance_fee) climb into the
        # competing top-3 slot, and topic alignment (not the numbers, which never changed) is
        # what wins that competition. Re-opening with nat_34's own words -- "kusajili kampuni",
        # "gharama ya kuanzia", "kuhifadhi jina" -- in that order, values up front, mirrors the
        # question almost verbatim. All 14 group-member figures are still present verbatim
        # (checked by _grouped_verdict's substring containment, order-independent).
        #
        # WORDING SEARCH, not the first attempt (2026-08-26, eval/results/
        # nat34_reledger_probe.json). A softer lead that kept qualifying phrases ("kwa mtaji
        # wa hisa hadi...", "hizi ni ada mbili tofauti") still lost, rank 4 -- filler words
        # dilute the embedding toward the ladder's other content and away from the two
        # numbers the question asks for. Only the SHORT, filler-free lead (values right after
        # each named concept, qualifiers moved later) cleared rank 3. Five phrasings measured
        # against the fixed remainder of the prospective index; this is the only one that won.
        # ⛔ UPDATED 2026-10-06 TO THE CURRENT SCHEDULE, AND THE SHAPE CHANGED, NOT ONLY THE
        # NUMBERS. BRELA replaced its fee schedule between 2026-06-30 and 2026-10-06 (dated,
        # hashed captures: brela_ada_kampuni_v2.html -> brela_ada_kampuni_20261006T140442Z.html).
        # The share-capital table went from FIVE bands with an open-ended top ("zaidi ya TZS
        # 50,000,000 ni TZS 440,000") to NINE with a closed top, and the no-share-capital fee
        # went 300,000 -> 500,000.
        #
        # THE RE-LED OPENING IS PRESERVED EXACTLY. The 2026-08-26 wording search (five phrasings,
        # eval/results/nat34_reledger_probe.json) established that only the SHORT, filler-free
        # lead -- "kusajili kampuni", "gharama ya kuanzia", "kuhifadhi jina", values immediately
        # after each named concept -- clears rank 3 for nat_34. That is a measurement about the
        # LEAD, not about the band list, so the lead is byte-identical and every change is below
        # it. The row grows by four bands, which is a dilution risk and therefore a RANK question
        # to re-measure in the dry run -- not a reason to drop bands the regulator publishes
        # (CLAUDE.md: vary length before concluding anything about content, and say which draft a
        # rank was measured on).
        #
        # BANDS 1-4 ARE UNCHANGED, which is worth stating rather than leaving to inference: only
        # the old open-ended band 5 split, into five closed bands. So this is not a re-pricing of
        # the ladder, it is an extension of its top.
        'text': (
            'Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. '
            'Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; '
            'zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 '
            'hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni '
            'TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya '
            'TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi '
            'TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 '
            'ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji '
            'wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.'),
    },
    'brela_filing_fees': {
        'keys': [
            'memorandum_articles_of_association_filing_fee',
            'stamp_duty_per_copy_memorandum_articles_copy',
            'stamp_duty_form_14b_fee',
            'document_acceptance_registration_fee',
            'document_certification_fee_per_page',
            'file_search_fee', 'file_search_report_fee',
            'certified_copy_certificate_of_registration_fee',
            'document_filing_fee_section_12_act_excluding_balance_sheet',
            'balance_sheet_filing_fee_section_12_act',
            'late_filing_penalty_monthly_fee_section_12_act',
        ],
        # 2026-12-07 (founder, R37): the three June line items are NO LONGER in the served text. They are absent from the
        # 2026-12-05 capture of BRELA's own page (brela_ada_kampuni_20261205T193934Z.html, sha256 5f2fc411...), and a trader
        # told 'TZS 66,000' for a line the regulator no longer prints is being served a figure nobody can source. The text
        # asserts nothing about WHY they are gone (abolished, folded or relocated stay unresolved). These members stay in
        # 'keys' so they are not re-emitted as standalone rows; their figures are exempted from the survival check below.
        'figure_absent_ok': [
            'memorandum_articles_of_association_filing_fee',
            'stamp_duty_per_copy_memorandum_articles_copy',
            'stamp_duty_form_14b_fee',
        ],
        # ⛔ UPDATED 2026-10-06. THE FOREIGN-COMPANY LIMB WAS THE LIVE WRONG ANSWER: this row is
        # what served "USD 220 / USD 220 / USD 25" after BRELA's own page moved the whole block
        # into shillings (item 15: 600,000 / 600,000 / 70,000). Dated, hashed capture:
        # data/source_documents/brela/brela_ada_kampuni_20261006T140442Z.html.
        #
        # "kifungu 12" -> "Sehemu ya XII", which is BRELA'S OWN WORDING on the current page
        # ("Ada chini ya Masharti ya Sehemu ya XII ya Sheria (Makampuni ya Nje)") and matches the
        # Act read directly on 2026-10-04. The old "kifungu 12" is the string the 2026-09-23
        # guard rewrite was built around; see act_section_12's _pattern_note before touching it.
        #
        # ⚠️ THREE JUNE LINE ITEMS ARE GONE FROM THE OCTOBER SCHEDULE and are DELIBERATELY STILL
        # HERE: memorandum/articles TZS 66,000, stamp duty TZS 10,000, fomu 14B TZS 1,200. Their
        # locked facts were not edited because ABSENCE IS NOT A VALUE -- abolished, folded into
        # another fee, and moved to another page are three different answers giving three
        # different pieces of advice, and no capture distinguishes them (see
        # _unresolved_items.brela_vanished_fee_line_items). Removing them from this passage would
        # assert "abolished" by omission, which is the one reading we have no evidence for.
        # THREE OTHERS DID CHANGE ON THE SAME PAGE and are updated: file search 3,000 -> 5,000,
        # search report 22,000 -> 30,000, certified copy of the registration certificate
        # 4,000 -> 10,000.
        'text': (
            'Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; '
            'kuwasilisha nyaraka TZS 600,000; mizania TZS 600,000. Ada nyingine za BRELA: '
            'kupokea/kusajili nyaraka TZS 22,000; kuthibitisha nyaraka kwa ukurasa TZS 3,000; '
            'kutafuta jalada TZS 5,000 na ripoti maalum ya taarifa za kampuni TZS 30,000; '
            'nakala iliyothibitishwa ya cheti cha usajili TZS 10,000. SI USD 220 na SI USD 25 — hizo ni ada za zamani.'),
        # ⚠️ "SI USD 220 NA SI USD 25", NOT "SI USD 220 WALA USD 25", and the reason is mechanical
        # rather than stylistic. The polarity gate in kaggle/regenerate_rag_e5.py looks back a
        # FIXED 14 characters for a negation. In "SI USD 220 wala USD 25" the second figure has
        # "USD 220 wala " behind it, so the gate would read it as an ASSERTION and fail this row
        # for carrying the contradiction it was written to carry. Repeating the negator keeps each
        # figure inside its own window.
        #
        # Worth knowing generally: a polarity rule with a fixed look-back distance constrains how
        # the protected text may be PHRASED. That is a real coupling between a guard and the prose
        # it guards, and the cheap side to fix is the prose.
        # ⚠️ THE CONTRADICTION CLAUSE IS DATELESS ON PURPOSE. A first draft read "hizo zilikuwa
        # ada za mwaka 2026 kabla ya Julai", which asserts an effective date this project
        # explicitly does not have -- the same invented-date error the amendments were careful to
        # avoid in effective_date, reappearing in the served text where a user would actually
        # read it. "ada za zamani" (old fees) is true and carries no claim about when.
        # It is also kept SHORT: the 172-char row-57 measurement showed a correction's rank cost
        # is dilution, not correctness.
    },
    'electrical_test_fee_reduction': {
        # Found 2026-09-03: the R15 regen packaged in fc9b0c8 self-retrieval-failed on this
        # pair -- electrical_test_fee_reduction_initial retrieves its OWN sibling (_final) at
        # 0.925 cosine instead of itself. Both facts open with near-identical sentences
        # ("TZS N was/is the [OLD/REDUCED] fee for OSHA electrical-system inspection at RURAL
        # FUEL STATIONS specifically... NOT a general/universal OSHA electrical inspection
        # fee") -- the two texts differ mainly in the single number and OLD/REDUCED adjective,
        # which is exactly the shape e5-base collapses to a near-duplicate embedding. A fact
        # that cannot retrieve itself can never be served; per instruction this must be fixed,
        # not left as a tolerated <10% self-retrieval failure. Merged into one passage, the
        # same treatment as the fee-schedule groups above -- a before/after fee pair is a
        # single retrievable fact ("the fee dropped from X to Y"), not two competing rows for
        # the same underlying question. Both figures verified to survive verbatim (checked by
        # _figure_of's substring containment below).
        'keys': ['electrical_test_fee_reduction_initial', 'electrical_test_fee_reduction_final'],
        'text': (
            'Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: '
            'Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 '
            'kutoka TZS 650,000 hadi TZS 150,000 ili kuhamasisha uwekezaji vijijini. Hii SI ada '
            'ya jumla ya ukaguzi wa umeme kwa maeneo yote ya kazi -- kila kiwanda/eneo la kazi '
            'linalotumia umeme linahitajika kukaguliwa KILA MWAKA chini ya Cap.297, '
            'kwa ada tofauti isiyothibitishwa (si TZS 650,000 wala 150,000).'),
    },
}

# Every member key must exist, and every member's FIGURE must survive into the group text.
# R20: this assertion can fail -- drop a band from the ladder text and the build stops. That is
# the only thing standing between "consolidated" and "silently lost a fee".
_GROUP_MEMBERS = {k: g for g, spec in FACT_GROUPS.items() for k in spec['keys']}


def _figure_of(value: str):
    """The number a fee row asserts, normalised for containment in the group text."""
    m = re.search(r'([\d][\d,]*(?:\.\d+)?)', value or '')
    return m.group(1) if m else None


# --- Noise keys to drop, two different mechanisms ---
#
# SHAPE-BASED (regex): safe to guess by pattern because the SHAPE alone -- bare
# citation, bare section number, no independent value -- determines low retrieval
# value regardless of what the content says. These patterns target structure, not
# subject matter, so a new key matching one of them is safe to drop unread.
_NOISE_KEY_PATTERNS = [
    r'^legal_citation_',
    r'_act_citation$',
    r'_act_section$',
    r'_rules_section$',
    r'_act_reference$',
    r'_act_chapter$',
    r'^order_made_under_section$',
    r'^offence_penalty_mention$',
    r'^prohibited_business_activities_for_non_citizens_order_year$',
    r'^gn487a_signatory$',  # low-value (who signed the order) — was outranking the 10M penalty
]

# CONTENT-REVIEWED (explicit list, not a pattern): `^exemption_category_` used to be
# a regex here. It swept up all 10 exemption_category_* keys on the strength of their
# NAME alone -- but their CONTENT is real (ten genuine exempt-employer categories, verified
# 2026-08-17 by reading each value), not the bare-citation shape the other patterns
# target. A prefix guess cannot tell those apart; only reading the content can. These
# 10 are excluded here because they are now consolidated into ONE retrievable fact
# (sdl_exemption_categories, in CONCISE_BILINGUAL_FACTS above) -- not because the
# prefix looks like the other noise patterns. THE LESSON, for whoever names the next
# family: a key-name pattern is only safe for shape (a citation is always low-value no
# matter what it cites); it is never safe for a content-bearing family -- add those
# here, individually, after reading them, not as a regex.
_NOISE_KEYS_REVIEWED = {
    # 'contribution_rate_emplyees' -- traced as one of FOUR named live-defect sources in the
    # FACT_GROUPS comment above ([209], "THE NSSF 10%-vs-20% collapse"), still live as of the
    # fc9b0c8 regen (2026-09-03): confirmed reshuffled into nat_27's post-regen top-3 alongside
    # unrelated NSSF rows, still misspelled, still rendering as the context-free, unqualified
    # "contribution rate emplyees: 10 %" this comment already predicted would keep happening.
    # R25 test: (1) what defect does dropping this repair? An unqualified employee-only 10%
    # figure with no "of 20% total" framing, highly retrievable on ANY NSSF-rate question,
    # competing against the correctly-framed nssf_employer_rate/nssf_total_rate facts. (2) what
    # correct output could dropping it damage? None -- nssf_total_rate's own CONCISE text
    # ("NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi)") already states the
    # employee's 10% share, correctly disambiguated from the employer's and the total. This key
    # adds no reachable content that isn't already better-stated elsewhere; dropped as noise
    # rather than merged (it has no fee-schedule sibling to consolidate with, and its content is
    # a strict subset of an existing fact -- see the FACT_GROUPS comment's own note that [209]
    # "needs its own fix, not absorption").
    'contribution_rate_emplyees',
    # 'penalty_fine_non_citizen' -- found 2026-09-03 while re-adjudicating nat_36's post-regen
    # top-3, the SAME shape and same discovery route as contribution_rate_emplyees above: an
    # old-schema, context-free bare fragment ("penalty fine non citizen: ten million TZS") that
    # is a strict, less-precise SUBSET of the existing gn487a_penalty_noncitizen CONCISE fact
    # (which already states the figure in both digit and word form, PLUS the imprisonment term
    # and visa-revocation consequence, PLUS wrong_patterns guarding against the 5M/3-month
    # confusions). R25 test: (1) defect repaired -- an unqualified "ten million TZS" fragment
    # was crowding nat_36's top-3 (an EFD-threshold question, nothing to do with GN487A
    # penalties). (2) correct output damaged by dropping it -- none; gn487a_penalty_noncitizen
    # already carries every fact this key states and more, and already has its own dedicated
    # displacement guard in kaggle/regenerate_rag_e5.py.
    'penalty_fine_non_citizen',
    # 'late_payment_penalty_rate' -- a bare "2 %" value, no fact/correct_value/primary_source/
    # wrong_patterns fields at all (compare every other entry in locked_facts.json), found
    # 2026-09-03 while diagnosing nat_27's displacement. R25 test: (1) what defect does
    # dropping this repair? Measured directly: retrieved RANK 1 for nat_27's exact VAT-
    # standard-rate question ("late payment penalty rate: 2 %" beat every genuinely relevant
    # fact, including vat_standard_rate's own then-unfixed row), an unscoped 2% figure with
    # no domain attached, competing on pure numeric/percent similarity against completely
    # unrelated questions. Domain unknown to this project across multiple prior sessions
    # (PROGRESS.md, "name/value mismatch found, not resolved") -- a same-arc discovery
    # (workers_compensation_amendment_rules_section, GN668/2021 s.2, WCF late-tariff-payment
    # interest reduced 10%->2%) numerically matches, but per this project's own standing
    # instruction NOT to reconcile an unscoped figure by inference, that identification was
    # explicitly left unconfirmed, not adopted. (2) what correct output could dropping it
    # damage? None identifiable: if it IS the WCF rate, that content is already fully and
    # correctly captured, with primary citation, in workers_compensation_amendment_rules_
    # section; if it is something else, nobody has ever named what. An un-scoped, un-cited,
    # already-proven-harmful figure with no identified correct use is not being deprived of
    # anything by leaving the index. Dropped as noise rather than merged (there is no
    # confirmed sibling to merge it INTO -- merging into the WCF fact would be exactly the
    # unconfirmed inference this project already declined to make).
    'late_payment_penalty_rate',
    # 2026-12-08 (founder, item 7; R37, R25): two BARE STRINGS with no fact/source fields, 'registration_certificate_processing_time_new: 1 days' and 'compliance_license_processing_time_old: 28 days'. R25 test:
    # (1) defect repaired: nothing in our sources supports either figure (docs/r28_reads_2026_12_07_batch11.md: BRELA FAQ Q8 says the certificate is issued within THREE days, the BRELA newsletter says a business
    # licence within three working days, and three captured BRELA service pages state no processing time); the first was the traced source of nat_41's fabricated "siku 1" (see the [167] note in the FACT_GROUPS block).
    # (2) correct output damaged by dropping them: none; registration_certificate_processing_time already states the sourced 3 days. They are moved to the BLOCKED list (docs/statements_status_2026_12_07.md, group D).
    'registration_certificate_processing_time_new',
    'compliance_license_processing_time_old',
    'exemption_category_government_departments',
    'exemption_category_diplomatic_missions',
    'exemption_category_religious_institutions',
    'exemption_category_educational_institutions',
    'exemption_category_farm_employers_agriculture',
    'exemption_category_charitable_organizations',
    'exemption_category_local_government_authorities',
    'exemption_category_trainees_under_TAESA',
    'exemption_category_un_and_agencies',
    'exemption_category_international_organizations_aid',
    'exemption_category_water_authorities',   # 2026-11-23: SDL s.19(1)(k) (Finance Act 2024 s.112), absorbed by the consolidated sdl_exemption_categories row like its siblings; a new key must be listed here or it becomes an English fallback row
}


def is_noise_key(key: str) -> bool:
    return key in _NOISE_KEYS_REVIEWED or any(re.search(p, key) for p in _NOISE_KEY_PATTERNS)


def fact_value(v) -> str:
    if isinstance(v, dict):
        return (v.get('fact') or v.get('correct_value') or '').strip()
    return str(v).strip()


# ─── 2026-11-13 THREE-PROFILE COVERAGE BATCH ─────────────────────────────────────────────────────────────────────────────
# Employer / trader / bookkeeper questions that reached NO fact (see eval/results/coverage_profiles_before.json). Each text is
# Swahili-first, led with the asker's own words (R15), kept SHORT because retrieval rank falls with length, and cites the section
# it was read from. Primary-source detail, edition and amending-Act checks live in scripts/locked_facts.json.
_COVERAGE_2026_11_13 = {
    'paye_remittance_deadline':
        'PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.',
    'employment_particulars_required':
        'Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, mahali pa kazi, saa za kazi, malipo na faida (ELRA).',
    'employment_particulars_keeping':
        'Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki kwa anayefanya kazi chini ya siku 6 kwa mwezi. Mwajiri asipoweza kuonyesha mkataba, yeye ndiye anayethibitisha masharti ya ajira (ELRA).',
    'termination_notice_period':
        'Notisi ya kuacha au kuachishwa kazi ni siku ngapi? Mwezi wa kwanza: siku 7. Baada ya hapo: siku 4 kwa mfanyakazi wa kila siku au kila wiki, siku 28 kwa wa kila mwezi. Mkataba unaweza kuweka muda mrefu zaidi ikiwa ni sawa kwa mwajiri na mfanyakazi. Notisi iandikwe ikitaja sababu na tarehe; mwajiri anaweza kulipa mshahara wa kipindi cha notisi badala yake (ELRA).',
    'severance_pay':
        'Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).',
    'annual_leave_days':
        'Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake. Mwajiri apange ichukuliwe ndani ya miezi 6 baada ya mzunguko, au miezi 12 kwa ridhaa ya mfanyakazi na sababu ya kiutendaji (ELRA).',
    'overtime_pay_rate':
        'Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).',
    'working_hours_limits':
        'Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote (ELRA).',
    'maternity_leave_days':
        'Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).',
    'maternity_leave_premature_birth':
        'Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).',
    'paternity_leave_days':
        'Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).',
    'unfair_termination_compensation':
        'Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).',
    'domestic_worker_minimum_wage':
        'Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; na maafisa wenye stahili (entitled officers) TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.',
    'tin_apply_deadline':
        'Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).',
    'individual_income_tax_return':
        'Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hivyo mwisho ni 30 Juni ya mwaka unaofuata. Mkazi asiye na kodi ya kulipa, au mwenye mapato ya ajira tu ambayo PAYE inakatwa, hahitajiki isipokuwa TRA ikiomba (Sheria ya Kodi ya Mapato).',
    'dividend_withholding_rate':
        'Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomiliki 25% au zaidi: 5%; kampuni nyingine: 10%. Mtu binafsi anayelipa nje ya biashara hahusiki (Sheria ya Kodi ya Mapato).',
    'professional_service_fee_wht':
        'Kodi ya zuio kwa mshauri, wakili, mhasibu, mkaguzi, mhandisi au huduma nyingine za kitaalamu: mkazi 5%, asiye mkazi 15%. Haisemi kiwango cha mkandarasi wa kawaida: thibitisha na TRA (Sheria ya Kodi ya Mapato).',
    'vat_registration_who_must':
        'Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughuli za kiuchumi pia. Kamishna anaweza kumsajili anayetarajia kuanza biashara (intending trader) mwenye ushahidi (Sheria ya VAT).',
    'vat_refund_when':
        'Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).',
    'vat_refund_deadline':
        'Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).',
    'vat_credit_sale_timing':
        'Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).',
    'record_keeping_period':
        'Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).',
    'input_vat_passenger_vehicle':
        'Naweza kudai VAT ya pembejeo kwa gari la kampuni? Hapana kwa gari la abiria, vipuri au matengenezo yake, isipokuwa biashara yako ni kuuza, kukodisha au kusafirisha abiria na gari lilinunuliwa kwa kusudi hilo. Burudani nayo haidaiwi (Sheria ya VAT).',
    'late_return_penalty':
        'Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).',
    # --- existing rows REWRITTEN Swahili-first / led with the asker's words (B: rows that existed but did not surface); each keeps its
    #     committed guard anchors (checked by eval/index_quality/measure_coverage_batch_2026_11_13.py) ---
    'paye_penalty_rate':
        'Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).',
    'efd_tra_closure_authority':
        'Nikikosa kutoa risiti ya EFD adhabu ni nini? TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara kutoa risiti za EFD (Sheria ya Usimamizi wa Kodi).',
    'provisional_tax_instalments':
        'Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Mapato).',
    'VAT_zero_rated_vs_exempt_input_VAT':
        'Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.',
    'efd_not_every_business':
        'Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.',
}
_COVERAGE_NEW_KEYS = ('paye_remittance_deadline', 'employment_particulars_required', 'employment_particulars_keeping', 'termination_notice_period', 'severance_pay', 'annual_leave_days', 'overtime_pay_rate', 'working_hours_limits', 'maternity_leave_days', 'maternity_leave_premature_birth', 'paternity_leave_days', 'unfair_termination_compensation', 'domestic_worker_minimum_wage', 'tin_apply_deadline', 'individual_income_tax_return', 'dividend_withholding_rate', 'professional_service_fee_wht', 'vat_registration_who_must', 'vat_refund_when', 'vat_refund_deadline', 'vat_credit_sale_timing', 'record_keeping_period', 'input_vat_passenger_vehicle', 'late_return_penalty')
CONCISE_BILINGUAL_FACTS.update(_COVERAGE_2026_11_13)


# ─── 2026-11-16 FOUR-UNANSWERED-QUESTIONS FOLLOW-UP ─────────────────────────────────────────────────────────────
# Two NEW rows (voluntary VAT registration, construction withholding) appended after the group passages like the 2026-11-13 batch, and
# one REWRITTEN row (wcf_accident_reporting, in place: the served text gave '7 WORKING days' with no trigger and its sibling row said
# 'from date of accident'). No section numbers in the Swahili text (CLAUDE.md R44); they live in locked_facts.json metadata.
_COVERAGE_2026_11_16 = {
    'wcf_accident_reporting':
        "Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).",
    'vat_voluntary_registration':
        "Je naweza kujisajili VAT kwa hiari ukiwa chini ya kiwango? Njia zilizotajwa wazi na Sheria ya VAT ni: kufikia kiwango (TZS 200M kwa miezi 12 au TZS 100M kwa miezi 6), mtoa huduma za kitaalamu, taasisi ya Serikali, na anayetarajia kuanza biashara mwenye ushahidi (anaweza kuomba wakati wowote; Kamishna ndiye anayeamua). Maandishi ya Sheria hayataji usajili wa hiari kwa mfanyabiashara aliyepo aliye chini ya kiwango, lakini TRA inasema usajili wa hiari unaruhusiwa kwa 'shughuli maalum za kiuchumi' bila kuzitaja -- thibitisha na TRA kabla ya kuomba (Sheria ya VAT; TRA).",
    'wht_construction_services':
        'Kodi ya zuio kwa kazi za ujenzi: kwa huduma za kitaalamu zinazohusisha ujenzi (mfano usanifu, uhandisi, usimamizi), Sheria ya Kodi ya Mapato inasema kiasi kinachokatwa kinahesabiwa kwa uwiano wa 3:2 kati ya vifaa na huduma; kiwango cha huduma za kitaalamu kwa mkazi ni 5%. Sheria haisemi wazi kama mkandarasi wa kawaida wa ujenzi yumo, wala jinsi uwiano unavyotumika kwa kiasi -- thibitisha na TRA (Sheria ya Kodi ya Mapato).',
    'vat_withholding_mixed_supply':
        'Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Julai 2026, thamani inayozuiwa inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma (Sheria ya Fedha 2026). Kiwango cha bidhaa ni 3% na cha huduma ni 6%.',
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('vat_voluntary_registration', 'wht_construction_services', 'vat_withholding_mixed_supply', 'elra_application_scope', 'elra_night_work', 'elra_sick_leave', 'elra_other_paid_leave', 'elra_unpaid_leave', 'elra_paid_leave_six_months', 'elra_unfair_termination_six_months')
CONCISE_BILINGUAL_FACTS.update(_COVERAGE_2026_11_16)


# ─── 2026-11-17 FOLLOW-UP: licence validity CORRECTED, dividend clarified, four NEW rows ─────────────────────────────────────
# business_licence_expiry_30_june is REWRITTEN IN PLACE (row 168 keeps its position): the served text said every licence expires on 30 June, the pre-2014 rule (Cap.208 R.E.2002 s.7). The key still says 30_june and is
# kept (R27: renaming it orphans every anchor), so it is listed here to be embedded WITHOUT the 'key: ' prefix -- otherwise the row would still open with the words 'business licence expiry 30 june'. dividend_withholding_rate
# is clarified (a model replied '15% kwa wasio wakazi'); its text is ordered so the 15% sits BEFORE 'asiye mkazi', which keeps the row clear of its own wrong_patterns. Four NEW rows trail the index like every coverage batch.
# No section numbers in the Swahili text (CLAUDE.md R44); they live in locked_facts.json metadata.
_FOLLOWUP_2026_11_17 = {
    'business_licence_expiry_30_june':
        'Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).',
    'dividend_withholding_rate':
        'Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomiliki 25% au zaidi: 5%; kampuni nyingine: 10%. 15% si kiwango cha gawio; ni vilevile kwa mpokeaji asiye mkazi. Mkataba wa kodi mara mbili unaweza kubadilisha: thibitisha na TRA. Mtu binafsi anayelipa nje ya biashara hahusiki (Sheria ya Kodi ya Mapato).',
    'corporate_income_tax_return':
        'Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni ya mwaka unaofuata; mwaka tofauti ulioidhinishwa na Kamishna unahamisha tarehe. Si miezi 12, si 30 Septemba (hiyo ni awamu ya kodi). Mapato jumla zaidi ya TZS 100,000,000: return ipitiwe na CPA. Anayekaguliwa na CAG: miezi 9 (Sheria ya Kodi ya Mapato).',
    'business_licence_authority':
        'Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).',
    'gn605a_issuer':
        'GN 605A ni nini na nani aliitoa? Ni Amri ya Kima cha Chini cha Mshahara kwa Sekta Binafsi, 2025, iliyotolewa na Waziri anayehusika na masuala ya kazi (Waziri wa Nchi, Ofisi ya Waziri Mkuu: Kazi, Vijana, Ajira na Watu Wenye Ulemavu) chini ya Sheria ya Taasisi za Kazi, 13 Oktoba 2025; inaanza 1 Januari 2026. Si PKF wala kampuni ya ushauri.',
    # 2026-12-06 (founder, Zanzibar scope; R28 read of TRA's own pages): individual income tax / PAYE bands are the same for Mainland and Zanzibar. NEW ROW (224 -> 225): in the pending package (R48).
    'zanzibar_individual_income_tax_same_bands':
        'PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.',
    'severance_pay_income_tax':
        'Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15. Thibitisha na TRA (Sheria ya Kodi ya Mapato).',
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('corporate_income_tax_return', 'business_licence_authority', 'gn605a_issuer', 'severance_pay_income_tax')
CONCISE_BILINGUAL_FACTS.update(_FOLLOWUP_2026_11_17)

# ─── 2026-11-17 BATCH 3: the company annual-return deadline (queued in kaggle/NEXT_REGEN_QUEUE.md, founder-approved) ─────────────────────────────────────
# ONE NEW row, appended after row 214 so no existing row number moves. Ask-aligned lead (the asker's words first, R15), the value, then the qualifier; NO section number in the Swahili text (R44: it lives in locked_facts metadata).
# Companies Act Cap.212 R.E.2023: each annual return is made up to the anniversary of incorporation (or of the last return's date) and delivered within 28 days of that return date. The wrong claims it exists to displace
# are 'ndani ya miezi 12 tangu usajili' (a live reply, gate c2143c0 / 0e11c3d eval_072) and '30 Septemba'; the row names both to deny them, and the fact's own wrong_patterns are shown NOT to match it (check_correction_sync).
_BATCH3_2026_11_17 = {
    'company_annual_return_deadline':
        'Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya return iliyotangulia). '
        'Ukichelewa zaidi ya siku 28 baada ya tarehe hiyo, kampuni na maafisa wake wanaweza kutozwa faini (Sheria ya Makampuni). Si miezi 12 tangu usajili, na si 30 Septemba.',
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('company_annual_return_deadline',)
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('zanzibar_individual_income_tax_same_bands',)
# 2026-12-12 (founder-approved business-licence batch, Mainland only): 15 new rows AFTER every existing one, so no row number moves. NOT served until the held regen package (docs/regen_pending.md).
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('business_licence_who_needs', 'business_licence_one_per_place', 'business_licence_renewal_tax_clearance', 'business_licence_late_penalty', 'business_licence_penalty_trading_without', 'business_licence_penalty_within_21_days', 'business_licence_group_a_brela_vs_council', 'business_licence_fee_paid_where', 'business_licence_display_inspection', 'business_licence_eligibility_age_other_permits', 'council_service_levy_rate_current', 'council_service_levy_who_pays_threshold', 'council_service_levy_non_corporate_schedule_conflict_current', 'council_service_levy_in_lieu_of_produce_cess', 'council_hotel_levy_rate_current',)
# 2026-12-12 (founder-approved coverage batch): ONE new row AFTER every existing one, so no row number moves. NOT served until the held regen package (docs/regen_pending.md).
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('vat_exempt_education_materials_other',)
CONCISE_BILINGUAL_FACTS.update(_BATCH3_2026_11_17)

# ─── 2026-11-23: TWO NEW rows (SDL scope for household employers; NSSF contributions at age 60), founder-approved texts, appended after the company annual-return row so no existing row number moves ──────────────
# Ask-aligned lead (the asker's words first, R15), the value, then the qualifier; NO section number in the Swahili text (R44: it lives in locked_facts metadata). Both are HEDGES by construction: the first says household workers' status is not settled and the
# premises rule is not in the Act; the second says the Act is silent on any age cut-off. The consolidated sdl_exemption_categories row (above) was REVISED in place in the same pass (ten R.E.2023 paragraphs + (k) + the Gazette power).
_BATCH_2026_11_23 = {
    'sdl_domestic_workers_scope':
        "Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu. Thibitisha na TRA.",
    'nssf_contributions_age_60':
        'Michango ya NSSF inakoma ukifika miaka 60? Sheria haisemi hivyo wala kinyume; 60 ni umri wa pensheni (michango 180). Mwajiri hajaondolewa wajibu kwa anayestahili manufaa. Thibitisha na NSSF.',
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('sdl_domestic_workers_scope', 'nssf_contributions_age_60')
CONCISE_BILINGUAL_FACTS.update(_BATCH_2026_11_23)

# ─── 2026-11-24: TWO NEW rows (the SDL base: allowances are IN it; medical services are VAT-exempt on two conditions), founder-approved fact, appended after the 2026-11-23 rows so no existing row number moves ─────────────────────────────────────────────────────
# Ask-aligned lead (R15), short (the 172-char draft measured rank 1 where a 415-char one fell to 4), no section number in the Swahili text (R44). Benefits in kind are deliberately NOT asserted either way.
_BATCH_2026_11_24 = {
    'sdl_base_includes_allowances':
        "Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Faida zisizo za fedha hazijatajwa: thibitisha na TRA.",
    'form_number_payment_credit_slip':      # REWRITTEN IN PLACE (row 108 keeps its position: the key is not in _COVERAGE_NEW_KEYS): the served text was a long English key-prefixed sentence at rank 14 for the live question; a short ask-aligned Swahili lead is the measured lever (R15)
        "Nalipa SDL kwa fomu gani? Jina la fomu halijathibitishwa: ritani ya SDL inawasilishwa TRA kupitia IDRAS na malipo kwa Kamishna kufikia tarehe 7. ITX 300.01.E ni ya mwongozo wa zamani, si uhakika. Thibitisha na TRA.",
    'medical_services_vat_exempt':
        "Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.",
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('sdl_base_includes_allowances', 'medical_services_vat_exempt')
CONCISE_BILINGUAL_FACTS.update(_BATCH_2026_11_24)

# --- 2026-11-24b: FOUR NEW rows (founder-approved facts: medicines VAT-exempt, the PAYE base, the SDL deemed month of payment, the WCF base), appended after row 219 so no existing row number moves; plus the in-place WCF 'cash' correction of row 66 (built from the fact text, no entry here). ---
# Ask-aligned lead (R15), short (R15 length lesson), no section number in the Swahili text (R44). The NSSF base is HELD by the founder (the Act's 'wages' definition reads 'in respect of living').
_BATCH_2026_11_24B = {
    'medicines_vat_exempt':
        "Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zero-rated ni mauzo ya nje; bidhaa yenye msamaha na zero-rating huwa zero-rated. Thibitisha na TRA.",
    'paye_base_employment_income':
        "PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha zilizokokotolewa kisheria; si mshahara wa msingi pekee. Posho ya kurudisha gharama tu haihesabiwi. Thibitisha na TRA.",
    'sdl_deemed_month_of_payment':
        "SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya malipo yaliyolipwa Januari. Thibitisha na TRA.",
    'wcf_contribution_base':
        "WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiwango asilimia 0.5 kwa mujibu wa WCF, hulipwa kila mwezi. Mwajiri haruhusiwi kumkata mfanyakazi. Thibitisha na WCF.",
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('medicines_vat_exempt', 'paye_base_employment_income', 'sdl_deemed_month_of_payment', 'wcf_contribution_base')
CONCISE_BILINGUAL_FACTS.update(_BATCH_2026_11_24B)

# 2026-12-05 R15 package: FOUR rows revised IN PLACE (31, 39, 45, 64; no key added, so no row moves and rag_fact_count stays 224). Each replaces served text that
# carried a claim the primary text does not support or states imprecisely (docs/r28_queue.md items 7 and the 2026-12-06 advisor review items 20 and 27).
# Ask-aligned lead (R15), short (R15 length lesson), no consolidated-Act section number in the Swahili text (R44); GN paragraph numbers are kept.
# 'mfanyakazi wa kwanza' is deliberately NOT used in the WCF row: it is an anchor of the accepted-ambiguous OSHA/WCF small-count guard, and a third match would widen that ambiguity for no reason.
_BATCH_2026_12_05 = {
    'objection_extension_statutory_right':
        "Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu akiridhika hutoa nyongeza (Sheria ya Usimamizi wa Kodi). Thibitisha na TRA.",
    'brela_share_transfer_legal_effect':
        "Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.",
    'wcf_new_employer_registration':
        "Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenzi Mkuu wa WCF kwenye Fomu WCR-1 (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185/2016, kanuni ya 9(1)). Thibitisha na WCF.",
    'paye_bands_monthly_2025_26':
        "PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).",
}
CONCISE_BILINGUAL_FACTS.update(_BATCH_2026_12_05)

# ─── 2026-12-07 (founder: write the scope facts NOW and ship them in the ONE held regen, R48): EIGHT NEW rows (225 -> 233), appended so no existing row number moves ──────────────────────────────
# Ask-aligned lead (the asker's words first, R15), the value, then the qualifier; NO section number (R44). R28 reads: docs/decisions/2026-12-07_scope_facts_r28.md. Rank UNMEASURED until the dry run (owed: docs/regen_pending.md).
_SCOPE_2026_12_07 = {
    'elra_application_scope':
        'ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la Wananchi, Polisi, Magereza, Jeshi la Kujenga Taifa, Zimamoto na Uokoaji, na Idara ya Uhamiaji, lakini hata kwao marufuku ya ajira ya watoto, kazi ya kulazimishwa na ubaguzi kazini inatumika (ELRA).',
    'elra_night_work':
        'Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku; kwa saa za ziada za usiku asilimia 5 inahesabiwa kwenye kiwango cha overtime. Hawaruhusiwi kufanya kazi usiku: wajawazito (miezi 2 kabla ya kujifungua), mama (miezi 2 baada ya kujifungua), walio chini ya miaka 18, na aliyethibitishwa na daktari kuwa hawezi (ELRA).',
    'elra_sick_leave':
        'Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).',
    'elra_other_paid_leave':
        'Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, mjukuu, kaka au dada; mwajiri anaweza kuomba uthibitisho wa tukio (ELRA).',
    'elra_unpaid_leave':
        'Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongezwa kwa makubaliano ya pande mbili (Sheria ya Marekebisho ya Sheria za Kazi, 2025).',
    'elra_paid_leave_six_months':
        'Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa msimu ana haki; aliyefanya kazi kwa mwajiri yuleyule zaidi ya mara moja kwa mwaka na jumla ya muda ikazidi miezi 6 pia ana haki (ELRA).',
    'elra_unfair_termination_six_months':
        'Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).',
    'royalties_wht_rate':
        'Zuio la kodi la mirabaha ni asilimia ngapi? Asilimia 15 kwa wakazi na wasio wakazi; mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10. Mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania haina kiwango tofauti tangu 1 Julai 2026: ni asilimia 15 kama mirabaha mingine (Sheria ya Fedha 2026; Sheria ya Kodi ya Mapato).',
    'company_name_maintenance_fee':
        'Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.',
    'vat_exempt_unprocessed_agricultural_produce':
        "Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).",
    'vat_exports_zero_rated':
        'Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni, akiwa na ushahidi wa nyaraka kwamba zitaondolewa nchini (Sheria ya VAT).',
    'vat_education_services_exempt':
        'Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari; vyuo vya ufundi na vya kijamii; vyuo vikuu; elimu ya watu wazima na ufundi stadi; taasisi za watu wenye ulemavu; na mafunzo ya wanamichezo (Sheria ya VAT).',
    'vat_residential_property_exempt':
        'VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya kwanza ya nyumba mpya iliyojengwa, au uuzaji upya wa nyumba iliyokaliwa kwa chini ya miaka miwili; nyumba ya thamani isiyozidi TZS 50,000,000 inayouzwa na msanidi wa mali isiyohamishika pia imesamehewa (Sheria ya VAT).',
    'vat_insurance_exempt_kinds':
        'Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).',
    'vat_exempt_education_materials':
        'Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia (Sheria ya VAT).',
    'nssf_coverage_scope':
        'NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF). Je, aliyejiajiri anaweza kujiunga mwenyewe? Sheria haisemi kama ni lazima au kwa hiari: thibitisha na NSSF.',
    'tin_apply_duty_scope':
        'Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).',
}
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + ('vat_exempt_unprocessed_agricultural_produce', 'vat_exports_zero_rated', 'vat_education_services_exempt', 'vat_residential_property_exempt', 'vat_insurance_exempt_kinds', 'vat_exempt_education_materials', 'nssf_coverage_scope', 'tin_apply_duty_scope',)
CONCISE_BILINGUAL_FACTS.update(_SCOPE_2026_12_07)

# 2026-12-10 (held package, stage-2 index-gap read, docs/decisions/2026-12-10_stage2_index_gap_read.md): the English `key: value` row for gn487a_nature ranked 7 / 2 / 8 for the three natural phrasings of "what does GN 487A prohibit". Swahili-first, the asker's words first,
# every activity taken from the 15 CONFIRMED gn487a_prohibited_activity_* facts (the exceptions stay in their own rows: "Baadhi zina vighairi"); measured rank 1 / 1 / 1 in the dry run (eval/results/dryrun_regen_2026_12_10.json). NO new sourcing: nothing here is not in a CONFIRMED locked fact.
_GAP_2026_12_10 = {
    'gn487a_nature':
        'GN 487A inasema nini hasa, inazuia nini kwa wageni (wasio raia)? Inakataza wageni kufanya shughuli 15 za biashara, si masuala ya uhamiaji: rejareja na jumla, pesa za simu, kutengeneza simu na vifaa vya kielektroniki, saluni, usafi wa nyumba na ofisi, uchimbaji mdogo, posta na vifurushi ndani ya nchi, '
        'uongozaji watalii ndani ya nchi, redio na TV, makumbusho na curio, udalali wa biashara na majengo, clearing and forwarding, ununuzi wa mazao shambani, mashine za kamari, viwanda vidogo (micro na small). Baadhi zina vighairi.',
}
CONCISE_BILINGUAL_FACTS.update(_GAP_2026_12_10)


def build_fact_text(key: str, value: str) -> str:
    # Concise Swahili-dominant text for high-stakes facts (short — no long English tail).
    if key in CONCISE_BILINGUAL_FACTS:
        return CONCISE_BILINGUAL_FACTS[key]
    # All other facts: readable key + value.
    key_readable = key.replace('_', ' ')
    return f'{key_readable}: {value}'


# ─── 2026-12-16 v19 INDEX PACKAGE (founder-approved batches 1, 2, 2b, 3, 4, 5, 6 = 119 statements; batch 8 = everyday-wording aliases for the 117 English key:value rows) ──────────────────────────────────────
# The 119 rows are APPENDED after every existing row (so no existing row number moves); their texts are the founder-approved Swahili statements, generated into scripts/v19_index_rows.json by scripts/v19_index_rows.py.
# ALIASES ARE RETRIEVAL TEXT ONLY: they are added to the EMBEDDED copy of a row (`embed_passages`), never to the SERVED text (rag_facts_text.json holds the plain statement), exactly like the 'passage: ' prefix.
import os as _os
_HERE_V19 = _os.path.dirname(_os.path.abspath(__file__))
_V19_ROWS_PATH = _os.path.join(_HERE_V19, 'v19_index_rows.json')
_V19_ALIASES_PATH = _os.path.join(_HERE_V19, '..', 'docs', 'answer_statements', 'v19_batch_08_aliases_2026_12_16.json')


def _read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


_V19_ROWS = _read_json(_V19_ROWS_PATH)['rows'] if _os.path.exists(_V19_ROWS_PATH) else {}
CONCISE_BILINGUAL_FACTS.update({_k: _v['text'] for _k, _v in _V19_ROWS.items()})
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + tuple(k for k in _V19_ROWS if k not in _COVERAGE_NEW_KEYS)
_V19_ALIASES = {_k: list(_v['aliases']) for _k, _v in _V19_ROWS.items()}
if _os.path.exists(_V19_ALIASES_PATH):
    for _k, _v in _read_json(_V19_ALIASES_PATH)['rows'].items():
        _V19_ALIASES.setdefault(_k, list(_v['aliases']))


_V19_SUPP_PATH = _os.path.join(_HERE_V19, '..', 'docs', 'answer_statements', 'v19_batch_09_alias_supplement_2026_12_16.json')
if _os.path.exists(_V19_SUPP_PATH):    # 2026-12-16 batch 9: extra aliases for the 6 new rows whose probes fell outside the top 3 (retrieval text only)
    for _k, _al in _read_json(_V19_SUPP_PATH)['rows'].items():
        assert _k in _V19_ROWS, _k
        _V19_ALIASES[_k] = _V19_ALIASES.get(_k, []) + [_a for _a in _al if _a not in _V19_ALIASES.get(_k, [])]

_V19_FIX_PATH = _os.path.join(_HERE_V19, '..', 'docs', 'answer_statements', 'v19_batch_10_alias_fix_2026_12_18.json')
if _os.path.exists(_V19_FIX_PATH):    # 2026-12-18 batch 10 (founder, Part B): retrieval-only aliases on EXISTING rows that the v19 rows displaced out of the regen's critical top 3 (never served text)
    for _k, _al in _read_json(_V19_FIX_PATH)['rows'].items():
        assert _k not in _V19_ROWS and not _k.startswith('_'), _k    # existing rows only; the new rows' aliases live in batch 8/9
        _V19_ALIASES[_k] = _V19_ALIASES.get(_k, []) + [_a for _a in _al if _a not in _V19_ALIASES.get(_k, [])]

_V19_REVERTS_PATH = _os.path.join(_HERE_V19, 'v19_alias_reverts.json')
_V19_REVERTED = frozenset(_read_json(_V19_REVERTS_PATH)['reverted']) if _os.path.exists(_V19_REVERTS_PATH) else frozenset()    # rows whose aliases HURT their own leave-one-out rank (eval/index_quality/v19_rank_check_2026_12_16.py)


# ─── 2026-12-21 v20 INDEX PACKAGE (founder-approved: 21 new W3 facts, 106 W3b rewrites of English key:value rows, the batch-00b wording of 4 rows, 12 removals; ONE batched regen, R48) ──────────────────────────────
# Generated into scripts/v20_index_rows.json by scripts/v20_index_rows.py from the approved notes (every text pinned by sha256 in docs/answer_statements/approvals.json, batches 14-20).
#   new_rows  APPENDED after every existing row (like v19), so no existing row moves because of them.
#   rewrites  REPLACE the served text of an existing key IN PLACE (CONCISE_BILINGUAL_FACTS), so they move nothing.
#   removed   keys dropped from the served index: this does shift later row numbers; every pin is by key or re-derived (scripts/verify_v20_package.py).
# Aliases of the new rows are RETRIEVAL TEXT ONLY, like v19. The rewritten rows keep the aliases they already have (keyed by fact key).
_V20_PATH = _os.path.join(_HERE_V19, 'v20_index_rows.json')
_V20 = _read_json(_V20_PATH) if _os.path.exists(_V20_PATH) else {'new_rows': {}, 'rewrites': {}, 'removed': []}
CONCISE_BILINGUAL_FACTS.update(_V20['rewrites'])
CONCISE_BILINGUAL_FACTS.update({_k: _v['text'] for _k, _v in _V20['new_rows'].items()})
_COVERAGE_NEW_KEYS = _COVERAGE_NEW_KEYS + tuple(k for k in _V20['new_rows'] if k not in _COVERAGE_NEW_KEYS)
for _k, _v in _V20['new_rows'].items():
    _V19_ALIASES[_k] = list(_v['aliases'])
V20_REMOVED = frozenset(_V20['removed'])


def embed_suffix(key):
    """The retrieval-only alias text appended to a row's EMBEDDED copy ('' for a row with no aliases, or whose aliases the R15 rank check reverted). NEVER part of the served text."""
    al = None if key in _V19_REVERTED else _V19_ALIASES.get(key)
    return (' Maneno ya kawaida ya swali: ' + '; '.join(al) + '.') if al else ''


def embed_passages(texts, keys):
    """The strings that get EMBEDDED: 'passage: ' + the served text + the row's alias suffix. The served texts are untouched."""
    assert len(texts) == len(keys)
    return [E5_PASSAGE_PREFIX + t + embed_suffix(k) for t, k in zip(texts, keys)]


def build_fact_texts():
    """Return (kept_texts, kept_keys, dropped_keys) — importable without side effects.

    Rows are emitted per fact key, EXCEPT that FACT_GROUPS members are absorbed into one
    consolidated passage per group, appended after the per-key rows (the position the
    2026-08-25 measurement used).
    """
    with open(FACTS_PATH, encoding='utf-8') as f:
        facts = json.load(f)

    missing = [k for k in _GROUP_MEMBERS if k not in facts]
    assert not missing, (
        f'FACT_GROUPS names {len(missing)} key(s) absent from locked_facts.json: {missing}. '
        f'A renamed or removed fact would otherwise be silently dropped from the index.')

    texts, keys, dropped, absorbed, trailing = [], [], [], [], []
    for k, v in facts.items():
        if k == '_meta':
            continue
        if k in V20_REMOVED:
            continue    # 2026-12-21 v20: removed from the served index by the founder (the locked fact stays)
        if is_noise_key(k):
            dropped.append(k)
            continue
        if k in _GROUP_MEMBERS:
            absorbed.append(k)
            continue
        if k in _COVERAGE_NEW_KEYS:
            # 2026-11-13: NEW coverage rows are emitted AFTER the group passages, so no existing row number moves. Index positions
            # are pinned all over this repo (row 9, row 57, the ladder at 181, ...); inserting 24 rows mid-index would have shifted
            # every group passage by 24 and silently invalidated each of those pins.
            trailing.append(k)
            continue
        texts.append(build_fact_text(k, fact_value(v)))
        keys.append(k)

    for gname, spec in FACT_GROUPS.items():
        lost = [k for k in spec['keys']
                if k not in spec.get('figure_absent_ok', ())
                and (fig := _figure_of(fact_value(facts[k]))) and fig not in spec['text']]
        assert not lost, (
            f"group '{gname}' drops the figure asserted by {lost} — consolidation must carry "
            f'every absorbed value into the passage, or the index has lost a fee.')
        texts.append(spec['text'])
        keys.append(gname)

    for k in trailing:
        texts.append(build_fact_text(k, fact_value(facts[k])))
        keys.append(k)
    missing_new = [k for k in _COVERAGE_NEW_KEYS if k not in facts]
    assert not missing_new, f'_COVERAGE_NEW_KEYS names key(s) absent from locked_facts.json: {missing_new}'

    assert len(absorbed) == len(_GROUP_MEMBERS), (absorbed, sorted(_GROUP_MEMBERS))
    return texts, keys, dropped


if __name__ == '__main__':
    from sentence_transformers import SentenceTransformer

    fact_texts, fact_keys, dropped = build_fact_texts()
    print(f'[rag] kept {len(fact_texts)} facts, dropped {len(dropped)} noise')

    print(f'[rag] Loading model: {EMBED_MODEL}')
    model = SentenceTransformer(EMBED_MODEL)

    # e5 asymmetric retrieval: embed facts as passages. The plain fact_texts are
    # still what gets saved + injected into the prompt; only the embedded copy is
    # prefixed. Queries get the 'query: ' prefix at retrieval time in modal_app.py.
    print(f'[rag] Embedding {len(fact_texts)} facts (with e5 passage prefix)...')
    fact_texts_prefixed = embed_passages(fact_texts, fact_keys)
    embeddings = np.array(model.encode(fact_texts_prefixed, show_progress_bar=True))

    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    embeddings = embeddings / (norms + 1e-10)
    print('[rag] normalized embeddings for cosine similarity')

    np.save(OUTPUT_NPY, embeddings)
    with open(OUTPUT_TEXTS, 'w', encoding='utf-8') as f:
        json.dump(fact_texts, f, ensure_ascii=False, indent=2)

    print(f'[rag] Saved {OUTPUT_NPY} ({embeddings.shape})')
    print(f'[rag] Saved {OUTPUT_TEXTS} ({len(fact_texts)} facts)')
